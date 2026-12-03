"""Shared dimensions.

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

SPEC = {
    "plate_w": 120.0,
    "plate_d": 120.0,
    "plate_h": 4.0,
    "dot_diameter": 1.55,
    "dot_height": 0.60,
    "dot_spacing": 2.40,
    "cell_spacing": 6.50,
    "line_spacing": 10.16,
    "min_feature": 1.50,
    "dovetail_depth": 5.2,
    "dovetail_base": 9.5,
    "dovetail_tip": 13.5,
    "dovetail_clearance": 0.35,
    "dovetail_ys": [38.0, 86.0],
    "notch": [100.0, 0.0, 16.0, 4.8],
    "clip": 11.0,
    "home_xy": [10.5, 8.0],
    "home_radius": 2.15,
    "window": [6.0, 99.0, 18.0],
    "window_wall": 1.8,
    "scale_bar": [32.0, 108.2, 20.0, 2.3],
    "scale_caption_xy": [56.0, 103.2],
    "title_braille_x": 20.0,
    "title_print_x": 20.0,
    "edge_margin": 5.0,
    "print_braille_gap": 9.5,
    "title_cap": 7.2,
    "title_max_width": 88.0,
    "cord_radius": 1.30,
    "bead_radius": 1.55,
    "bead_spacing": 6.4,
    "axis_width": 2.0,
    "axis_height": 1.35,
    "tick_each_side": 4.0,
    "hatch_length": 7.0,
    "hatch_width": 1.7,
    "hatch_spacing": 4.2,
    "curve_height": 2.55,
    "bed_max": 150.0,
    "height_max": 40.0,
}


def public_spec() -> dict:
    """JSON-serializable copy for the browser generator and the tests."""
    return {k: (list(v) if isinstance(v, tuple) else v) for k, v in SPEC.items()}
