#!/usr/bin/env python3
"""Generate simple 3:4 Xiaohongshu cards from a JSON spec."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont


W, H = 1242, 1660
FONT_CANDIDATES = [
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
]


def pick_font(size: int) -> ImageFont.FreeTypeFont:
    for item in FONT_CANDIDATES:
        path = Path(item)
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default(size=size)


def hex_color(value: str | None, default: tuple[int, int, int]) -> tuple[int, int, int]:
    if not value:
        return default
    raw = value.strip().lstrip("#")
    if len(raw) != 6:
        return default
    try:
        return tuple(int(raw[i : i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return default


def mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def gradient(bg1: tuple[int, int, int], bg2: tuple[int, int, int]) -> Image.Image:
    img = Image.new("RGB", (W, H), bg1)
    px = img.load()
    for y in range(H):
        ty = y / (H - 1)
        for x in range(W):
            tx = x / (W - 1)
            px[x, y] = mix(bg1, bg2, min(1, ty * 0.75 + tx * 0.25))
    return img


def text_width(draw: ImageDraw.ImageDraw, s: str, fnt: ImageFont.FreeTypeFont) -> int:
    box = draw.textbbox((0, 0), s, font=fnt)
    return box[2] - box[0]


def wrap(draw: ImageDraw.ImageDraw, s: str, fnt: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in str(s).splitlines() or [""]:
        line = ""
        for ch in paragraph:
            trial = line + ch
            if text_width(draw, trial, fnt) <= max_width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = ch
        if line:
            lines.append(line)
        elif paragraph == "":
            lines.append("")
    return lines


def draw_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    s: str,
    size: int,
    fill: tuple[int, int, int],
    max_width: int | None = None,
    line_gap: int = 12,
    anchor: str | None = None,
) -> int:
    fnt = pick_font(size)
    x, y = xy
    lines = wrap(draw, s, fnt, max_width) if max_width else [s]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill, anchor=anchor)
        y += size + line_gap
    return y


def rounded(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int, int, int],
    radius: int,
    fill: tuple[int, int, int],
    outline: tuple[int, int, int] | None = None,
    width: int = 2,
) -> None:
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def normalize_slides(spec: dict) -> Iterable[dict]:
    slides = spec.get("slides")
    if isinstance(slides, list) and slides:
        return slides
    return [
        {
            "kicker": spec.get("kicker", "PROJECT"),
            "title": spec.get("title", "Project Note"),
            "body": spec.get("body", ""),
            "bullets": spec.get("bullets", []),
            "accent": spec.get("accent", "#e64048"),
        }
    ]


def draw_slide(slide: dict, footer: str, index: int, out: Path) -> Path:
    accent = hex_color(slide.get("accent"), (226, 64, 72))
    bg1 = hex_color(slide.get("bg1"), (247, 252, 252))
    bg2 = hex_color(slide.get("bg2"), mix(accent, (255, 255, 255), 0.82))
    ink = hex_color(slide.get("ink"), (28, 42, 54))
    sub = hex_color(slide.get("sub"), (78, 92, 104))

    img = gradient(bg1, bg2)
    draw = ImageDraw.Draw(img)

    kicker = str(slide.get("kicker", f"{index:02d}")).upper()
    rounded(draw, (72, 72, 326, 136), 32, accent)
    draw_text(draw, (199, 94), kicker[:16], 30, (255, 255, 255), anchor="ma")

    rounded(draw, (78, 210, 1164, 1368), 44, (255, 255, 255), mix(accent, (255, 255, 255), 0.55), 4)

    y = 286
    title = str(slide.get("title", ""))
    y = draw_text(draw, (132, y), title, int(slide.get("title_size", 78)), ink, max_width=930, line_gap=18)

    body = str(slide.get("body", ""))
    if body:
        y += 36
        y = draw_text(draw, (132, y), body, int(slide.get("body_size", 40)), sub, max_width=930, line_gap=12)

    bullets = slide.get("bullets") or []
    if isinstance(bullets, str):
        bullets = [bullets]
    y += 42
    x = 132
    for item in bullets[:12]:
        label = str(item)
        fnt = pick_font(32)
        bw = min(940, text_width(draw, label, fnt) + 46)
        if x + bw > 1110:
            x = 132
            y += 82
        rounded(draw, (x, y, x + bw, y + 58), 29, mix(accent, (255, 255, 255), 0.86), mix(accent, (255, 255, 255), 0.35), 2)
        draw.text((x + 23, y + 12), label, font=fnt, fill=accent)
        x += bw + 18

    note = str(slide.get("note", ""))
    if note:
        rounded(draw, (132, 1184, 1110, 1272), 28, ink)
        draw_text(draw, (164, 1208), note, 34, (255, 255, 255), max_width=910, line_gap=8)

    if footer:
        draw_text(draw, (72, 1528), footer, 34, ink, max_width=1040)
    usage = str(slide.get("usage_note", ""))
    if usage:
        draw_text(draw, (72, 1584), usage, 28, sub, max_width=1040)

    path = out / f"{index:02d}-{safe_slug(title) or 'card'}.png"
    img.save(path)
    return path


def safe_slug(value: str) -> str:
    keep = []
    for ch in value.lower().replace(" ", "-"):
        if ch.isalnum() or ch in "-_":
            keep.append(ch)
    return "".join(keep).strip("-_")[:40]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True, help="JSON file describing slides")
    parser.add_argument("--out", required=True, help="Output directory for PNG cards")
    args = parser.parse_args()

    spec_path = Path(args.spec)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    footer = str(spec.get("footer", ""))
    paths = [draw_slide(slide, footer, i, out) for i, slide in enumerate(normalize_slides(spec), start=1)]
    print("\n".join(str(path) for path in paths))


if __name__ == "__main__":
    main()
