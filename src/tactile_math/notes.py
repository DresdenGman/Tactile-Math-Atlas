"""Per-model printing notes. Numbers come from the mesh metadata."""

from __future__ import annotations


def render_note(meta: dict) -> str:
    bb = meta["bbox_mm"]
    lines = [
        f"# {meta['title_print']}",
        "",
        meta.get("summary", ""),
        "",
        f"Formula: {meta.get('formula', '')}",
        "",
        meta.get("math_note", ""),
        "",
        "## Print",
        "",
        "- Process: FDM. A 0.4 mm nozzle, 0.16 mm or 0.20 mm layers, PLA.",
        "- Orientation: label side up. The dovetails and the notch are designed for that orientation. No supports.",
        f"- Bounding box, including the right-hand tongues: {bb[3] - bb[0]:.1f} by {bb[4] - bb[1]:.1f} by {bb[5] - bb[2]:.1f} mm.",
        f"- Optional color change at z = {meta['color_change_z_mm']:.2f} mm, so everything above the slab is a second, high-contrast filament. One pause colors the cord, the braille, and the large print together.",
        "- Braille sits on the top face. Do not mirror the plate.",
        "- Walls: 4 perimeters. Top layers: at least 5, so the 0.6 mm dots are solid. Infill 20 percent is enough for the slab.",
        "- The dovetail gap is 0.35 mm per side. It has not been fit-tested. If the joint is tight, ease the tongue, not the braille.",
        "- Structural features are at least 1.5 mm across, except the braille dots, which follow the rigid-braille size on purpose (1.55 mm diameter, 0.60 mm tall).",
        "",
        "## Labels that were placed",
        "",
    ]
    placed = meta.get("placed_labels") or []
    dropped = meta.get("dropped_labels") or []
    lines.append(", ".join(placed) if placed else "(none)")
    lines += ["", "## Labels that did not fit", ""]
    lines.append(", ".join(dropped) if dropped else "(none)")
    if "mm_per_x" in meta:
        lines += [
            "",
            "## Scale",
            "",
            f"- About {meta['mm_per_x']:.2f} mm per x unit and {meta['mm_per_y']:.2f} mm per y unit.",
        ]
        if meta.get("isotropic"):
            lines.append("- The two scales match, so a slope of 1 feels like 45 degrees.")
        else:
            lines.append("- The two scales are not equal. The shape was fit to the window. See the math note.")
    if meta.get("ap_unit"):
        lines += ["", "## Course", "", meta["ap_unit"]]
    if meta.get("braille_code") == "nemeth":
        lines += [
            "",
            "Numbers and the optional math label on this file use the experimental Nemeth encoder. It is not a certified transcription.",
        ]
    if meta.get("zeros_t"):
        lines += ["", "## Detected zeros (t)", "", ", ".join(str(v) for v in meta["zeros_t"])]
    lines += [
        "",
        "This file is generated from the model. It is not a record of a print.",
        "",
    ]
    return "\n".join(lines)
