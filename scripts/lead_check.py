#!/usr/bin/env python3
"""Report health problems in a lead CSV before anyone works the list.

Usage:
    python3 lead_check.py leads.csv
    python3 lead_check.py leads.csv --today 2026-12-21

Checks each row for:
- a missing or syntactically invalid email address,
- a missing country,
- a next-follow-up date that has passed (due today is not overdue),
- a next-follow-up value that is not a YYYY-MM-DD date.

A blank next-follow-up date is not flagged: not every lead needs one.
The report identifies rows by line number and company/contact only;
email addresses are never printed, so the report is safe to share
with the team. Nothing is modified — fix the source list (or your
CRM) and run the check again.

Exit codes: 0 = no problems, 1 = problems found, 2 = the CSV is
missing a required column or --today is not a valid date.
"""
import argparse
import csv
import re
import sys
from datetime import date

# Same conservative syntax check as csv_dedupe.py: one @, no spaces, a
# dotted domain. It catches typos; it does not prove a mailbox exists.
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def check_row(row, today, email_column, country_column, follow_up_column):
    """Return the list of problem codes for one CSV row."""
    problems = []
    email = (row.get(email_column) or "").strip()
    if not email:
        problems.append("missing_email")
    elif not EMAIL_RE.match(email):
        problems.append("invalid_email")
    if not (row.get(country_column) or "").strip():
        problems.append("missing_country")
    follow_up = (row.get(follow_up_column) or "").strip()
    if follow_up:
        try:
            due = date.fromisoformat(follow_up)
        except ValueError:
            problems.append("invalid_follow_up_date")
        else:
            if due < today:
                problems.append("overdue_follow_up")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="input CSV file")
    parser.add_argument("--today",
                        help="reference date YYYY-MM-DD (default: today); "
                             "follow-ups before this date are overdue")
    parser.add_argument("--email-column", default="email")
    parser.add_argument("--country-column", default="country")
    parser.add_argument("--follow-up-column", default="next_follow_up")
    args = parser.parse_args()

    if args.today:
        try:
            today = date.fromisoformat(args.today)
        except ValueError:
            print(f"--today '{args.today}' is not a YYYY-MM-DD date",
                  file=sys.stderr)
            return 2
    else:
        today = date.today()

    with open(args.input, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        required = [args.email_column, args.country_column,
                    args.follow_up_column]
        missing = [c for c in required
                   if reader.fieldnames is None or c not in reader.fieldnames]
        if missing:
            print(f"column(s) not found: {', '.join(missing)}",
                  file=sys.stderr)
            return 2
        rows = list(reader)

    counts = {"missing_email": 0, "invalid_email": 0, "missing_country": 0,
              "overdue_follow_up": 0, "invalid_follow_up_date": 0}
    problem_rows = 0
    for index, row in enumerate(rows):
        problems = check_row(row, today, args.email_column,
                             args.country_column, args.follow_up_column)
        if not problems:
            continue
        problem_rows += 1
        for problem in problems:
            counts[problem] += 1
        # Line number in the file: header is line 1, first row is line 2.
        label = " / ".join(part for part in
                           ((row.get("company") or "").strip(),
                            (row.get("contact") or "").strip()) if part)
        print(f"line {index + 2}" + (f" ({label})" if label else "")
              + f": {', '.join(problems)}")

    print(f"total={len(rows)} problem_rows={problem_rows} "
          f"missing_email={counts['missing_email']} "
          f"invalid_email={counts['invalid_email']} "
          f"missing_country={counts['missing_country']} "
          f"overdue_follow_up={counts['overdue_follow_up']} "
          f"invalid_follow_up_date={counts['invalid_follow_up_date']}",
          file=sys.stderr)
    return 1 if problem_rows else 0


if __name__ == "__main__":
    raise SystemExit(main())
