# User Guide — Artifact Intake Checker
**Tool version 1.4 — released. Merged Dec 1, 2026 (PRs #18/#19); Step 1 certified 50/50.**

## USE CASE
Run Step 1 before the diagnostic starts. Collect the six categories in one deal folder: (a) CRM opportunity record, (b) quote and pricing spreadsheet, (c) redlined contract and order form, (d) approval/Slack/email thread, (e) price book and discount rules, and (f) all applicable governing pricing playbooks. Six categories, not necessarily six physical files. Intake clearance is not deal approval.

## WHAT IT DOES
The offline Python checker compares the actual folder against the reviewer-declared expected-document inventory. The [pull script](step1_tool_artifact_pull_script.md) builds this inventory as files are collected. The checker reports RECEIVED, MISSING, PARTIAL, SECONDARY-ONLY or PROPRIETARY-HELD, records hashes and file names, and produces a spreadsheet register. It checks presence, nonempty files and eligible formats, not the meaning, authenticity or authority of their contents.

## HOW YOU RUN IT
1. Download the [checker source](step1_tool_artifact_intake_checker.py) and [fictional example manifest](step1_intake_manifest.example.json).
2. Place the script and actual raw files in the deal folder. Copy the template as `step1_intake_manifest.json`. Replace the sample opportunity ID and reviewer. Record exact expected filenames under b/c/e/f, including expected files still missing. The pull log records receipt and gaps, not independent proof.
3. Map both slots to the same file only when the reviewer confirms that it serves both purposes inside the same category. No cross-category reuse. Declare the governing playbook structure: combined, separate, or per-product. For per-product, list every applicable product ID and a distinct book for each. Add other expected governing books as additional slots. Unknown scope stays unconfirmed.
4. Install Python and openpyxl if needed: `python -m pip install openpyxl`. Run the following from the deal folder:

```sh
python step1_tool_artifact_intake_checker.py . --deal "Account name" --opp "ACTUAL-OPP-ID" --ae "AE name"
```

5. Open the generated `.xlsx` register in Google Sheets (import as a native Sheet to recalculate). Read the verdict at D23 and the detailed gap notes in J8:J13. Check every named file and correct unresolved gaps. For a different manifest path use `--manifest path/to/inventory.json`.
6. For a separate withheld discount policy, record its expected slot as JSON null, name the source in the pull log and use `--e-proprietary --e-location "Policy system"`. The actual price book is still required. A stale playbook withholding marker does not defeat complete declared governing evidence; missing governing evidence remains RED.

A sales book plus a designated nonempty `CONFIRMED_NONE` email, PDF, screenshot or supported document may satisfy a declared no-separate-book structure. The actual governing book must still be present; a confirmation cannot substitute for it or for other required books. The human reviewer checks sender, date, authority, substance and authenticity. A screenshot of a governing playbook is not a primary source. Restricted books come directly from authorized Pricing/Deal Desk/Finance staff.

## WHAT IT TELLS YOU
- GREEN — all six native categories, complete declared inventory and firewall satisfied; proceed to Step 2 only after session sign-off.
- YELLOW CONDITIONAL HOLD — an expected non-firewall component or one category missing; resolve it before Step 2. Do not confuse with conditional pass.
- YELLOW CONDITIONAL PASS — one named eligible withheld policy gap, all other required evidence verified, firewall satisfied.
- RED — missing/invalid manifest or unresolved governing inventory, ineligible core file, or insufficient primary evidence. Do not proceed.

Exit codes: 0 GREEN, 1 YELLOW, 2 RED. Historical regression replay only: `--legacy-v13` with no manifest reproduces v1.3 presence verdicts, marks the output LEGACY and is never production clearance. Do not use historical GREEN to proceed.

## HOW IT IS DIFFERENT FROM THE PRIMARY SOURCE GATE
The checker audits actual folder bytes and builds the register. The [manual gate](step1_tool_primary_source_gate.html) records reviewer-attested file receipt, quarantine and session sign-off using the same declared inventory. Neither authenticates client evidence.

## WATCH IT RUN
The existing v1.3 video is historical. Film and link v1.4 only after the owner merges the verified release. Do not treat an older video as the new workflow.
