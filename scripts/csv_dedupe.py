#!/usr/bin/env python3
"""Deduplicate a lead CSV by email address or email domain.

Usage:
    python3 csv_dedupe.py leads.csv --dry-run
    python3 csv_dedupe.py leads.csv --out leads_clean.csv
    python3 csv_dedupe.py leads.csv --by domain --out leads_one_per_company.csv
    python3 csv_dedupe.py leads.csv --report removed.csv
    python3 csv_dedupe.py leads.csv --drop-invalid --out leads_clean.csv

By default keeps the first row for each email address (case-insensitive).
With --by domain it keeps only the first row per email domain, which is
useful when you want at most one contact per company. Rows without a
usable email address are always kept unless --drop-invalid is given.

--report writes every removed row to a CSV with two extra columns,
``_removed_reason`` (duplicate / invalid_email) and ``_dedupe_key``,
so a human can review exactly what was dropped before sending.
Syntactically invalid addresses are always counted (``invalid=`` in the
summary) even when they are kept.
"""
import argparse
import csv
import re
import sys

# Deliberately conservative syntax check: one @, no spaces, a dotted domain.
# This catches typos before sending; it does not prove a mailbox exists.
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_RE.match(email))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="input CSV file")
    parser.add_argument("--email-column", default="email")
    parser.add_argument("--by", choices=["email", "domain"], default="email",
                        help="deduplicate by full email address (default) "
                             "or by email domain")
    parser.add_argument("--out", help="output CSV (default: stdout)")
    parser.add_argument("--report",
                        help="write removed rows (duplicates and, with "
                             "--drop-invalid, invalid addresses) to this CSV")
    parser.add_argument("--drop-invalid", action="store_true",
                        help="drop rows whose email is blank or syntactically "
                             "invalid (default: keep them, count only)")
    parser.add_argument("--dry-run", action="store_true",
                        help="only report counts, write nothing")
    args = parser.parse_args()

    with open(args.input, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None or args.email_column not in reader.fieldnames:
            print(f"column '{args.email_column}' not found", file=sys.stderr)
            return 1
        rows = list(reader)
        fieldnames = reader.fieldnames

    seen = set()
    kept = []
    removed = []  # (row, reason, key)
    duplicates = 0
    invalid = 0
    for row in rows:
        email = (row.get(args.email_column) or "").strip().lower()
        if not is_valid_email(email):
            invalid += 1
            if args.drop_invalid:
                removed.append((row, "invalid_email", email))
                continue
            kept.append(row)
            continue
        key = email.rsplit("@", 1)[-1] if args.by == "domain" else email
        if key in seen:
            duplicates += 1
            removed.append((row, "duplicate", key))
            continue
        seen.add(key)
        kept.append(row)

    print(f"total={len(rows)} kept={len(kept)} duplicates={duplicates} "
          f"invalid={invalid}", file=sys.stderr)
    if args.dry_run:
        return 0

    if args.report:
        with open(args.report, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f, fieldnames=[*fieldnames, "_removed_reason", "_dedupe_key"])
            writer.writeheader()
            for row, reason, key in removed:
                writer.writerow({**row, "_removed_reason": reason,
                                 "_dedupe_key": key})

    out = open(args.out, "w", newline="", encoding="utf-8") if args.out else sys.stdout
    try:
        writer = csv.DictWriter(out, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(kept)
    finally:
        if args.out:
            out.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
