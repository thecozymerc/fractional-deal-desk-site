# User Guide — Primary Source Gate
**Tool version 1.4 — released. Merged Dec 1, 2026 (PRs #18/#19); Step 1 certified 50/50.**

## USE CASE
Run this at the start of the Step 1 diagnostic. Work from actual native files, not the AE's story. Six categories remain: CRM, quote/pricing spreadsheet, contract/order form, approval thread, price book/discount rules, and every applicable governing pricing playbook.

## WHAT IT DOES
The session page has a ten-minute timer, deal header, six-category table, provenance card, expected-document inventory, quarantine log and sign-off. The browser does not open or authenticate the files or verify their bytes. The reviewer attests actual eligible receipt; the offline Python tool independently checks folder presence.

## HOW YOU RUN IT
1. Open the [gate page](step1_tool_primary_source_gate.html). Fill the account, opportunity ID, date, value and participants. Enter CRM and approval-thread file names, source and native status. Record all six categories in the table.
2. Follow the [pull script](step1_tool_artifact_pull_script.md), copy the [fictional manifest template](step1_intake_manifest.example.json) as `step1_intake_manifest.json`, and replace example data. Record the expected files for b/c/e/f as you pull, even if missing. Declare combined, separate or per-product structure and all applicable books. A document may serve two slots inside its own category if explicitly designated; not across categories.
3. In Section 2c paste the same completed JSON used by Python. Paste the actual eligible filenames, one per line. Do not list files you did not open or verify as eligible. Confirm the receipt checkbox after checking scope, opportunity, native/nonempty status and actual evidence. Changing either list resets the receipt and firewall sign-offs.
4. In the provenance card record source, version and locations. If a separate discount policy is withheld, declare `discount_rules: null` under e, record the named location and mark e PROPRIETARY-HELD. The price book must still be present. The manifest-derived b/c/e/f statuses drive the gate; the six rows are descriptive. A stale f withholding marker is superseded by complete declared governing evidence.
5. The pricing-book firewall remains a RED hard stop until the actual governing books are present or the actual sales book plus applicable filed `CONFIRMED_NONE` establishes that there is no separate book. No confirmation substitutes for a governing book. A confirmation screenshot is eligible evidence; a screenshot of a governing book is not. Human reviewer checks sender, date, authority, meaning and authenticity; authorized Pricing/Deal Desk/Finance sends restricted books directly.
6. Record verbal and screen-shown claims as unverified. Complete the quarantine and firewall sign-offs. Save the JSON snapshot and export CSV; both preserve the manifest/receipt evidence record. Review the banner and named findings. Loading a saved snapshot preserves the old evidence record but resets receipt and firewall sign-offs. Recheck actual evidence and sign off again; a saved attestation is not live verification.

## WHAT IT TELLS YOU
- GREEN — all six native categories, complete declared inventory, quarantine and firewall signed off.
- YELLOW CONDITIONAL HOLD — one missing/unverified category or component, or incomplete non-firewall quarantine sign-off. Do not automatically proceed.
- YELLOW PROCEED WITH LOGGED GAP — exactly one eligible named withheld policy gap; all remaining evidence and sign-offs complete.
- RED HARD STOP — missing/invalid manifest, unconfirmed receipt, unresolved governing scope/firewall, partial or non-native core file, or fewer than five verified categories.

GREEN intake is not approval of the deal. The checker and manual gate have different evidence mechanisms; a hand-entered filename is not proof of actual file presence without the human review.

## HOW IT IS DIFFERENT FROM THE ARTIFACT INTAKE CHECKER
The [checker](step1_tool_artifact_intake_checker.py) audits the folder and writes the Google Sheets-compatible register. The gate handles the live session, human receipt attestation, claims and sign-offs. The inventory is the shared expected-document contract.

## WATCH IT RUN
[Watch the Kestrel Primary Source Gate (1:45)](step1_primary_source_gate_video_v14.html). The film shows nine receipts and a red stop. The [worked example](step1_sample_kestrel_primary_source_gate.html) assumes all ten receipts and completed sign-offs.
