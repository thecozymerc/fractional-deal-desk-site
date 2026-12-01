#!/usr/bin/env python3
"""
Runbook A — Step 1 Primary-Source Artifact Intake Verifier & Excel Register Builder (6-Item Pull).

Tool version 1.4 — reviewer-declared component inventory; document presence, not authenticity. The pricing-book firewall is enforced for every item (f) status: proprietary withholding cannot waive it — it clears only with the pricing book or a filed CONFIRMED_NONE.
A nonempty designated CONFIRMED_NONE email, document or screenshot counts as filed evidence.
The reviewer verifies its source and substance; the firewall still holds RED if evidence is missing.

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
      they exist. Every reviewer-declared component must be present; one native file alone is not sufficient.

Proprietary opt-out & screenshot handling:
  - A withholding flag or marker records a gap; missing governing evidence stays RED.
    Complete declared governing files (or the sales book plus applicable filed
    CONFIRMED_NONE) supersede an old withholding marker. No waiver of the firewall.
  - Pass --e-proprietary / --e-location if separate discount rules/policies under (e) live on
    another system or are withheld as proprietary.
  - Screenshots of governing files are secondary-only, not primary. A missing required
    governing playbook holds RED; screenshots in (a)-(d) trigger RED. Confirmation
    screenshots remain eligible as separately designated CONFIRMED_NONE evidence.
  - Production requires step1_intake_manifest.json; use --legacy-v13 only for historical
    folders without a manifest. Legacy verdicts are not production clearance.

Usage:
    python step1_tool_artifact_intake_checker.py <folder_path> --deal "Kestrel Industrial Holdings" --opp "0068c00000xR9pLQAS"
    python step1_tool_artifact_intake_checker.py <folder_path> --deal "Kestrel Industrial Holdings" --f-proprietary --f-location "Sales Wiki"
"""

import argparse
import hashlib
import json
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
        if "intake_register" in low or "confirmed_none" in low:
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
        if "intake_register" in low or "confirmed_none" in low:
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


def is_proprietary_marker(path: Path, filename_only: bool = False) -> bool:
    low = path.name.lower()
    if any(k in low for k in ("proprietary_held", "proprietary", "withheld", "refused")):
        return True
    if not filename_only and path.suffix.lower() in {".txt", ".md"} and path.stat().st_size < 2048:
        try:
            body = path.read_text(encoding="utf-8", errors="ignore").lower()
            if "proprietary" in body and any(k in body for k in ("withheld", "held back", "cannot share", "opt-out")):
                return True
        except OSError:
            pass
    return False


def _audit_folder_presence(folder: Path, f_proprietary: bool = False, f_location: str = "",
                 e_proprietary: bool = False, e_location: str = "",
                 filename_only: bool = False) -> list[dict]:
    results = []
    for spec in ARTIFACT_SPECS:
        code = spec["code"]
        matched = find_artifact_file(folder, code, spec["patterns"], spec["preferred_ext"])
        loc_val = f_location if code == "f" else (e_location if code == "e" else "")
        prop_flag = (code == "f" and f_proprietary) or (code == "e" and e_proprietary)

        # Standalone PROPRIETARY-HELD handling for (f) Pricing Playbook (and optional (e) separate policies)
        if code in ("e", "f") and (prop_flag or (matched is not None and is_proprietary_marker(matched, filename_only))):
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
                    + ("Pricing-book firewall must be resolved before proceeding. " if code == "f" else "Proceed under YELLOW path if other 5 items are verified. ")
                    + "Any rule shown on screen or read aloud stays quarantined until a document backs it."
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
            real_f = [p for p in all_f if not is_proprietary_marker(p, filename_only)]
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
                    "or pass --f-proprietary (or drop *_f_pricing_playbook_PROPRIETARY_HELD.txt) to log the named gap; this does not waive the firewall."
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
            if filename_only:
                native_ok = "NO"
                status = "PARTIAL"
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

    # Apply the firewall to every (f) status, including proprietary-held.
    # CONFIRMED_NONE is evidence about absence of a separate book, never the
    # governing playbook itself. Presence checks are not authenticity checks.
    for r in results:
        if r["code"] != "f":
            continue
        spec_f = next(s for s in ARTIFACT_SPECS if s["code"] == "f")
        all_f = find_all_artifact_files(folder, "f", spec_f["patterns"], spec_f["preferred_ext"])
        natives_f = [x for x in all_f if not is_proprietary_marker(x, filename_only)
                     and x.suffix.lower() in spec_f["preferred_ext"] and x.stat().st_size > 0]
        sales_only, confirmed = classify_playbook_folder(folder, natives_f)
        withheld = f_proprietary or any(is_proprietary_marker(x, filename_only) for x in all_f)
        if not natives_f and (confirmed or withheld):
            r["firewall_hold"] = True
            r["audit_note"] += (" FIREWALL HOLD: no native governing playbook is filed. "
                                "A confirmation or proprietary marker cannot substitute for the governing document.")
        elif (withheld or sales_only) and not confirmed:
            r["firewall_hold"] = True
            r["audit_note"] += (" FIREWALL HOLD: required pricing-book evidence is unresolved. "
                                "Obtain the book or applicable written CONFIRMED_NONE; proprietary withholding cannot waive this gate.")
        elif confirmed:
            r["audit_note"] += (f" CONFIRMED_NONE on file ({confirmed}) — presence only; "
                                "reviewer verifies source, authority, applicability and authenticity.")
    return results


def _confirmed_none_has_content(path: Path) -> bool:
    """Check that designated evidence is filed, not that its claims are true.

    The reviewer owns sender, meaning, authority and authenticity verification.
    A screenshot of a confirmation is eligible; a screenshot of the playbook
    itself remains subject to the existing secondary-evidence rule.
    """
    text_ext = {".txt", ".md", ".csv", ".json", ".html", ".htm", ".eml"}
    document_ext = text_ext | SCREENSHOT_EXT | {".pdf", ".doc", ".docx", ".msg", ".rtf", ".odt", ".xlsx", ".xls", ".tif", ".tiff"}
    try:
        if not path.is_file() or path.suffix.lower() not in document_ext or path.stat().st_size == 0:
            return False
        if path.suffix.lower() in text_ext:
            return bool(path.read_bytes().strip())
        return True
    except OSError:
        return False


def classify_playbook_folder(folder: Path, natives: list[Path]) -> tuple[bool, str]:
    """Stage-3 firewall classification for item (f). Returns (sales_only, confirmed_none_name).
    A nonempty designated CONFIRMED_NONE evidence file counts as received.
    Human reviewers verify its content and source."""
    confirmed = next((item.name.lower() for item in sorted(folder.iterdir())
                      if item.is_file() and "confirmed_none" in item.name.lower()
                      and _confirmed_none_has_content(item)), "")
    if not natives:
        return False, confirmed
    def is_sales(n: str) -> bool:
        return "sales" in n
    def is_pricing(n: str) -> bool:
        # Explicit combined-book naming is a reviewer designation, not a content claim.
        # Do not match generic "pricing": a sales_pricing_rules-only file is not
        # necessarily a restricted/combined governing playbook.
        combined = re.search(r"(?:^|[_ -])(?:combined|unified)(?:[_ -]|$)", n)
        sales_pricing_book = re.search(r"(?:^|[_ -])sales[_ -](?:and[_ -])?pricing[_ -]playbook(?:[_. -]|$)", n)
        return bool(combined or sales_pricing_book or "pricing_team" in n or "pricing-team" in n or "restricted" in n
                    or "deal_desk" in n or "deal-desk" in n)
    sales_only = (all(is_sales(x.name.lower()) for x in natives)
                  and not any(is_pricing(x.name.lower()) for x in natives)
                  and not confirmed)
    return sales_only, confirmed


# A declaration describes the expected inventory; the tool checks file presence,
# not whether the reviewer correctly interpreted a document's contents.
MANIFEST_NAME = "step1_intake_manifest.json"
REQUIRED_COMPONENTS = {"b": {"quote", "pricing_spreadsheet"},
                       "c": {"contract", "order_form"},
                       "e": {"price_book", "discount_rules"}}


def _safe_manifest_name(value) -> bool:
    return (isinstance(value, str) and bool(value.strip()) and value == value.strip()
            and value.lower() != MANIFEST_NAME and "intake_register" not in value.lower()
            and value not in {".", ".."} and not any(ch in value for ch in ("/", chr(92), ";", ":"))
            and not any(ord(ch) < 32 for ch in value))


def _manifest_marker_name(name: str) -> bool:
    return any(k in name.lower() for k in ("proprietary_held", "proprietary", "withheld", "refused"))


def _manifest_error(rows: list[dict], message: str) -> list[dict]:
    # No declared playbook scope means the mandatory firewall is unresolved.
    frow = next(r for r in rows if r["code"] == "f")
    frow["firewall_hold"] = True
    frow["audit_note"] += " FIREWALL HOLD: MANIFEST HOLD: " + message
    return rows


def audit_folder(folder: Path, f_proprietary: bool = False, f_location: str = "",
                 e_proprietary: bool = False, e_location: str = "",
                 manifest_path: Path | None = None, expected_opp: str = "",
                 legacy_v13: bool = False) -> list[dict]:
    """Production audit: six categories plus reviewer-declared component inventory.
    Exact declared filenames may be reused within b/c/e for a combined document,
    but never across categories or across separate/per-product playbook slots.
    """
    mpath = manifest_path if manifest_path is not None else folder / MANIFEST_NAME
    legacy_replay = legacy_v13 and manifest_path is None and not mpath.exists()
    rows = _audit_folder_presence(folder, f_proprietary, f_location, e_proprietary, e_location,
                                  filename_only=not legacy_replay)
    if legacy_replay:
        for row in rows:
            row["legacy_replay"] = True
        return rows  # Same v1.3 verdict, explicitly historical only.
    try:
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        return _manifest_error(rows, f"File {MANIFEST_NAME} is absent or unreadable ({type(exc).__name__}).")
    if not isinstance(manifest, dict):
        return _manifest_error(rows, "Manifest must be an object.")
    reviewer = manifest.get("reviewer")
    opp = manifest.get("opportunity_id")
    shape = manifest.get("playbook_shape")
    components = manifest.get("components")
    if (not isinstance(reviewer, str) or not reviewer.strip()
            or not isinstance(opp, str) or not opp.strip()
            or (expected_opp and expected_opp != "TBD" and opp != expected_opp)
            or manifest.get("scope_confirmed") is not True
            or shape not in ("combined", "separate", "per_product")
            or not isinstance(components, dict)
            or set(components) != {"b", "c", "e", "f"}):
        return _manifest_error(rows, "Reviewer, matching opportunity, confirmed scope, playbook shape, and b/c/e/f component maps are mandatory.")

    fmap = components["f"]
    if not isinstance(fmap, dict):
        return _manifest_error(rows, "Playbook component map is invalid.")
    if shape == "combined":
        required_f = {"combined"}
    elif shape == "separate":
        required_f = {"sales", "pricing"} if "pricing" in fmap else {"sales", "confirmation"}
    else:
        products = manifest.get("products")
        if (not isinstance(products, list) or not products
                or any(not isinstance(p, str) or not p.strip() or p != p.strip() for p in products)
                or len(set(products)) != len(products)):
            return _manifest_error(rows, "Per-product scope requires a nonempty unique list of applicable product identifiers.")
        required_f = {"product:" + p for p in products}
    if not required_f.issubset(fmap):
        return _manifest_error(rows, "Playbook map omits required slots: " + ", ".join(sorted(required_f - set(fmap))))

    owners = {}
    for r in rows:
        if r["code"] in ("a", "d") and r["file_name"]:
            key = r["file_name"].lower()
            if key in owners:
                return _manifest_error(rows, "One file cannot satisfy both CRM and approval categories.")
            owners[key] = r["code"]
    for code in ("b", "c", "e", "f"):
        mapping = components[code]
        if not isinstance(mapping, dict):
            return _manifest_error(rows, f"Component map ({code}) must be an object.")
        for slot, name in mapping.items():
            if not isinstance(slot, str) or not slot.strip():
                return _manifest_error(rows, f"Empty component slot in ({code}).")
            if code == "e" and slot == "discount_rules" and name is None:
                continue
            if not _safe_manifest_name(name):
                return _manifest_error(rows, f"Invalid exact filename for ({code}) {slot}.")
            key = name.lower()
            if key in owners and owners[key] != code:
                return _manifest_error(rows, f"One file cannot satisfy different artifact categories: {name}.")
            owners[key] = code
    native_fnames = [name.lower() for slot, name in fmap.items() if slot != "confirmation"]
    if shape in ("separate", "per_product") and len(native_fnames) != len(set(native_fnames)):
        return _manifest_error(rows, "Separate/per-product governing playbook slots must refer to distinct files.")

    for code in ("b", "c", "e", "f"):
        row = next(r for r in rows if r["code"] == code)
        mapping = components[code]
        spec = next(s for s in ARTIFACT_SPECS if s["code"] == code)
        required = required_f if code == "f" else REQUIRED_COMPONENTS[code]
        errors = []
        invalid = False
        withheld_e = False
        valid_files = {}
        evidence_names = []
        if not required.issubset(mapping):
            errors.append("Missing declared slots: " + ", ".join(sorted(required - set(mapping))))
        for slot, name in mapping.items():
            if code == "e" and slot == "discount_rules" and name is None:
                if e_proprietary and e_location.strip():
                    withheld_e = True
                    evidence_names.append("discount_rules: PROPRIETARY-HELD at " + e_location)
                else:
                    errors.append("discount_rules: withheld only with --e-proprietary and a named --e-location")
                continue
            p = folder / name
            try:
                if not p.is_file() or p.is_symlink():
                    errors.append(f"{slot}: missing file {name}")
                    continue
                if code == "f" and slot == "confirmation":
                    if "confirmed_none" not in name.lower() or not _confirmed_none_has_content(p):
                        errors.append(f"{slot}: missing/invalid designated CONFIRMED_NONE {name}")
                    else:
                        evidence_names.append(f"confirmation: {name} (SHA256 {sha256_file(p)[:16]})")
                    continue
                extensions = spec["preferred_ext"]
                if (p.suffix.lower() not in extensions or p.stat().st_size == 0
                        or "confirmed_none" in name.lower() or _manifest_marker_name(name)):
                    invalid = True
                    errors.append(f"{slot}: ineligible or empty primary file {name}")
                    continue
                digest = sha256_file(p)[:16]
                valid_files[name] = (p, digest)
                evidence_names.append(f"{slot}: {name} (SHA256 {digest})")
            except OSError:
                invalid = True
                errors.append(f"{slot}: unreadable file {name}")
        if code == "e" and e_proprietary and not withheld_e:
            errors.append("Proprietary policy flag requires a declared withheld discount_rules slot and named location.")
        if code == "f":
            # Manifest is an explicit reviewer designation, replacing filename heuristics.
            # A withholding marker never waives the need for actual governing evidence.
            previously_withheld = (f_proprietary or row["status"] == "PROPRIETARY-HELD"
                                   or any(_manifest_marker_name(p.name) for p in
                                          find_all_artifact_files(folder, "f", spec["patterns"], spec["preferred_ext"])))
            # A stale flag/marker cannot override a complete declared governing
            # inventory. Missing required slots still hard-stop even with a marker.
            if previously_withheld and not errors:
                evidence_names.append("Prior withholding flag/marker superseded by complete governing evidence.")
            previously_withheld = False
            if not valid_files:
                errors.append("No actual governing playbook filed.")
            row.pop("firewall_hold", None)
            if errors:
                row["firewall_hold"] = True
        else:
            previously_withheld = False

        items = list(valid_files.values())
        row.update({
            "status": ("PARTIAL" if invalid else "MISSING") if errors else
                      ("PROPRIETARY-HELD" if withheld_e or previously_withheld else "RECEIVED"),
            "file_name": "; ".join(valid_files),
            "ext": "; ".join(sorted({p.suffix.lower() for p, _ in items})),
            "size_bytes": sum(p.stat().st_size for p, _ in items),
            "modified_utc": datetime.fromtimestamp(max(p.stat().st_mtime for p, _ in items), tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC") if items else "",
            "sha256_short": "; ".join(digest for _, digest in items),
            "native_check": "NO" if errors else ("PROPRIETARY-HELD" if withheld_e or previously_withheld else "YES"),
            "audit_note": f"Reviewer-declared inventory ({reviewer}, {opp}); " + "; ".join(evidence_names),
        })
        if errors:
            row["manifest_hold"] = True
            row["audit_note"] += " MANIFEST HOLD: " + "; ".join(errors)
            if code == "f":
                row["audit_note"] += " FIREWALL HOLD: governing playbook inventory unresolved."
    return rows


def evaluate_verdict(results: list[dict]) -> tuple[str, str]:
    received = sum(1 for r in results if r["status"] == "RECEIVED")
    native = sum(1 for r in results if r["native_check"] == "YES")
    prop_held = sum(1 for r in results if r["status"] == "PROPRIETARY-HELD")
    sec_only = sum(1 for r in results if r["status"] == "SECONDARY-ONLY")
    core_ad_bad = sum(1 for r in results if r["code"] in ("a", "b", "c", "d") and r["status"] == "PARTIAL")

    if any(r.get("firewall_hold") for r in results):
        return "RED", "RED — HARD STOP (PRICING-BOOK FIREWALL UNRESOLVED)"
    if received == 6 and native == 6 and not any(r.get("manifest_hold") for r in results):
        return "GREEN", "GREEN — PROCEED TO STEP 2"
    if core_ad_bad > 0:
        return "RED", "RED — HARD STOP (NON-NATIVE / SCREENSHOT STANDING IN FOR CORE FILE a–d)"
    if any(r.get("manifest_hold") for r in results):
        if native >= 5:
            return "YELLOW", "YELLOW — CONDITIONAL HOLD (EXPECTED COMPONENT INVENTORY INCOMPLETE)"
        return "RED", "RED — HARD STOP (EXPECTED COMPONENT INVENTORY INCOMPLETE)"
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
    ws["A1"] = ("LEGACY v1.3 REPLAY — NOT PRODUCTION CLEARANCE" if any(r.get("legacy_replay") for r in results)
                else "RUNBOOK A — STEP 1 PRIMARY-SOURCE ARTIFACT INTAKE REGISTER (6 STANDALONE ITEMS)")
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
            '=IF(D22>0,"RED — HARD STOP (PRICING-BOOK FIREWALL UNRESOLVED)",'
            'IF(D20>0,"RED — HARD STOP (NON-NATIVE / SCREENSHOT STANDING IN FOR CORE FILE a–d)",'
            'IF(COUNTIF(J8:J13,"*MANIFEST HOLD*")>0,IF(D17>=5,"YELLOW — CONDITIONAL HOLD (EXPECTED COMPONENT INVENTORY INCOMPLETE)","RED — HARD STOP (EXPECTED COMPONENT INVENTORY INCOMPLETE)"),'
            'IF(AND(D16=6,D17=6),"GREEN — PROCEED TO STEP 2",'
            'IF(AND(D16=5,D17=5,D18=1),"YELLOW — CONDITIONAL PASS (PROPRIETARY-HELD GAP LOGGED — PROCEED)",'
            'IF(AND(D16=5,D17=5,D19=1),"YELLOW — CONDITIONAL HOLD (SECONDARY-ONLY SCREENSHOT — PULL PRINTOUT OR LOG GAP)",'
            'IF(AND(D16=5,D17=5),"YELLOW — CONDITIONAL HOLD (1 ITEM MISSING — NAMED GAP LOGGED)",'
            '"RED — HARD STOP (DO NOT DIAGNOSE ON HEARSAY)")))))))'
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
        ("6", "Loaded (f) governing playbook(s) and resolved pricing-book firewall; logged any proprietary gap without waiving firewall", "NO", ""),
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
    parser.add_argument("--f-proprietary", action="store_true", help="Log (f) proprietary-held gap; cannot waive mandatory pricing-book firewall")
    parser.add_argument("--f-location", default="", help="Optional site/wiki/system where (f) Pricing Playbook lives")
    parser.add_argument("--manifest", default="", help="Reviewer-declared inventory JSON (default: folder/step1_intake_manifest.json)")
    parser.add_argument("--legacy-v13", action="store_true", help="Replay v1.3 only for old folders without a manifest; NOT production clearance")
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
        manifest_path=Path(args.manifest) if args.manifest else None,
        expected_opp=args.opp,
        legacy_v13=args.legacy_v13,
    )
    received = sum(1 for r in results if r["status"] == "RECEIVED")
    native = sum(1 for r in results if r["native_check"] == "YES")
    verdict_code, verdict_text = evaluate_verdict(results)

    slug = re.sub(r"[^a-z0-9]+", "_", args.deal.lower()).strip("_") or "deal"
    legacy_suffix = "_legacy_v13" if any(r.get("legacy_replay") for r in results) else ""
    out_path = Path(args.out) if args.out else folder / f"{slug}{legacy_suffix}_step1_intake_register.xlsx"
    build_excel_register(out_path, args.deal, args.opp, args.ae, args.e_location, args.f_location, results)

    print(f"=== STEP 1 PRIMARY-SOURCE AUDIT (6 ITEMS) [Tool v1.4]: {args.deal} ({args.opp}) ===")
    if args.legacy_v13 and not args.manifest and not (folder / MANIFEST_NAME).exists():
        print("LEGACY v1.3 REPLAY — presence-only historical verdict; NOT production Step 2 clearance.")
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