from __future__ import annotations

import argparse
import csv
from datetime import date, timedelta
from pathlib import Path

from . import __version__, config
from .licensing import PREFIX, generate_key, is_pro, set_key, verify_key
from .notify import send_summary
from .presets import PRESETS
from .reports import build_cards_pdf, build_report_pdf
from .store import Database, SLOTS
from .web import create_app


def _db() -> Database:
    db = Database(config.db_path())
    db.initialize()
    return db


def cmd_init(args: argparse.Namespace) -> None:
    db = _db()
    if db.tasks(active_only=False) and not args.force:
        print("Checklist already exists. Use --force to replace it.")
        return
    db.reset_all()
    for name, slot, note in PRESETS[args.preset]:
        db.add_task(name, slot, note)
    db.set_setting("setup_done", "1")
    db.set_setting("owner_name", args.name)
    db.set_setting("font_size", args.font)
    print(f"Ready. {len(db.tasks())} tasks. Database: {config.db_path()}")


def cmd_add(args: argparse.Namespace) -> None:
    db = _db()
    task_id = db.add_task(args.name, args.slot, args.note or "")
    print(f"Added task #{task_id}: {args.name}")


def cmd_list(args: argparse.Namespace) -> None:
    db = _db()
    checked = db.checked(date.today().isoformat())
    tasks = db.tasks()
    if not tasks:
        print("No tasks yet. Run: daymark init --preset full")
        return
    for task in tasks:
        mark = "x" if task["id"] in checked else " "
        print(f"[{mark}] {task['id']:>2}  {task['slot']:<9} {task['name']}")
    print(f"\n{len(checked)} of {len(tasks)} done today.")


def _find_task(db: Database, value: str) -> int | None:
    tasks = db.tasks()
    if value.isdigit():
        ident = int(value)
        return ident if any(t["id"] == ident for t in tasks) else None
    needle = value.lower()
    for task in tasks:
        if needle in task["name"].lower():
            return int(task["id"])
    return None


def cmd_done(args: argparse.Namespace) -> None:
    db = _db()
    day = args.day or date.today().isoformat()
    if args.all:
        for task in db.tasks():
            db.set_done(int(task["id"]), day, True)
        print(f"Marked every task done for {day}.")
        return
    ident = _find_task(db, args.task)
    if ident is None:
        print("Task not found. Run 'daymark list' to see the numbers.")
        return
    done = db.toggle(ident, day)
    print(f"{'Done' if done else 'Undone'}: {day}")


def cmd_today(args: argparse.Namespace) -> None:
    cmd_list(args)


def cmd_history(args: argparse.Namespace) -> None:
    db = _db()
    for item in db.history(args.days)[-14:]:
        bar = "#" * item["done"] + "." * max(0, item["total"] - item["done"])
        print(f"{item['day']}  [{bar:<12}] {item['done']}/{item['total']}")
    print(f"Current streak: {db.streak()} day(s)")


def cmd_export(args: argparse.Namespace) -> None:
    db = _db()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["day", "name", "slot", "done_at"])
        writer.writeheader()
        writer.writerows(db.export_rows())
    print(f"Wrote {out}")


def cmd_report(args: argparse.Namespace) -> None:
    db = _db()
    tasks = db.tasks()
    day = args.day or date.today().isoformat()
    full = is_pro(db) and not args.preview
    pdf = build_report_pdf(
        tasks, db.checked(day), db.history(7), db.streak(), full=full, day=day
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(pdf)
    print(f"Wrote {'full' if full else 'free preview'} report to {out}")


def cmd_cards(args: argparse.Namespace) -> None:
    db = _db()
    if not is_pro(db):
        print("Printable task cards are a Pro feature. Run: daymark license KEY")
        return
    out = Path(args.out)
    out.write_bytes(build_cards_pdf(db.tasks()))
    print(f"Wrote printable cards to {out}")


def cmd_license(args: argparse.Namespace) -> None:
    db = _db()
    if not args.key:
        ok, _ = verify_key(db.get_setting("license_key", ""))
        print(f"Status: {'PRO' if ok else 'FREE'}")
        return
    ok, message = set_key(db, args.key)
    print(("Pro unlocked. " if ok else "") + message)


def cmd_keygen(args: argparse.Namespace) -> None:
    keys = [
        (generate_key(args.email or "demo", args.expires), args.email or "demo", args.expires)
        for _ in range(args.batch)
    ]
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["key", "id", "expires"])
            writer.writerows(keys)
        print(f"Wrote {len(keys)} keys to {out}")
    else:
        for key, _, _ in keys:
            print(key)
    print(f"Key prefix is {PREFIX}. Keep DAYMARK_LICENSE_SECRET private.")


def cmd_remind(args: argparse.Namespace) -> None:
    ok, message = send_summary(_db(), args.days)
    print(("Sent. " if ok else "") + message)


def cmd_serve(args: argparse.Namespace) -> None:
    app = create_app()
    print(f"DayMark running at http://127.0.0.1:{args.port}")
    app.run(host="127.0.0.1", port=args.port, debug=False)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="daymark", description="Big-button daily checklist")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="create the database and starter tasks")
    p.add_argument("--preset", choices=sorted(PRESETS), default="full")
    p.add_argument("--name", default="")
    p.add_argument("--font", choices=["normal", "large", "xlarge"], default="large")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("add", help="add a task")
    p.add_argument("name")
    p.add_argument("--slot", choices=SLOTS, default="anytime")
    p.add_argument("--note", default="")
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("list", help="list tasks with today's ticks")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("done", help="tick or untick a task")
    p.add_argument("task", nargs="?", default="")
    p.add_argument("--day", default="")
    p.add_argument("--all", action="store_true")
    p.set_defaults(func=cmd_done)

    p = sub.add_parser("today", help="show today's checklist")
    p.set_defaults(func=cmd_today)

    p = sub.add_parser("history", help="show completed days")
    p.add_argument("--days", type=int, default=14)
    p.set_defaults(func=cmd_history)

    p = sub.add_parser("export", help="export ticks to CSV")
    p.add_argument("--out", default="daymark-export.csv")
    p.set_defaults(func=cmd_export)

    p = sub.add_parser("report", help="printable daily sheet (PDF)")
    p.add_argument("--out", default="daymark-report.pdf")
    p.add_argument("--day", default="")
    p.add_argument("--preview", action="store_true", help="force the free preview")
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("cards", help="Pro: printable task cards (PDF)")
    p.add_argument("--out", default="daymark-cards.pdf")
    p.set_defaults(func=cmd_cards)

    p = sub.add_parser("license", help="view status or activate a Pro key")
    p.add_argument("key", nargs="?", default="")
    p.set_defaults(func=cmd_license)

    p = sub.add_parser("keygen", help="seller-only: generate Pro keys")
    p.add_argument("--email", default="")
    p.add_argument("--expires", default="")
    p.add_argument("--batch", type=int, default=1)
    p.add_argument("--out", default="")
    p.set_defaults(func=cmd_keygen)

    p = sub.add_parser("remind", help="Pro: email a weekly summary")
    p.add_argument("--days", type=int, default=7)
    p.set_defaults(func=cmd_remind)

    p = sub.add_parser("serve", help="launch the big-button dashboard")
    p.add_argument("--port", type=int, default=7861)
    p.set_defaults(func=cmd_serve)

    return parser


def main() -> None:
    args = build_parser().parse_args()
    args.func(args)
