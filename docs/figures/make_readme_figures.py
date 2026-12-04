"""Build the explanatory figures used in README.md.

    python docs/figures/make_readme_figures.py

Inputs are files already in the repository: the committed top-view render of
the linear plate and the committed tone file for the sine and cosine plate.
Outputs go to media/readme/. The anatomy figure is a render with callouts, not
a photograph. The spectrogram is computed from the WAV file; it is not a
recording of anyone listening.
"""

from __future__ import annotations

import json
import wave
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "media" / "readme"
PAPER = "#f4f0e6"
INK = "#1d2025"
MUTED = "#5b5e63"
COPPER = "#a94f24"
COBALT = "#1f3f95"


def _spec() -> dict:
    return json.loads((ROOT / "site" / "spec.json").read_text())


def anatomy() -> None:
    """Linear plate, top view, with the shared layout called out."""
    spec = _spec()
    im = Image.open(ROOT / "media" / "renders" / "linear-top.png").convert("RGB")
    # Drop the render's own title and caption strips; the figure has its own.
    im = im.crop((150, 80, 1050, 850))
    ox, oy = 150, 80

    fig = plt.figure(figsize=(16, 9.6), dpi=110, facecolor=PAPER)
    ax = fig.add_axes([0.22, 0.06, 0.56, 0.84])
    ax.imshow(im)
    ax.set_axis_off()

    # Pixel positions in the uncropped 1200 x 900 render.
    left = [
        ("Label window", "flat inside, for a sticker later", (322, 185)),
        ("Dovetail sockets", "chain to the previous plate", (250, 312)),
        ("Large-print title", "capital I stem at least 1.5 mm", (420, 675)),
        (
            "Braille title",
            f"UEB Grade 1, {spec['print_braille_gap']:g} mm below the print",
            (420, 770),
        ),
        ("Home dome", "near left: where the hand starts", (295, 770)),
    ]
    right = [
        ("Scale bar", "20 mm, the same on every plate", (480, 185)),
        ("Clipped corner", "far right: the plate only fits one way", (905, 140)),
        ("Function cord", "taller and round, so it reads first", (760, 305)),
        ("Braille tick number", "no numeric indicator across quadrants", (600, 297)),
        ("Axes", "low flat bars; ticks cross them", (830, 432)),
        ("Dovetail tongues", "chain to the next plate", (952, 595)),
        ("Notch", "near edge: faces you", (866, 805)),
    ]

    def place(items, x_text, ha):
        n = len(items)
        for i, (name, note, (px, py)) in enumerate(items):
            y_text = 0.86 - i * (0.74 / max(n - 1, 1))
            fig.text(x_text, y_text + 0.012, name, ha=ha, va="bottom", fontsize=15, weight="bold", color=INK)
            fig.text(x_text, y_text + 0.008, note, ha=ha, va="top", fontsize=11.5, color=MUTED)
            # Figure coordinates of the target pixel.
            tx, ty = ax.transData.transform((px - ox, py - oy))
            fx, fy = fig.transFigure.inverted().transform((tx, ty))
            start_x = x_text - 0.005 if ha == "left" else x_text + 0.005
            fig.add_artist(
                matplotlib.lines.Line2D(
                    [start_x, fx], [y_text + 0.01, fy], color=COPPER, lw=1.3, alpha=0.9
                )
            )
            fig.add_artist(matplotlib.patches.Circle((fx, fy), 0.0045, color=COPPER, transform=fig.transFigure))

    place(left, 0.205, "right")
    place(right, 0.795, "left")

    fig.text(0.02, 0.965, "One layout on every plate", fontsize=24, weight="bold", color=INK, va="top")
    fig.text(
        0.02,
        0.918,
        "Linear plate, top view. Render of the mesh, not a photograph. Callouts added.",
        fontsize=13,
        color=MUTED,
        va="top",
    )
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "anatomy.png", facecolor=PAPER)
    plt.close(fig)


def _read_wav(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path)) as handle:
        rate = handle.getframerate()
        channels = handle.getnchannels()
        data = np.frombuffer(handle.readframes(handle.getnframes()), dtype=np.int16)
    data = data.reshape(-1, channels).astype(float) / 32767.0
    return data, rate


def listen() -> None:
    """Sine and cosine plate: the render beside a spectrogram of its tone file."""
    data, rate = _read_wav(ROOT / "audio" / "sonify" / "trig.wav")
    mono = data.mean(axis=1)
    seconds = len(mono) / rate
    left, right = data[:, 0], data[:, 1]

    fig = plt.figure(figsize=(16, 7.4), dpi=110, facecolor=PAPER)
    fig.text(0.02, 0.965, "The same curve, by touch and by ear", fontsize=24, weight="bold", color=INK, va="top")
    fig.text(
        0.02,
        0.905,
        "Left: sine and cosine plate, top view (render, not a photograph). "
        "Right: spectrogram computed from audio/sonify/trig.wav.",
        fontsize=13,
        color=MUTED,
        va="top",
    )

    im = Image.open(ROOT / "media" / "renders" / "trig-top.png").convert("RGB").crop((200, 80, 1000, 850))
    ax0 = fig.add_axes([0.01, 0.04, 0.36, 0.8])
    ax0.imshow(im)
    ax0.set_axis_off()

    ax1 = fig.add_axes([0.44, 0.30, 0.54, 0.50], facecolor=PAPER)
    with np.errstate(divide="ignore"):
        ax1.specgram(mono, NFFT=2048, Fs=rate, noverlap=1792, cmap="magma", vmin=-110)
    ax1.set_ylim(120, 1700)
    ax1.set_xlim(0, seconds)
    ax1.set_ylabel("Hz", color=INK)
    ax1.tick_params(colors=INK, labelbottom=False)
    for spine in ax1.spines.values():
        spine.set_color(MUTED)

    # Where each series sits in the file: write_tracks plays 4.2 s, 0.35 s gap, 4.2 s.
    first, gap = 4.2, 0.35
    ax1.axvline(first + gap / 2, color="white", lw=1, ls="--", alpha=0.7)
    ax1.text(first / 2, 1600, "smooth cord: sine", color="white", ha="center", va="top", fontsize=13, weight="bold")
    ax1.text(first + gap + first / 2, 1600, "beads: cosine", color="white", ha="center", va="top", fontsize=13, weight="bold")

    ax2 = fig.add_axes([0.44, 0.10, 0.54, 0.16], facecolor=PAPER)
    t = np.arange(len(mono)) / rate
    window = int(rate * 0.05)
    kernel = np.ones(window) / window
    l_env = np.sqrt(np.convolve(left**2, kernel, mode="same"))
    r_env = np.sqrt(np.convolve(right**2, kernel, mode="same"))
    pan = r_env / np.maximum(l_env + r_env, 1e-9)
    pan[(l_env + r_env) < 0.02] = np.nan
    ax2.plot(t, pan, color=COBALT, lw=2)
    ax2.set_xlim(0, seconds)
    ax2.set_ylim(-0.05, 1.05)
    ax2.set_yticks([0, 1], ["left ear", "right ear"])
    ax2.set_xlabel("seconds", color=INK)
    ax2.tick_params(colors=INK)
    for spine in ax2.spines.values():
        spine.set_color(MUTED)

    fig.text(
        0.44,
        0.815,
        "Bright line: pitch follows height, 196 to 784 Hz (the fainter copy above is the second harmonic).\n"
        "Grainy background: the hiss that plays while the value is below the axis. Bottom: the left-to-right pan.",
        fontsize=12,
        color=INK,
    )
    fig.savefig(OUT / "listen.png", facecolor=PAPER)
    plt.close(fig)


def browser_crops() -> None:
    """Working parts of the two Playwright screenshots, cropped for the README."""
    shots = ROOT / "site" / "screenshots"
    Image.open(shots / "generate-riemann_left.png").crop((80, 500, 1200, 1760)).save(OUT / "browser-make.png")
    Image.open(shots / "listen.png").crop((80, 395, 1200, 1370)).save(OUT / "browser-listen.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    anatomy()
    listen()
    browser_crops()
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))
