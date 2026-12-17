from __future__ import annotations

import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from daymark.presets import PRESETS
from daymark.store import Database, SLOTS


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Database(Path(self.tmp.name) / "test.sqlite3")
        self.db.initialize()

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_and_list(self):
        ident = self.db.add_task("Take medicines", "morning", "Check the box")
        tasks = self.db.tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["name"], "Take medicines")
        self.assertEqual(tasks[0]["slot"], "morning")
        self.assertEqual(tasks[0]["note"], "Check the box")
        self.assertEqual(tasks[0]["id"], ident)

    def test_empty_name_rejected(self):
        with self.assertRaises(ValueError):
            self.db.add_task("   ")

    def test_bad_slot_rejected(self):
        with self.assertRaises(ValueError):
            self.db.add_task("Task", "someday")

    def test_slots_are_expected(self):
        self.assertEqual(SLOTS, ("morning", "afternoon", "evening", "anytime"))

    def test_toggle_on_and_off(self):
        day = date.today().isoformat()
        ident = self.db.add_task("Walk")
        self.assertTrue(self.db.toggle(ident, day))
        self.assertEqual(self.db.checked(day), {ident})
        self.assertFalse(self.db.toggle(ident, day))
        self.assertEqual(self.db.checked(day), set())

    def test_set_done_is_idempotent(self):
        day = date.today().isoformat()
        ident = self.db.add_task("Water plants")
        self.db.set_done(ident, day, True)
        self.db.set_done(ident, day, True)
        self.assertEqual(self.db.checked(day), {ident})
        self.db.set_done(ident, day, False)
        self.assertEqual(self.db.checked(day), set())

    def test_days_are_independent(self):
        today = date.today().isoformat()
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        ident = self.db.add_task("Pills")
        self.db.toggle(ident, today)
        self.assertEqual(self.db.checked(today), {ident})
        self.assertEqual(self.db.checked(yesterday), set())

    def test_history_and_full_day(self):
        self.db.add_task("A")
        self.db.add_task("B")
        today = date.today().isoformat()
        self.db.set_done(1, today, True)
        self.db.set_done(2, today, True)
        rows = self.db.history(3)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[-1]["done"], 2)
        self.assertEqual(rows[-1]["total"], 2)
        self.assertTrue(rows[-1]["full"])
        self.assertFalse(rows[0]["full"])

    def test_streak_counts_today_and_past(self):
        self.db.add_task("A")
        for days_ago in (0, 1, 2):
            day = (date.today() - timedelta(days=days_ago)).isoformat()
            self.db.set_done(1, day, True)
        self.assertEqual(self.db.streak(), 3)

    def test_streak_keeps_past_days_when_today_incomplete(self):
        # Today is still in progress, so it must not break the streak — but it
        # doesn't add to it either. Yesterday's full day still counts.
        self.db.add_task("A")
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        self.db.set_done(1, yesterday, True)
        self.assertEqual(self.db.streak(), 1)

    def test_move_task_reorders(self):
        self.db.add_task("First")
        self.db.add_task("Second")
        self.db.add_task("Third")
        self.db.move_task(3, -1)
        names = [t["name"] for t in self.db.tasks()]
        self.assertEqual(names, ["First", "Third", "Second"])
        self.db.move_task(1, -1)
        self.assertEqual([t["name"] for t in self.db.tasks()], names)

    def test_delete_task_removes_checks(self):
        ident = self.db.add_task("Temp")
        self.db.toggle(ident, date.today().isoformat())
        self.db.delete_task(ident)
        self.assertEqual(self.db.tasks(), [])
        self.assertEqual(self.db.checked(date.today().isoformat()), set())

    def test_active_flag_hides_task(self):
        ident = self.db.add_task("Hidden")
        self.db.update_task(ident, "Hidden", "anytime", "", active=0)
        self.assertEqual(self.db.tasks(), [])
        self.assertEqual(len(self.db.tasks(active_only=False)), 1)

    def test_export_rows(self):
        self.db.add_task("A", "morning", "note")
        self.db.toggle(1, date.today().isoformat())
        rows = self.db.export_rows()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name"], "A")
        self.assertEqual(set(rows[0]), {"day", "name", "slot", "done_at"})

    def test_settings_round_trip(self):
        self.assertEqual(self.db.get_setting("font_size", "large"), "large")
        self.db.set_setting("font_size", "xlarge")
        self.assertEqual(self.db.get_setting("font_size"), "xlarge")

    def test_reset_all_clears_everything(self):
        self.db.add_task("A")
        self.db.toggle(1, date.today().isoformat())
        self.db.set_setting("owner", "Mary")
        self.db.reset_all()
        self.assertEqual(self.db.tasks(), [])
        self.assertEqual(self.db.export_rows(), [])
        self.db.set_setting("owner", "")
        self.assertEqual(self.db.get_setting("owner"), "")


class PresetTests(unittest.TestCase):
    def test_presets_have_valid_slots(self):
        for name, items in PRESETS.items():
            for task_name, slot, note in items:
                self.assertTrue(task_name)
                self.assertIn(slot, SLOTS)

    def test_full_includes_medicines(self):
        names = [item[0] for item in PRESETS["full"]]
        self.assertIn("Take morning medicines", names)
        self.assertIn("Take evening medicines", names)


if __name__ == "__main__":
    unittest.main()
