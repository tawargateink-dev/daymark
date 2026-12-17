# Gumroad product listing — DayMark Pro

Copy/paste ready. Replace the bracketed bits only if you want to.

## Product name

**DayMark Pro — big-button daily checklist (one-time)**

## Price

**$19 USD, one-time payment.** Not a subscription.

## Short description (the card on Gumroad)

A simple daily routine checklist with big buttons and printable sheets. Made for older adults and the people who care for them. No account, no app store, nothing uploaded.

## Long description (paste into the product page)

**A calmer day, one big button at a time.**

DayMark turns a daily routine into large, simple buttons: medicines, meals, a walk, a call. Tick them off as you go. A progress bar shows how far you've got, and a forgiving streak never breaks just because today isn't finished yet.

It runs on the computer — no account, no password, no upload, no tracking. After buying, you download the app and paste in the license key. That's it.

### What's included in Pro

- Full printable daily sheet — every task, not just a preview
- Printable task cards to cut out and keep by the door
- Weekly summary email to a family member (you press send; nothing is automatic)
- 12 months of updates

### What you need

- A computer with Python 3.10 or newer (Windows, Mac, or Linux)
- About two minutes to install, following the included README

### Important, please read

- DayMark is a simple routine reminder, **not a medical device**. Always follow your doctor's advice about medicines and care.
- This is a digital download. There is no physical item shipped.
- **14-day refund.** Email within 14 days if it isn't what you expected.

### Payment from Morocco

Card payments are handled by Gumroad, which supports Morocco and pays out in MAD to your bank. If card payment doesn't work for you, contact me and I'll arrange PayPal, bank transfer, Cash Plus, or USDT — same product, same price.

## Suggested files to attach

- `daymark.zip` — the whole project folder (without `.git`, `.venv`, and any database)
- `README.md` — included inside the ZIP

## License key setup

Gumroad's built-in license keys **will not work** with DayMark. You must generate your own keys:

```bash
export DAYMARK_LICENSE_SECRET="a-long-random-secret-only-you-know"
.venv/bin/python -m daymark keygen --batch 25 --out daymark-keys.csv
```

Then either:

1. Import `daymark-keys.csv` into Gumroad's license-key option, **or**
2. Email a `DM-PRO-...` key to each buyer by hand.

Use the **same** `DAYMARK_LICENSE_SECRET` every time. Keys made with another secret will be rejected. Never publish the secret or the CSV — the pre-commit guard blocks them.

## Buyer email template

Subject: Your DayMark Pro key

```text
Hi [name],

Thank you for buying DayMark Pro. Here is your license key:

DM-PRO-[....]

1. Unzip the file you downloaded and open a terminal in that folder.
2. Run: bash install.sh
3. Run: bash start.sh
4. Open http://127.0.0.1:7861 in your browser.
5. Go to the Pro tab, paste the key above, and press Save settings.

Full instructions are in the README inside the ZIP.

If anything doesn't work, just reply to this email — I'll help you.

Kind regards,
[your name]
```
