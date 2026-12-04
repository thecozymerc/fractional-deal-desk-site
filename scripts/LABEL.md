# scripts/ — site build tooling

What this folder is: the small build scripts that keep the site's generated files honest. Not pages — nothing here is served as a page.

- `build_site_index.py` — the index/sitemap generator (Python stdlib only). Reads the real pages, renders `assets/search-index.json`, `sitemap.xml`, and the categorized directory inside `search/index.html`. Modes: default (write), `--dry-run` (report only), `--check` (fail unless the committed outputs are current — this is what the held CI workflow runs). Lastmod comes from git log per file, never bulk-stamped.
- `search-catalog.json` — the generator's catalog: site origin, utility files (404, Google verification, /search/ itself), the 5 archived $240K samples kept out of the index and sitemap, and curated keywords per page (terms that live only inside tool JS, like CHECKS and FLAGS_51).

How to regenerate: `python3 scripts/build_site_index.py` from the repo root, then `python3 scripts/build_site_index.py --check` must print "check ok: outputs are current". Commit the regenerated outputs in the same change.

Status: Live (PR #37, Dec 4, 2026).
