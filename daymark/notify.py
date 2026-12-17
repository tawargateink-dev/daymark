from __future__ import annotations

import smtplib
from email.message import EmailMessage

from .licensing import is_pro
from .store import Database


def summary_text(db: Database, days: int = 7) -> str:
    history = db.history(days)
    total_done = sum(item["done"] for item in history)
    full_days = sum(1 for item in history if item["full"])
    lines = [
        "DayMark weekly summary",
        "",
        f"Tasks completed: {total_done}",
        f"Fully completed days: {full_days} of {days}",
        f"Current streak: {db.streak()} day(s)",
        "",
        "Last 7 days:",
    ]
    for item in history[-7:]:
        mark = "OK" if item["full"] else "-"
        lines.append(f"  {item['day']}  {item['done']}/{item['total']}  {mark}")
    lines.append("")
    lines.append("Everything stays on the computer. Nothing was uploaded.")
    return "\n".join(lines)


def send_summary(db: Database, days: int = 7) -> tuple[bool, str]:
    if not is_pro(db):
        return False, "Pro is needed to send email summaries."
    target = db.get_setting("summary_email", "").strip()
    host = db.get_setting("smtp_host", "").strip()
    if not target or not host:
        return False, "Add a recipient email and SMTP host on the Pro page first."
    try:
        port = int(db.get_setting("smtp_port", "587") or 587)
        user = db.get_setting("smtp_user", "").strip()
        password = db.get_setting("smtp_password", "").strip()
        sender = db.get_setting("smtp_from", "").strip() or user or "daymark@localhost"
        mail = EmailMessage()
        mail["Subject"] = "DayMark weekly summary"
        mail["From"] = sender
        mail["To"] = target
        mail.set_content(summary_text(db, days))
        with smtplib.SMTP(host, port, timeout=10) as server:
            server.starttls()
            if user:
                server.login(user, password)
            server.send_message(mail)
        return True, "Summary email sent."
    except Exception as exc:
        return False, f"Could not send email: {exc}"
