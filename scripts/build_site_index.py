#!/usr/bin/env python3
"""Build the site search index and sitemap for fractional-deal-desk-site.

Zero-dependency (Python 3 stdlib only). Reads scripts/search-catalog.json
for the canonical origin, utility/noindex exclusions, and curated keywords
for terms that live only inside a tool's inline JavaScript.

Outputs:
  assets/search-index.json  - one record per indexed page
  sitemap.xml               - one <url> per indexed page, lastmod from git

Modes:
  (default)   write both outputs
  --dry-run   print counts only, write nothing
  --check     regenerate in memory; exit 1 if committed outputs differ
"""
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG_PATH = os.path.join(ROOT, "scripts", "search-catalog.json")
INDEX_PATH = os.path.join(ROOT, "assets", "search-index.json")
SITEMAP_PATH = os.path.join(ROOT, "sitemap.xml")


def load_catalog():
    with open(CATALOG_PATH, encoding="utf-8") as f:
        return json.load(f)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def find_html_files():
    out = []
    for dp, dn, fn in os.walk(ROOT):
        if ".git" in dp.split(os.sep):
            continue
        for name in fn:
            if name.endswith(".html"):
                out.append(os.path.relpath(os.path.join(dp, name), ROOT))
    return sorted(out)


def canonical_pages(files, catalog):
    """Group byte-identical files; pick one canonical file per group.

    Preference inside a group: index.html first, then a file whose name
    does not look like an ID-named mirror (P01-*, S6-*), then the rest.
    Utility files are dropped entirely.
    """
    utility = set(catalog["utility_files"])
    groups = {}
    for rel in files:
        if rel in utility:
            continue
        groups.setdefault(sha256(os.path.join(ROOT, rel)), []).append(rel)

    def rank(rel):
        base = os.path.basename(rel)
        if base == "index.html":
            return 0
        if re.match(r"^[PS]\d", base):
            return 2
        return 1

    canonical = []
    mirrors = 0
    for group in groups.values():
        group.sort(key=rank)
        canonical.append(group[0])
        mirrors += len(group) - 1
    return sorted(canonical), mirrors


def head_section(html):
    m = re.search(r"<head[^>]*>(.*?)</head>", html, re.S | re.I)
    return m.group(1) if m else ""


def extract(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8", errors="ignore") as f:
        html = f.read()
    head = head_section(html)
    t = re.search(r"<title>(.*?)</title>", head, re.S | re.I)
    title = re.sub(r"\s+", " ", t.group(1)).strip() if t else ""
    title = (title.replace("&amp;", "&").replace("&lt;", "<")
             .replace("&gt;", ">").replace("&quot;", '"').replace("&#39;", "'"))
    d = re.search(r'<meta[^>]*name=["\']description["\'][^>]*>', head, re.I)
    desc = ""
    if d:
        c = re.search(r'content=["\'](.*?)["\']', d.group(0), re.S | re.I)
        desc = re.sub(r"\s+", " ", c.group(1)).strip() if c else ""
    headings = []
    for h in re.findall(r"<h[123][^>]*>(.*?)</h[123]>", html, re.S | re.I):
        txt = re.sub(r"<[^>]+>", " ", h)
        txt = re.sub(r"\s+", " ", txt).strip()
        if txt:
            headings.append(txt)
    body = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    body = re.sub(r"<style.*?</style>", " ", body, flags=re.S | re.I)
    body = re.sub(r"<[^>]+>", " ", body)
    body = (body.replace("&amp;", "&").replace("&nbsp;", " ")
            .replace("&lt;", "<").replace("&gt;", ">")
            .replace("&quot;", '"').replace("&#39;", "'"))
    text = re.sub(r"\s+", " ", body).strip()
    return title, desc, headings, text


def url_path(rel):
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


def category(rel):
    if rel.startswith("runbook-a-tools/"):
        base = os.path.basename(rel)
        if base in ("index.html", "runbook_a_tools_and_samples_hub.html"):
            return "Runbook A"
        if "_tool_" in base:
            return "Runbook A Tool"
        if "_sample_" in base:
            return "Runbook A Sample"
        return "Runbook A Demo"
    if rel.startswith("tools/contracts-library"):
        return "Contracts Library"
    if rel.startswith("tools/sample-playbooks"):
        return "Playbook"
    if rel.startswith("tools/"):
        partitions = ("tools/pricing-engines/", "tools/contract-operations/",
                      "tools/executive-intelligence/",
                      "tools/stories-and-sandboxes/")
        if rel == "tools/index.html" or rel.startswith(partitions):
            return "Tool Hub"
        return "Tool"
    return "Core Page"


def git_lastmod(rel):
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", rel],
            cwd=ROOT, capture_output=True, text=True, timeout=15)
        date = out.stdout.strip()
        if re.match(r"^\d{4}-\d{2}-\d{2}$", date):
            return date
    except Exception:
        pass
    return None


def build(catalog):
    files = find_html_files()
    canonical, mirrors = canonical_pages(files, catalog)
    noindex = set(catalog["noindex_files"])
    keywords = catalog.get("page_keywords", {})
    records = []
    skipped_noindex = 0
    for rel in canonical:
        if rel in noindex:
            skipped_noindex += 1
            continue
        title, desc, headings, text = extract(rel)
        records.append({
            "url": url_path(rel),
            "file": rel,
            "title": title,
            "category": category(rel),
            "description": desc,
            "headings": headings[:6],
            "keywords": keywords.get(rel, []),
            "text": text[:700],
            "lastmod": git_lastmod(rel),
        })
    return records, mirrors, skipped_noindex


def render_directory(records):
    """Static categorized directory injected into search/index.html so the
    full page list is usable with JavaScript off or the index fetch failed.
    Links are relative to /search/ (one level below the site root)."""
    order = ["Core Page", "Tool Hub", "Tool", "Contracts Library",
             "Playbook", "Runbook A", "Runbook A Tool", "Runbook A Demo",
             "Runbook A Sample"]
    groups = {}
    for r in records:
        groups.setdefault(r["category"], []).append(r)
    out = []
    for cat in order:
        if cat not in groups:
            continue
        out.append('    <section class="dir-group">')
        out.append("      <h2>%s</h2>" % cat)
        out.append("      <ul>")
        for r in sorted(groups[cat], key=lambda x: x["title"]):
            desc = (" — " + r["description"]) if r["description"] else ""
            out.append('        <li><a href="..%s">%s</a>%s</li>'
                       % (r["url"], r["title"], desc))
        out.append("      </ul>")
        out.append("    </section>")
    return "\n".join(out)


def inject_directory(page_html, records):
    start = "<!-- SITE-DIRECTORY:START -->"
    end = "<!-- SITE-DIRECTORY:END -->"
    if start not in page_html or end not in page_html:
        return None
    rendered = render_directory(records)
    return re.sub(re.escape(start) + r".*?" + re.escape(end),
                  start + "\n" + rendered + "\n    " + end,
                  page_html, flags=re.S)


def render_index(records):
    slim = [{k: v for k, v in r.items() if k != "file"} for r in records]
    return json.dumps({"pages": slim}, indent=1, ensure_ascii=False) + "\n"


def render_sitemap(records, origin):
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<!-- Canonical XML sitemap for %s/ - generated by" % origin,
        "     scripts/build_site_index.py; do not edit by hand. -->",
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for r in records:
        lines.append("  <url>")
        lines.append("    <loc>%s%s</loc>" % (origin, r["url"]))
        if r["lastmod"]:
            lines.append("    <lastmod>%s</lastmod>" % r["lastmod"])
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def main():
    catalog = load_catalog()
    records, mirrors, skipped_noindex = build(catalog)
    titles = [r["title"] for r in records]
    dupes = len(titles) - len(set(titles))
    print("indexed pages: %d" % len(records))
    print("mirrors excluded: %d" % mirrors)
    print("noindex pages excluded: %d" % skipped_noindex)
    print("duplicate titles: %d" % dupes)
    print("pages without description: %d"
          % sum(1 for r in records if not r["description"]))
    index_out = render_index(records)
    sitemap_out = render_sitemap(records, catalog["site_origin"])
    print("search-index.json bytes: %d" % len(index_out.encode("utf-8")))
    search_page_path = os.path.join(ROOT, "search", "index.html")
    search_out = None
    if os.path.exists(search_page_path):
        with open(search_page_path, encoding="utf-8") as f:
            search_out = inject_directory(f.read(), records)
        if search_out is None:
            print("WARNING: search/index.html has no directory markers")
    if "--dry-run" in sys.argv:
        return 0
    if "--check" in sys.argv:
        bad = 0
        pairs = [(INDEX_PATH, index_out), (SITEMAP_PATH, sitemap_out)]
        if search_out is not None:
            pairs.append((search_page_path, search_out))
        for path, want in pairs:
            try:
                with open(path, encoding="utf-8") as f:
                    have = f.read()
            except FileNotFoundError:
                have = None
            if have != want:
                print("STALE: %s" % os.path.relpath(path, ROOT))
                bad = 1
        if not bad:
            print("check ok: outputs are current")
        return bad
    os.makedirs(os.path.dirname(INDEX_PATH), exist_ok=True)
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        f.write(index_out)
    with open(SITEMAP_PATH, "w", encoding="utf-8") as f:
        f.write(sitemap_out)
    if search_out is not None:
        with open(search_page_path, "w", encoding="utf-8") as f:
            f.write(search_out)
        print("wrote assets/search-index.json, sitemap.xml, "
              "and the search/index.html directory")
    else:
        print("wrote assets/search-index.json and sitemap.xml")
    return 0


if __name__ == "__main__":
    sys.exit(main())
