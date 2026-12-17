# DayMark

**A big-button daily checklist for older adults and the people who care for them.**

DayMark turns a routine into large, simple buttons: medicines, meals, a walk, a call.
Tick them off as you go. Print a sheet for the fridge. Email a gentle weekly summary
to a family member. Everything stays on the computer — no account, no upload, no
telemetry.

- **Live site:** https://daymark-tau.vercel.app *(update after first deploy)*
- **Source code:** https://github.com/tawargateink-dev/daymark
- **License:** MIT for the core. Optional Pro key ($19 once) unlocks printouts and summaries.

---

## Who is this for?

- An older adult who wants a simple, reassuring routine without learning an app.
- A son, daughter, or carer who wants to help from a distance without tracking anyone.
- Anyone who prefers **big text, few clicks, and something printable** over a dashboard full of charts.

DayMark is **not** a medical device. Always follow a doctor's advice about medicines.

---

## What's free, and what's Pro?

### Free — forever

- Big-button daily checklist with morning / afternoon / evening groups
- Three ready-made starter lists (full day, morning only, evening only)
- Progress bar and a forgiving streak
- 30-day history
- CSV export
- PDF sheet **preview** (first three tasks)

### Pro — $19 once

- Full printable daily sheet (every task)
- Printable task cards to cut out and keep by the door
- Weekly summary email to a family member
- 12 months of updates

The free version never stops working. There is no subscription and no online
license check.

---

## Run it on your computer (beginner steps)

You need **Python 3.10 or newer**. If you don't have it, install it from
<https://www.python.org/downloads/> first.

### 1. Open a terminal in this folder

Double-click the folder, then right-click and choose "Open in terminal"
(or "New Terminal at Folder").

### 2. Install once

```bash
bash install.sh
```

This creates a private `venv` folder, installs Flask, and makes your starter checklist.

### 3. Start DayMark

```bash
bash start.sh
```

### 4. Open the page

In your browser go to **<http://127.0.0.1:7861>**.

You'll see a 1-minute setup: choose a name, pick a starter list, and choose text size.
Then tap the big buttons as the day goes on.

> **Tip:** bookmark that address. DayMark only runs while the terminal window is open.

---

## Using the app

| Page | What it does |
|---|---|
| **Today** | The big buttons. Tap to tick, tap again to undo. |
| **Setup** | Start over with a different ready-made list. |
| **Edit list** | Add tasks, change the words, move them up/down, choose "Extra large" text. |
| **History** | See the last 30 days and your current streak. |
| **Pro** | Paste a license key, set up the optional weekly email. |
| **↓ CSV** | Download your ticks as a spreadsheet file. |
| **↓ PDF** | Print today's sheet (free preview, full with Pro). |

A day that isn't finished yet does **not** break your streak — you have all day.

---

## Command line (optional)

Everything the web page does is also available in a terminal:

```bash
.venv/bin/python -m daymark init --preset full --name Mary
.venv/bin/python -m daymark list
.venv/bin/python -m daymark done 1          # or: daymark done "medicines"
.venv/bin/python -m daymark add "Water plants" --slot evening
.venv/bin/python -m daymark history
.venv/bin/python -m daymark export --out my-checklist.csv
.venv/bin/python -m daymark report --out today.pdf
.venv/bin/python -m daymark cards --out cards.pdf     # Pro
.venv/bin/python -m daymark remind                    # Pro: email summary
.venv/bin/python -m daymark license DM-PRO-...        # activate Pro
```

Run `.venv/bin/python -m daymark --help` for the full list.

---

## Where is my data?

In one file: **`~/.daymark/daymark.sqlite3`**.

To back it up, copy that file somewhere safe. To move to another computer, copy it
across and DayMark picks up where you left off. To reset, delete it and run `init` again.

You can change the location with an environment variable:

```bash
export DAYMARK_HOME="/path/to/where/I/want/my/data"
```

No data ever leaves your machine, except the optional weekly summary email that
you send yourself by pressing a button.

---

## Selling Pro (seller instructions)

### 1. Create the Gumroad product

1. Make a free account on **Gumroad** (works from Morocco — no Stripe needed; payouts arrive in MAD).
2. Add a product named **DayMark Pro**, price **$19 one-time**.
3. Copy the product URL into `buyPro` in `landing/config.js`.

### 2. Generate your own license keys

DayMark keys are made by our own `keygen` command. **Store-generated license keys
will not work.**

```bash
export DAYMARK_LICENSE_SECRET="a-long-random-secret-only-you-know"
.venv/bin/python -m daymark keygen --batch 25 --out daymark-keys.csv
```

Do NOT commit `daymark-keys.csv`, `.env`, or the secret. The pre-commit guard blocks them.

> **Important:** use the **same** `DAYMARK_LICENSE_SECRET` when generating keys and when
> the buyer runs the app. Keys made with a different secret will be rejected.

Import the CSV into Gumroad's license-key option, or email a key to each buyer manually.
Buyers paste the `DM-PRO-...` key into the **Pro** tab. There is no license server.

### 3. Manual payment fallback

`landing/order.html` is a ready-made page for people who can't pay by card. It shows
only the methods you fill in, and creates pre-filled email and WhatsApp messages so
buyers can send payment proof in one click.

Until `buyPro` is set, the site's **Get Pro** buttons lead to that page automatically —
no dead buttons. Once Gumroad is set, it becomes primary and the order page stays linked
from pricing and FAQ.

---

## Publish the website (free)

The site is static and lives in the `landing/` folder.

1. Edit **`landing/config.js`** — this is the **only** file you need to touch.
2. Push to GitHub: `git push origin main`
3. Deploy: `vercel --prod --yes`

Vercel reads `vercel.json` and publishes `landing/` automatically. Or run `bash publish.sh`
to do the GitHub and Vercel steps together.

To check the site locally before publishing:

```bash
cd landing && python3 -m http.server 8899
```

Then open <http://127.0.0.1:8899>.

---

## Tests

```bash
../.venv/bin/python -m unittest discover -s tests -q
```

49 tests cover the storage engine, licensing, PDF output, and the web app.

---

## Files you may edit

| File | Why |
|---|---|
| `landing/config.js` | Your payment links, support email, manual payment details. |
| `~/.daymark/daymark.sqlite3` | Your checklist data (not in git). |

Everything else is code. You don't need to change it.

## Files that must never be committed

`DAYMARK_LICENSE_SECRET`, `daymark-keys.csv`, any `.sqlite3` database, any `.csv`
export, `.env`, `.venv/`, and Vercel metadata. The pre-commit guard enforces this.
