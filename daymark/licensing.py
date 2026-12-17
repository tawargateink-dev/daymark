from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
from datetime import date
from typing import Any

from .store import Database

PREFIX = "DM-PRO-"


def secret() -> str:
    """Change this via env before selling real licenses."""
    return os.environ.get(
        "DAYMARK_LICENSE_SECRET",
        "daymark-demo-secret-change-me-before-selling",
    )


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def generate_key(identifier: str = "demo", expires: str = "") -> str:
    """Seller-side helper. `expires` is an ISO date like 2027-12-31."""
    payload = {"plan": "pro", "id": identifier, "exp": expires}
    encoded = _b64(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signature = _b64(hmac.new(secret().encode(), encoded.encode(), hashlib.sha256).digest())
    return f"{PREFIX}{encoded}.{signature}"


def verify_key(key: str) -> tuple[bool, str]:
    key = (key or "").strip()
    if not key.startswith(PREFIX):
        return False, f"Key must start with {PREFIX}."
    body = key[len(PREFIX) :]
    if "." not in body:
        return False, "Key is incomplete."
    encoded, signature = body.rsplit(".", 1)
    expected = _b64(hmac.new(secret().encode(), encoded.encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(signature, expected):
        return False, (
            "Key is not valid. If you generated it yourself, check that "
            "DAYMARK_LICENSE_SECRET matches the app's secret."
        )
    try:
        payload: dict[str, Any] = json.loads(_unb64(encoded).decode("utf-8"))
    except Exception:
        return False, "Key could not be read."
    if payload.get("plan") != "pro":
        return False, "This is not a Pro key."
    exp = payload.get("exp")
    if exp and str(exp) < date.today().isoformat():
        return False, "This key has expired."
    return True, str(payload.get("id", "customer"))


def is_pro(db: Database) -> bool:
    ok, _ = verify_key(db.get_setting("license_key", ""))
    return ok


def set_key(db: Database, key: str) -> tuple[bool, str]:
    ok, message = verify_key(key)
    db.set_setting("license_key", key.strip() if ok else "")
    return ok, message
