from __future__ import annotations

import unittest
from datetime import date

from daymark.reports import build_cards_pdf, build_report_pdf


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.tasks = [
            {"id": 1, "name": "Medicines", "slot": "morning", "note": "Check box"},
            {"id": 2, "name": "Walk", "slot": "afternoon", "note": ""},
            {"id": 3, "name": "Call family", "slot": "evening", "note": ""},
            {"id": 4, "name": "Prepare bed", "slot": "evening", "note": ""},
        ]
        self.checked = {1, 2}
        self.history = [
            {"day": date.today().isoformat(), "done": 2, "total": 4, "full": False}
        ]

    def test_pdf_is_valid_header(self):
        pdf = build_report_pdf(self.tasks, self.checked, self.history, 0)
        self.assertTrue(pdf.startswith(b"%PDF-1.4"))
        self.assertTrue(pdf.rstrip().endswith(b"%%EOF"))

    def test_free_preview_marks_limit(self):
        pdf = build_report_pdf(self.tasks, self.checked, self.history, 0, full=False)
        self.assertIn(b"FREE PREVIEW", pdf)

    def test_full_report_marks_pro(self):
        pdf = build_report_pdf(self.tasks, self.checked, self.history, 0, full=True)
        self.assertIn(b"PRO SHEET", pdf)
        self.assertNotIn(b"FREE PREVIEW", pdf)

    def test_cards_pdf_is_valid(self):
        pdf = build_cards_pdf(self.tasks)
        self.assertTrue(pdf.startswith(b"%PDF-1.4"))
        self.assertIn(b"Cut along the edges", pdf)

    def test_pdf_is_not_empty(self):
        pdf = build_report_pdf([], set(), self.history, 0, full=True)
        self.assertGreater(len(pdf), 500)


if __name__ == "__main__":
    unittest.main()
