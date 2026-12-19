# FAQ

## How is the toolkit used day to day?

A typical loop for a small export team:

1. New inquiries from marketplaces, email, and the website land in one
   queue (see `docs/workflow.md`).
2. Before working a merged lead list, run `scripts/csv_dedupe.py` so
   nobody is contacted twice, and `scripts/lead_check.py` to catch
   rows with a missing email or country and follow-ups that are
   already overdue.
3. Grade each inbound reply with `templates/reply-grading.md` before
   drafting anything.
4. Draft with the templates (`templates/first-touch-email.md`,
   `templates/follow-up-cadence.md`, `templates/sample-followup.md`).
   AI can prepare the draft; a person approves the exact text.
5. Send through your normal mailbox or platform account, log what was
   sent, and schedule the next follow-up date in the lead list.

## Where does the data live?

In your CRM and in local CSV files on your own machine — never in this
repository. The CSVs here (`examples/leads.csv`,
`templates/leads-template.csv`) are fictional or empty. Customer
lists, prices, and tokens do not belong in version control; that is
one of the project's core principles, not an afterthought.

The `lead_check.py` report follows the same rule: it identifies rows
by line number and company/contact and never prints email addresses,
so the report can be shared with the team as-is.

## Why is there no sender?

Deliberately. This is not a bulk-mailing or scraping tool: there is no
sender, no contact harvesting, and nothing that bypasses platform
rules or sending limits. Sending stays in the mailbox and platform
accounts your team already uses, under their rate limits, with a
human approving every message first. The toolkit covers the parts
around sending — list hygiene, grading, drafting, and follow-up
rhythm — where small teams actually lose track.

## What is the difference between csv_dedupe.py and lead_check.py?

`csv_dedupe.py` cleans a list: it removes duplicate rows (by email or
by domain) and can export what it removed, with reasons, for review.
`lead_check.py` only reports: missing or invalid emails, missing
countries, and overdue follow-ups. It changes nothing — you fix the
source list or the CRM, then run it again. Run the check first to see
what is wrong, dedupe when merging lists, and check again before a
follow-up round.

## Does "invalid email" mean the mailbox does not exist?

No. The check is syntax only (one `@`, no spaces, a dotted domain).
It catches typos before sending; it cannot prove a mailbox exists or
that mail will be delivered. Treat a bounce as new information: grade
it with the reply-grading template and stop following up that address.

## When is a follow-up "overdue"?

When `next_follow_up` is before today. Due today is not overdue, and
a blank date is not flagged — not every lead needs a scheduled
follow-up. Use `--today YYYY-MM-DD` to check the list as of a
different date, for example when planning next week's queue.

## Can I use my own column names?

Yes. Both scripts accept column options (`--email-column`, and for
`lead_check.py` also `--country-column` and `--follow-up-column`), so
an export from your CRM usually works without renaming fields. The
default schema is documented in `templates/lead-fields.md`.

## Is there a Chinese version?

The README is available in Simplified Chinese (`README.zh-CN.md`).
Templates and scripts are in English, since they are used for
international outreach; issues and pull requests in either language
are welcome.
