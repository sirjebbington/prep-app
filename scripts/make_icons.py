#!/usr/bin/env python3
"""Generate crisp PWA PNG icons using only Python's standard library (zlib + struct)."""
from __future__ import annotations

import struct
import zlib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ICONS_DIR = REPO_ROOT / "frontend" / "public" / "icons"

TEAL_BG = (15, 118, 110, 255)      # #0f766e
CREAM_CARD = (250, 247, 242, 255)  # #faf7f2
TEAL_LINE = (17, 94, 89, 255)      # #115e59
AMBER_ACC = (217, 119, 6, 255)     # #d97706


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    chunk = chunk_type + data
    return struct.pack("!I", len(data)) + chunk + struct.pack("!I", zlib.crc32(chunk) & 0xFFFFFFFF)


def _in_rounded_rect(x: int, y: int, rx0: int, ry0: int, rx1: int, ry1: int, r: int) -> bool:
    if not (rx0 <= x <= rx1 and ry0 <= y <= ry1):
        return False
    cx = max(rx0 + r, min(x, rx1 - r))
    cy = max(ry0 + r, min(y, ry1 - r))
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def write_icon_png(path: Path, size: int, maskable: bool = False) -> None:
    pad_frac = 0.24 if maskable else 0.16
    card_x0 = int(size * pad_frac)
    card_x1 = size - card_x0
    card_y0 = int(size * (pad_frac + 0.04))
    card_y1 = size - card_y0
    card_r = max(8, int(size * 0.07))

    # Accent bar + two study text lines inside the cream flashcard
    inner_x0 = card_x0 + int((card_x1 - card_x0) * 0.14)
    inner_x1 = card_x1 - int((card_x1 - card_x0) * 0.14)
    bar_y0 = card_y0 + int((card_y1 - card_y0) * 0.18)
    bar_y1 = bar_y0 + max(6, int(size * 0.055))
    bar_x1 = inner_x0 + int((inner_x1 - inner_x0) * 0.42)

    line1_y0 = bar_y1 + int((card_y1 - card_y0) * 0.14)
    line1_y1 = line1_y0 + max(5, int(size * 0.045))

    line2_y0 = line1_y1 + int((card_y1 - card_y0) * 0.12)
    line2_y1 = line2_y0 + max(5, int(size * 0.045))
    line2_x1 = inner_x0 + int((inner_x1 - inner_x0) * 0.72)

    raw_rows = bytearray()
    for y in range(size):
        raw_rows.append(0)  # PNG filter type 0 (None)
        for x in range(size):
            if _in_rounded_rect(x, y, card_x0, card_y0, card_x1, card_y1, card_r):
                if inner_x0 <= x <= bar_x1 and bar_y0 <= y <= bar_y1:
                    rgba = AMBER_ACC
                elif inner_x0 <= x <= inner_x1 and line1_y0 <= y <= line1_y1:
                    rgba = TEAL_LINE
                elif inner_x0 <= x <= line2_x1 and line2_y0 <= y <= line2_y1:
                    rgba = TEAL_LINE
                else:
                    rgba = CREAM_CARD
            else:
                rgba = TEAL_BG
            raw_rows.extend(rgba)

    ihdr = struct.pack("!IIBBBBB", size, size, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows), level=9)
    png = b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", idat) + _png_chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def main() -> int:
    targets = [
        (ICONS_DIR / "icon-192.png", 192, False),
        (ICONS_DIR / "icon-512.png", 512, False),
        (ICONS_DIR / "maskable-512.png", 512, True),
        (ICONS_DIR / "apple-touch-icon.png", 180, False),
    ]
    for path, size, maskable in targets:
        write_icon_png(path, size, maskable=maskable)
        print(f"Generated {path} ({size}x{size})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
