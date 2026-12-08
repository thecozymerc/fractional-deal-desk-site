"""Render review copies of the two public Step 1 videos with Gemini narration."""
import argparse
import base64
import hashlib
import html
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import urllib.request

ROOT = Path("runbook-a-tools")
STORY = "step1_artifact_pull_story_v14"
CHECKER = "step1_checker_public_demo_v14.mp4"
VOICES = {"SALES": "Puck", "DEAL DESK": "Kore", "Narrator": "Kore"}
CHECKER_LINES = [
    (0, "Narrator", "The intake checker compares the files received with the expected evidence for this fictional deal."),
    (7, "Narrator", "With all six categories and their expected documents present, intake is green."),
    (15, "Narrator", "When discount rules are missing, the price book alone is insufficient. The checker puts intake on hold."),
    (30, "Narrator", "A missing required pricing playbook is a red hard stop. Even a green intake result does not approve the deal."),
]


def story_lines():
    page = html.unescape((ROOT / (STORY + ".html")).read_text())
    cues = re.findall(r"^(\d\d):(\d\d):(\d\d),(\d{3})[^\n]*\n(SALES|DEAL DESK): ([^\n]+)", page, re.M)
    if len(cues) != 14:
        raise ValueError("Story transcript changed. Review its cues before synthesis.")
    return [(3600*int(h) + 60*int(m) + int(s) + int(ms)/1000, role, line.strip())
            for h, m, s, ms, role, line in cues]


def synthesize(role, line):
    payload = {"model": "gemini-3.8-flash-lite-tts",
               "input": [{"type": "user_input", "content": [{"type": "text", "text": line,
                   "annotations": [{"type": "speech_metadata", "style": "Conversational American English, clear, unhurried, matter-of-fact."}]}]}],
               "response_format": {"type": "audio"},
               "generation_config": {"speech_config": [{"voice": VOICES[role]}]}}
    request = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions",
        data=json.dumps(payload).encode(), headers={"Content-Type": "application/json",
        "x-goog-api-key": os.environ["GEMINI_FREE_TIER_API_KEY"]})
    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.load(response)
    chunks = [base64.b64decode(c["data"], validate=True) for s in result["steps"]
              if s["type"] == "model_output" for c in s["content"] if c["type"] == "audio"]
    if len(chunks) != 1:
        raise ValueError("Expected one spoken WAV per cue")
    return chunks[0]


def ffmpeg(*args):
    return subprocess.check_output(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", *map(str, args)])


def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
        "format=duration", "-of", "csv=p=0", str(path)]))


def render(source, lines, directory, out):
    total = duration(source)
    pcm = bytearray(round(total*24000)*2)
    for i, (start, role, line) in enumerate(lines):
        end = lines[i+1][0] if i+1 < len(lines) else total
        cue = directory / "cue.wav"
        cue.write_bytes(synthesize(role, line))
        speed = max(1.0, duration(cue)/(end-start-0.12))
        if speed > 1.45:
            raise ValueError(f"Cue at {start}s needs a shorter take")
        sound = ffmpeg("-i", cue, "-af", f"atempo={speed}", "-ar", "24000", "-ac", "1", "-f", "s16le", "-")
        offset = round(start*24000)*2
        if not sound or offset+len(sound) > round(end*24000)*2:
            raise ValueError(f"Cue at {start}s does not fit")
        pcm[offset:offset+len(sound)] = sound
    raw = directory / "voice.pcm"
    raw.write_bytes(pcm)
    ffmpeg("-i", source, "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", raw,
           "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
           "-movflags", "+faststart", out)
    def video_hash(path):
        return ffmpeg("-i", path, "-map", "0:v:0", "-c", "copy", "-f", "hash", "-")
    if video_hash(source) != video_hash(out) or abs(duration(out)-total) > 0.08:
        raise ValueError("Output changed the video stream or duration")
    ffmpeg("-i", out, "-f", "null", "-")
    out.with_suffix(".json").write_text(json.dumps({"cues": lines, "sha256": hashlib.sha256(out.read_bytes()).hexdigest()}, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        directory = Path(temp)
        story = directory / "story.mp4"
        encoded = "".join((ROOT / f"{STORY}.part{i}.b64.txt").read_text().strip() for i in (1, 2, 3))
        story.write_bytes(base64.b64decode(encoded, validate=True))
        assets = [(story, story_lines(), "PUB-01", "d2cf220d214e640c03a4c633032396b539b44a41d6932765eaf8964e806c9cae"),
                  (ROOT / CHECKER, CHECKER_LINES, "PUB-02", "1a26871c2fe40bb6940e52397afd1e03defedd95bd5d550e4b098bcfc660d498")]
        for source, lines, name, expected in assets:
            if hashlib.sha256(source.read_bytes()).hexdigest() != expected:
                raise ValueError(f"{name} changed. Review the current master first.")
            if not 0 <= lines[-1][0] < duration(source):
                raise ValueError("Cues fall outside the source video")
        if args.check:
            print("Both masters and cue lists verified.")
            return
        outdir = Path("voice-review")
        outdir.mkdir(exist_ok=True)
        for source, lines, name, _ in assets:
            render(source, lines, directory, outdir / f"{name}.mp4")


if __name__ == "__main__":
    main()
