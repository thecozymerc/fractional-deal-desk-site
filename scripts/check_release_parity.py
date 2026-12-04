#!/usr/bin/env python3
"""Read-only static release parity evidence; Python 3 standard library.

Run from repository root after both hosts deploy the same approved commit:
  python scripts/check_release_parity.py --ref <full-commit-sha> --output /tmp/parity.json
Exit 0 only when every tested response matches the source bytes.
Network failure, redirect off host, missing file or transformation is a failure.
No deployment, credential access, POST, or billable AI API call.
"""
import argparse
import hashlib
import json
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import PurePosixPath

ORIGINS = {
    "cloudflare": "https://fractional-deal-desk-site.pages.dev",
    "github_pages": "https://thecozymerc.github.io/fractional-deal-desk-site",
}
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
PUBLIC_EXT = {".html", ".js", ".css", ".json", ".xml", ".txt", ".svg",
              ".jpg", ".jpeg", ".png", ".webp", ".ico", ".pdf", ".xlsx",
              ".csv", ".py", ".md", ".mp4", ".vtt", ".eml", ".zip", ".docx", ".pptx"}

def git(*args):
    return subprocess.check_output(["git", *args])

def digest(data):
    return hashlib.sha256(data).hexdigest()

def route_to_file(route):
    p = urllib.parse.unquote(urllib.parse.urlsplit(route).path).lstrip("/")
    if not p or p.endswith("/"):
        p += "index.html"
    if any(x in {"..", "."} for x in p.split("/")):
        raise ValueError("unsafe route: " + route)
    return p

def file_to_route(path):
    if path == "index.html":
        return "/"
    if path.endswith("/index.html"):
        return "/" + path[:-len("index.html")]
    return "/" + path

def inventory(sitemap, tracked):
    routes = {}
    for item in ET.fromstring(sitemap).findall("s:url/s:loc", NS):
        u = urllib.parse.urlsplit(item.text.strip())
        if u.scheme != "https" or u.netloc != urllib.parse.urlsplit(ORIGINS["cloudflare"]).netloc:
            raise ValueError("unexpected sitemap origin: " + item.text)
        if u.query or u.fragment:
            raise ValueError("unexpected sitemap query/fragment")
        routes[u.path or "/"] = route_to_file(u.path)
    count = len(routes)
    for p in sorted(tracked):
        f = PurePosixPath(p)
        if (p.startswith(("runbook-a-tools/", "assets/", "tools/", "search/"))
            and f.suffix.lower() in PUBLIC_EXT
            and "__pycache__" not in f.parts
            and not any(part.startswith(".") for part in f.parts)
            and f.name != "LABEL.md"):
            routes.setdefault(file_to_route(p), p)
    for p in ("index.html", "search/index.html", "sitemap.xml", "robots.txt", "favicon.svg"):
        routes.setdefault(file_to_route(p), p)
    return count, sorted(routes.items())

class SameHostRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        a, b = urllib.parse.urlsplit(req.full_url), urllib.parse.urlsplit(newurl)
        if (a.scheme, a.netloc) != (b.scheme, b.netloc):
            raise ValueError("redirect off expected host: " + newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def check(origin, route, expected, timeout):
    url = origin + urllib.parse.quote(route, safe="/")
    result = {"url": url, "expected_sha256": expected, "ok": False}
    try:
        opener = urllib.request.build_opener(SameHostRedirect())
        req = urllib.request.Request(url, headers={"User-Agent": "Conteworks-release-parity/1",
            "Accept-Encoding": "identity", "Cache-Control": "no-cache"})
        with opener.open(req, timeout=timeout) as r:
            result.update(status=r.status, final_url=r.geturl(), content_type=r.headers.get("Content-Type"))
            encoding = r.headers.get("Content-Encoding", "identity").lower()
            if encoding not in ("", "identity"):
                raise ValueError("unexpected content encoding: " + encoding)
            h = hashlib.sha256()
            size = 0
            for block in iter(lambda: r.read(65536), b""):
                size += len(block)
                h.update(block)
            result.update(sha256=h.hexdigest(), bytes=size)
            result["ok"] = r.status == 200 and h.hexdigest() == expected
            if not result["ok"]:
                result["error"] = "status or source-byte mismatch"
    except Exception as exc:
        if isinstance(exc, urllib.error.HTTPError):
            result["status"] = exc.code
        result["error"] = str(exc)
    return result

def self_test():
    import http.server
    import threading
    from unittest.mock import patch
    assert route_to_file("/") == "index.html"
    assert route_to_file("/tools/a/") == "tools/a/index.html"
    assert file_to_route("runbook-a-tools/index.html") == "/runbook-a-tools/"
    xml = b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://fractional-deal-desk-site.pages.dev/</loc></url></urlset>'
    count, paths = inventory(xml, {"assets/a.js", "runbook-a-tools/a.xlsx", "runbook-a-tools/__pycache__/x.pyc", "tools/LABEL.md"})
    assert count == 1 and ("/assets/a.js", "assets/a.js") in paths
    assert ("/runbook-a-tools/a.xlsx", "runbook-a-tools/a.xlsx") in paths
    assert not any("pycache" in r or "LABEL" in r for r, _ in paths)
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/missing":
                self.send_error(404); return
            if self.path == "/redirect":
                self.send_response(302); self.send_header("Location", "https://example.invalid/"); self.end_headers(); return
            self.send_response(200); self.end_headers(); self.wfile.write(b"exact")
        def log_message(self, *args):
            pass
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        origin = "http://127.0.0.1:" + str(server.server_port)
        with patch.dict("os.environ", {"NO_PROXY": "127.0.0.1"}):
            assert check(origin, "/ok", digest(b"exact"), 3)["ok"]
            assert not check(origin, "/ok", digest(b"wrong"), 3)["ok"]
            assert check(origin, "/missing", digest(b"exact"), 3)["status"] == 404
            assert not check(origin, "/redirect", digest(b"exact"), 3)["ok"]
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
    print("PASS: route mapping, inventory, exact bytes, mismatch, 404, redirect")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ref", default="HEAD")
    p.add_argument("--output", default="parity-report.json")
    p.add_argument("--timeout", type=float, default=15)
    p.add_argument("--workers", type=int, default=4, choices=range(1,9))
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()
    if args.self_test:
        self_test()
        return 0
    commit = git("rev-parse", "--verify", args.ref + "^{commit}").decode().strip()
    tracked = set(git("ls-tree", "-r", "--name-only", "-z", commit).decode().split("\0"))
    count, inventory_rows = inventory(git("show", commit + ":sitemap.xml"), tracked)
    rows = []
    tasks = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for route, path in inventory_rows:
            row = {"route": route, "source": path, "hosts": {}}
            rows.append(row)
            if path not in tracked:
                row["error"] = "source path not tracked at approved commit"
                continue
            expected = digest(git("show", commit + ":" + path))
            row["expected_sha256"] = expected
            for name, origin in ORIGINS.items():
                tasks.append((row, name, pool.submit(check, origin, route, expected, args.timeout)))
        for row, name, task in tasks:
            row["hosts"][name] = task.result()
    for row in rows:
        row["ok"] = len(row["hosts"]) == len(ORIGINS) and all(x["ok"] for x in row["hosts"].values())
    failed = sum(not row["ok"] for row in rows)
    report = {"commit": commit, "checked_at_utc": datetime.now(timezone.utc).isoformat(),
              "origins": ORIGINS, "sitemap_count": count, "route_count": len(rows),
              "failed_routes": failed, "passed": failed == 0,
              "scope": "static source bytes only; dynamic endpoints and UI behavior require separate tests",
              "rows": rows}
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    print(f"{commit}: {len(rows)-failed}/{len(rows)} routes passed on both hosts; report: {args.output}")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
