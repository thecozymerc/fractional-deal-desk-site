<!-- LEGACY TRAINING CASE — OPP-2026-4819 ($240,000). Step 1 v1.4 uses the $783,900 case (0068c00000xR9pLQAS); this file is the earlier case, kept for Steps 2–6 sample continuity. Do not mix the two cases in one run. -->
# RAW ARTIFACT (d) — APPROVAL / SLACK / EMAIL THREAD EXPORT

- **Account / Opp:** Kestrel Industrial Holdings, Inc. (`OPP-2026-4819`)
- **Export Range:** `2026-10-28 14:12 ET` through `2026-11-25 09:00 ET`
- **Channels Included:** Customer Email (`Exchange Export`), Slack `#deal-desk-approvals`, Slack DM (`Jordan Reyes <-> Marcus Vance`)
- **Chain-of-Custody Note:** Unedited raw export pulled prior to Step 2 interview.

---

```text
T001  [2026-10-28 14:12 ET] [EMAIL — EXTERNAL]
T002  From: Derek Halvorsen <d.halvorsen@kestrelindustrial.com> (VP of Operations, Kestrel)
T003  To: Jordan Reyes <j.reyes@sellercorp.com> (Enterprise AE)
T004  Subject: Re: Kestrel Enterprise Ramp Proposal
T005  Body: Jordan — my ops team loved the demo. To get this through our Q4 review, we need a
T006  3-year ramp starting at 50 seats (70 Y2, 80 Y3) and total 3-year spend needs to come in at
T007  or under $240K all-in including the SAP/ERP migration. Also heads up: our procurement team
T008  only signs Net-60 and our CFO Gregory Cho will definitely ask for a 1-year exit ramp before
T009  he puts it on the budget docket. Send me numbers I can show Nadia and Gregory.

T010  [2026-10-30 11:05 ET] [EMAIL — EXTERNAL]
T011  From: Jordan Reyes <j.reyes@sellercorp.com>
T012  To: Derek Halvorsen <d.halvorsen@kestrelindustrial.com>
T013  Attachment: Kestrel_Quote_v2_20pct.pdf ($264,000 TCV — 20% discount + $24K impl)
T014  Body: Derek, attached is v2 at 20% off our list price ($264K total). Let's get this into
T015  legal review today so we can hit a mid-November start!
T016  [AUDIT NOTE: Jordan uploaded Kestrel_Quote_v2_20pct.pdf into CRM OPP-2026-4819 on Oct 30
T017  and entered 20.0% discount and Net-30, triggering automatic CRM "Not Required" finance flag.]

T018  [2026-11-03 16:40 ET] [EMAIL — EXTERNAL]
T019  From: Jordan Reyes <j.reyes@sellercorp.com>
T020  To: Derek Halvorsen <d.halvorsen@kestrelindustrial.com>
T021  Attachment: step1_sample_kestrel_b_pricing_spreadsheet.xlsx (QT-2026-4819-v4 — $240,000 TCV)
T022  Body: Derek — heard you loud and clear on the $240K ceiling. I sharpened the pencil to 28%
T023  off subscription ($1,080/seat) and locked ERP implementation at $24K so we hit $240,000 flat
T024  with Net-60 payment terms. Let's get your legal team moving on the order form!
T025  [AUDIT NOTE: AE sent Quote v4 externally WITHOUT submitting to Deal Desk, WITHOUT updating
T026  CRM discount (still 20.0%) or payment terms (still Net-30), and WITHOUT Finance sign-off.]

T027  [2026-11-04 09:22 ET] [SLACK DM — INTERNAL] [APPROVAL HOP #1 START]
T028  From: @jordan.reyes (AE) -> @marcus.vance (VP Enterprise Sales)
T029  Message: Hey Marcus — Kestrel Industrial is ready to paper at $240K on a 3-yr ramp (50/70/80
T030  seats). Derek Halvorsen is super excited and wants to close in November. Good to push this
T031  across for Q4?
T032  [AUDIT NOTE: AE omitted 28% discount, omitted $6K impl override, omitted 70.8% gross margin,
T033  omitted Net-60 acceptance terms, and omitted Month-12 opt-out.]

T034  [2026-11-04 09:38 ET] [SLACK DM — INTERNAL] [APPROVAL HOP #1 RESPONSE: +16 MIN]
T035  From: @marcus.vance (VP Enterprise Sales) -> @jordan.reyes (AE)
T036  Message: Nice work. Yeah verbally good with $240K on a 3-yr ramp to get Kestrel closed this
T037  month — just run it through standard Desk/Legal.
T038  [AUDIT NOTE: Verbal/casual Slack nod only. Zero attachment viewed. Zero Finance margin sign-off.]

T039  [2026-11-06 10:14 ET] [EMAIL — EXTERNAL] [STALL CLOCK DAY 0 — REDLINE RETURNED]
T040  From: Nadia Benali <n.benali@kestrelindustrial.com> (General Counsel, Kestrel)
T041  To: Jordan Reyes <j.reyes@sellercorp.com>
T042  CC: Derek Halvorsen <d.halvorsen@kestrelindustrial.com>
T043  Attachment: OF-2026-4819-v3-KESTREL-REDLINE.docx
T044  Subject: Kestrel Redlines — Order Form OF-2026-4819-v3
T045  Body: Hi Jordan, attached are Kestrel's redlines reflecting the $240K 3-year ramp ($1,080/seat),
T046  Net-60 from Go-Live Acceptance, the Month-12 unilateral opt-out with zero clawback, and our
T047  standard enterprise risk terms. Please note that our CFO, Gregory Cho, has NOT yet reviewed
T048  or approved the budget allocation for this initiative. Derek and I cannot submit this to
T049  Gregory's Q4 budget committee until Seller confirms Section 2.3 (opt-out) and Section 4.1
T050  (Net-60 post-acceptance) in writing. Over to your side for turnaround.

T051  [2026-11-06 14:42 ET] [SLACK #deal-desk-approvals] [APPROVAL HOP #2: +4.5 HRS]
T052  From: @jordan.reyes (AE)
T053  Attachment: OF-2026-4819-v3-KESTREL-REDLINE.docx; step1_sample_kestrel_b_pricing_spreadsheet.xlsx
T054  Message: @tessa.morales @priyesh.patel Kestrel redlines are back! Marcus already blessed the
T055  $240K deal — just need a quick legal turn so we can close next week. Ticket DD-8842.

T056  [2026-11-06 16:18 ET] [SLACK #deal-desk-approvals] [APPROVAL HOP #3: +1.6 HRS]
T057  From: @tessa.morales (Senior Commercial Counsel)
T058  Message: HOLD on DD-8842. I cannot mark up Section 2.3 (Month-12 unilateral opt-out with zero
T059  clawback), Section 4.1 (Net-60 post-acceptance), Section 1.3 (20% seat true-down), or Section 9.1
T060  (3x cap / uncapped security) without Finance + Deal Desk commercial approval first. Exhibit A
T061  also shows $1,080/seat which is 28% off $1,500 list. Routing to @priyesh.patel for commercial audit.

T062  [2026-11-09 09:05 ET] [SLACK #deal-desk-approvals] [APPROVAL HOP #4: +64.8 CLOCK HRS / 1 BUS DAY]
T063  From: @priyesh.patel (Deal Desk Manager)
T064  Message: Deal Desk forensic check on OPP-2026-4819 (DD-8842) — HARD HOLD TRIGGERED:
T065  1. CRM MISMATCH: Salesforce shows 20.0% discount, Net-30, no opt-out, and old v2 quote PDF ($264K).
T066  2. TRUE PRICING (v4): 28.0% subscription discount = Tier 4 (>25%), requires VP Sales + Finance
T067     Controller / CFO written sign-off under Policy PB-3.0.
T068  3. HIDDEN OVERRIDE: Implementation cell E13 overwritten from $30,000 list to $24,000 (violates PB-1.3).
T069  4. MARGIN FLOOR BREACH: Deal Gross Margin is 70.8% ($170K GP / $240K), which is $10,000 BELOW
T070     our 75.0% GM floor (PB-4.1). Verbal Slack nod from Marcus is INVALID under PB-4.3.
T071  5. REV-REC / CASH RISK: Month-12 penalty-free opt-out cuts ASC 606 enforceable TCV from $240K to
T072     $78K ($162K at risk), and Net-60 post-acceptance pushes cash collection out ~105 days.
T073  ACTION REQUIRED FROM @jordan.reyes BEFORE LEGAL OR DESK CAN MOVE:
T074  (a) Update CRM fields to match v4 & redline; (b) Submit Tier-4 Margin Exception Packet to
T075  Elena Rostova (Finance Controller) + get written VP Sales sign-off acknowledging actual 70.8% GM
T076  and opt-out exposure. Ticket DD-8842 parked on HARD HOLD.

T077  [2026-11-12 17:10 ET] [SLACK #deal-desk-approvals] [APPROVAL HOP #5: +80.1 HRS — NO AE ACTION]
T078  From: @priyesh.patel (Deal Desk Manager)
T079  Message: Bump @jordan.reyes — still ZERO CRM update and ZERO Finance Margin Exception submitted
T080  to @elena.rostova for Kestrel (DD-8842). Legal and Deal Desk remain on HARD HOLD.

T081  [2026-11-16 11:30 ET] [EMAIL — EXTERNAL] [STALL DAY 10 — BUYER CHASING SELLER!]
T082  From: Derek Halvorsen <d.halvorsen@kestrelindustrial.com> (VP of Operations, Kestrel)
T083  To: Jordan Reyes <j.reyes@sellercorp.com>
T084  Subject: Re: Kestrel Redlines — Order Form OF-2026-4819-v3
T085  Body: Jordan — it has been 10 days since Nadia sent our redlines on Nov 6 and we haven't seen
T086  a response from your team. Gregory's Q4 capital budget committee meets December 2. If we don't
T087  have written alignment on the Month-12 opt-out and Net-60 terms before Dec 1, this project misses
T088  Q4 and gets pushed to Q2 2027. Where are we?

T089  [2026-11-18 08:45 ET] [SLACK DM — INTERNAL] [APPROVAL HOP #6: BYPASS ATTEMPT]
T090  From: @jordan.reyes (AE) -> @marcus.vance (VP Enterprise Sales)
T091  Message: Quick sanity check — still good on Kestrel at $240K? Desk is being super bureaucratic
T092  about paper and holding up legal.

T093  [2026-11-18 08:52 ET] [SLACK DM — INTERNAL] [RESPONSE: +7 MIN — STILL NO MARGIN SIGN-OFF]
T094  From: @marcus.vance (VP Enterprise Sales) -> @jordan.reyes (AE)
T095  Message: Yeah still support Kestrel at $240K if Finance clears it, just get Desk what they need.
T096  [AUDIT NOTE: Marcus Vance explicitly defers to Finance clearance; still never shown 70.8% GM,
T097  28% discount, or Month-12 opt-out. AE nonetheless logged "Verbal - Marcus Vance (Nov 4 & Nov 18)"
T098  in CRM and kept Forecast Category = Commit.]

T099  [2026-11-25 09:00 ET] [FORENSIC AUDIT PULL TIMESTAMP — STALL DAY 19]
T100  System Check (#deal-desk-approvals & Finance Queue):
T101  - Ticket DD-8842 Status: HARD HOLD (unchanged since 2026-11-09 09:05 ET — 16 calendar days).
T102  - Finance Controller (Elena Rostova) Queue: ZERO Margin Exception packets received for OPP-2026-4819.
T103  - External Redline Turnaround Sent to Kestrel Legal: NONE since 2026-11-06 (19 calendar days elapsed).
T104  - Buyer CFO (Gregory Cho) Engagement: ZERO meetings, ZERO emails, ZERO budget approval.
```
