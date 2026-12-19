"""Tests for scripts/lead_check.py. Run: python3 -m unittest discover tests"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "lead_check.py"
HEADER = "company,contact,email,country,next_follow_up\n"


def run(csv_text, *extra):
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "leads.csv"
        src.write_text(csv_text, encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(src),
             "--today", "2026-12-21", *extra],
            capture_output=True, text=True)


class LeadCheck(unittest.TestCase):
    def test_clean_list_exits_zero(self):
        proc = run(HEADER + "Acme,Alice,alice@acme.example,US,2026-12-22\n")
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, "")
        self.assertIn("problem_rows=0", proc.stderr)

    def test_missing_email_and_country_reported(self):
        proc = run(HEADER + "NoMail,Dan,,GB,2026-12-23\n"
                            "NoCountry,Eve,eve@x.example,,2026-12-23\n")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("line 2 (NoMail / Dan): missing_email", proc.stdout)
        self.assertIn("line 3 (NoCountry / Eve): missing_country",
                      proc.stdout)
        self.assertIn("missing_email=1", proc.stderr)
        self.assertIn("missing_country=1", proc.stderr)

    def test_invalid_email_reported_without_printing_it(self):
        proc = run(HEADER + "Acme,Alice,not-an-email,US,2026-12-22\n")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("invalid_email", proc.stdout)
        self.assertNotIn("not-an-email", proc.stdout)

    def test_overdue_only_when_before_today(self):
        proc = run(HEADER + "Old,A,a@x.example,US,2026-12-20\n"
                            "DueToday,B,b@x.example,US,2026-12-21\n"
                            "Future,C,c@x.example,US,2026-12-22\n"
                            "Blank,D,d@x.example,US,\n")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("line 2 (Old / A): overdue_follow_up", proc.stdout)
        self.assertNotIn("DueToday", proc.stdout)
        self.assertNotIn("Future", proc.stdout)
        self.assertNotIn("Blank", proc.stdout)
        self.assertIn("overdue_follow_up=1", proc.stderr)

    def test_invalid_follow_up_date_reported(self):
        proc = run(HEADER + "Acme,Alice,alice@acme.example,US,21/12/2026\n")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("invalid_follow_up_date", proc.stdout)

    def test_multiple_problems_on_one_row(self):
        proc = run(HEADER + "Acme,Alice,,,2026-12-01\n")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("missing_email, missing_country, overdue_follow_up",
                      proc.stdout)
        self.assertIn("problem_rows=1", proc.stderr)

    def test_missing_column_exits_two(self):
        proc = run("email,country\na@x.example,US\n")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("next_follow_up", proc.stderr)

    def test_bad_today_exits_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "leads.csv"
            src.write_text(HEADER, encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), str(src),
                 "--today", "tomorrow"],
                capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
