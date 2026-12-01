# Step 1 v1.4 — Video acceptance audit and replacement production specification

**Decision:** Existing MP4s are useful, version-correct result reels, but fail Rule 119 as complete instructional walkthroughs. Technical tracker concurrence: 49/50, item 08 desktop signed-in scroll only remains partial. Media compliance is separately open. Owner decides certification and publication; do not silently substitute a public teaser for the required internal walkthrough.

## 1. Authority and actual evidence

- [README — Making Tool Videos (read first)](https://docs.google.com/document/d/1uuSmH1A5G86_04PDku0Q4Lc7KDY6z-_STry09zpXio4/edit): screens only, actual tool running while filmed, each step named before it happens, sequential and phone-readable; get/paste, terminal, command and real output, entire result (checker table, summary, verdict, second tab), real failure scenarios including wrong-kind evidence, Drive/index filing, pretesting and exact words.
- [TEMPLATE — Tool Videos](https://docs.google.com/document/d/1M-ZsLWQv6DPYhLlgepmpwpVJtvnIZcG8x1GxF4s-jUc/edit), sections 1–4 and fill-in block: retain real output transcripts; close on actual result file; link next to tool in index and checklist; trash previous release only after replacement; board, Plans log and Tool Review Checklist version/link records.
- [Checker current film](https://drive.google.com/file/d/15GQp9KosU_QfytUWbbRNL_0PToF7jZNk/view): actual MP4 downloaded, 1920x1080 H.264, 30fps, 41.533s. Title 0–5s; case title and rendered transcript alternations; transcript frames approximately 3.2s each (7.53–10.73, 13.20–16.40, 18.93–22.13, 24.60–27.80, 30.33–33.53); closing text 33.53–41.53 describes register but never opens it. Actual five runs and verbatim output provenance reported by Muse; visual review confirms the rendered output style, not live capture.
- [Gate current film](https://drive.google.com/file/d/1mbkfw79-zXw890JndcHZfgkcZ_PVCAzb/view): actual MP4 downloaded, 1920x1080 H.264, 30fps, 52s. Title 0–5s; case title/banner alternations; banners roughly 4s each (7.53–11.53, 14–18, 20.53–24.53, 27–31, 33.53–37.53, 40–44); ending text 44–52. Actual six states executed through shipped verdict code reported by Muse; film displays cards rather than live page interaction.
- [Merged PR #20](https://github.com/thecozymerc/fractional-deal-desk-site/pull/20), merge 5c131e1e8af4da2735a971b5d26c0c0e9126f23c; current tools v1.4. Do not change tool behavior to make filming easier.

## 2. Compliance findings

| Requirement | Checker | Gate |
|---|---|---|
| Current shipped version, real outcome provenance | Pass on recorded execution evidence; version visible | Pass on recorded execution evidence; version visible |
| Screens only, no presenter | Pass | Pass |
| Actual screen operation during filming | Fail: static typeset terminal transcripts | Fail: reconstructed banners, not live form |
| Obtain/open tool on screen; show destination | Fail | Fail |
| Show terminal/folder/command then execution | Fail: command text present, no actual interactive workflow | Browser-specific equivalent absent (opening deployed URL, controls, input/attestation); do not invent a terminal step |
| Whole actual result | Fail: register not opened, neither tab shown | Fail: no actual header/table/provenance/manifest/claims/sign-off/result export |
| Failure scenarios | Partial: actual outcomes shown, but no visible file changes/run; wrong-kind core example missing | Partial: cards show real verdicts, but no visible trigger/reset; wrong-kind example missing |
| Phone-readable timing | Fail: dense terminal frames held ~3.2 seconds | Partial: larger banners but ~4 seconds, no workflow to follow |
| Close on actual output | Fail: explanatory card only | Fail: explanatory card only |
| Saved run transcripts | Reported real runs; source transcript locations not documented in reviewed records | Same; retain and link fresh browser capture/state records |
| Drive, Index, Checklist, guides | Pass: correct current IDs and links read back; prior versions trashed per Muse record | Pass, same |
| Build records | Board record exists; Plans video entry not verified; Tool Review Checklist currently scoped to site tools per Muse, explicit applicability decision required rather than forcing irrelevant rows | Same |

Do not assert invented verdicts or false outcomes. The issue is the format, workflow completeness, traceability and release record, not evidence that the rendered verdicts are false. Do not overwrite or trash existing films during production of replacements.

## 3. Common production gate (both replacements)

1. Freeze the exact merged main commit used for recording. Record Git SHA, actual tool version, source URL and checksums. Use only the approved fictional Kestrel/Meridian $783,900 v7, opportunity 0068c00000xR9pLQAS, or a distinct coherent fictional training pack; never mix with the old $240k case or unrelated ExampleCo confirmation. No actual client/confidential data. Make separate copied folders per case.
2. Pretest each case and save raw stdout/stderr, exit code, generated register and manifest/receipt inventory; for the browser save actual state JSON, exported CSV, screenshots of the exact banner and a run log with changed controls. Capture exact expected vs observed result before recording. Fixture docs are presence samples; humans confirm scope/authenticity. Never use prerecorded result cards as a substitute for operating the tool.
3. Use genuine screen recording or lossless capture of the actual screen while the tool executes. Sequential captions precede each action. Crop/zoom to improve readability but never omit a required part of the result. For desktop screen, keep critical text readable at normal phone playback; show each dense section at a usable zoom, in several consecutive shots if needed. Hold verdicts at least 12–15s in the short demonstration (production guidance, not an existing Rule 119 numerical requirement); longer if necessary. Full workflow length is driven by comprehension, not a forced 42/52s limit. No fake terminal animation, fabricated mouse movement, invented outputs, or overlays impersonating the tool.
4. Show actual verdict text exactly as emitted, including HOLD vs PASS. A caption explaining why is clearly separate from the tool's own output. GREEN intake is not deal approval. Show a test-case title with the fictional deal and specific missing/changed component; avoid generic TEST IDs in publication cuts.
5. Produce a full internal walkthrough first. A separately labeled short public demonstration may be cut only if owner approves; it does not replace the complete Rule 119 artifact. Keep gate internal unless owner expressly authorizes publication. Use existing board coordination for the release. Never make a Drive file broadly accessible merely to obtain footage.

## 4. Checker — executable shot list

**Target internal length: roughly 3–5 minutes, or longer if the actual register and failure cases require it.** Do not accelerate through required content.

| Shot | Approx duration | Actual screen action and required evidence |
|---|---:|---|
| 1. Get it | 15–25s | Open approved source/Drive location for the shipped checker and manifest template. Download/copy into separate fictional folder; show files landing. Show the exact staged inventory and its missing/received log. |
| 2. Open terminal | 10–15s | Show folder listing, Python environment and checker v1.4; if installation needed show or document `python -m pip install openpyxl`. |
| 3. Complete case | 25–35s | Type/run actual command; show full terminal output in legible sequential sections, exact verdict, path and exit code. |
| 4. Register | 45–75s | Open the actual produced XLSX in native Sheets (import); show full Primary_Source_Gate rows a–f, file names, hashes, notes, counts D16:D22 and D23 verdict; show entire Audit_Checklist second tab. Show remaining sections, not just a banner. |
| 5a. Missing discount policy file | 20–30s | Show expected filename in manifest, remove only its actual receipt from copied folder; run again, show exact YELLOW CONDITIONAL HOLD and named missing component, generated register and D23. |
| 5b. Missing governing book | 20–30s | Show separate required restricted book missing, with remaining actual book present; run, show actual RED firewall outcome. For per-product variant declare four and keep one, show RED. |
| 5c. Wrong-kind core file | 20–30s | Replace an expected core (b/c) document with screenshot or unsupported file in copied folder; run and show actual RED core/manifest outcome. Do not count a screenshot of governing book as eligible; confirmation document screenshots are a different rule. |
| 5d. No manifest | 15–25s | Show copy with manifest removed; run production mode, exact RED. Historical replay if needed only in clearly labeled appendix with LEGACY, not operational clearance. |
| 6. Close | 15–20s | Open actual result file from the last run, show named gap and verdict; return to complete register if desired, explicitly state HOLD/RED is not permission to proceed. |

Command pattern for a staged fictional folder (substitute its actual path; no unverified transcript strings inserted):

```sh
python step1_tool_artifact_intake_checker.py "/path/to/Kestrel-complete" --deal "Kestrel — fictional training" --opp "0068c00000xR9pLQAS" --ae "Training AE"
```

Use matching manifest opportunity ID and actual destination filenames. Run without `--legacy-v13` for every production case. The command prints `VERDICT:` and `REGISTER SAVED:`; capture the actual values. Record exit 0 GREEN, 1 YELLOW HOLD/PASS, 2 RED (verify each actual process exit). For named proprietary discount-policy example use `--e-proprietary --e-location` with matching declared null discount_rules and actual price book; this is a distinct permitted YELLOW PASS, never conflate with the missing-file YELLOW HOLD.

## 5. Primary Source Gate — browser-specific shot list

**Target internal length: roughly 3–5 minutes or longer.** The README's terminal steps adapt to browser operation; actually navigate/open/use the shipped browser tool, rather than showing a terminal or fabricating a download requirement. Begin at the real hub and show version. Use actual page, not a reconstructed design.

| Shot | Approx duration | Actual screen action and required evidence |
|---|---:|---|
| 1. Get/open | 15–20s | Click the approved internal hub link to blank production gate; show v1.4 and baseline RED. Open the fictional manifest and actual receipt list. |
| 2. Header and categories | 30–45s | Fill account, opportunity, deal value, participant/date; show six rows a–f and real filenames/status/native/source, provenance and actual governing playbook structure. |
| 3. Inventory and sign-offs | 30–45s | Paste same confirmed manifest into Section 2c, paste actual eligible receipt filenames, attest; show named component results, quarantine claims and all sign-offs, firewall last; observe exact GREEN. |
| 4. Whole output | 30–45s | Scroll sequentially through all actual sections: header, six rows/counts, provenance, expected inventory, receipt/attestation, quarantine log, notes/sign-offs and verdict. Save JSON, export CSV and open actual saved artifacts; show their contents including manifest/receipt and verdict-related evidence. |
| 5a. Missing expected discount rules | 20–30s | Remove expected receipt filename without deleting manifest slot; show sign-off reset, re-attest/re-sign after verifying remaining files and observe exact YELLOW HOLD. |
| 5b. Unchecked firewall / missing governing book | 20–30s | Restore complete list and attestation; uncheck only firewall → exact RED. Then show missing required governing receipt after appropriate fresh attestation, exact RED. |
| 5c. Clear inventory / wrong-kind file | 20–30s | Clear JSON → exact RED and visible receipt/firewall reset; separately set a core file to screenshot/partial and capture actual RED. |
| 5d. Restore saved session | 15–25s | Load saved JSON; visibly show required fresh receipt/firewall review; do not portray prior GREEN as current clearance. |
| 6. Close | 15–20s | Show actual exported register/JSON, evidence references and named gaps; return to page and current verdict. No client authorization inferred. |

If demonstrating allowed proprietary policy or applicable CONFIRMED_NONE, do it in a separately labeled scenario with actual governing book and correct manifest slots. Do not use unrelated ExampleCo email for Kestrel.

## 6. Media release checklist (per video; actual production remains pending)

- [ ] Rule 119 README and template re-read immediately before filming.
- [ ] Exact main SHA, source version, fixture case/opportunity, manifest and evidence filenames recorded.
- [ ] Pretest output locations, exit codes / live UI states, run logs saved; exact verdicts captured rather than paraphrased.
- [ ] Actual screen-recorded acquisition/open, input, execution, whole output, real failures and actual result close verified; phone playback reviewed; captions readable.
- [ ] New named MP4 placed in Website build folder; reviewer watches actual MP4 and verifies correct version, complete sequence and truthful outcomes before any link swap.
- [ ] Backup old MP4 and link metadata; new video links verified in Index C4/C7 (and named row labels B4/B7), Simple Checklist beside respective tool, both WATCH IT RUN guide links. Update displayed duration and describe it as full walkthrough.
- [ ] Log actual Drive ID, version, date, duration, production SHA, test evidence locations and reviewer in board, Plans log, and Tool Review Checklist as applicable. If site-tool-only checklist excludes these tools, document owner-approved exception or approved equivalent record; do not fabricate a completed entry.
- [ ] Retire previous public/active links only after approved replacement works; trash old active video only per owner/Rule 119 after recoverable backup.
- [ ] Explicit claim release; no unintended changes to production tools, original playbooks or Steps 2–6.

This specification is a proposed production correction, not a completed replacement MP4 or amended Rule 119. Existing media unchanged. Full videos need an actual recording-capable environment and an authorized filing/link swap. The owner can accept the technical 49/50 result with the separately disclosed media deficit and desktop limitation; complete package certification remains their decision.


## 7. Subsequent production and owner-directed release record — Dec 1, 2026

The original inspection and proposed shot lists above remain a historical record. Two actual local screen-recorded v1.4 walkthroughs were subsequently produced (checker 4:22; gate 4:09), with genuine CLI and browser execution, actual workbook, failure runs, export and reset evidence. The copies are private operator training assets in the Website build folder. The recordings use verified shipped source locally, LibreOffice rather than native Google Sheets during capture, and some spreadsheet text remains compressed. Do not describe them as independently certified full Rule 119 compliance. Prior rendered reels are preserved.

The owner directed the website publication of a separate checker-only 45-second fictional Kestrel demonstration. [PR #22](https://github.com/thecozymerc/fractional-deal-desk-site/pull/22) adds actual MP4 footage and a separate player linked from both mirrored tool hubs. It shows complete GREEN, missing declared discount rules YELLOW HOLD, and missing governing pricing book RED, with approximately 13-second readable verdict holds. The public cut is expressly not a complete operator guide. No gate recording or private recovery bundle is published. Full decode passed; 616,338 bytes, SHA-256 1a26871c2fe40bb6940e52397afd1e03defedd95bd5d550e4b098bcfc660d498. Automated regression: 31 Python, 22 gate scenarios, snapshot-reset checks, 42 mirrored cards. Technical 49/50 unchanged; desktop bookmark limitation remains disclosed. Owner-directed release is not independent media certification. Exact internal locations and recovery copies are recorded on the coordination board.
