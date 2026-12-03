# Print self-test results

Blank log for a print. Copy this file, fill the copy, and keep the copy with the photos. Leave this copy blank. There are no measurements in this repository. Do not type a number you did not read off a caliper.

TODO(Dresden): where the filled copy and the photos will be kept. Not in git until a print exists, and not described as a user test.

Any session with a student follows [docs/USER_TESTING_PROTOCOL.md](../USER_TESTING_PROTOCOL.md). This sheet is a maintainer self-test. Do not test with a minor unless a parent or guardian has given written consent, the student has given assent, and either of them can stop the session.

The checklist that says what to print and how to measure is [PRINT_AND_SELF_TEST.md](PRINT_AND_SELF_TEST.md).

## Setup

| Field | Entry |
|---|---|
| Date | |
| Person measuring | |
| Printer | |
| Slicer and version | |
| Nozzle diameter, as set | |
| Layer height, as set | |
| Material | |
| Filament name and color | |
| Perimeters | |
| Top layers | |
| Infill | |
| Supports (the notes say none) | |
| STL files | |
| Orientation (the notes say label side up) | |
| File mirrored (the notes say do not mirror) | |

## Braille, calipers

Pass range: 2010 ADA Standards, section 703.3.1, Table 703.3.1, and BANA Guidelines for the Creation of Braille Signage, guideline 5.2, approved October 2023. Drawn targets: `site/spec.json`. Center-to-center for the two spacing rows.

| Plate | Check | Drawn | Pass range | Measured (mm) | Inside range (yes/no) | Photo |
|---|---|---|---|---|---|---|
| | Dot height | 0.60 | 0.6–0.9 | | | |
| | Dot base diameter | 1.55 | 1.5–1.6 | | | |
| | Within a cell | 2.40 | 2.3–2.5 | | | |
| | Cell pitch | 6.50 | 6.1–7.6 | | | |

Line spacing is drawn at 10.16 mm (range 10.0–10.2 mm). Current strings are one line each, so this row has nothing to measure until a plate has two lines of braille.

Second dot, if you measure one: plate ______, check ______, measured ______ mm.

## Dovetail

Drawn per-side clearance 0.35 mm. No numeric tolerance is stated in the repo. The question to answer is whether the plates slide.

| Check | Drawn (mm) | Measured (mm) | Photo |
|---|---|---|---|
| Tongue, outer width | 13.5 | | |
| Slot, inner wide end | 14.2 | | |
| (slot − tongue) / 2 | 0.35 | | |
| Tongue stick-out | 5.2 | | |

Plates used: ______ and ______.

They slide without force: ______.

Braille was sanded: ______.

If they bind: ______.

## Photos

| # | Subject | File name | Caption says "photograph" (yes/no) |
|---|---|---|---|
| 1 | Whole legend, top face, scale in frame | | |
| 2 | Dot height, side, caliper in frame | | |
| 3 | Dot base, top, caliper in frame | | |
| 4 | Two cells, cell pitch | | |
| 5 | Tongue and slot, unmated | | |
| 6 | Two plates joined | | |

## Notes

What the printer did that the mesh does not show (stringing between dots, a dot that did not close, a tongue that warped):

## Sources for the ranges

- U.S. Access Board, 2010 ADA Standards for Accessible Design, section 703.3.1, Table 703.3.1, and section 703.3.2 (3/8 inch / 9.5 mm separation). https://www.access-board.gov/ada/#703-3-1
- Braille Authority of North America, Guidelines for the Creation of Braille Signage, approved October 2023, guideline 5.2 (the same ranges) and guideline 5.1 (domed dots). https://www.brailleauthority.org/sites/default/files/2024-01/BANA%20Guidelines%20for%20the%20Creation%20of%20Braille%20Signage%20Approved%2010-2023.pdf
- Drawn numbers: `site/spec.json`, read by `src/tactile_math/spec.py`. Dovetail construction: `src/tactile_math/assemble.py`, `_dovetail`. Print lines: `src/tactile_math/notes.py`.
