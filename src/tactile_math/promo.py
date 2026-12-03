"""Poster, infographic, and banner. Drawn from the renders. No stock photos."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
RENDERS = ROOT / "media" / "renders"
OUT = ROOT / "media" / "promo"

INK = (24, 28, 36)
MUTED = (70, 66, 58)
PAPER = (244, 240, 230)
COBALT = (22, 64, 140)
COPPER = (168, 78, 40)
RULE = (190, 180, 164)


def _font(size: int, bold: bool = False):
    name = "Inter-Bold.ttf" if bold else "Inter-Regular.ttf"
    path = f"/usr/share/fonts/truetype/macos/{name}"
    return ImageFont.truetype(path, size)


def _paste(canvas: Image.Image, name: str, box):
    im = Image.open(RENDERS / name).convert("RGB")
    im.thumbnail(box[2:], Image.Resampling.LANCZOS)
    x = box[0] + (box[2] - im.width) // 2
    y = box[1] + (box[3] - im.height) // 2
    canvas.paste(im, (x, y))


def poster() -> None:
    w, h = 1800, 2500
    im = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 18), fill=COBALT)
    d.text((90, 70), "PROTOTYPE  ·  TESTING PLANNED", font=_font(28, True), fill=COPPER)
    d.text((90, 130), "Tactile Math Atlas", font=_font(92, True), fill=INK)
    d.text(
        (90, 250),
        "Parametric plates for feeling a function.\nA fixed tone plays each curve from left to right.",
        font=_font(36),
        fill=MUTED,
        spacing=8,
    )
    _paste(im, "linear.png", (70, 400, 520, 400))
    _paste(im, "paraboloid.png", (640, 400, 520, 400))
    _paste(im, "zeta_line.png", (1210, 400, 520, 400))
    d.text((90, 830), "A plate, always the same way up", font=_font(40, True), fill=INK)
    rows = [
        "Notch toward you. Clipped corner far right. Home dome at the near left.",
        "Braille under the large print, with a 9.5 mm gap, the signage separation.",
        "Smooth cord, beads, or ladder: three line textures, one meaning each.",
        "A cone is a special point. A dome where the axes cross is the origin.",
        "Dovetails on the sides chain one plate to the next. The fit is untested.",
        "The square window is empty. A tag there is a proposal, not a feature.",
    ]
    y = 900
    for row in rows:
        d.ellipse((96, y + 10, 112, y + 26), fill=COBALT)
        d.text((140, y), row, font=_font(30), fill=INK)
        y += 58
    d.line((90, y + 20, 1710, y + 20), fill=RULE, width=2)
    d.text((90, y + 50), "Twenty-seven plates in the chain, and four tiles for the frame.", font=_font(34, True), fill=INK)
    d.text(
        (90, y + 110),
        "Linear through the zeta plates, then an integral, three Riemann sums,\n"
        "a cardioid, a rose, a parametric circle, a synthetic scatterplot,\n"
        "and four sampling-distribution plates. Nothing here has been printed.",
        font=_font(30),
        fill=MUTED,
        spacing=8,
    )
    row_y = y + 300
    _paste(im, "normal.png", (70, row_y, 540, 420))
    _paste(im, "binomial.png", (630, row_y, 540, 420))
    _paste(im, "saddle.png", (1190, row_y, 540, 420))
    foot = row_y + 440
    d.text((90, foot), "Dresden Goehner", font=_font(32, True), fill=INK)
    d.text((90, foot + 48), "github.com/DresdenGman/Tactile-Math-Atlas", font=_font(28), fill=MUTED)
    d.text((90, foot + 92), "Code MIT  ·  Models and media CC BY 4.0  ·  No student data yet", font=_font(26), fill=MUTED)
    im = im.crop((0, 0, w, min(h, foot + 160)))
    im.save(OUT / "poster.png", quality=95)


def infographic() -> None:
    w, h = 1800, 2200
    im = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 18, h), fill=COBALT)
    d.text((70, 50), "How to read a plate", font=_font(64, True), fill=INK)
    d.text((70, 140), "One layout, so the second plate is not a new object.", font=_font(30), fill=MUTED)
    blocks = [
        ("1  Hold", "Notch toward you.\nClipped corner, far right.\nHome dome, near left."),
        ("2  Name", "Braille, then print\nabove it. The gap\nis 9.5 mm."),
        ("3  Trace", "Low bars are axes.\nCord, beads, or ladder\nis the function."),
        ("4  Listen", "A fixed tone, left to right.\nHigher pitch, higher up.\nNoise means below."),
    ]
    for i, (title, body) in enumerate(blocks):
        x = 70 + (i % 4) * 430
        y = 240
        d.rounded_rectangle((x, y, x + 400, y + 280), radius=18, outline=RULE, width=2)
        d.text((x + 24, y + 24), title, font=_font(32, True), fill=COBALT)
        d.text((x + 24, y + 90), body, font=_font(26), fill=INK, spacing=6)
    d.text((70, 580), "Texture code", font=_font(40, True), fill=INK)
    textures = [
        (COBALT, "Cord", "The main function."),
        (COPPER, "Beads", "A second function."),
        ((24, 110, 90), "Ladder", "A reference line, often y = x."),
        ((40, 44, 48), "Axis", "Lower and flat. Ticks cross it."),
        ((150, 30, 36), "Cone", "A zero, or where a tangent touches."),
    ]
    for i, (color, name, desc) in enumerate(textures):
        y = 660 + i * 70
        d.rectangle((80, y, 140, y + 36), fill=color)
        d.text((170, y - 4), name, font=_font(30, True), fill=INK)
        d.text((420, y), desc, font=_font(28), fill=MUTED)
    d.text((70, 1060), "Suggested order", font=_font(40, True), fill=INK)
    order = [
        "Legend", "Linear", "Quadratic", "Cubic", "Swap frame",
        "Sine and cosine", "Exp and log", "Tangent", "Normal", "Binomial",
        "Paraboloid", "Saddle", "Wave", "Zeta line", "Zeta surface",
    ]
    for i, name in enumerate(order):
        col, row = divmod(i, 5) if False else (i % 5, i // 5)
        x = 70 + col * 340
        y = 1140 + row * 64
        d.text((x, y), f"{i + 1:02d}", font=_font(28, True), fill=COPPER)
        d.text((x + 60, y), name, font=_font(28), fill=INK)
    d.text(
        (70, 1340),
        "Then twelve AP plates: integral, three Riemann sums, cardioid, rose,",
        font=_font(28),
        fill=INK,
    )
    d.text(
        (70, 1378),
        "parametric, scatter, and four sampling-distribution plates.",
        font=_font(28),
        fill=INK,
    )
    d.text((70, 1448), "What is not true yet", font=_font(40, True), fill=INK)
    d.text(
        (70, 1518),
        "No one has been timed on these plates. There is no accuracy number,\n"
        "no partner school, and no printed copy on record in this repository.\n"
        "The study plan is in docs/USER_TESTING_PROTOCOL.md. It is a plan.\n"
        "A certified braille transcriber has not signed the labels.\n"
        "The dovetail clearance is a drawing, not a measured fit.",
        font=_font(30),
        fill=INK,
        spacing=10,
    )
    _paste(im, "normal.png", (70, 1760, 520, 380))
    _paste(im, "saddle.png", (640, 1760, 520, 380))
    _paste(im, "wave.png", (1210, 1760, 520, 380))
    im.save(OUT / "infographic.png", quality=95)


def banner() -> None:
    w, h = 1600, 900
    im = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 14, h), fill=COPPER)
    d.text((60, 70), "PROTOTYPE", font=_font(24, True), fill=COPPER)
    d.text((60, 120), "Tactile\nMath Atlas", font=_font(78, True), fill=INK, spacing=0)
    d.text((60, 340), "Feel the function.", font=_font(40), fill=COBALT)
    d.text(
        (60, 420),
        "3D-printable graphs for blind and\nlow-vision students. A fixed tone\nplays each curve left to right.",
        font=_font(28),
        fill=MUTED,
        spacing=8,
    )
    d.text((60, 780), "Testing planned. No results yet.", font=_font(24, True), fill=INK)
    _paste(im, "trig.png", (760, 40, 780, 520))
    _paste(im, "binomial.png", (980, 460, 560, 400))
    im.save(OUT / "banner.png", quality=95)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    poster()
    infographic()
    banner()
    print("promo", OUT)


if __name__ == "__main__":
    main()
