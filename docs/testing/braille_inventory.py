#!/usr/bin/env python3
"""Braille strings actually placed on each plate.

Reads ``config/models.json`` and builds every plate with
``tactile_math.assemble.build``. The table records the text, mode, and
dot cells passed to the encoder, and whether that call placed the label,
dropped it, or never reached the encoder.

Regenerate the committed table from the repository root::

    python docs/testing/braille_inventory.py --write

Check the committed table against a fresh build::

    python docs/testing/braille_inventory.py --check

``pytest -q`` collects ``tests/`` and ``docs/testing`` (see
``pyproject.toml``), so this check runs in CI.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "models.json"
JSON_PATH = Path(__file__).resolve().parent / "braille_strings.json"
MD_PATH = Path(__file__).resolve().parent / "BRAILLE_STRINGS.md"
REVIEW_PATH = Path(__file__).resolve().parent / "TVI_TRANSCRIBER_REVIEW.md"
BEGIN = "<!-- BEGIN GENERATED BRAILLE TABLE -->"
END = "<!-- END GENERATED BRAILLE TABLE -->"

SPEC_KEYS = (
    "dot_diameter",
    "dot_height",
    "dot_spacing",
    "cell_spacing",
    "line_spacing",
    "print_braille_gap",
    "dovetail_clearance",
    "dovetail_base",
    "dovetail_tip",
    "dovetail_depth",
    "plate_w",
    "plate_d",
    "plate_h",
)


def _dots(cell: tuple[int, ...] | list[int]) -> str:
    if not cell:
        return "(space)"
    return "-".join(str(n) for n in cell)


def _glyph(cell: tuple[int, ...] | list[int]) -> str:
    if not cell:
        return "\u2800"
    bits = 0
    for n in cell:
        bits |= 1 << (int(n) - 1)
    return chr(0x2800 + bits)


def _tick_name(tick, axis: str) -> tuple[str, str, str]:
    if isinstance(tick, dict):
        text = str(tick["text"])
        mode = str(tick.get("mode", "number"))
    else:
        value = float(tick)
        text = str(int(value)) if float(value).is_integer() else str(value)
        mode = "number"
    return f"{axis}:{text}", text, mode


def _row(name: str, text: str, mode: str, numeric: bool, status: str, note: str) -> dict:
    from tactile_math.braille import cells_for

    cells = [list(cell) for cell in cells_for(text, mode, numeric)]
    return {
        "name": name,
        "status": status,
        "text": text,
        "mode": mode,
        "numeric_indicator": bool(numeric),
        "cells": cells,
        "dots": " / ".join(_dots(cell) for cell in cells),
        "braille": "".join(_glyph(cell) for cell in cells),
        "note": note,
    }


def _settle_retries(rows: list[dict]) -> list[dict]:
    """Keep one row per label when the generator tries it a second time.

    Plate.add_ticks retries the y axis letter after the ticks. A retry that
    places it replaces the earlier dropped row; a retry that fails again is
    the same drop and adds nothing.
    """
    out: list[dict] = []
    for row in rows:
        earlier = next((i for i, old in enumerate(out) if old["name"] == row["name"]), None)
        if earlier is None:
            out.append(row)
        elif row["status"] == "placed" and out[earlier]["status"] == "dropped":
            del out[earlier]
            out.append(row)
    return out


def collect() -> dict:
    """Build every config entry and return the inventory dict."""
    from tactile_math.assemble import Plate, build
    from tactile_math.spec import SPEC

    models = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    calls: list[tuple[str, dict]] = []
    orig_braille = Plate._braille
    orig_try = Plate.try_braille

    def wrapped_braille(self, text, mode, numeric, x, dot1_y, name, force=False):
        placed, dropped = len(self.placed), len(self.dropped)
        result = orig_braille(self, text, mode, numeric, x, dot1_y, name, force=force)
        if len(self.placed) > placed:
            status = "placed"
        elif len(self.dropped) > dropped:
            status = "dropped"
        else:
            status = "unchanged"
        calls.append(
            (
                self.spec["id"],
                _row(name, text, mode, bool(numeric), status, ""),
            )
        )
        return result

    def wrapped_try(self, text, mode, numeric, anchor, prefs, name):
        placed, dropped = len(self.placed), len(self.dropped)
        result = orig_try(self, text, mode, numeric, anchor, prefs, name)
        if len(self.placed) > placed:
            status = "placed"
        elif len(self.dropped) > dropped:
            status = "dropped"
        else:
            status = "unchanged"
        calls.append(
            (
                self.spec["id"],
                _row(name, text, mode, bool(numeric), status, ""),
            )
        )
        return result

    Plate._braille = wrapped_braille
    Plate.try_braille = wrapped_try
    plates = []
    try:
        for spec in models:
            start = len(calls)
            model = build(spec)
            rows = _settle_retries([row for plate_id, row in calls[start:] if plate_id == spec["id"]])
            if spec["kind"] == "tile":
                rows.append(
                    _row(
                        "title",
                        spec["title_braille"],
                        "word",
                        False,
                        "placed",
                        "Tiles draw the title in build_tile, not through Plate._braille.",
                    )
                )
            placed = [row["name"] for row in rows if row["status"] == "placed"]
            dropped = [row["name"] for row in rows if row["status"] == "dropped"]
            meta_placed = list(model.meta.get("placed_labels") or [])
            meta_dropped = list(model.meta.get("dropped_labels") or [])
            if placed != meta_placed or dropped != meta_dropped:
                raise RuntimeError(
                    f"{spec['id']} label log does not match the mesh metadata: "
                    f"placed {placed} vs {meta_placed}; dropped {dropped} vs {meta_dropped}"
                )
            seen = {row["name"] for row in rows}
            for axis, key in (("x", "xticks"), ("y", "yticks")):
                for tick in spec.get(key) or []:
                    name, text, mode = _tick_name(tick, axis)
                    if name in seen:
                        continue
                    rows.append(
                        _row(
                            name,
                            text,
                            mode,
                            bool(spec.get("numeric_indicator")) and mode == "number",
                            "not_attempted",
                            "Present in config. The generator did not pass it to the "
                            "braille placer, and it is not in placed_labels or dropped_labels.",
                        )
                    )
            plates.append(
                {
                    "id": spec["id"],
                    "kind": spec["kind"],
                    "title_print": spec["title_print"],
                    "title_braille": spec["title_braille"],
                    "numeric_indicator": bool(spec.get("numeric_indicator")),
                    "labels": rows,
                }
            )
            del model
    finally:
        Plate._braille = orig_braille
        Plate.try_braille = orig_try

    return {
        "source": "config/models.json",
        "built_by": "tactile_math.assemble.build",
        "spec_mm": {key: SPEC[key] for key in SPEC_KEYS},
        "plates": plates,
    }


def _mm(value: float) -> str:
    return f"{float(value):.2f}"


def render_section(inventory: dict) -> str:
    spec = inventory["spec_mm"]
    lines = [
        "Generated by `docs/testing/braille_inventory.py` from `config/models.json` "
        "by building each plate. Do not edit this section by hand.",
        "",
        "Drawn dimensions read from `site/spec.json` for this table:",
        "",
        "| Constant | Millimeters |",
        "|---|---:|",
    ]
    labels = {
        "dot_diameter": "Dot base diameter",
        "dot_height": "Dot height",
        "dot_spacing": "Distance between dot centers in one cell",
        "cell_spacing": "Distance between corresponding dots in adjacent cells",
        "line_spacing": "Distance between corresponding dots on successive lines",
        "print_braille_gap": "Gap used between the title's raised print and the title braille",
        "dovetail_clearance": "Dovetail clearance, per side",
        "dovetail_base": "Dovetail width where it meets the plate",
        "dovetail_tip": "Dovetail width at the outer end",
        "dovetail_depth": "Dovetail depth",
        "plate_w": "Plate width",
        "plate_d": "Plate depth",
        "plate_h": "Plate slab thickness",
    }
    for key, label in labels.items():
        lines.append(f"| {label} | {_mm(spec[key])} |")
    lines.append("")
    modes = sorted({row["mode"] for plate in inventory["plates"] for row in plate["labels"]})
    lines.append(
        "Encoder modes passed for the rows below: " + ", ".join(f"`{mode}`" for mode in modes) + "."
    )
    lines.append("")
    lines.append(
        "This table is the default build, `braille_code` `ueb`. "
        "`tactile-math generate --braille-code nemeth` (and the same flag on `custom` and `all`, "
        "and the matching control on `site/generate.html`) switches numbers and a few formula labels "
        "to an experimental Nemeth encoder. That flag is not what these cells are. "
        "The committed plates stay Grade 1 UEB. The Nemeth encoder is not a certified transcription. "
        "See `docs/DESIGN.md`."
    )
    lines.append("")
    lines.append(
        "A row marked `placed` is on the mesh. A row marked `dropped` was passed to the "
        "placer and rejected. A row marked `not_attempted` is in `config/models.json` and "
        "was not passed to the placer. For `placed` and `dropped`, `Number sign` is the "
        "flag passed with that call. For `not_attempted`, the cells are what the encoder "
        "would produce from the config flag; those dots are not on the plate. "
        "Dot numbers use the standard cell (dot 1 top left, dot 4 top right). "
        "An empty cell is a space."
    )
    lines.append("")
    for plate in inventory["plates"]:
        lines.append(f"### {plate['id']}")
        lines.append("")
        lines.append(
            f"Large print: {plate['title_print']}. "
            f"Title braille source: {plate['title_braille']}. "
            f"Kind: {plate['kind']}. "
            f"Config `numeric_indicator`: {'true' if plate['numeric_indicator'] else 'false'}."
        )
        lines.append("")
        lines.append("| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |")
        lines.append("|---|---|---|---|---|---|---|")
        notes = []
        for row in plate["labels"]:
            sign = "yes" if row["numeric_indicator"] else "no"
            text = row["text"].replace("|", "\\|")
            lines.append(
                f"| {row['name']} | {row['status']} | {text} | {row['mode']} | {sign} | {row['dots']} | {row['braille']} |"
            )
            if row["note"] and row["note"] not in notes:
                notes.append(row["note"])
        for note in notes:
            lines.append("")
            lines.append(note)
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_markdown(inventory: dict) -> str:
    body = render_section(inventory)
    return (
        "# Braille strings on each plate\n\n"
        "This file is generated. The review packet embeds the same section.\n\n"
        + body
    )


def _replace_marked(text: str, section: str) -> str:
    if BEGIN not in text or END not in text:
        raise RuntimeError(f"{REVIEW_PATH} is missing the generated-table markers")
    pre, rest = text.split(BEGIN, 1)
    _, post = rest.split(END, 1)
    return f"{pre}{BEGIN}\n\n{section}\n{END}{post}"


def write_outputs(inventory: dict) -> None:
    JSON_PATH.write_text(json.dumps(inventory, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    MD_PATH.write_text(render_markdown(inventory), encoding="utf-8")
    review = REVIEW_PATH.read_text(encoding="utf-8")
    REVIEW_PATH.write_text(_replace_marked(review, render_section(inventory).rstrip()), encoding="utf-8")


def check() -> int:
    fresh = collect()
    committed = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    problems = []
    if fresh != committed:
        problems.append(f"{JSON_PATH.name} does not match a fresh build")
    expected_md = render_markdown(fresh)
    if MD_PATH.read_text(encoding="utf-8") != expected_md:
        problems.append(f"{MD_PATH.name} does not match a fresh build")
    review = REVIEW_PATH.read_text(encoding="utf-8")
    if BEGIN not in review or END not in review:
        problems.append(f"{REVIEW_PATH.name} is missing markers")
    else:
        middle = review.split(BEGIN, 1)[1].split(END, 1)[0].strip() + "\n"
        if middle != render_section(fresh):
            problems.append(f"the table inside {REVIEW_PATH.name} does not match a fresh build")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print(f"{len(fresh['plates'])} plates match the committed braille table")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true", help="rebuild the committed table")
    group.add_argument("--check", action="store_true", help="fail if the committed table is stale")
    args = parser.parse_args(argv)
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT / "src"))
    if args.check:
        return check()
    inventory = collect()
    write_outputs(inventory)
    placed = sum(row["status"] == "placed" for plate in inventory["plates"] for row in plate["labels"])
    print(f"wrote {len(inventory['plates'])} plates, {placed} placed labels")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
