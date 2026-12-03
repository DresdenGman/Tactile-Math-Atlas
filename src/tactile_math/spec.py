"""Shared dimensions.

The numbers live in ``site/spec.json``. This module reads that file so the
browser builder and the Python generator cannot drift apart. ``letters`` in
the same file is the Grade 1 table, owned by ``braille.py`` and checked by
the tests; it is not a plate dimension.

Rigid-plastic braille follows the ranges in the 2010 ADA Standards for
Accessible Design, section 703.3.1, which match the BANA Guidelines for the
Creation of Braille Signage (approved October 2023). Paper braille (NLS
Specification 800, 2008, section 3.2) is slightly smaller and is cited in
docs/DESIGN.md as the figure the project brief called "~0.5 mm." These plates
are rigid, so the generator uses the signage minimum height, 0.6 mm, not the
paper nominal 0.48 mm.

Spacing is inside the signage ranges and a little more open than literary
paper (2.34 mm / 6.2 mm) so a 0.4 mm FDM nozzle has less chance of bridging
neighboring dots. Line spacing is the classic 0.400 inch.
"""

from __future__ import annotations

import json
from pathlib import Path

# site/spec.json is the one copy. parents[2] is the repository root when this
# file lives at src/tactile_math/spec.py.
SPEC_PATH = Path(__file__).resolve().parents[2] / "site" / "spec.json"

# Keys the geometry reads. Anything else in the JSON (the braille table) stays
# out of SPEC so a generate rewrite cannot treat it as a millimeter.
_DIMENSIONS = (
    "plate_w",
    "plate_d",
    "plate_h",
    "dot_diameter",
    "dot_height",
    "dot_spacing",
    "cell_spacing",
    "line_spacing",
    "min_feature",
    "dovetail_depth",
    "dovetail_base",
    "dovetail_tip",
    "dovetail_clearance",
    "dovetail_ys",
    "notch",
    "clip",
    "home_xy",
    "home_radius",
    "window",
    "window_wall",
    "scale_bar",
    "scale_caption_xy",
    "title_braille_x",
    "title_print_x",
    "edge_margin",
    "print_braille_gap",
    "title_cap",
    "title_max_width",
    "cord_radius",
    "bead_radius",
    "bead_spacing",
    "axis_width",
    "axis_height",
    "tick_each_side",
    "hatch_length",
    "hatch_width",
    "hatch_spacing",
    "curve_height",
    "bed_max",
    "height_max",
)


def _load() -> dict:
    raw = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    missing = [key for key in _DIMENSIONS if key not in raw]
    if missing:
        raise RuntimeError(f"{SPEC_PATH} is missing {missing}")
    return {key: raw[key] for key in _DIMENSIONS}


SPEC = _load()


def public_spec() -> dict:
    """JSON-serializable copy for the browser generator and the tests."""
    return {k: (list(v) if isinstance(v, list) else v) for k, v in SPEC.items()}
