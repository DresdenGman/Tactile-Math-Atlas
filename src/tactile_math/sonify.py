"""Tone files that follow a trace from left to right.

Pitch tracks the vertical value, in the spirit of the Desmos audio-trace
mapping (higher pitch, higher on the graph; noise when the value is
negative). The synthesis itself is original. It is not a recording of a test.
"""

from __future__ import annotations

import wave

import numpy as np

SR = 22050


def _write(path: str, left: np.ndarray, right: np.ndarray) -> None:
    stereo = np.column_stack([left, right])
    peak = np.max(np.abs(stereo))
    if peak > 0:
        stereo = stereo / peak * 0.9
    pcm = np.clip(stereo, -1, 1)
    pcm = (pcm * 32767).astype(np.int16)
    with wave.open(path, "w") as handle:
        handle.setnchannels(2)
        handle.setsampwidth(2)
        handle.setframerate(SR)
        handle.writeframes(pcm.tobytes())


def _pan(signal: np.ndarray, pan: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # Constant-power pan. 0 is left, 1 is right.
    angle = np.clip(pan, 0, 1) * (np.pi / 2)
    return signal * np.cos(angle), signal * np.sin(angle)


def _tone_from_series(x: np.ndarray, y: np.ndarray, seconds: float) -> tuple[np.ndarray, np.ndarray]:
    order = np.argsort(x)
    x = np.asarray(x, float)[order]
    y = np.asarray(y, float)[order]
    mask = np.isfinite(x) & np.isfinite(y)
    x, y = x[mask], y[mask]
    if len(x) < 2:
        silence = np.zeros(int(SR * 0.4))
        return silence, silence
    n = int(SR * seconds)
    # Collapse duplicate x so interp is happy.
    _, uniq = np.unique(x, return_index=True)
    x, y = x[np.sort(uniq)], y[np.sort(uniq)]
    grid = np.linspace(x[0], x[-1], n)
    values = np.interp(grid, x, y)
    y0, y1 = float(np.min(values)), float(np.max(values))
    span = max(y1 - y0, 1e-9)
    normal = (values - y0) / span
    freq = 196.0 * (2.0 ** (normal * 2.0))
    phase = np.cumsum(freq) / SR * 2 * np.pi
    tone = np.sin(phase).astype(float)
    # A second, quieter harmonic keeps the tone from sounding like a raw beep.
    tone += 0.25 * np.sin(2 * phase)
    rng = np.random.default_rng(1)
    noise = rng.normal(0.0, 1.0, size=n)
    below = values < 0
    tone = np.where(below, 0.62 * tone + 0.28 * noise, tone)
    # Clicks where the trace crosses zero.
    sign = np.sign(values)
    sign[sign == 0] = 1
    flips = np.where(np.diff(sign))[0]
    click = np.hanning(int(SR * 0.012))
    for idx in flips:
        a = idx
        b = min(n, a + len(click))
        tone[a:b] += 0.9 * click[: b - a]
    fade = int(SR * 0.02)
    env = np.ones(n)
    env[:fade] = np.linspace(0, 1, fade)
    env[-fade:] = np.linspace(1, 0, fade)
    tone *= env * 0.7
    pan = (grid - grid[0]) / max(grid[-1] - grid[0], 1e-9)
    return _pan(tone, pan)


def _discrete(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    order = np.argsort(x)
    x = np.asarray(x, float)[order]
    y = np.asarray(y, float)[order]
    mask = np.isfinite(y)
    x, y = x[mask], y[mask]
    if len(y) == 0:
        z = np.zeros(int(SR * 0.2))
        return z, z
    y0, y1 = float(np.min(y)), float(np.max(y))
    span = max(y1 - y0, 1e-9)
    note = int(SR * 0.28)
    gap = int(SR * 0.06)
    chunks_l = []
    chunks_r = []
    for i, value in enumerate(y):
        normal = (value - y0) / span
        freq = 196.0 * (2.0 ** (normal * 2.0))
        t = np.arange(note) / SR
        env = np.hanning(note)
        tone = 0.7 * np.sin(2 * np.pi * freq * t) * env
        pan = i / max(len(y) - 1, 1)
        left, right = _pan(tone, np.full(note, pan))
        chunks_l.append(left)
        chunks_r.append(right)
        chunks_l.append(np.zeros(gap))
        chunks_r.append(np.zeros(gap))
    return np.concatenate(chunks_l), np.concatenate(chunks_r)


def write_tracks(tracks: list[dict], path: str) -> None:
    """One file. Series play in order, with a short silence between them."""
    lefts = []
    rights = []
    gap = np.zeros(int(SR * 0.35))
    for track in tracks:
        if track.get("discrete"):
            left, right = _discrete(track["x"], track["y"])
        else:
            left, right = _tone_from_series(track["x"], track["y"], 4.2)
        if lefts:
            lefts.append(gap)
            rights.append(gap)
        lefts.append(left)
        rights.append(right)
    if not lefts:
        return
    _write(path, np.concatenate(lefts), np.concatenate(rights))
