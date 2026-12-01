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

    def test_fictional_sample_never_counts_as_real(self):
        p = self.write("confirmed_none_example.eml", good_email() + b"\nFICTIONAL TEST FIXTURE")
        self.assertFalse(checker._confirmed_none_has_content(p))

    def test_bad_email_missing_date(self):
        msg = EmailMessage()
        msg["From"] = "Pricing Lead <lead@example.com>"
        msg.set_content("Pricing Lead confirms no separate pricing playbook exists.")
        self.assertFalse(checker._confirmed_none_has_content(self.write("confirmed_none.eml", msg.as_bytes())))

    def test_bad_email_wrong_subject_matter(self):
        msg = EmailMessage()
        msg["From"] = "Morgan Vale <morgan.vale@example.com>"
        msg["Date"] = "Mon, 30 Nov 2026 14:00:00 -0800"
        msg.set_content("I am the Pricing Lead. The pricing process is under review; no statement of absence has been made.")
        self.assertFalse(checker._confirmed_none_has_content(self.write("confirmed_none.eml", msg.as_bytes())))

    def test_arbitrary_binary_and_pdf_rejected(self):
        self.assertFalse(checker._confirmed_none_has_content(self.write("confirmed_none.pdf", b"%PDF-1.4 dummy")))
        self.assertFalse(checker._confirmed_none_has_content(self.write("confirmed_none.png", b"\x89PNG test")))

    def test_structured_text_requires_verification(self):
        good = ("From: Morgan Vale <morgan.vale@example.com>\n"
                "Date: 2026-11-30\nPricing Lead: Morgan Vale\n"
                "Statement: I confirm that no separate pricing playbook exists.\n"
                "Verified By: Intake Reviewer\nVerification Date: 2026-12-01\n")
        self.assertTrue(checker._confirmed_none_has_content(self.write("confirmed_none.txt", good)))
        self.assertFalse(checker._confirmed_none_has_content(
            self.write("confirmed_none.txt", good.replace("Verified By: Intake Reviewer\n", ""))))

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

    def test_sales_only_accepts_valid_confirmation(self):
        self.sample_folder()
        self.write("confirmed_none_approval.eml", good_email())
        rows = checker.audit_folder(self.path)
        verdict, _ = checker.evaluate_verdict(rows)
        self.assertEqual(verdict, "GREEN")
        self.assertEqual(len(rows), 6)
        self.assertFalse(any(r.get("firewall_hold") for r in rows))

    def test_fictional_evidence_does_not_bypass_firewall(self):
        self.sample_folder()
        self.write("confirmed_none_example.eml", good_email() + b"\nFICTIONAL TEST FIXTURE")
        verdict, _ = checker.evaluate_verdict(checker.audit_folder(self.path))
        self.assertEqual(verdict, "RED")

    def test_missing_core_cannot_pass_even_with_email(self):
        self.sample_folder()
        (self.path / "sample_a_crm_opportunity.csv").unlink()
        self.write("confirmed_none_approval.eml", good_email())
        verdict, _ = checker.evaluate_verdict(checker.audit_folder(self.path))
        self.assertNotEqual(verdict, "GREEN")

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
