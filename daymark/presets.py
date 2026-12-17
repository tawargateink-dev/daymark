from __future__ import annotations

PRESETS = {
    "none": [],
    "morning": [
        ("Get up and sit safely", "morning", ""),
        ("Take morning medicines", "morning", "Check the pill box"),
        ("Wash and get dressed", "morning", ""),
        ("Breakfast", "morning", ""),
    ],
    "evening": [
        ("Take evening medicines", "evening", ""),
        ("Call a family member", "evening", ""),
        ("Prepare for bed", "evening", ""),
    ],
    "full": [
        ("Get up and sit safely", "morning", ""),
        ("Take morning medicines", "morning", "Check the pill box"),
        ("Wash and get dressed", "morning", ""),
        ("Breakfast", "morning", ""),
        ("Walk or move for 10 minutes", "afternoon", ""),
        ("Afternoon medicines", "afternoon", ""),
        ("Take evening medicines", "evening", ""),
        ("Call a family member", "evening", ""),
        ("Prepare for bed", "evening", ""),
        ("Write down tomorrow's plan", "evening", ""),
    ],
}

KEEP = "keep"
