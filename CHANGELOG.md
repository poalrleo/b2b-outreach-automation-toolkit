# Changelog

## 0.3.0 — 2026-12-21

- `lead_check.py`: report rows missing an email or country, invalid
  email syntax, and overdue or unparseable next-follow-up dates.
  Report only; exit 1 when problems are found. (issue #3)
- FAQ (`docs/faq.md`): day-to-day use, where data lives, and why
  there is no sender. (issue #3)

## 0.2.0 — 2026-12-18

- `csv_dedupe.py`: `--report` export listing removed duplicate rows with
  reasons, and email syntax validation (`--drop-invalid` to remove
  invalid rows; counted only by default). (issue #1)
- Reply-grading template: seven tiers (hot / warm / cold / auto-reply /
  wrong person / unsubscribe / bounce) with an evidence checklist.
- Sample follow-up template: six messages from sample confirmation to
  order conversion. (issue #2)
- Simplified Chinese README (README.zh-CN.md).

## 0.1.0 — 2026-12-14

- Initial public release: workflow documentation, follow-up templates,
  SEO checklist, and the CSV dedupe utility.
