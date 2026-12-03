# Print and self-test

Bench sheet for Dresden. Write only numbers you measured. This repository has no measured print. Ranges, photo log, and full source addresses: [PRINT_SELF_TEST_RESULTS.md](PRINT_SELF_TEST_RESULTS.md).

A student session follows [docs/USER_TESTING_PROTOCOL.md](../USER_TESTING_PROTOCOL.md). Do not test with a minor unless a parent or guardian has given written consent, the student has given assent, and either of them can stop the session.

## Print these STL files first

1. `models/stl/legend.stl`
2. `models/stl/linear.stl`
3. Dovetail pair: legend's right-hand tongues into linear's left-hand slots. Both have `"chain": true` in `config/models.json`. A tile has `"chain": false` and no dovetails. Do not use a tile.

The study plan prints legend and linear before any session. `docs/DESIGN.md` asks whether two plates slide.

## Slicer

From `models/notes/` and `site/spec.json`.

| Setting | Repo value |
|---|---|
| Process | FDM, PLA, 0.4 mm nozzle |
| Layer height | 0.16 mm or 0.20 mm. Record which. |
| Orientation | Label side up. Braille is on the top face. Do not mirror. |
| Supports | None. Dovetails and the notch are drawn for this orientation. |
| Walls / top / infill | 4 perimeters, at least 5 top layers, 20% infill |
| Second color | Optional pause at z = 4.00 mm |

Drawn dot height is 0.60 mm. 0.60 / 0.20 = 3 layers exactly. 0.60 / 0.16 = 3.75, not an integer. The notes list both heights and do not pick one. Five top layers are 1.00 mm at 0.20 mm, or 0.80 mm at 0.16 mm, both thicker than the dot. That is the "at least 5" line.

Edge gap inside a cell: 2.40 − 1.55 = 0.85 mm, wider than the 0.4 mm nozzle. Between cells: 6.50 − 1.55 = 4.95 mm. The README gives that opening as the reason a 0.4 mm nozzle is less likely to bridge dots. Those are drawn gaps, not print measurements. Features other than braille are at least 1.5 mm. If a joint is tight, ease the tongue, not the braille. Slab 120 × 120 × 4 mm. Tongues add 5.2 mm. Plan bounding box in the notes: 125.2 × 120.0 mm. `bed_max` is 150 mm.

## Calipers

Title braille on legend or linear. Drawn targets: `site/spec.json`. Pass range: 2010 ADA Standards, section 703.3.1, Table 703.3.1, and BANA signage guideline 5.2 (approved October 2023). Spacing is center to center. No extra print tolerance is stated. Leave Pass blank until you have a reading.

| Check | How | Drawn | Pass range | Measured | Pass |
|---|---|---|---|---|---|
| Dot height | Slab top to title-dot top | 0.60 mm | 0.6–0.9 mm | | |
| Dot base diameter | At the slab, not the crown | 1.55 mm | 1.5–1.6 mm | | |
| Within a cell | Dot 1 to dot 2, or dot 1 to dot 4 | 2.40 mm | 2.3–2.5 mm | | |
| Cell pitch | Dot 1 to next cell's dot 1 | 6.50 mm | 6.1–7.6 mm | | |

Line spacing is drawn at 10.16 mm (signage range 10.0–10.2 mm). Each current braille string is one line, so there is no second line to measure. Dots are spherical caps (signage guideline 5.1).

## Dovetail, 0.35 mm per side

`assemble.py`: tongue is `dovetail_base` 9.5 mm at the plate and `dovetail_tip` 13.5 mm at the outer end. The slot adds `dovetail_clearance` 0.35 mm on every side, so 10.2 mm and 14.2 mm. Stick-out past the 120 mm edge is `dovetail_depth` 5.2 mm. The pair sits at y = 38 mm and y = 86 mm, so a flipped plate will not chain.

| Check | Drawn | Measured |
|---|---|---|
| Tongue, outer width | 13.5 mm | |
| Slot, wide inner end | 14.2 mm | |
| (slot − tongue) / 2 | 0.35 mm | |
| Tongue stick-out | 5.2 mm | |

No numeric pass band around 0.35 mm is stated. The question in `docs/DESIGN.md` is whether they slide. Do not sand the braille.

Plates slide without force: ______. Braille was sanded: ______.

## Photos and log

Photograph these. Caption each file as a photograph of a print, with the date and the printer. `media/renders/` is mesh pictures. Do not photograph a face. Copy [PRINT_SELF_TEST_RESULTS.md](PRINT_SELF_TEST_RESULTS.md), fill that copy, and keep it with the photos. The git copy stays blank. TODO(Dresden): where the filled sheet and the photos will be kept.

| | Subject | File |
|---|---|---|
| 1 | Legend, whole top face, scale in frame | |
| 2 | Side view, caliper on dot height | |
| 3 | Top view, caliper on dot base | |
| 4 | Top view, caliper across two cells | |
| 5 | Tongue and slot, unmated | |
| 6 | Legend and linear joined | |
