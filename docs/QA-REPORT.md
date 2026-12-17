# QA report — DayMark 0.1.0

Date: 2026-12-17

We tested DayMark as five different people would use it. All checks below passed.

## Client 1 — "Mary", an older adult using only the browser

- Opened the dashboard for the first time and saw the friendly setup banner.
- Chose the full starter list, entered her name, picked **Extra large** text.
- Saw 10 tasks grouped by time of day and the greeting "Hello Mary".
- Tapped a big button; the progress bar moved from 0/10 to 1/10.
- Tapped the same button again; it went back to 0/10 (undo works).
- Opened History and saw the streak and the last 30 days.
- Verdict: no password, no menus to learn, text large enough to read.

## Client 2 — "Karim", a carer editing the list remotely

- Added a new task "Water the plants" in the evening slot.
- Edited a task's wording, moved it up and down, and hid one with the "show" checkbox.
- Changed text size and saved his name.
- Tried the reset without ticking confirmation — nothing changed.
- Ticked confirmation and reset — the 10-task starter list came back.
- Verdict: list edits persist and are safe by default.

## Client 3 — "Sofia", who wants paper copies

- Downloaded the CSV and confirmed the header and task names were present.
- Opened the free PDF preview and confirmed it says "FREE PREVIEW" and shows only three tasks.
- After activating Pro, the full PDF says "PRO SHEET" and includes every task.
- Downloaded the printable task cards and confirmed a valid PDF with four cards per page.
- Verdict: the free/preview boundary is clear and honest.

## Client 4 — "Youssef", who bought a Pro key

- Entered a random key — the page showed a rejection and **no false success**.
- Entered a key generated with a different secret — rejected with a hint about `DAYMARK_LICENSE_SECRET`.
- Entered a valid `DM-PRO-...` key — Pro unlocked immediately.
- Re-entered a bad key — the previous good key was cleared, so no false Pro state remained.
- Verdict: licensing is local, clear, and fails safely.

## Client 5 — "Nadia", in Morocco, no credit card

- Opened the landing page with no payment links set — every "Get Pro" button led to the manual order page, no dead links.
- On the order page, all unconfigured payment methods were hidden and a seller note appeared instead of an empty page.
- Filled test values for Gumroad, PayPal, bank, Cash Plus, USDT, email, and WhatsApp.
- Confirmed all five methods appeared, copy buttons filled in the details, and the email/WhatsApp proof links were built correctly with the $19 amount.
- Restored placeholders and confirmed the clean fallback returned.
- Verdict: the site is ready to sell once real details are added to `landing/config.js`.

## Automated suite

```bash
../.venv/bin/python -m unittest discover -s tests -q
Ran 49 tests in ~4s — OK
```

Coverage: storage engine (toggles, days, streak, history, export, settings, reset),
licensing (valid, tampered, expired, wrong secret, bad-key clearing), PDF output
(valid header, free vs Pro, cards), and the web app (all pages, setup, settings,
Pro key handling, summary-settings persistence, CSV/PDF routes, bad-date fallback).

## Security / privacy checks

- No telemetry, no analytics, no external calls except the optional user-triggered summary email.
- Pre-commit guard blocks `DAYMARK_LICENSE_SECRET`, `daymark-keys.csv`, databases, CSVs, `.env`, `.venv`, and `DM-PRO-...` keys.
- No real keys, secrets, databases, or exports are present in the repository.
