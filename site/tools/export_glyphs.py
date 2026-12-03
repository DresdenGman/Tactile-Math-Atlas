"""Write site/glyphs.json from the same DejaVu outlines the plates use.

Large-print letters in Python come from Matplotlib's TextPath of DejaVu Sans
Bold. The browser cannot call Matplotlib, so this file stores each glyph's
flattened contours, the advance, and the kerning Matplotlib's layout applies.
Run it again if the font package changes. The test compares a fresh build
with the committed JSON.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from matplotlib import ft2font
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath, TextToPath

try:
    from tactile_math.text3d import FONT
except ImportError:  # run without the package installed
    FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "site" / "glyphs.json"
CHARSET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 -"
# Longest first. DejaVu Sans Bold substitutes these lowercase sequences.
LIGATURES = ("ffi", "ffl", "ff", "fi", "fl")
CHECKS = (
    "SINE",
    "WAVE",
    "QUADRATIC",
    "20",
    "To",
    "SINE PLUS",
    "I",
    "affine",
    "office",
    "difficult",
    "off",
    "fflown",
)


def _face():
    face = ft2font.FT2Font(FONT)
    face.set_size(TextToPath.FONT_SCALE, TextToPath.DPI)
    return face


def _contours(text: str):
    prop = FontProperties(fname=FONT)
    path = TextPath((0, 0), text, size=100.0, prop=prop)
    polys = path.to_polygons(width=0, height=0, closed_only=True)
    out = []
    for poly in polys:
        arr = np.asarray(poly, dtype=float)
        if len(arr) < 4:
            continue
        if np.linalg.norm(arr[0] - arr[-1]) < 1e-6:
            arr = arr[:-1]
        if len(arr) < 3:
            continue
        out.append([[round(float(x), 6), round(float(y), 6)] for x, y in arr])
    return out


def tokenize(text: str) -> list[str]:
    tokens = []
    i = 0
    while i < len(text):
        found = next((lig for lig in LIGATURES if text.startswith(lig, i)), None)
        if found:
            tokens.append(found)
            i += len(found)
        else:
            tokens.append(text[i])
            i += 1
    return tokens


def _layout(face, text: str):
    return list(face._layout(text, ft2font.LoadFlags.NO_HINTING))


def _advance_token(face, token: str) -> float:
    items = _layout(face, token)
    if len(items) != 1 or items[0].char != token:
        raise RuntimeError(f"{token!r} did not shape as one glyph")
    glyph = face.load_glyph(items[0].glyph_index, ft2font.LoadFlags.NO_HINTING)
    return glyph.horiAdvance / 64.0


def build() -> dict:
    face = _face()
    tokens = list(CHARSET) + list(LIGATURES)
    _check_shaping(face)
    advances = {token: round(_advance_token(face, token), 6) for token in tokens}
    glyphs = {}
    for token in tokens:
        glyphs[token] = [] if token == " " else _contours(token)
    kerning = {}
    for left in tokens:
        for right in tokens:
            # A pair that itself forms a longer ligature is never placed as two tokens.
            if tokenize(left + right) != [left, right]:
                continue
            items = _layout(face, left + right)
            chars = [item.char for item in items]
            if chars != [left, right]:
                raise RuntimeError(f"shaping mismatch for {left!r}+{right!r}: {chars}")
            kern = float(items[1].x) - advances[left]
            if abs(kern) > 1e-6:
                kerning[f"{left}|{right}"] = round(kern, 6)
    data = {
        "font": "DejaVu Sans Bold",
        "size": 100,
        "ligatures": list(LIGATURES),
        "notice": (
            "Flattened outlines of DejaVu Sans Bold, traced the same way as "
            "src/tactile_math/text3d.py (Matplotlib TextPath, no hinting). "
            "Lowercase ff, fi, fl, ffi, and ffl are the ligatures that font uses. "
            "DejaVu is Bitstream Vera plus public-domain changes. See NOTICE.md."
        ),
        "advances": advances,
        "kerning": kerning,
        "glyphs": glyphs,
    }
    _verify(data)
    return data


def layout_contours(data: dict, text: str) -> list:
    rings = []
    x = 0.0
    tokens = tokenize(text)
    for i, token in enumerate(tokens):
        if token not in data["glyphs"]:
            raise KeyError(token)
        if i:
            x += data["kerning"].get(f"{tokens[i - 1]}|{token}", 0.0)
        for ring in data["glyphs"][token]:
            rings.append([[px + x, py] for px, py in ring])
        x += data["advances"][token]
    return rings


def _check_shaping(face) -> None:
    """Every pair, and every ff/fi/fl plus one more letter, must match tokenize."""
    samples = [a + b for a in CHARSET for b in CHARSET]
    samples += ["ff" + c for c in CHARSET]
    samples += ["fi" + c for c in CHARSET]
    samples += ["fl" + c for c in CHARSET]
    for text in samples:
        chars = [item.char for item in _layout(face, text)]
        if chars != tokenize(text):
            raise RuntimeError(f"tokenize does not match the font for {text!r}: {chars}")


def _bounds(contours) -> tuple[float, float, float, float]:
    xs = [p[0] for ring in contours for p in ring]
    ys = [p[1] for ring in contours for p in ring]
    return min(xs), min(ys), max(xs), max(ys)


def _verify(data: dict) -> None:
    import manifold3d as m3d

    for text in CHECKS:
        composed = layout_contours(data, text)
        direct = _contours(text)
        if not composed or not direct:
            raise RuntimeError(f"no contours for {text!r}")
        cb = _bounds(composed)
        db = _bounds(direct)
        if max(abs(a - b) for a, b in zip(cb, db)) > 0.05:
            raise RuntimeError(f"bounds differ for {text!r}: {cb} vs {db}")
        left = m3d.CrossSection(composed, m3d.FillRule.EvenOdd)
        right = m3d.CrossSection(direct, m3d.FillRule.EvenOdd)
        if abs(left.area() - right.area()) > 0.5:
            raise RuntimeError(
                f"area differs for {text!r}: {left.area()} vs {right.area()}"
            )


def main() -> None:
    data = build()
    OUT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT} glyphs={len(data['glyphs'])} kerns={len(data['kerning'])}")


if __name__ == "__main__":
    main()
