from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from daymark.licensing import generate_key
from daymark.store import Database
from daymark.web import create_app

SECRET = "web-test-secret"


class WebTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {"DAYMARK_LICENSE_SECRET": SECRET})
        self.env.start()
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test.sqlite3"
        self.app = create_app(self.db_path)
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def seed(self, preset="full"):
        db = Database(self.db_path)
        for name, slot, note in __import__(
            "daymark.presets", fromlist=["PRESETS"]
        ).PRESETS[preset]:
            db.add_task(name, slot, note)
        db.set_setting("setup_done", "1")
        return db

    def test_all_pages_load(self):
        self.seed()
        for path in ("/", "/setup", "/settings", "/history", "/pro"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)

    def test_setup_banner_when_not_configured(self):
        response = self.client.get("/")
        self.assertIn(b"Finish the 1-minute setup", response.data)

    def test_setup_post_creates_tasks(self):
        response = self.client.post(
            "/setup",
            data={"name": "Mary", "preset": "morning", "font_size": "xlarge"},
            follow_redirects=True,
        )
        self.assertIn(b"4 tasks ready", response.data)
        self.assertNotIn(b"Finish the 1-minute setup", response.data)

    def test_setup_rejects_unknown_preset(self):
        response = self.client.post(
            "/setup", data={"preset": "nope"}, follow_redirects=True
        )
        self.assertIn(b"Choose one of the ready-made lists", response.data)

    def test_toggle_updates_today(self):
        self.seed()
        self.client.post("/toggle/1")
        home = self.client.get("/")
        self.assertIn(b"1 / 10", home.data)

    def test_settings_add_task(self):
        self.seed()
        response = self.client.post(
            "/settings",
            data={"action": "add", "name": "Water plants", "slot": "evening", "note": ""},
            follow_redirects=True,
        )
        self.assertIn(b"Added task #11", response.data)
        self.assertIn(b"Water plants", self.client.get("/settings").data)

    def test_settings_save_name_and_font(self):
        self.seed()
        self.client.post("/settings", data={"action": "name", "name": "Mary"})
        self.client.post("/settings", data={"action": "font", "font_size": "xlarge"})
        self.assertIn(b"Hello Mary", self.client.get("/").data)
        self.assertIn(b"font-xlarge", self.client.get("/").data)

    def test_settings_delete_and_move(self):
        self.seed("morning")
        self.client.post("/settings", data={"action": "down", "id": "1"})
        names = [t["name"] for t in Database(self.db_path).tasks()]
        self.assertEqual(names[0], "Take morning medicines")
        self.client.post("/settings", data={"action": "delete", "id": "1"})
        self.assertEqual(len(Database(self.db_path).tasks()), 3)

    def test_settings_reset_requires_confirmation(self):
        self.seed("none")
        self.client.post("/settings", data={"action": "reset"})
        self.assertEqual(len(Database(self.db_path).tasks()), 0)
        self.client.post("/settings", data={"action": "reset", "confirm": "yes"})
        self.assertEqual(len(Database(self.db_path).tasks()), 10)

    def test_bad_license_key_shows_no_false_success(self):
        self.seed()
        response = self.client.post(
            "/pro", data={"license_key": "DM-PRO-bad.signature"}, follow_redirects=True
        )
        self.assertIn(b"rejected", response.data)
        self.assertIn(b"You are on the Free plan", response.data)

    def test_good_license_unlocks_pro(self):
        self.seed()
        key = generate_key("buyer")
        response = self.client.post(
            "/pro", data={"license_key": key}, follow_redirects=True
        )
        self.assertIn(b"Pro is unlocked", response.data)
        self.assertIn(b"Pro is active", self.client.get("/").data)

    def test_test_summary_saves_settings_even_without_pro(self):
        self.seed()
        self.client.post(
            "/pro",
            data={
                "test_summary": "1",
                "summary_email": "family@example.com",
                "smtp_host": "smtp.example.com",
                "smtp_port": "2525",
            },
            follow_redirects=True,
        )
        db = Database(self.db_path)
        self.assertEqual(db.get_setting("summary_email"), "family@example.com")
        self.assertEqual(db.get_setting("smtp_host"), "smtp.example.com")
        self.assertEqual(db.get_setting("smtp_port"), "2525")

    def test_export_csv(self):
        self.seed("morning")
        self.client.post("/toggle/1")
        response = self.client.get("/export.csv")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"day,name,slot,done_at", response.data)
        self.assertIn(b"Get up and sit safely", response.data)

    def test_report_pdf_free_and_full(self):
        self.seed()
        pdf = self.client.get("/report.pdf")
        self.assertIn(b"FREE PREVIEW", pdf.data)
        key = generate_key("buyer")
        self.client.post("/pro", data={"license_key": key})
        pdf = self.client.get("/report.pdf")
        self.assertIn(b"PRO SHEET", pdf.data)

    def test_cards_pdf_gated_by_pro(self):
        self.seed()
        response = self.client.get("/cards.pdf", follow_redirects=True)
        self.assertIn(b"Pro feature", response.data)
        key = generate_key("buyer")
        self.client.post("/pro", data={"license_key": key})
        self.assertEqual(self.client.get("/cards.pdf").status_code, 200)

    def test_bad_day_falls_back_to_today(self):
        self.seed()
        response = self.client.get("/?day=not-a-date")
        self.assertEqual(response.status_code, 200)
        self.assertIn(date_today(), response.data)


def date_today():
    from datetime import date

    return date.today().isoformat().encode()


if __name__ == "__main__":
    unittest.main()
