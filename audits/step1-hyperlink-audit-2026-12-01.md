# Runbook A / Simple Checklist — Step 1 hyperlink and document audit
**Audited:** 2026-12-01 (Pacific)  
**Scope:** Step 1 only (not checklist Steps 2–6).  
**Source of truth:** native Google Doc Simple Checklist ID `1mneqZGFAS9gyxVfy_TJWed6O1xjuJdS3av8Cz9zYNaQ`, Runbook A ID `1_WpMx3E7Fh-UbMGs8_DKAAM3zOZXHJYe434BYCsWU44`, linked guides and GitHub `main`.

## Verified findings
- Extracted **33 linked text runs, 27 unique URLs** inside Step 1 of the Simple Checklist.
- **22/22 unique linked Google Drive / Docs / Slides file IDs resolve** via authenticated Google Drive metadata. Each resolved to a file of the expected type. This includes the six intake artifact categories, the original sample pricing and restricted playbooks, two historical v4.1 deck links, videos, guides, and ExampleCo Sample 7.
- **Public tool URLs:** the Artifact Pull Script (.md) and interactive Primary Source Gate (.html) rendered from the deployed GitHub Pages site. Both explicitly require six evidence categories; the Gate describes a RED firewall hold. A live public browser confirmed the old GitHub Pages `.py` URL returns **HTTP 404**; the source file nevertheless exists in GitHub `main`. The working **GitHub source viewer URL** was independently fetched and verified: `https://github.com/thecozymerc/fractional-deal-desk-site/blob/main/runbook-a-tools/step1_tool_artifact_intake_checker.py`. The Simple Checklist link, Step 1 Tools Index cell B3, and both GitHub-hosted hub pages were targeted for this one-link replacement. No playbook links changed.
- **Runbook A “Go deeper” link:** the target document exists and contains the matching “1. Step 1 — Pull Raw Artifacts First” section. Its `#bookmark=id.6waq1z47dw73` fragment **could not be independently verified** through the Docs connector or a login-required external browser. Verify the exact scroll destination in a signed-in browser before marking this deep link completely tested.
- The linked `Next Steps — Step 1 Updates` document exists; it retains some historical descriptions of the superseded YELLOW sales-only firewall. The document labels itself a running change log; the working checklist and current guides require RED for an uncleared pricing firewall.
- **Sample 7:** `SAMPLE_CONFIRMED_NONE_ExampleCo_Pricing_Lead.eml` is linked at the correct Step 1 item (7) and exists in Drive; the simulated case has a passing automated regression fixture. The example is test data, not authentic approval from a real customer.

## Step 1 mapping (not a copy rewrite)
| Checklist item | Appropriate supporting record | Existence |
|---|---|---|
| 1 CRM deal page | Kestrel CRM PDF | Verified |
| 2 Live quote/pricing sheet | CPQ quote PDF + native XLSX pricing sheet | Verified |
| 3 Edited contract/order form | Redlined contract DOCX + order form DOCX | Verified |
| 4 Approval thread | Kestrel email/Slack PDF | Verified |
| 5 Price book/discount rules | Meridian 02g price book + 02h discount policy PDFs | Verified |
| 6 Pricing playbooks | Unified v4.1 reference; 02i combined, 02i-1 Sales, 02i-2 Restricted; Item 6 guide and deck | Verified |
| 7 Proprietary/restricted evidence and CONFIRMED_NONE | Pricing Lead ExampleCo .eml test fixture | Verified |
| 8 Verify against primary files | Six-item checker and browser gate | GitHub source viewer verified; old Pages `.py` URL 404 and repaired |

## Four published v4.2 presentation editions (preserve distinctions)
- GPT presentation: 70-slide curated; 426-slide full reference (expanded navigation).
- Neon presentation: 53-slide curated; 206-slide full reference.
- All **four presentation IDs are separate** and resolve in Drive. The two v4.2 manuscripts also resolve independently.
- Preserve the four variants and original manuscripts; corrected Step 1 v4.2.1 manuscripts are separate copies. **No playbook files or presentation links are modified by this audit.**

## Test and release evidence
- GitHub PR #2 (firewall and Excel/Python consistency) merged; PR #6 (Pricing Lead .eml evidence, 12 Python cases, and actual browser-gate regression harness) merged.
- The final PR #6 regression workflow on head `e85f61ae91809a274115d1e82dfd9a2bfdc5a912` completed successfully in two runs.
- GitHub Pages workflow for merge `9ccf9fe3f60d14fdda4846b586056fd030834b56` completed **successfully**.
- Do not conflate a successful simulation, Google Drive file existence, or passing test harness with live signed-in browser validation or authenticity of a customer's email.
- Remaining manual verification: signed-in bookmark scroll destination, live post-merge navigation on both website hub pages, and (if acceptance requires them) Microsoft Excel and native Sheets recalculation of the latest newly generated registers. Earlier engine tests are separate historical evidence.

## Edit decision and version policy
The only demonstrated dead link was the Python intake checker on GitHub Pages. **Only that tool URL was replaced**: in the Simple Checklist, native Sheets Tools Index (B3), and both GitHub Runbook A hub HTML entry points. No other Step 1 URL was changed. Do not alter checklist Steps 2–6; do not overwrite original v4.1/v4.2 manuscripts or homogenize the four v4.2 decks. For future changes, copy first, patch only demonstrated mismatches, and retain original link destinations unless replacement is explicitly necessary.
