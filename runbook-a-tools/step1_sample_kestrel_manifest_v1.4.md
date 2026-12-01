# Kestrel training case — v1.4 inventory migration (proposed)

**Dependency:** [PR #18](https://github.com/thecozymerc/fractional-deal-desk-site/pull/18) must be independently verified and approved before treating this as the v1.4 workflow. The live v1.3 worked page is preserved. This is a fictional training example, not evidence of customer authorization or a deal approval.

**Case:** Meridian Cloud / Kestrel Industrial Holdings; opportunity `0068c00000xR9pLQAS`, $783,900 v7 working pricing sheet. The CPQ v6 quote is $798,400 and marked DRAFT / NOT SUBMITTED. Retain the discrepancy rather than “fixing” evidence to make the numbers agree. The ExampleCo CONFIRMED_NONE sample is unrelated.

## Stage the ten physical files

Use the [existing worked example](step1_sample_kestrel_primary_source_gate.html) and its ten source links. Existing Drive access controls remain in effect. The source titles and readable content were checked on Dec 1, 2026; local downloads and receipt must be verified by the operator. Do not distribute the restricted book to Sales.

| Category / slot | Exact local destination filename | Source action |
|---|---|---|
| a | step1_01_kestrel_crm_deal_page.pdf | Download CRM export unchanged |
| b / quote | step1_02a_kestrel_live_quote.pdf | Download CPQ v6 unchanged |
| b / pricing_spreadsheet | step1_02b_kestrel_pricing_sheet.xlsx | Download v7 workbook unchanged |
| c / contract | step1_03b_kestrel_edited_contract.docx | Download MSA unchanged |
| c / order_form | step1_03_kestrel_edited_order_form.docx | Download order form unchanged |
| d | step1_04_kestrel_approval_thread_email_slack.pdf | Download approval thread unchanged |
| e / price_book | step1_05a_meridian_price_book.pdf | Download price book unchanged |
| e / discount_rules | step1_05b_meridian_discount_rules.pdf | Download separate discount policy unchanged |
| f / sales | step1_06a_meridian_sales_playbook_v2.0.docx | Export existing Sample 02i-1 as Word; save under this alias |
| f / pricing | step1_06b_meridian_pricing_deal_desk_playbook_v2.0.docx | Authorized reviewer exports existing Sample 02i-2 as Word; save under this alias |

The two playbook filenames are proposed export aliases, not existing Drive titles. Do not rename the source files. Do not count the ExampleCo email in this case.

## Run the intake

1. Copy [the Kestrel manifest](step1_sample_kestrel_manifest_v1.4.json) into the isolated sample folder as `step1_intake_manifest.json`. It declares eight expected component files under b/c/e/f. The CRM and approval thread retain their own categories. The receipt log begins empty: fill it only as files are staged, keeping missing expected slots in the inventory.
2. After PR #18 is approved, obtain the verified v1.4 checker and gate; do not substitute the live v1.3 code. Run from the sample folder:
   ```sh
   python step1_tool_artifact_intake_checker.py . --deal "Kestrel training" --opp "0068c00000xR9pLQAS"
   ```
3. In the v1.4 manual gate, enter the exact opportunity ID and native CRM/approval filenames. Paste the same manifest and actual eligible receipt filenames into Section 2c. Simulate authorized receipt only in this fictional demonstration; recheck the evidence, then sign off. Save snapshot and CSV. Import the generated XLSX to native Google Sheets and read D23.
4. Record actual verdicts from Python, native Sheets and browser; compare results, not just labels. Never overwrite the original training folder or source documents.

## Acceptance scenarios (expected, not newly executed against actual source bytes)

| Test | Expected v1.4 result |
|---|---|
| All ten eligible files staged, all human signoffs complete | GREEN intake, not deal approval |
| Remove separate discount rules | YELLOW HOLD; do not proceed |
| Remove the MSA while the order form remains | YELLOW HOLD |
| Remove restricted pricing book while sales book remains | RED |
| Remove restricted pricing book and add unrelated ExampleCo confirmation | RED; expected restricted book remains missing |
| Remove manifest | RED in production mode |
| Import an old session snapshot | Fresh receipt and firewall sign-off required |

Use isolated copies for negative tests. The manifest does not resolve Kestrel's pricing or contract inconsistencies. The underlying deal remains frozen pending its separate diagnosis and approvals.

## Source-function regression evidence (Dec 1, 2026)

Executed the actual `checkManifest()` and `recalc()` functions fetched from PR #18 head `e0125ff26b574dd20b9736782cb657d1345d8dee` with the saved sample inventory, simulated receipt lists and a mocked DOM. Six of six expected color verdicts matched: complete GREEN; discount missing YELLOW HOLD; MSA missing YELLOW HOLD; restricted missing RED; restricted missing plus unrelated confirmation RED; no manifest RED. This was not a real browser session or a local-byte Python / Google Sheets acceptance run. Snapshot-import coverage is from PR #18 CI, not this sample-specific run. All ten linked Drive sources were readable; no restricted book content was copied into this PR.

## Release checklist

After owner merge of PR #18, independently verify this fixture with actual source downloads and fresh native Sheets/browser runs. Update the existing worked page, both hubs, Drive index, native guides and standalone mirrors under explicitly claimed scopes only after release. Refilm both instructional videos against the approved version. Keep this migration draft and its source references distinct from the live v1.3 example until then.
