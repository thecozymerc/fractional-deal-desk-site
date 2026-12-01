"""Regression checks for Runbook A Step 1 confirmation and intake firewall."""
import importlib.util
import tempfile
import unittest
from email.message import EmailMessage
from pathlib import Path
from openpyxl import Workbook, load_workbook

SCRIPT = Path(__file__).resolve().parents[1] / "runbook-a-tools" / "step1_tool_artifact_intake_checker.py"
spec = importlib.util.spec_from_file_location("step1_checker", SCRIPT)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


def good_email():
    msg = EmailMessage()
    msg["From"] = "Morgan Vale <morgan.vale@example.com>"
    msg["To"] = "Intake <intake@example.com>"
    msg["Date"] = "Mon, 30 Nov 2026 14:00:00 -0800"
    msg["Subject"] = "No separate pricing playbook"
    msg.set_content("I am Morgan Vale, Pricing Lead for ExampleCo. I confirm that no separate pricing playbook exists. Our combined playbook contains all relevant rules.")
    return msg.as_bytes()


class ConfirmationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)

    def write(self, name, payload):
        p = self.path / name
        p.write_bytes(payload.encode() if isinstance(payload, str) else payload)
        return p

    def test_valid_original_email(self):
        p = self.write("confirmed_none_approval.eml", good_email())
        self.assertTrue(checker._confirmed_none_has_content(p))

    def test_published_style_sample_is_valid_in_simulation(self):
        fixture = Path(__file__).resolve().parent / "fixtures" / "SAMPLE_CONFIRMED_NONE_ExampleCo_Pricing_Lead.eml"
        self.assertTrue(fixture.exists())
        self.assertTrue(checker._confirmed_none_has_content(fixture))
        self.sample_folder()
        (self.path / "sample_CONFIRMED_NONE_ExampleCo_Pricing_Lead.eml").write_bytes(fixture.read_bytes())
        rows = checker.audit_folder(self.path)
        verdict, _ = checker.evaluate_verdict(rows)
        self.assertEqual(verdict, "GREEN")
        self.assertEqual(len(rows), 6)

    def test_empty_and_whitespace(self):
        for data in ("", "  \n\t"):
            with self.subTest(data=data):
                self.assertFalse(checker._confirmed_none_has_content(self.write("confirmed_none.txt", data)))

    def test_fictional_email_counts_as_filed(self):
        p = self.write("confirmed_none_example.eml", good_email() + b"\nFICTIONAL TEST FIXTURE")
        self.assertTrue(checker._confirmed_none_has_content(p))

    def test_email_content_is_reviewers_responsibility(self):
        p = self.write("confirmed_none.eml", good_email())
        self.assertTrue(checker._confirmed_none_has_content(p))
        p = self.write("confirmed_none.eml", b"From: lead@example.com\n\nSee attached confirmation")
        self.assertTrue(checker._confirmed_none_has_content(p))

    def test_document_formats_and_empty_binary(self):
        for name, payload in (
            ("confirmed_none.pdf", b"%PDF-1.4 sample"),
            ("confirmed_none.png", b"\x89PNG sample"),
            ("confirmed_none.jpg", b"\xff\xd8 sample"),
            ("confirmed_none.docx", b"PK sample"),
            ("confirmed_none.txt", b"See Pricing Lead written confirmation."),
        ):
            with self.subTest(name=name):
                self.assertTrue(checker._confirmed_none_has_content(self.write(name, payload)))
                self.assertFalse(checker._confirmed_none_has_content(self.write(name, b"")))
        self.assertFalse(checker._confirmed_none_has_content(self.write("confirmed_none.exe", b"sample")))

    def sample_folder(self):
        self.write("sample_a_crm_opportunity.csv", "id,status\n1,open\n")
        wb = Workbook()
        wb.active["A1"] = "=2+2"
        wb.save(self.path / "sample_b_pricing_spreadsheet.xlsx")
        self.write("sample_c_redlined_contract.md", "Latest redline v3")
        self.write("sample_d_approval_thread.md", "Approval thread 2026-11-30")
        self.write("sample_e_price_book.md", "Price book and discount rules")
        self.write("sample_f_sales_playbook.md", "Sales deal playbook")
        return self.path

    def test_sales_only_is_red_without_confirmation(self):
        rows = checker.audit_folder(self.sample_folder())
        verdict, _ = checker.evaluate_verdict(rows)
        self.assertEqual(verdict, "RED")
        self.assertTrue(any(r.get("firewall_hold") for r in rows))

    def test_explicit_combined_sales_pricing_names_are_green(self):
        self.sample_folder()
        (self.path / "sample_f_sales_playbook.md").unlink()
        for name in ("deal_f_sales_pricing_playbook.md",
                     "deal_f_sales_and_pricing_playbook.md",
                     "deal_f_combined_sales_playbook.md"):
            with self.subTest(name=name):
                p = self.write(name, "Combined sales and restricted pricing rules")
                rows = checker.audit_folder(self.path)
                self.assertEqual(checker.evaluate_verdict(rows)[0], "GREEN")
                self.assertFalse(rows[-1].get("firewall_hold"))
                p.unlink()

    def test_sales_pricing_rules_only_is_not_combined(self):
        self.sample_folder()
        (self.path / "sample_f_sales_playbook.md").unlink()
        self.write("deal_f_sales_pricing_rules_playbook.md", "Sales-only rules")
        rows = checker.audit_folder(self.path)
        self.assertEqual(checker.evaluate_verdict(rows)[0], "RED")
        self.assertTrue(rows[-1].get("firewall_hold"))

    def test_sales_only_accepts_valid_confirmation(self):
        self.sample_folder()
        self.write("confirmed_none_approval.eml", good_email())
        rows = checker.audit_folder(self.path)
        verdict, _ = checker.evaluate_verdict(rows)
        self.assertEqual(verdict, "GREEN")
        self.assertEqual(len(rows), 6)
        self.assertFalse(any(r.get("firewall_hold") for r in rows))

    def test_filed_confirmation_formats_clear_only_firewall(self):
        self.sample_folder()
        for name, payload in (
            ("confirmed_none_example.eml", good_email() + b"\nFICTIONAL TEST FIXTURE"),
            ("deal_f_pricing_playbook_CONFIRMED_NONE.pdf", b"%PDF-1.4 sample"),
            ("deal_f_pricing_playbook_CONFIRMED_NONE.png", b"\x89PNG sample"),
            ("deal_f_pricing_playbook_CONFIRMED_NONE.txt", b"Written confirmation"),
        ):
            with self.subTest(name=name):
                p = self.write(name, payload)
                rows = checker.audit_folder(self.path)
                self.assertEqual(checker.evaluate_verdict(rows)[0], "GREEN")
                self.assertIn("sample_f_sales_playbook.md", rows[-1]["file_name"])
                p.unlink()

    def test_confirmation_is_not_a_playbook(self):
        self.sample_folder()
        (self.path / "sample_f_sales_playbook.md").unlink()
        self.write("deal_f_pricing_playbook_CONFIRMED_NONE.pdf", b"%PDF-1.4 sample")
        rows = checker.audit_folder(self.path)
        self.assertEqual(checker.evaluate_verdict(rows)[0], "RED")
        self.assertTrue(rows[-1].get("firewall_hold"))

    def test_missing_core_cannot_pass_even_with_email(self):
        self.sample_folder()
        (self.path / "sample_a_crm_opportunity.csv").unlink()
        self.write("confirmed_none_approval.eml", good_email())
        verdict, _ = checker.evaluate_verdict(checker.audit_folder(self.path))
        self.assertNotEqual(verdict, "GREEN")

    def test_sales_only_with_proprietary_flag_is_red(self):
        rows = checker.audit_folder(self.sample_folder(), f_proprietary=True)
        self.assertEqual(checker.evaluate_verdict(rows)[0], "RED")
        self.assertTrue(rows[-1].get("firewall_hold"))
        self.assertIn("FIREWALL HOLD", rows[-1]["audit_note"])

    def test_sales_only_with_proprietary_marker_is_red(self):
        self.sample_folder()
        self.write("sample_f_pricing_playbook_PROPRIETARY_HELD.txt", "Withheld")
        rows = checker.audit_folder(self.path)
        self.assertEqual(checker.evaluate_verdict(rows)[0], "RED")
        self.assertTrue(rows[-1].get("firewall_hold"))

    def test_proprietary_flag_and_blank_confirmation_is_red(self):
        self.sample_folder()
        self.write("confirmed_none.txt", "  ")
        rows = checker.audit_folder(self.path, f_proprietary=True)
        self.assertEqual(checker.evaluate_verdict(rows)[0], "RED")

    def test_confirmation_and_native_book_with_proprietary_flag_is_yellow(self):
        self.sample_folder()
        self.write("confirmed_none_approval.eml", good_email())
        rows = checker.audit_folder(self.path, f_proprietary=True)
        self.assertEqual(checker.evaluate_verdict(rows)[0], "YELLOW")
        self.assertFalse(rows[-1].get("firewall_hold"))

    def test_policy_only_proprietary_gap_can_be_yellow(self):
        self.sample_folder()
        self.write("sample_f_restricted_pricing_playbook.md", "Restricted book")
        rows = checker.audit_folder(self.path, e_proprietary=True)
        self.assertEqual(checker.evaluate_verdict(rows)[0], "YELLOW")
        self.assertFalse(rows[-1].get("firewall_hold"))

    def test_excel_proprietary_firewall_is_recorded(self):
        rows = checker.audit_folder(self.sample_folder(), f_proprietary=True)
        path = self.path / "register.xlsx"
        checker.build_excel_register(path, "Test Deal", "OPP-1", "Test AE", "", "", rows)
        wb = load_workbook(path)
        ws = wb["Primary_Source_Gate"]
        self.assertIn("FIREWALL HOLD", ws["J13"].value)
        self.assertIn("D22>0", ws["D23"].value)

    def test_excel_register_has_live_firewall_branch(self):
        rows = checker.audit_folder(self.sample_folder())
        path = self.path / "register.xlsx"
        checker.build_excel_register(path, "Test Deal", "OPP-1", "Test AE", "", "", rows)
        wb = load_workbook(path)
        ws = wb["Primary_Source_Gate"]
        self.assertIn("D22>0", ws["D23"].value)
        self.assertIn("RED", ws["D23"].value)
        self.assertEqual(ws["D22"].value, '=COUNTIF(J8:J13,"*FIREWALL HOLD*")')


if __name__ == "__main__":
    unittest.main()
