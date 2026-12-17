from __future__ import annotations

import csv
import io
import os
from datetime import date, datetime
from pathlib import Path

from flask import Flask, Response, flash, redirect, render_template, request, url_for

from . import __version__, config
from .licensing import is_pro, set_key
from .notify import send_summary
from .reports import build_cards_pdf, build_report_pdf
from .presets import PRESETS
from .store import Database, SLOTS

PAGE = Path(__file__).parent


def create_app(db_path: str | Path | None = None) -> Flask:
    app = Flask(
        __name__,
        template_folder=str(PAGE / "templates"),
        static_folder=str(PAGE / "static"),
    )
    app.secret_key = os.environ.get("DAYMARK_SECRET", "local-daymark-key")
    db = Database(db_path or config.db_path())
    db.initialize()

    def setup_done() -> bool:
        return db.get_setting("setup_done", "0") == "1"

    def chosen_day() -> str:
        raw = request.args.get("day", "")
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date().isoformat() if raw else date.today().isoformat()
        except ValueError:
            return date.today().isoformat()

    def day_args() -> str:
        day = chosen_day()
        return f"?day={day}" if day != date.today().isoformat() else ""

    @app.context_processor
    def common() -> dict:
        return {
            "version": __version__,
            "setup_done": setup_done(),
            "pro": is_pro(db),
            "font_size": db.get_setting("font_size", "large"),
            "owner": db.get_setting("owner_name", ""),
        }

    @app.route("/")
    def index():
        day = chosen_day()
        tasks = db.tasks()
        checked = db.checked(day)
        for task in tasks:
            task["done"] = task["id"] in checked
        by_slot = {
            slot: [t for t in tasks if t["slot"] == slot]
            for slot in SLOTS
        }
        return render_template(
            "dashboard.html",
            day=day,
            tasks=tasks,
            by_slot=by_slot,
            done_count=len(checked),
            total=len(tasks),
            streak=db.streak(),
            history=db.history(7),
            query=day_args(),
        )

    @app.post("/toggle/<int:task_id>")
    def toggle(task_id: int):
        done = db.toggle(task_id, chosen_day())
        return redirect(url_for("index") + day_args())

    @app.route("/setup", methods=["GET", "POST"])
    def setup():
        if request.method == "POST":
            name = (request.form.get("name") or "").strip()
            preset = request.form.get("preset", "full")
            font = request.form.get("font_size", "large")
            if preset not in PRESETS:
                flash("Choose one of the ready-made lists.", "error")
                return redirect(url_for("setup"))
            if font not in {"normal", "large", "xlarge"}:
                font = "large"
            if preset != "keep":
                db.reset_all()
                for task_name, slot, note in PRESETS[preset]:
                    db.add_task(task_name, slot, note)
            db.set_setting("owner_name", name)
            db.set_setting("font_size", font)
            db.set_setting("setup_done", "1")
            count = len(db.tasks())
            flash(f"All set — {count} tasks ready. Tap a big button to tick it off.", "success")
            return redirect(url_for("index"))
        return render_template("setup.html", presets=PRESETS)

    @app.route("/settings", methods=["GET", "POST"])
    def settings():
        if request.method == "POST":
            action = request.form.get("action", "")
            if action == "add":
                try:
                    task_id = db.add_task(
                        request.form.get("name", ""),
                        request.form.get("slot", "anytime"),
                        request.form.get("note", ""),
                    )
                    flash(f"Added task #{task_id}.", "success")
                except ValueError as exc:
                    flash(str(exc), "error")
            elif action == "save":
                for task in db.tasks(active_only=False):
                    ident = task["id"]
                    name = request.form.get(f"name__{ident}", "").strip()
                    if not name:
                        continue
                    db.update_task(
                        ident,
                        name,
                        request.form.get(f"slot__{ident}", "anytime"),
                        request.form.get(f"note__{ident}", ""),
                        1 if request.form.get(f"active__{ident}") else 0,
                    )
                flash("Tasks saved.", "success")
            elif action == "delete":
                try:
                    db.delete_task(int(request.form.get("id", "0")))
                    flash("Task removed.", "success")
                except ValueError:
                    flash("That task could not be removed.", "error")
            elif action in {"up", "down"}:
                db.move_task(int(request.form.get("id", "0")), -1 if action == "up" else 1)
            elif action == "font":
                font = request.form.get("font_size", "large")
                if font not in {"normal", "large", "xlarge"}:
                    font = "large"
                db.set_setting("font_size", font)
                flash("Text size updated.", "success")
            elif action == "name":
                db.set_setting("owner_name", (request.form.get("name") or "").strip())
                flash("Name saved.", "success")
            elif action == "reset":
                if request.form.get("confirm") == "yes":
                    db.reset_all()
                    for task_name, slot, note in PRESETS["full"]:
                        db.add_task(task_name, slot, note)
                    flash("Reset to the starter list.", "success")
                else:
                    flash("Reset needs confirmation.", "error")
            return redirect(url_for("settings"))
        return render_template(
            "settings.html", tasks=db.tasks(active_only=False), slots=SLOTS
        )

    @app.get("/history")
    def history():
        return render_template(
            "history.html",
            history=db.history(30),
            streak=db.streak(),
            total=len(db.tasks()),
        )

    @app.route("/pro", methods=["GET", "POST"])
    def pro():
        keys = ("summary_email", "smtp_host", "smtp_port", "smtp_user", "smtp_password", "smtp_from")

        def save_other_settings() -> None:
            for name in keys:
                db.set_setting(name, (request.form.get(name) or "").strip())

        if request.method == "POST":
            if request.form.get("test_summary"):
                save_other_settings()
                ok, detail = send_summary(db, 7)
                flash(detail, "success" if ok else "error")
                return redirect(url_for("pro"))

            key = (request.form.get("license_key") or "").strip()
            key_ok = True
            if key:
                key_ok, message = set_key(db, key)
                flash(("Pro unlocked. " if key_ok else "") + message, "success" if key_ok else "error")
            save_other_settings()
            if key_ok:
                flash("Pro settings saved.", "success")
            else:
                flash("Other settings saved, but the license key was rejected.", "error")
            return redirect(url_for("pro"))
        return render_template(
            "pro.html",
            settings={name: db.get_setting(name, "") for name in keys},
        )

    @app.get("/export.csv")
    def export_csv():
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=["day", "name", "slot", "done_at"])
        writer.writeheader()
        writer.writerows(db.export_rows())
        return Response(
            buffer.getvalue(),
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=daymark-export.csv"},
        )

    @app.get("/report.pdf")
    def report_pdf():
        day = chosen_day()
        full = is_pro(db) and request.args.get("preview") != "1"
        pdf = build_report_pdf(
            db.tasks(), db.checked(day), db.history(7), db.streak(), full=full, day=day
        )
        return Response(pdf, mimetype="application/pdf")

    @app.get("/cards.pdf")
    def cards_pdf():
        if not is_pro(db):
            flash("Printable task cards are a Pro feature.", "error")
            return redirect(url_for("pro"))
        return Response(build_cards_pdf(db.tasks()), mimetype="application/pdf")

    return app
