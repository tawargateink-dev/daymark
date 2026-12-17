from __future__ import annotations

import os
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

from daymark.licensing import PREFIX, generate_key, is_pro, set_key, verify_key
from daymark.store import Database

FAKE_SECRET = "test-only-secret-not-for-selling"


class LicenseTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(
            os.environ, {"DAYMARK_LICENSE_SECRET": FAKE_SECRET}
        )
        self.env.start()
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Database(Path(self.tmp.name) / "test.sqlite3")
        self.db.initialize()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_valid_key(self):
        key = generate_key("buyer@example.com")
        self.assertTrue(key.startswith(PREFIX))
        ok, identifier = verify_key(key)
        self.assertTrue(ok)
        self.assertEqual(identifier, "buyer@example.com")

    def test_bad_prefix_rejected(self):
        ok, message = verify_key("TL-PRO-something.fake")
        self.assertFalse(ok)
        self.assertIn(PREFIX, message)

    def test_incomplete_key_rejected(self):
        ok, _ = verify_key(PREFIX + "onlypayload")
        self.assertFalse(ok)

    def test_tampered_key_rejected(self):
        key = generate_key("buyer")
        body = key[len(PREFIX) :]
        payload, signature = body.rsplit(".", 1)
        bad = PREFIX + payload[:-2] + "xy." + signature
        ok, message = verify_key(bad)
        self.assertFalse(ok)
        self.assertIn("not valid", message.lower())

    def test_wrong_secret_rejected(self):
        key = generate_key("buyer")
        with patch.dict(os.environ, {"DAYMARK_LICENSE_SECRET": "a-different-secret"}):
            ok, message = verify_key(key)
        self.assertFalse(ok)
        self.assertIn("DAYMARK_LICENSE_SECRET", message)

    def test_expired_key_rejected(self):
        expired = (date.today() - timedelta(days=1)).isoformat()
        key = generate_key("buyer", expired)
        ok, message = verify_key(key)
        self.assertFalse(ok)
        self.assertIn("expired", message.lower())

    def test_future_key_accepted(self):
        future = (date.today() + timedelta(days=30)).isoformat()
        ok, _ = verify_key(generate_key("buyer", future))
        self.assertTrue(ok)

    def test_set_key_and_is_pro(self):
        self.assertFalse(is_pro(self.db))
        key = generate_key("buyer")
        ok, _ = set_key(self.db, key)
        self.assertTrue(ok)
        self.assertTrue(is_pro(self.db))
        self.assertEqual(self.db.get_setting("license_key"), key)

    def test_bad_key_does_not_unlock(self):
        ok, _ = set_key(self.db, "DM-PRO-bad.signature")
        self.assertFalse(ok)
        self.assertFalse(is_pro(self.db))
        self.assertEqual(self.db.get_setting("license_key"), "")

    def test_rejected_key_clears_previous_key(self):
        set_key(self.db, generate_key("buyer"))
        set_key(self.db, "DM-PRO-bad.signature")
        self.assertFalse(is_pro(self.db))


if __name__ == "__main__":
    unittest.main()
