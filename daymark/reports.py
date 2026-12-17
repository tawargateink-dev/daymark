from __future__ import annotations

from datetime import date
from typing import Any

PAGE_W, PAGE_H = 595, 842


def _clip(text: Any, length: int) -> str:
    value = str(text).encode("latin-1", "replace").decode("latin-1")
    return value if len(value) <= length else value[: length - 1] + "."


class _Pdf:
    """Tiny dependency-free PDF writer: Helvetica text, lines, and boxes."""

    def __init__(self) -> None:
        self.parts: list[str] = []
        self.y = PAGE_H - 50

    def text(
        self,
        value: Any,
        x: float = 50,
        y: float | None = None,
        size: float = 10,
        bold: bool = False,
        color: tuple[float, float, float] = (0, 0, 0),
    ) -> None:
        y = self.y if y is None else y
        text = str(value).encode("latin-1", "replace").decode("latin-1")
        escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        font = "F2" if bold else "F1"
        r, g, b = color
        self.parts.append(
            f"BT /{font} {size} Tf {r:.3f} {g:.3f} {b:.3f} rg "
            f"1 0 0 1 {x:.1f} {y:.1f} Tm ({escaped}) Tj ET\n"
        )

    def line(self, x1: float, y1: float, x2: float, y2: float, color: tuple[float, float, float]) -> None:
        r, g, b = color
        self.parts.append(f"0.7 w {r:.3f} {g:.3f} {b:.3f} RG {x1:.1f} {y1:.1f} m {x2:.1f} {y2:.1f} l S\n")

    def rect(self, x: float, y: float, w: float, h: float, color: tuple[float, float, float]) -> None:
        r, g, b = color
        self.parts.append(f"{r:.3f} {g:.3f} {b:.3f} rg {x:.1f} {y:.1f} {w:.1f} {h:.1f} re f\n")

    def down(self, amount: float) -> None:
        self.y -= amount


def _assemble(pdf: _Pdf) -> bytes:
    content = "".join(pdf.parts).encode("latin-1")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        b"/Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length " + str(len(content)).encode() + b" >>\nstream\n" + content + b"endstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{index} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n".encode()
    out += b"0000000000 65535 f \n"
    for offset in offsets[1:]:
        out += f"{offset:010d} 00000 n \n".encode()
    out += (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref}\n%%EOF\n"
    ).encode()
    return bytes(out)


def _header(pdf: _Pdf, label: str) -> None:
    muted = (0.65, 0.72, 0.78)
    accent = (0.37, 0.92, 0.83)
    pdf.rect(0, PAGE_H - 92, PAGE_W, 92, (0.05, 0.08, 0.11))
    pdf.text("DayMark", 50, PAGE_H - 38, 20, True, accent)
    pdf.text(label, 50, PAGE_H - 62, 9, False, muted)
    pdf.y = PAGE_H - 120


def build_report_pdf(
    tasks: list[dict[str, Any]],
    checked: set[int],
    history: list[dict[str, Any]],
    streak: int,
    *,
    full: bool = False,
    day: str | None = None,
) -> bytes:
    pdf = _Pdf()
    muted = (0.55, 0.62, 0.70)
    bright = (0.90, 0.95, 0.98)
    accent = (0.37, 0.92, 0.83)
    day = day or date.today().isoformat()
    _header(
        pdf,
        f"{day}  |  generated {date.today().isoformat()}  |  "
        + ("PRO SHEET" if full else "FREE PREVIEW"),
    )

    pdf.text("TODAY'S CHECKLIST", 50, pdf.y, 12, True, bright)
    pdf.line(50, pdf.y - 6, 545, pdf.y - 6, (0.20, 0.28, 0.35))
    pdf.down(24)

    items = tasks if full else tasks[:3]
    for task in items:
        done = int(task["id"]) in checked
        pdf.rect(50, pdf.y - 14, 20, 20, (0.10, 0.14, 0.19))
        if done:
            pdf.rect(54, pdf.y - 10, 12, 12, accent)
        pdf.text(_clip(task["name"], 46), 84, pdf.y, 15, True, bright)
        pdf.text(str(task["slot"]).upper(), 470, pdf.y, 9, False, muted)
        pdf.down(22)
        if task.get("note"):
            pdf.text(_clip(task["note"], 70), 84, pdf.y, 9, False, muted)
            pdf.down(16)
        pdf.down(6)
        if pdf.y < 250 and full:
            break

    if not full and len(tasks) > 3:
        pdf.text(f"+ {len(tasks) - 3} more tasks in Pro", 84, pdf.y, 10, False, accent)
        pdf.down(18)

    pdf.y = max(pdf.y, 250)
    pdf.text("LAST 7 DAYS", 50, pdf.y, 12, True, bright)
    pdf.down(18)
    for item in history[-7:]:
        pdf.text(item["day"], 50, pdf.y, 10, color=bright)
        pdf.text(f"{item['done']} / {item['total']}", 200, pdf.y, 10, color=bright)
        if item["full"]:
            pdf.text("all done", 300, pdf.y, 10, True, accent)
        pdf.down(14)
    pdf.text(f"Current streak: {streak} day(s)", 50, pdf.y - 4, 11, True, bright)

    if not full:
        pdf.rect(0, 90, PAGE_W, 34, (0.12, 0.09, 0.06))
        pdf.text(
            "FREE PREVIEW — upgrade to Pro for the full sheet",
            50, 102, 10, True, (1.0, 0.75, 0.45),
        )
    pdf.line(50, 62, 545, 62, (0.20, 0.28, 0.35))
    pdf.text("Print it, put it on the fridge. No account, no upload.", 50, 46, 8, False, muted)
    pdf.text("daymark · local-first", 430, 46, 8, False, muted)
    return _assemble(pdf)


def build_cards_pdf(tasks: list[dict[str, Any]]) -> bytes:
    """Pro: large printable cards, one per task, four cards per page."""
    pdf = _Pdf()
    bright = (0.90, 0.95, 0.98)
    muted = (0.55, 0.62, 0.70)
    accent = (0.37, 0.92, 0.83)
    _header(pdf, "Printable task cards  |  one card per task")

    for index, task in enumerate(tasks[:8]):
        column = index % 2
        row = index // 2
        x = 50 + column * 260
        y = PAGE_H - 145 - row * 165
        pdf.rect(x, y - 145, 235, 145, (0.08, 0.11, 0.15))
        pdf.rect(x + 14, y - 40, 26, 26, (0.16, 0.22, 0.28))
        pdf.text(_clip(task["name"], 24), x + 50, y - 24, 15, True, bright)
        pdf.text(str(task["slot"]).upper(), x + 50, y - 44, 9, False, muted)
        if task.get("note"):
            pdf.text(_clip(task["note"], 34), x + 14, y - 76, 10, False, bright)
        pdf.text("Done:  [  ]     [  ]     [  ]", x + 14, y - 118, 10, False, accent)
    pdf.text("Cut along the edges and keep a card by the door.", 50, 46, 9, False, muted)
    return _assemble(pdf)
