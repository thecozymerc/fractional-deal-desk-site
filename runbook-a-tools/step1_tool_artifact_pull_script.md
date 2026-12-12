# Runbook A — Step 1 · Artifact Pull Script v1.4

[Watch the Kestrel example (3:26)](step1_artifact_pull_story_v14.html) · [Example manifest](step1_intake_manifest.example.json)

## 1. Send the request at least 24 hours before the diagnostic

Replace the bracketed fields. Set up read-only access for the reviewer. List the expected files in the manifest before anything arrives. Six categories can require more than six files.

Subject: Original deal files for [ACCOUNT NAME] · [OPPORTUNITY ID]

Hi [CLIENT LEAD],

For our diagnostic on [DATE] at [TIME], please share the originals below through [APPROVED FOLDER LINK]. Give [REVIEWER] read-only access. We’ll review the files first, so you can skip the slides and verbal briefing.

A. CRM export — Include the opportunity ID, stage and close-date history, discount, terms and next steps.

B. Quote and workbook — Send the quote the buyer received and the working spreadsheet with formulas intact. If one file covers both, say so.

C. Contract and order form — Send the latest buyer redline with comments and tracked changes. Include the order form if separate.

D. Approval history — Export the full email and Slack threads with dates, approvals, holds and buyer replies. Include the sent quote attachment.

E. Price book and discount rules — Include approval tiers, payment terms and margin floors. For rules stored separately, include a dated, versioned export and its source.

F. Pricing playbooks — Tell us whether you use one combined book, separate Sales and Pricing books, or books by product. Include every book that governs this deal, with its version and source.

Please have Pricing, Finance or Deal Desk share restricted files directly with [REVIEWER] through an approved private channel. Sales should never forward them. If there is no separate Pricing book, please include written confirmation from the Pricing Lead along with the governing book.

For each missing or withheld file, please tell us its exact name, where it lives, who owns it and why it’s unavailable.

Thank you,
[REVIEWER]

---

## 2. Send the day-of reminder in Slack or Teams

> Hi [CLIENT LEAD], for [ACCOUNT NAME] at [TIME] today, please confirm what’s in [APPROVED FOLDER LINK] across all six categories. Originals only, please. If anything is missing or withheld, reply with its filename and owner. Restricted books go directly from Pricing, Finance or Deal Desk to [REVIEWER].

---

## 3. Run the 10-minute intake check

### Minute 0:00–2:00 — Set expectations

> “We’ll spend the first ten minutes checking the original files for [ACCOUNT NAME]. We’ll record what arrived and what’s missing, then decide whether we can move on to the deal history.”

### Minute 2:00–7:00 — Verify the six categories in order
Read each line aloud while opening the actual file on screen:
1. **Artifact (a) CRM Opportunity Record:** "Show me the native CRM record. What is the exact Opportunity ID, last modified date, stage history, close date pushes, discount entered, payment terms, and next-step notes?"
2. **Artifact (b) Quote / Pricing Spreadsheet:** "Open the quote sent to the buyer and the working pricing spreadsheet. Check the sent attachment, dates, versions and formulas. If they differ, keep both."
3. **Artifact (c) Latest Redlined Contract / Order Form:** "Open the latest file returned by the buyer's legal or procurement team. What date did it arrive, who marked it up, and are tracked changes and comments visible?"
4. **Artifact (d) Approval / Slack / Email Thread:** "Show me the unedited thread covering internal pricing approvals, Deal Desk/Legal holds, and the latest buyer correspondence. Do we have exact timestamps?"
5. **Artifact (e) Standard Price Book and Discount Rules:** "Open the official price book and discount rules. What version is active, and where are the list prices, discount tiers, payment-term rules, and margin floor written? If any pricing policies sit outside the price book — in another doc, a wiki, an intranet page, or a separate system — tell us where they live and open the export or printout. If those policies are held back as proprietary, say so now so we log the gap and proceed only if the gate permits it."
6. **Artifact (f) Pricing Playbooks:** "Which books govern these products? Are they combined, separate or per product? Open each applicable book and confirm its source, date, discount bands, approval rules and escalation path." A restricted book comes directly from Pricing, Finance or Deal Desk. If the Pricing Lead confirms that no separate book exists, verify the written confirmation and file it as `CONFIRMED_NONE` alongside the actual governing book. A confirmation alone cannot clear the gate.

### Prepare the manifest before the pull and reconcile it during the session
1. Copy [the fictional template](step1_intake_manifest.example.json) into the deal folder as `step1_intake_manifest.json`. Replace the example reviewer and opportunity ID.
2. Before the files arrive, record each expected filename in the component map: (b) quote and pricing_spreadsheet; (c) contract and order_form; (e) price_book and discount_rules; (f) every governing book. Ask the client lead what exists, not merely what has arrived. A combined file may be explicitly assigned to two slots in its own category. Do not reuse a filename across categories.
3. Choose `combined` (slot `combined`), `separate` (slots `sales` and `pricing`, or `sales` and `confirmation` if no separate book exists), or `per_product` (list `products` and a distinct `product:<ID>` slot for each applicable product). Add any additional governing books as additional named slots. If scope is unknown, leave `scope_confirmed: false`.
4. As you collect files, update `pull_log.received` and `pull_log.missing_or_withheld` with exact filenames and notes. Keep every missing expected filename in the component map. For a specifically withheld separate discount policy, set only `e.discount_rules` to JSON null, record its named location and use `--e-proprietary --e-location` when running Python; the actual price book still must be filed.
5. Once the reviewer confirms expected scope, set `scope_confirmed: true`, save the manifest, and run the checker with the real `--opp` ID. For hand-run sessions paste the same JSON and the actual receipt filenames (one per line) into Gate section 2c, attest eligible receipt and check the firewall. The pull log is a human record; Python verifies actual folder files independently.
6. No manifest or unknown governing scope means RED, not production clearance. No semantic or authenticity inference is made by the checker. The reviewer owns those checks. A historical `--legacy-v13` replay is not production clearance.

### Minute 7:00–9:00 — Quarantine Verbal & Screen-Shown Claims
> “I’ll log each claim we haven’t verified, including any rules shared only on screen or read aloud. In Step 4, we’ll check those claims against the actual files and timestamps.”

### Minute 9:00–10:00 — Call the Gate Status
- **GREEN (6/6 native categories and complete declared inventory verified, firewall and quarantine checks complete):** "Gate passed. All 6 primary sources are locked. Starting Step 2 — Focused History."
- **YELLOW — conditional pass.** Proceed only when the sole gap is a named, withheld separate discount policy. Record its location. Verify the official price book, the other five categories and every required sign-off. Keep any unverified rules in the claims log.
- **YELLOW — hold.** Pause here. Log the gap, get the original file or missing sign-off and rerun the gate before you start Step 2.
- **RED (missing/invalid manifest or unresolved governing-book inventory; mandatory firewall check incomplete; or insufficient primary sources, a screenshot standing in for a core file `(a)–(d)`, or only verbal summaries):** "Hard stop. Diagnosing without raw files guesses at the cause. Let's take 15 minutes to pull the real exports or reschedule when primary sources are in hand."

---

## 4. AE Storytelling Deflection Playbook (9 Common Pushbacks)

| What the AE / Sponsor Says | Verbatim Clinician Response |
|---|---|
| *"Let me give you the 10-minute backstory first so you have context."* | "I definitely want your history in Step 2 — right after we check all six evidence categories. Opening the files first keeps us from anchoring on the wrong hypothesis." |
| *"I don't have the Excel handy, it's roughly a 25% discount."* | "In a forensic check, 'roughly' is where margin leaks hide. Let's pull the exact file from your sent folder or CPQ right now." |
| *"Our VP already verbally approved the pricing."* | "Great — I am logging 'verbal VP support' in the Quarantine Log. In Step 1 we still need the raw approval thread, the discount rules, and the pricing playbook to see what counts as sign-off." |
| *"The redlines are just standard legal boilerplate."* | "Let's open the raw Word/PDF redline anyway. Boilerplate redlines often hide opt-out or acceptance clauses that break rev-rec." |
| *"CRM is out of date — ignore what Salesforce says."* | "Do not fix CRM right now. A stale CRM record is primary evidence of a handoff failure, so we want the exact record as it sits today." |
| *"Can you just tell us how to reply to their GC right now?"* | "We diagnose first and never rescue mid-intake. Give us 2 hours to prove the exact failure point so you don't patch the wrong symptom." |
| *"Our playbook is proprietary — we can't hand it over."* | "We’ll record the filename and owner. The restricted book has to come directly from Pricing, Finance or Deal Desk. We can’t advance while a required book is missing. A rule shared on screen stays unverified." |
| *"Our pricing policies are proprietary — Legal won't let us export the wiki."* | "Please identify the separate policy, where it lives and who owns it. We’ll record the gap. We still need the official price book and all other evidence. The gate determines whether we can proceed." |
| *"Our discount rules aren't inside the price book — they live on an intranet page / Confluence wiki."* | "Tell us where each policy lives and drop a wiki export or PDF printout of that site page with its version or date. Just avoid a phone photo of the screen — a phone screenshot counts as `SECONDARY-ONLY`, not primary evidence." |

---

## 5. Primary-Source Acceptance Standard

| Artifact | ACCEPT (Primary Source) | REJECT (Hearsay / Secondary) |
|---|---|---|
| (a) CRM Opportunity Record | Native CSV/JSON export or full printed CRM record with stage history, close date pushes, discount %, payment terms, and next-step notes | Verbal recap or Forecast slide bullet |
| (b) Quote / Pricing Spreadsheet | Native `.xlsx` / `.csv` / CPQ export with live formulas intact | Rounded dollar number typed into Slack or a summary slide |
| (c) Latest Redlined Contract / Order Form | Latest buyer-returned `.docx` / `.pdf` / `.md` with tracked changes & comments visible | AE summary of "only 2 minor redlines" |
| (d) Approval / Slack / Email Thread | Unedited timestamped Slack/email thread export covering internal approvals, Deal Desk/Legal holds, and latest buyer messages | Paraphrased "everyone is aligned" |
| (e) Standard Price Book and Discount Rules | Official Finance/Deal Desk price book plus discount rules/policies wherever they live — file, wiki export, or PDF printout of the intranet/site page with version and effective date | "Our usual rule of thumb is around 20%"; phone screenshot (`SECONDARY-ONLY`). *If separate policies are withheld as proprietary, log `PROPRIETARY-HELD` gap and proceed only if the gate permits it.* |
| (f) Pricing Playbooks | ALL of the company's pricing playbooks, in whatever shape they exist — one combined document, the sales playbook and the pricing-team playbook as separate documents, or several per-product playbooks/runbooks — each as a native file (`.pdf`/`.docx`/`.xlsx`/`.md`), wiki export, or PDF printout of the live site page showing version or date | Verbal summary of the rules. **A phone screenshot of a playbook page is secondary evidence only (`SECONDARY-ONLY`).** *If withheld, record the gap and stop until the governing book is verified. Log screen-shown and verbal rules as unverified.* |

---

## 6. Standard Deal-Folder File Naming Convention

Save pulled artifacts in one read-only folder using these exact prefixes so automated scripts can verify them:
- `<deal>_a_crm_opportunity.<csv|pdf>`
- `<deal>_b_live_quote.<pdf|xlsx|csv>` and `<deal>_b_pricing_spreadsheet.<xlsx|csv>` (one file if explicitly combined)
- `<deal>_c_redlined_contract.<docx|pdf|md>` *(and `<deal>_c_redlined_order_form.<docx|pdf>` if separate)*
- `<deal>_d_approval_thread.<md|pdf|txt>`
- `<deal>_e_price_book_policy.<md|pdf|docx|html>` and `<deal>_e_discount_rules.<md|pdf|docx|html>` if separate; explicitly map both slots to the combined file if applicable
- `<deal>_f_pricing_playbook.<pdf|docx|xlsx|md|html>` — one file per playbook when the company holds several: `<deal>_f_pricing_playbook_sales.<...>`, `<deal>_f_pricing_playbook_pricing_team.<...>`, `<deal>_f_pricing_playbook_<product>.<...>`
- If no separate pricing book exists, save the Pricing Lead's written confirmation as `<deal>_f_pricing_playbook_CONFIRMED_NONE.<ext>` (nonempty email, PDF, screenshot or other supported document); retain the source message. The checker counts the filed evidence; the human reviewer verifies substance, sender, authority and authenticity.
- *(Proprietary marker file option if `(f)` is withheld)* `<deal>_f_pricing_playbook_PROPRIETARY_HELD.txt` *(or pass `--f-proprietary` to the Artifact Intake Checker; same option via `--e-proprietary` if separate `(e)` policies are withheld)*
