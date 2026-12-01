#!/usr/bin/env python3
"""
Runbook A — Step 1 Primary-Source Artifact Intake Verifier & Excel Register Builder (6-Item Pull).

Tool version 1.1 — Nov 30, 2026 (supersedes v1.0): gate-consistency fixes — an empty or
whitespace-only CONFIRMED_NONE file no longer passes the pricing-book firewall; the Excel
register's live verdict formula now carries the firewall branch and agrees with this
checker on every scenario; a firewall hold is RED (exit 2), not YELLOW.

Checks all 6 standalone required artifacts:
  (a) CRM Opportunity Record
  (b) Quote / Pricing Spreadsheet
  (c) Latest Redlined Contract / Order Form
  (d) Approval / Slack / Email Thread
  (e) Standard Price Book and Discount Rules (including separate-location pricing policies)
  (f) Pricing Playbooks (standalone sixth item) — EVERY pricing playbook the company has.
      The sales playbook and the pricing-team playbook both count as pricing playbooks,
      because both govern concessions (what can be given away and who can approve it).
      Companies hold them as one combined document, as separate documents, or as several
      per-product playbooks/runbooks — item (f) pulls all of them, in whatever shape
      they exist, and passes when at least one native playbook file is verified.

Proprietary opt-out & screenshot handling:
  - Pass --f-proprietary (or drop *_f_*proprietary*.* marker file) to log (f) Pricing Playbook
    as PROPRIETARY-HELD (YELLOW conditional pass when 5/6 verified — never silently passed,
    never treated like a fake file).
  - Pass --e-proprietary / --e-location if separate discount rules/policies under (e) live on
    another system or are withheld as proprietary.
  - Screenshot extensions (.png/.jpg/etc.) on (f) (or (e) policy pages) are classified
    SECONDARY-ONLY (YELLOW); screenshot extensions on core artifacts (a)-(d) trigger RED.

Usage:
    python step1_tool_artifact_intake_checker.py <folder_path> --deal "Kestrel Industrial Holdings" --opp "0068c00000xR9pLQAS"
    python step1_tool_artifact_intake_checker.py <folder_path> --deal "Kestrel Industrial Holdings" --f-proprietary --f-location "Sales Wiki"
"""

import argparse
import hashlib
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    print("ERROR: openpyxl is required. Install with: pip install openpyxl", file=sys.stderr)
    sys.exit(1)

ARTIFACT_SPECS = [
    {
        "code": "a",
        "name": "(a) CRM Opportunity Record",
        "patterns": ["_a_crm", "crm_opportunity", "opportunity_record", "crm_deal_page"],
        "preferred_ext": {".csv", ".json", ".xlsx", ".pdf"},
    },
    {
        "code": "b",
        "name": "(b) Quote / Pricing Spreadsheet",
        "patterns": ["_b_pricing", "pricing_spreadsheet", "pricing_sheet", "live_quote", "quote", "calculator"],
        "preferred_ext": {".xlsx", ".xls", ".csv", ".xlsm", ".pdf"},
    },
    {
        "code": "c",
        "name": "(c) Latest Redlined Contract / Order Form",
        "patterns": ["_c_redlined", "redlined_contract", "edited_contract", "edited_order_form", "order_form", "redline"],
        "preferred_ext": {".docx", ".pdf", ".md", ".txt"},
    },
    {
        "code": "d",
        "name": "(d) Approval / Slack / Email Thread",
        "patterns": ["_d_approval", "approval_thread", "slack", "email_thread"],
        "preferred_ext": {".md", ".txt", ".pdf", ".eml", ".json", ".csv"},
    },
    {
        "code": "e",
        "name": "(e) Standard Price Book and Discount Rules",
        "patterns": ["_e_price_book", "price_book", "discount_policy", "discount_rules", "pricing_polic"],
        "preferred_ext": {".md", ".pdf", ".docx", ".xlsx", ".html", ".htm", ".txt"},
    },
    {
        "code": "f",
        "name": "(f) Pricing Playbooks — every playbook the company has",
        "patterns": ["_f_pricing_playbook", "_f_playbook", "pricing_playbook", "sales_playbook", "deal_playbook", "playbook"],
        "preferred_ext": {".pdf", ".docx", ".xlsx", ".md", ".html", ".htm", ".txt"},
    },
]

SCREENSHOT_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".heic"}
ALL_CODE_TAGS = {f"_{s['code']}_" for s in ARTIFACT_SPECS}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def find_artifact_file(folder: Path, code: str, patterns: list[str], preferred_ext: set[str]) -> Path | None:
    own_tag = f"_{code}_"
    other_tags = ALL_CODE_TAGS - {own_tag}
    candidates = []
    for item in sorted(folder.iterdir()):
        if not item.is_file():
            continue
        low = item.name.lower()
        if "intake_register" in low:
            continue
        if any(t in low for t in other_tags) and own_tag not in low:
            continue
        # Keep (e) and (f) cleanly separated even without explicit _e_/_f_ tags
        if code == "e" and "playbook" in low and own_tag not in low:
            continue
        if code == "f" and "price_book" in low and own_tag not in low:
            continue
        if any(p in low for p in patterns):
            if item.suffix.lower() == ".py":
                candidates.append((2, item))
            elif item.suffix.lower() in preferred_ext:
                candidates.append((0, item))
            else:
                candidates.append((1, item))
    if not candidates:
        return None
    candidates.sort(key=lambda pair: (pair[0], pair[1].name))
    return candidates[0][1]


def find_all_artifact_files(folder: Path, code: str, patterns: list[str], preferred_ext: set[str]) -> list[Path]:
    """Every file matching an artifact's patterns (used for (f): a company may hold
    several pricing playbooks — sales + pricing-team, or one per product)."""
    own_tag = f"_{code}_"
    other_tags = ALL_CODE_TAGS - {own_tag}
    found = []
    for item in sorted(folder.iterdir()):
        if not item.is_file():
            continue
        low = item.name.lower()
        if "intake_register" in low:
            continue
        if any(t in low for t in other_tags) and own_tag not in low:
            continue
        if code == "e" and "playbook" in low and own_tag not in low:
            continue
        if code == "f" and "price_book" in low and own_tag not in low:
            continue
        if any(p in low for p in patterns):
            found.append(item)
    return found


def is_proprietary_marker(path: Path) -> bool:
    low = path.name.lower()
    if any(k in low for k in ("proprietary_held", "proprietary", "withheld", "refused")):
        return True
    if path.suffix.lower() in {".txt", ".md"} and path.stat().st_size < 2048:
        try:
            body = path.read_text(encoding="utf-8", errors="ignore").lower()
            if "proprietary" in body and any(k in body for k in ("withheld", "held back", "cannot share", "opt-out")):
                return True
        except OSError:
            pass
    return False


def audit_folder(folder: Path, f_proprietary: bool = False, f_location: str = "",
                 e_proprietary: bool = False, e_location: str = "") -> list[dict]:
    results = []
    for spec in ARTIFACT_SPECS:
        code = spec["code"]
        matched = find_artifact_file(folder, code, spec["patterns"], spec["preferred_ext"])
        loc_val = f_location if code == "f" else (e_location if code == "e" else "")
        prop_flag = (code == "f" and f_proprietary) or (code == "e" and e_proprietary)

        # Standalone PROPRIETARY-HELD handling for (f) Pricing Playbook (and optional (e) separate policies)
        if code in ("e", "f") and (prop_flag or (matched is not None and is_proprietary_marker(matched))):
            loc_note = f" Policy/playbook location: {loc_val}." if loc_val else ""
            results.append({
                "code": code,
                "name": spec["name"],
                "status": "PROPRIETARY-HELD",
                "file_name": matched.name if matched else "(Proprietary-Held — No File)",
                "ext": matched.suffix.lower() if matched else "N/A",
                "size_bytes": matched.stat().st_size if matched else 0,
                "modified_utc": datetime.fromtimestamp(matched.stat().st_mtime, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC") if matched else "",
                "sha256_short": sha256_file(matched)[:16] if matched else "",
                "native_check": "PROPRIETARY-HELD",
                "audit_note": (
                    f"Named gap logged: client withheld {spec['name']} as proprietary. "
                    "Proceed under YELLOW path if other 5 items are verified; any rule shown on screen or read aloud stays quarantined until a document backs it."
                    + loc_note
                ),
            })
            continue

        # (f) ONE-OR-MANY: a company may hold several pricing playbooks (sales +
        # pricing-team, or one per product). When more than one playbook-shaped file
        # is present, verify them all: (f) is RECEIVED when at least one native
        # playbook file is verified; screenshots ride along as SECONDARY-ONLY.
        if code == "f":
            all_f = find_all_artifact_files(folder, code, spec["patterns"], spec["preferred_ext"])
            real_f = [p for p in all_f if not is_proprietary_marker(p)]
            natives = [p for p in real_f if p.suffix.lower() in spec["preferred_ext"] and p.stat().st_size > 0]
            shots = [p for p in real_f if p.suffix.lower() in SCREENSHOT_EXT]
            if len(all_f) > 1 and natives:
                note = (
                    f"{len(natives)} pricing playbook file(s) verified — item (f) pulls EVERY pricing playbook the company has "
                    "(the sales playbook and the pricing-team playbook both count, because both govern concessions): one combined "
                    "document, separate documents, or several per-product playbooks are all the right shape. Files: "
                    + ", ".join(f"{p.name} (SHA256 {sha256_file(p)[:16]})" for p in natives) + "."
                )
                if shots:
                    note += f" Plus {len(shots)} screenshot(s) classified SECONDARY-ONLY (secondary evidence only)."
                results.append({
                    "code": code,
                    "name": spec["name"],
                    "status": "RECEIVED",
                    "file_name": "; ".join(p.name for p in natives),
                    "ext": natives[0].suffix.lower(),
                    "size_bytes": sum(p.stat().st_size for p in natives),
                    "modified_utc": datetime.fromtimestamp(max(p.stat().st_mtime for p in natives), tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                    "sha256_short": sha256_file(natives[0])[:16],
                    "native_check": "YES",
                    "audit_note": note,
                })
                continue

        if matched is None:
            if code == "f":
                miss_note = (
                    "Required (f) Pricing Playbooks not found — item (f) pulls every pricing playbook the company has "
                    "(sales playbook and pricing-team playbook; one combined document, separate documents, or per-product playbooks). "
                    "Drop the native playbook file(s), wiki export, or site printout — "
                    "or pass --f-proprietary (or drop *_f_pricing_playbook_PROPRIETARY_HELD.txt) to log the named gap and proceed."
                )
            elif code == "e":
                miss_note = (
                    "Required (e) Standard Price Book and Discount Rules not found. If discount rules live on a separate wiki/intranet, "
                    "drop an export/printout — or pass --e-proprietary if held back."
                )
            else:
                miss_note = "Required raw artifact not found in deal folder."
            results.append({
                "code": code,
                "name": spec["name"],
                "status": "MISSING",
                "file_name": "",
                "ext": "",
                "size_bytes": 0,
                "modified_utc": "",
                "sha256_short": "",
                "native_check": "NO",
                "audit_note": miss_note,
            })
            continue

        stat = matched.stat()
        ext = matched.suffix.lower()
        mod_utc = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        digest = sha256_file(matched)

        notes = []
        native_ok = "YES"
        status = "RECEIVED"

        if stat.st_size == 0:
            native_ok = "NO"
            status = "PARTIAL"
            notes.append("File is 0 bytes (empty).")
        elif ext in SCREENSHOT_EXT:
            if code in ("e", "f"):
                status = "SECONDARY-ONLY"
                native_ok = "SECONDARY-ONLY"
                notes.append(
                    "Screenshot classified SECONDARY-ONLY (phone/screen photo of a playbook or policy page is secondary evidence). "
                    "Pull native file, wiki export, or PDF printout of the live site page with version/date."
                )
            else:
                status = "PARTIAL"
                native_ok = "NO"
                notes.append("Image/screenshot rejected as primary source (SECONDARY-ONLY); pull native file.")
        elif ext == ".py":
            native_ok = "NO"
            status = "PARTIAL"
            notes.append("Found Python generator script; run it first to produce the native .xlsx file.")
        elif ext not in spec["preferred_ext"]:
            notes.append(f"Non-standard extension ({ext}); confirm native export.")

        if not notes:
            loc_str = f" Separate system/location noted: {loc_val}." if loc_val else ""
            if code == "f":
                notes.append(f"Native Pricing Playbook document or site printout verified and hashed. Item (f) pulls every pricing playbook the company has (sales + pricing-team, one combined document or separate documents, company-wide or per product).{loc_str}")
            elif code == "e":
                notes.append(f"Native Price Book / Discount Rules verified and hashed.{loc_str}")
            else:
                notes.append("Native primary-source file verified and hashed.")

        results.append({
            "code": code,
            "name": spec["name"],
            "status": status,
            "file_name": matched.name,
            "ext": ext,
            "size_bytes": stat.st_size,
            "modified_utc": mod_utc,
            "sha256_short": digest[:16],
            "native_check": native_ok,
            "audit_note": " ".join(notes),
        })

    # (f) FIREWALL (stage 3, Neon design): a sales book alone does not complete (f)
    # when a separate pricing book may exist. CONFIRMED_NONE completes it in writing.
    for r in results:
        if r["code"] == "f" and r["status"] == "RECEIVED":
            spec_f = next(s for s in ARTIFACT_SPECS if s["code"] == "f")
            all_f = find_all_artifact_files(folder, "f", spec_f["patterns"], spec_f["preferred_ext"])
            natives_f = [x for x in all_f if not is_proprietary_marker(x)
                         and x.suffix.lower() in spec_f["preferred_ext"] and x.stat().st_size > 0]
            sales_only, confirmed = classify_playbook_folder(folder, natives_f)
            if confirmed:
                r["audit_note"] += (f" CONFIRMED_NONE on file ({confirmed}) — the Pricing Lead's written "
                                    "confirmation that no separate pricing playbook exists is logged as completion evidence for the pricing-book slot.")
            elif sales_only:
                r["firewall_hold"] = True
                r["audit_note"] += (" FIREWALL HOLD: only the Sales Playbook was pulled. If a separate Pricing / Deal Desk "
                                    "Playbook exists, item (f) is NOT complete — the Primary Source Gate holds RED until that "
                                    "book is logged or a CONFIRMED_NONE confirmation is filed. Do not proceed blind to confidential floors.")
    return results


def _confirmed_none_has_content(path: Path) -> bool:
    """Check the content of a Pricing Lead confirmation, NOT email authenticity.

    Only .eml or structured, reviewer-signed text evidence is eligible.
    PDF/screenshots require separate human review and do not clear this checker.
    A fictional sample is never real approval evidence.
    """
    from email import policy
    from email.parser import BytesParser
    from email.utils import parseaddr, parsedate_to_datetime

    try:
        if path.stat().st_size == 0:
            return False
        if path.suffix.lower() not in {".txt", ".md", ".eml"}:
            return False
        raw = path.read_bytes()
        text = raw.decode("utf-8", errors="replace")
        if "FICTIONAL" in text.upper() or "TEST FIXTURE" in text.upper():
            return False

        if path.suffix.lower() == ".eml":
            msg = BytesParser(policy=policy.default).parsebytes(raw)
            _, address = parseaddr(str(msg.get("From", "")))
            date = str(msg.get("Date", "")).strip()
            if "@" not in address or not date:
                return False
            parsedate_to_datetime(date)
            body = msg.get_body(preferencelist=("plain",))
            content = body.get_content() if body else ""
            if not content:
                return False
        else:
            fields = {
                key.lower(): value.strip()
                for key, value in re.findall(
                    r"(?im)^\s*(From|Date|Pricing Lead|Statement|Verified By|Verification Date)\s*:\s*(.+)$",
                    text,
                )
            }
            required = ("from", "date", "pricing lead", "statement",
                        "verified by", "verification date")
            if not all(fields.get(key) for key in required):
                return False
            if "@" not in fields["from"]:
                return False
            content = fields["statement"] + " Pricing Lead: " + fields["pricing lead"]

        normalized = re.sub(r"\s+", " ", content.lower()).strip()
        if re.search(r"\b(?:cannot|can't|do not|not able to) confirm\b", normalized):
            return False
        no_separate = bool(re.search(
            r"\bno separate (?:(?:pricing|deal desk) )?playbook"
            r"(?: or deal desk playbook)? (?:exists|is maintained|is in use)\b",
            normalized,
        ))
        return no_separate and bool(re.search(r"\bpricing lead\b", normalized))
    except (OSError, ValueError, UnicodeError, TypeError):
        return False


def classify_playbook_folder(folder: Path, natives: list[Path]) -> tuple[bool, str]:
    """Stage-3 firewall classification for item (f). Returns (sales_only, confirmed_none_name).
    Only a CONFIRMED_NONE file with validated statement (see _confirmed_none_has_content)
    counts as the Pricing Lead's written confirmation."""
    confirmed = next((item.name.lower() for item in sorted(folder.iterdir())
                      if item.is_file() and "confirmed_none" in item.name.lower()
                      and _confirmed_none_has_content(item)), "")
    if not natives:
        return False, confirmed
    def is_sales(n: str) -> bool:
        return "sales" in n
    def is_pricing(n: str) -> bool:
        return ("pricing_team" in n or "pricing-team" in n or "restricted" in n
                or "deal_desk" in n or "deal-desk" in n)
    sales_only = (all(is_sales(x.name.lower()) for x in natives)
                  and not any(is_pricing(x.name.lower()) for x in natives)
                  and not confirmed)
    return sales_only, confirmed


def evaluate_verdict(results: list[dict]) -> tuple[str, str]:
    received = sum(1 for r in results if r["status"] == "RECEIVED")
    native = sum(1 for r in results if r["native_check"] == "YES")
    prop_held = sum(1 for r in results if r["status"] == "PROPRIETARY-HELD")
    sec_only = sum(1 for r in results if r["status"] == "SECONDARY-ONLY")
    core_ad_bad = sum(1 for r in results if r["code"] in ("a", "b", "c", "d") and r["status"] == "PARTIAL")

    if any(r.get("firewall_hold") for r in results):
        return "RED", "RED — HARD STOP (SALES PLAYBOOK ONLY — PRICING BOOK NOT PULLED, CONFIRMED_NONE NOT FILED)"
    if received == 6 and native == 6:
        return "GREEN", "GREEN — PROCEED TO STEP 2"
    if core_ad_bad > 0:
        return "RED", "RED — HARD STOP (NON-NATIVE / SCREENSHOT STANDING IN FOR CORE FILE a–d)"
    if received == 5 and native == 5 and prop_held == 1:
        return "YELLOW", "YELLOW — CONDITIONAL PASS (PROPRIETARY-HELD GAP LOGGED — PROCEED)"
    if received == 5 and native == 5 and sec_only == 1:
        return "YELLOW", "YELLOW — CONDITIONAL HOLD (SECONDARY-ONLY SCREENSHOT — PULL PRINTOUT OR LOG GAP)"
    if received == 5 and native == 5:
        return "YELLOW", "YELLOW — CONDITIONAL HOLD (1 ITEM MISSING — NAMED GAP LOGGED)"
    return "RED", "RED — HARD STOP (DO NOT DIAGNOSE ON HEARSAY)"


def build_excel_register(output_path: Path, deal_name: str, opp_id: str, ae_name: str,
                         e_location: str, f_location: str, results: list[dict]) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Primary_Source_Gate"

    thin = Side(border_style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    navy_fill = PatternFill("solid", fgColor="0F172A")
    hdr_fill = PatternFill("solid", fgColor="E2E8F0")
    green_fill = PatternFill("solid", fgColor="DCFCE7")
    amber_fill = PatternFill("solid", fgColor="FEF3C7")
    red_fill = PatternFill("solid", fgColor="FEE2E2")

    ws.merge_cells("A1:J1")
    ws["A1"] = "RUNBOOK A — STEP 1 PRIMARY-SOURCE ARTIFACT INTAKE REGISTER (6 STANDALONE ITEMS)"
    ws["A1"].font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    ws["A1"].fill = navy_fill
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 28

    meta = [
        ("Account / Deal:", deal_name, "CRM Opp ID:", opp_id),
        ("AE Owner:", ae_name, "Audit Timestamp (UTC):", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")),
        ("(e) Separate Policy Location:", e_location or "(Inside Price Book / Not Stated)", "(f) Playbook Location:", f_location or "(Standalone File / Not Stated)"),
    ]
    for r_idx, row in enumerate(meta, start=3):
        ws.cell(r_idx, 1, row[0]).font = Font(bold=True)
        ws.cell(r_idx, 2, row[1])
        ws.cell(r_idx, 5, row[2]).font = Font(bold=True)
        ws.cell(r_idx, 6, row[3])

    headers = [
        "Code", "Required Artifact", "Receipt Status", "File Name",
        "Ext", "Size (Bytes)", "Last Modified (UTC)", "SHA-256 (16-char)",
        "Native Primary?", "Automated Audit Note"
    ]
    header_row = 7
    for c_idx, h in enumerate(headers, start=1):
        cell = ws.cell(header_row, c_idx, h)
        cell.font = Font(bold=True, color="0F172A")
        cell.fill = hdr_fill
        cell.border = border
        cell.alignment = Alignment(horizontal="center", vertical="center")

    # Rows 8..13 = (a) through (f); (a)-(d) = Rows 8..11; (e) = Row 12; (f) = Row 13
    start_row = 8
    for idx, rec in enumerate(results):
        r = start_row + idx
        vals = [
            rec["code"], rec["name"], rec["status"], rec["file_name"],
            rec["ext"], rec["size_bytes"], rec["modified_utc"],
            rec["sha256_short"], rec["native_check"], rec["audit_note"]
        ]
        for c_idx, val in enumerate(vals, start=1):
            cell = ws.cell(r, c_idx, val)
            cell.border = border
            if c_idx == 6:
                cell.number_format = "#,##0"
            if c_idx == 3:
                cell.font = Font(bold=True)
                if val == "RECEIVED":
                    cell.fill = green_fill
                elif val in ("PARTIAL", "PROPRIETARY-HELD", "SECONDARY-ONLY"):
                    cell.fill = amber_fill
                else:
                    cell.fill = red_fill
            if c_idx == 9 and val in ("SECONDARY-ONLY", "PROPRIETARY-HELD"):
                cell.fill = amber_fill
                cell.font = Font(bold=True)

    # Live Excel Gate Formulas (Rows 16-23 — values accurately in Column D!)
    ws["A15"] = "AUTOMATED STEP 1 GATE SUMMARY (LIVE EXCEL FORMULAS — 6 ITEMS)"
    ws["A15"].font = Font(bold=True, size=11)

    summary_rows = [
        ("Artifacts Received (Target = 6)", '=COUNTIF(C8:C13,"RECEIVED")'),
        ("Native Primary-Source Verified (Target = 6)", '=COUNTIF(I8:I13,"YES")'),
        ("Proprietary-Held Named Gaps (e / f)", '=COUNTIF(C8:C13,"PROPRIETARY-HELD")'),
        ("Secondary-Only Policy/Playbook Screenshots", '=COUNTIF(C8:C13,"SECONDARY-ONLY")'),
        ("Core File (a–d) Non-Native / Screenshot Fails", '=COUNTIF(C8:C11,"PARTIAL")'),
        ("Missing / Secondary / Proprietary-Held Count", '=6-D16'),
        ("Pricing Book Firewall Holds (f)", '=COUNTIF(J8:J13,"*FIREWALL HOLD*")'),
        (
            "Step 1 Gate Verdict",
            '=IF(D22>0,"RED — HARD STOP (SALES PLAYBOOK ONLY — PRICING BOOK NOT PULLED, CONFIRMED_NONE NOT FILED)",'
            'IF(AND(D16=6,D17=6),"GREEN — PROCEED TO STEP 2",'
            'IF(D20>0,"RED — HARD STOP (NON-NATIVE / SCREENSHOT STANDING IN FOR CORE FILE a–d)",'
            'IF(AND(D16=5,D17=5,D18=1),"YELLOW — CONDITIONAL PASS (PROPRIETARY-HELD GAP LOGGED — PROCEED)",'
            'IF(AND(D16=5,D17=5,D19=1),"YELLOW — CONDITIONAL HOLD (SECONDARY-ONLY SCREENSHOT — PULL PRINTOUT OR LOG GAP)",'
            'IF(AND(D16=5,D17=5),"YELLOW — CONDITIONAL HOLD (1 ITEM MISSING — NAMED GAP LOGGED)",'
            '"RED — HARD STOP (DO NOT DIAGNOSE ON HEARSAY)"))))))'
        ),
    ]
    for offset, (label, formula) in enumerate(summary_rows):
        r = 16 + offset
        ws.cell(r, 1, label).font = Font(bold=True)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
        val_cell = ws.cell(r, 4, formula)
        ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=10)
        val_cell.font = Font(bold=True)
        for c in range(1, 11):
            ws.cell(r, c).border = border

    # Tab 2: Clinician Checklist
    ws2 = wb.create_sheet("Audit_Checklist")
    ws2["A1"] = "STEP 1 CLINICIAN HYGIENE CHECKLIST (6 STANDALONE ITEMS)"
    ws2["A1"].font = Font(bold=True, size=12)
    ws2.append(["Item #", "Control Rule", "Done (YES/NO)", "Clinician Note"])
    for c in range(1, 5):
        ws2.cell(2, c).font = Font(bold=True)
        ws2.cell(2, c).fill = hdr_fill
        ws2.cell(2, c).border = border

    checks = [
        ("1", "Pulled all 6 raw artifacts BEFORE accepting AE verbal framing", "NO", ""),
        ("2", "Verified (b) quote spreadsheet contains live formulas (no uninspected PDF summary)", "NO", ""),
        ("3", "Confirmed (c) latest redlined contract/order form includes tracked changes and comments", "NO", ""),
        ("4", "Exported (d) raw approval/Slack/email thread with intact timestamps", "NO", ""),
        ("5", "Loaded (e) Standard Price Book & Discount Rules (wherever separate policies live) — or logged PROPRIETARY-HELD", "NO", ""),
        ("6", "Loaded (f) standalone Pricing Playbook (file, wiki export, or site printout) — or logged PROPRIETARY-HELD", "NO", ""),
        ("7", "Classified any phone screenshot of a playbook/policy page as SECONDARY-ONLY (never silently passed)", "NO", ""),
        ("8", "Logged all verbal AE claims AND any screen-shown/read-aloud proprietary rules into Quarantine Log", "NO", ""),
    ]
    for idx, row in enumerate(checks, start=3):
        for c_idx, val in enumerate(row, start=1):
            cell = ws2.cell(idx, c_idx, val)
            cell.border = border

    ws2["A12"] = "Checklist Completion %"
    ws2["A12"].font = Font(bold=True)
    ws2["C12"] = '=COUNTIF(C3:C10,"YES")/COUNTA(C3:C10)'
    ws2["C12"].number_format = "0%"
    ws2["C12"].font = Font(bold=True)

    widths = [7, 40, 18, 42, 8, 14, 22, 18, 18, 56]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for i, w in enumerate([10, 78, 16, 40], start=1):
        ws2.column_dimensions[get_column_letter(i)].width = w

    wb.save(output_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify Runbook A Step 1 raw artifacts (6 standalone items) and build Excel intake register.")
    parser.add_argument("folder", help="Path to directory containing the 6 raw deal artifacts")
    parser.add_argument("--deal", default="Unnamed Deal", help="Account / deal name")
    parser.add_argument("--opp", default="TBD", help="CRM Opportunity ID")
    parser.add_argument("--ae", default="TBD", help="Account Executive name")
    parser.add_argument("--e-proprietary", action="store_true", help="Flag (e) separate discount rules/policies as PROPRIETARY-HELD")
    parser.add_argument("--e-location", default="", help="Optional site/wiki/system where separate (e) discount policies live")
    parser.add_argument("--f-proprietary", action="store_true", help="Flag (f) Pricing Playbook as PROPRIETARY-HELD (YELLOW logged gap)")
    parser.add_argument("--f-location", default="", help="Optional site/wiki/system where (f) Pricing Playbook lives")
    parser.add_argument("--out", default="", help="Optional output .xlsx path")
    args = parser.parse_args()

    folder = Path(args.folder).resolve()
    if not folder.is_dir():
        print(f"ERROR: Folder does not exist: {folder}", file=sys.stderr)
        sys.exit(1)

    results = audit_folder(
        folder,
        f_proprietary=args.f_proprietary,
        f_location=args.f_location,
        e_proprietary=args.e_proprietary,
        e_location=args.e_location,
    )
    received = sum(1 for r in results if r["status"] == "RECEIVED")
    native = sum(1 for r in results if r["native_check"] == "YES")
    verdict_code, verdict_text = evaluate_verdict(results)

    slug = re.sub(r"[^a-z0-9]+", "_", args.deal.lower()).strip("_") or "deal"
    out_path = Path(args.out) if args.out else folder / f"{slug}_step1_intake_register.xlsx"
    build_excel_register(out_path, args.deal, args.opp, args.ae, args.e_location, args.f_location, results)

    print(f"=== STEP 1 PRIMARY-SOURCE AUDIT (6 ITEMS) [Tool v1.1]: {args.deal} ({args.opp}) ===")
    for r in results:
        print(f"[{r['status']:16s}] {r['name']} -> {r['file_name'] or 'NOT FOUND'} | Native={r['native_check']} | SHA256={r['sha256_short'] or '-'}")
        if r["audit_note"]:
            print(f"                   Note: {r['audit_note']}")
    print(f"VERDICT: {verdict_text} (Received {received}/6, Native {native}/6)")
    print(f"REGISTER SAVED: {out_path}")
    # Exit codes: 0 = GREEN, 1 = YELLOW (conditional hold/pass), 2 = RED hard stop.
    if verdict_code == "RED":
        sys.exit(2)
    if verdict_code == "YELLOW":
        sys.exit(1)


if __name__ == "__main__":
    main()