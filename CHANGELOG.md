# Changelog

All notable changes to DayMark are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-17

First public release — a sellable, local-first daily checklist.

### Core (local-first engine)

- SQLite store with tasks, per-day checks, and settings in one file under `~/.daymark`
- Tasks grouped into morning / afternoon / evening / anytime
- Ready-made starter lists: full day, morning only, evening only, or empty
- Forgiving streak: a day still in progress never breaks it
- 30-day history with progress counts and full-day flags
- CSV export of every tick
- Dependency-free PDF writer: daily sheet and printable task cards

### Web dashboard

- Big-button, large-text interface designed for older adults (three text sizes)
- 1-minute setup wizard; edit list, move tasks, and hide tasks
- History page with streak and full-day counts
- Pro tab: license key entry and optional weekly summary email settings
- Free PDF sheet preview; full sheet and cards gated behind Pro
- No account, no upload, no telemetry

### CLI

- `init`, `add`, `list`, `today`, `done`, `history`, `export`, `report`, `cards`, `license`, `keygen`, `remind`, `serve`

### Pro licensing

- Own HMAC `DM-PRO-...` keys generated with `daymark keygen`
- No license server, no online activation; keys checked locally
- Clear error hint pointing to `DAYMARK_LICENSE_SECRET` when keys don't match

### Publishing

- Static landing site in `landing/`, Vercel-ready via `vercel.json`
- `landing/config.js` is the only file a seller edits
- Gumroad primary payment plus manual fallback page (`order.html`) for Morocco / no-card buyers
- Pre-commit secret guard blocking keys, secrets, databases, and CSV exports

### Tests

- 49 tests across storage, licensing, PDF output, and the web app
