# Review packet for a transcriber or a TVI

For a certified braille transcriber or a teacher of the visually impaired. The plates are a prototype. No certified transcriber has signed the labels. No student has used a plate. The blanks in the form are for the reviewer. Do not fill them in on the reviewer's behalf.

Any session with a student follows [docs/USER_TESTING_PROTOCOL.md](../USER_TESTING_PROTOCOL.md). Do not test with a minor unless a parent or guardian has given written consent, the student has given assent, and either of them can stop the session. Sending this packet to an adult reviewer is not that session.

## Cover note template

Copy this, replace the TODO lines, and send it with the packet. It is a blank. It is not a letter that has been sent.

TODO(Dresden): your own words. Two or three sentences on what you are asking the reviewer to do is enough.

TODO(Dresden): your name, and the email or phone the reviewer should use to reply. Do not put a student's name in the note.

TODO(Dresden): say whether a physical print is in the package, or only this file. This repository has no measured print. If you enclose a print, say which STL files you printed and that the photograph, if you include one, is a photograph.

TODO(Dresden): say how the reviewer should send the form back, and whether you have offered to cover postage. This template promises no payment.

## What the plates are

Tactile Math Atlas is a set of 3D-printable plates for blind and low-vision high-school and college students. Each full plate is a 120 × 120 × 4 mm slab. A function is a raised cord, a line of beads, or a ladder of crossbars. Axes are lower flat bars. A home dome is on the near left. A notch on the near edge faces the reader. The far-right corner is clipped. Dovetails on the left and right edges are drawn so one plate can chain to the next. An empty square is a label window for a sticker that has not been designed. Four smaller tiles drop into a swap frame.

The words on the committed plates are Grade 1 Unified English Braille: uncontracted, lowercase titles, no grade-1 passage indicator. The table below is that default build. `tactile-math generate --braille-code nemeth` is an experimental option for numbers and a few short expressions. It is not a certified transcription, and it is not the braille in the table or on the STL files this packet lists. `docs/DESIGN.md` names the Nemeth Code 2022 examples the encoder tests copy, and the expressions it refuses. The plates now also include an integral, three Riemann sums, two polar curves, a parametric circle, a synthetic scatterplot, and four sampling-distribution plates. Those rows are in the table. TODO(Dresden): name the commit you send, and say that the reviewer is looking at UEB unless you regenerated a plate with the Nemeth flag.

The generator is `src/tactile_math/`. Parameters are `config/models.json`. Dot geometry is `src/tactile_math/braille.py` and `site/spec.json`. Decisions and the places they fall short of the tactile-graphics guidelines are written in `docs/DESIGN.md`.

## Braille dimensions

Drawn values are in the generated table below. They are read from `site/spec.json`. The pass ranges a print is checked against are the rigid-signage ranges, not the smaller paper nominal.

| | Signage range | Where that range is published |
|---|---|---|
| Dot base diameter | 1.5–1.6 mm | 2010 ADA Standards, section 703.3.1, Table 703.3.1. BANA Guidelines for the Creation of Braille Signage, approved October 2023, guideline 5.2.1. |
| Dot height | 0.6–0.9 mm | ADA Table 703.3.1. BANA signage guideline 5.2.4. |
| Dot centers in one cell | 2.3–2.5 mm, center to center | ADA Table 703.3.1, footnote 1. BANA signage guideline 5.2.2. |
| Corresponding dots in the next cell | 6.1–7.6 mm, center to center | ADA Table 703.3.1. BANA signage guideline 5.2.3. |
| Corresponding dots on the next line | 10.0–10.2 mm, center to center | ADA Table 703.3.1. BANA signage guideline 5.2.5. |

ADA also requires a domed or rounded dot (703.3.1). BANA signage guideline 5.1 says the same. The generator builds spherical caps of the drawn height, not cylinders.

The drawn title gap between raised print and braille is the 3/8 inch (9.5 mm) minimum in ADA 703.3.2 and BANA signage guideline 5.3. Tick labels are not given another 9.5 mm. `docs/DESIGN.md` says they are kept off the cord by a smaller pad, under the tactile-graphics clear-space rule rather than the signage rule.

`docs/DESIGN.md` cites NLS Specification 800 (2008), section 3.2, for the paper nominals it compares against (about 1.44 mm, 0.48 mm, 2.34 mm, 6.2 mm, and 10.0 mm). This packet did not re-open that specification. The paper figures are not the pass band for these rigid plates.

Sources:

- U.S. Access Board, 2010 ADA Standards for Accessible Design, sections 703.3.1 and 703.3.2. https://www.access-board.gov/ada/#703-3-1
- Braille Authority of North America, Guidelines for the Creation of Braille Signage, approved October 2023. https://www.brailleauthority.org/sites/default/files/2024-01/BANA%20Guidelines%20for%20the%20Creation%20of%20Braille%20Signage%20Approved%2010-2023.pdf
- Braille Authority of North America, Guidelines and Standards for Tactile Graphics, 2022. https://www.brailleauthority.org/sites/default/files/tg/Tactile%20Graphics%20Standards%20and%20Guidelines%202022.pdf and https://brailleauthority.org/guidelines-and-standards-tactile-graphics

## How a string is encoded

`cells_for` in `src/tactile_math/braille.py` has three modes in the default UEB path. A fourth argument, `code="nemeth"`, is the experimental encoder. The committed plates do not pass it.

- `word`. Letters a–z, lowercase even if the source has a capital. Space is an empty cell. Hyphen is dots 3-6. No capital indicator, no grade-1 indicator, no contractions.
- `letter`. One letter, as an axis label. Two cells: dot 6, then the letter. The grade-1 indicator is not added. The code comment says the letter is capitalized so that indicator is not added.
- `number`. Optional hyphen (dots 3-6) for a leading minus, then an optional numeric indicator (dots 3-4-5-6), then digits. Digit 1 is a, digit 0 is j. There is no decimal point. A label that is not an integer is rejected.

The numeric indicator is on or off per plate in `config/models.json`, field `numeric_indicator`. Multi-quadrant graphs set it false. The binomial bars always pass true, in `build_bars`, ignoring that field. The zeta-line plate sets the field true. The rule the project is applying is BANA tactile graphics 2022, section 6.6.2 (numeric indicators are not inserted on the axes of a multiple-quadrant Cartesian graph) and section 6.6.2.1 (numeric indicators are shown on single-quadrant Cartesian graphs). The chart "Use and Omission of Numeric Indicator" at the front of that unit also marks bar graphs "Yes".

Minus signs use the hyphen, dots 3-6, with no dot-5 prefix. Example 6-10 in the 2022 guidelines treats that omission as something a transcriber's note must explain (the example points at 6.6.1.3). `docs/DESIGN.md` is the project's note. It is not a certification.

## Every braille string

The table is generated from `config/models.json` by building each plate. A `placed` row is on the mesh. A `dropped` row was offered to the placer and rejected because it hit the cord, another label, the margin, or the gap under the large print. A `not_attempted` row is in the config and was never offered. The generator returns before the placer when a tick's anchor is outside the inner edge of the data window, and it does not record that tick as dropped.

Regenerate with `python docs/testing/braille_inventory.py --write` from the repository root, after the package is installed. `python docs/testing/braille_inventory.py --check` rebuilds every plate and fails if this section, `braille_strings.json`, or `BRAILLE_STRINGS.md` has drifted. `pytest -q` collects `tests/` and `docs/testing`, so CI runs that check.

<!-- BEGIN GENERATED BRAILLE TABLE -->

Generated by `docs/testing/braille_inventory.py` from `config/models.json` by building each plate. Do not edit this section by hand.

Drawn dimensions read from `site/spec.json` for this table:

| Constant | Millimeters |
|---|---:|
| Dot base diameter | 1.55 |
| Dot height | 0.60 |
| Distance between dot centers in one cell | 2.40 |
| Distance between corresponding dots in adjacent cells | 6.50 |
| Distance between corresponding dots on successive lines | 10.16 |
| Gap used between the title's raised print and the title braille | 9.50 |
| Dovetail clearance, per side | 0.35 |
| Dovetail width where it meets the plate | 9.50 |
| Dovetail width at the outer end | 13.50 |
| Dovetail depth | 5.20 |
| Plate width | 120.00 |
| Plate depth | 120.00 |
| Plate slab thickness | 4.00 |

Encoder modes passed for the rows below: `letter`, `number`, `word`.

This table is the default build, `braille_code` `ueb`. `tactile-math generate --braille-code nemeth` (and the same flag on `custom` and `all`, and the matching control on `site/generate.html`) switches numbers and a few formula labels to an experimental Nemeth encoder. That flag is not what these cells are. The committed plates stay Grade 1 UEB. The Nemeth encoder is not a certified transcription. See `docs/DESIGN.md`.

A row marked `placed` is on the mesh. A row marked `dropped` was passed to the placer and rejected. A row marked `not_attempted` is in `config/models.json` and was not passed to the placer. For `placed` and `dropped`, `Number sign` is the flag passed with that call. For `not_attempted`, the cells are what the encoder would produce from the config flag; those dots are not on the plate. Dot numbers use the standard cell (dot 1 top left, dot 4 top right). An empty cell is a space.

### legend

Large print: LEGEND. Title braille source: legend. Kind: legend. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | legend | word | no | 1-2-3 / 1-5 / 1-2-4-5 / 1-5 / 1-3-4-5 / 1-4-5 | ⠇⠑⠛⠑⠝⠙ |
| axis | placed | axis | word | no | 1 / 1-3-4-6 / 2-4 / 2-3-4 | ⠁⠭⠊⠎ |
| curve | placed | curve | word | no | 1-4 / 1-3-6 / 1-2-3-5 / 1-2-3-6 / 1-5 | ⠉⠥⠗⠧⠑ |
| beads | placed | beads | word | no | 1-2 / 1-5 / 1 / 1-4-5 / 2-3-4 | ⠃⠑⠁⠙⠎ |
| hatch | placed | hatch | word | no | 1-2-5 / 1 / 2-3-4-5 / 1-4 / 1-2-5 | ⠓⠁⠞⠉⠓ |
| round | placed | round | word | no | 1-2-3-5 / 1-3-5 / 1-3-6 / 1-3-4-5 / 1-4-5 | ⠗⠕⠥⠝⠙ |
| sharp | placed | sharp | word | no | 2-3-4 / 1-2-5 / 1 / 1-2-3-5 / 1-2-3-4 | ⠎⠓⠁⠗⠏ |

### linear

Large print: LINEAR. Title braille source: linear. Kind: graph. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | linear | word | no | 1-2-3 / 2-4 / 1-3-4-5 / 1-5 / 1 / 1-2-3-5 | ⠇⠊⠝⠑⠁⠗ |
| axis-x | placed | x | letter | no | 6 / 1-3-4-6 | ⠠⠭ |
| axis-y | placed | y | letter | no | 6 / 1-3-4-5-6 | ⠠⠽ |
| x:-2 | placed | -2 | number | no | 3-6 / 1-2 | ⠤⠃ |
| x:-1 | placed | -1 | number | no | 3-6 / 1 | ⠤⠁ |
| x:1 | placed | 1 | number | no | 1 | ⠁ |
| x:2 | placed | 2 | number | no | 1-2 | ⠃ |
| y:-1 | dropped | -1 | number | no | 3-6 / 1 | ⠤⠁ |
| y:1 | dropped | 1 | number | no | 1 | ⠁ |
| y:-2 | not_attempted | -2 | number | no | 3-6 / 1-2 | ⠤⠃ |
| y:2 | not_attempted | 2 | number | no | 1-2 | ⠃ |

Present in config. The generator did not pass it to the braille placer, and it is not in placed_labels or dropped_labels.

### quadratic

Large print: QUADRATIC. Title braille source: quadratic. Kind: graph. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | quadratic | word | no | 1-2-3-4-5 / 1-3-6 / 1 / 1-4-5 / 1-2-3-5 / 1 / 2-3-4-5 / 2-4 / 1-4 | ⠟⠥⠁⠙⠗⠁⠞⠊⠉ |
| axis-x | placed | x | letter | no | 6 / 1-3-4-6 | ⠠⠭ |
| axis-y | placed | y | letter | no | 6 / 1-3-4-5-6 | ⠠⠽ |
| x:-2 | placed | -2 | number | no | 3-6 / 1-2 | ⠤⠃ |
| x:-1 | dropped | -1 | number | no | 3-6 / 1 | ⠤⠁ |
| x:1 | dropped | 1 | number | no | 1 | ⠁ |
| x:2 | placed | 2 | number | no | 1-2 | ⠃ |
| y:1 | dropped | 1 | number | no | 1 | ⠁ |
| y:2 | placed | 2 | number | no | 1-2 | ⠃ |
| y:4 | not_attempted | 4 | number | no | 1-4-5 | ⠙ |

Present in config. The generator did not pass it to the braille placer, and it is not in placed_labels or dropped_labels.

### cubic

Large print: CUBIC. Title braille source: cubic. Kind: graph. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | cubic | word | no | 1-4 / 1-3-6 / 1-2 / 2-4 / 1-4 | ⠉⠥⠃⠊⠉ |
| axis-x | placed | x | letter | no | 6 / 1-3-4-6 | ⠠⠭ |
| axis-y | placed | y | letter | no | 6 / 1-3-4-5-6 | ⠠⠽ |
| x:-1 | placed | -1 | number | no | 3-6 / 1 | ⠤⠁ |
| x:1 | placed | 1 | number | no | 1 | ⠁ |
| y:-2 | placed | -2 | number | no | 3-6 / 1-2 | ⠤⠃ |
| y:2 | placed | 2 | number | no | 1-2 | ⠃ |

### frame

Large print: SWAP FRAME. Title braille source: frame. Kind: frame. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | frame | word | no | 1-2-4 / 1-2-3-5 / 1 / 1-3-4 / 1-5 | ⠋⠗⠁⠍⠑ |

### trig

Large print: SINE COSINE. Title braille source: sine cosine. Kind: graph. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | sine cosine | word | no | 2-3-4 / 2-4 / 1-3-4-5 / 1-5 / (space) / 1-4 / 1-3-5 / 2-3-4 / 2-4 / 1-3-4-5 / 1-5 | ⠎⠊⠝⠑⠀⠉⠕⠎⠊⠝⠑ |
| key-sine | placed | sine | word | no | 2-3-4 / 2-4 / 1-3-4-5 / 1-5 | ⠎⠊⠝⠑ |
| key-cosine | placed | cosine | word | no | 1-4 / 1-3-5 / 2-3-4 / 2-4 / 1-3-4-5 / 1-5 | ⠉⠕⠎⠊⠝⠑ |
| axis-x | dropped | x | letter | no | 6 / 1-3-4-6 | ⠠⠭ |
| axis-y | placed | y | letter | no | 6 / 1-3-4-5-6 | ⠠⠽ |
| y:-1 | placed | -1 | number | no | 3-6 / 1 | ⠤⠁ |
| y:1 | placed | 1 | number | no | 1 | ⠁ |
| x:-pi | not_attempted | -pi | word | no | 3-6 / 1-2-3-4 / 2-4 | ⠤⠏⠊ |
| x:pi | not_attempted | pi | word | no | 1-2-3-4 / 2-4 | ⠏⠊ |

Present in config. The generator did not pass it to the braille placer, and it is not in placed_labels or dropped_labels.

### exp_log

Large print: EXP AND LOG. Title braille source: exp and log. Kind: graph. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | exp and log | word | no | 1-5 / 1-3-4-6 / 1-2-3-4 / (space) / 1 / 1-3-4-5 / 1-4-5 / (space) / 1-2-3 / 1-3-5 / 1-2-4-5 | ⠑⠭⠏⠀⠁⠝⠙⠀⠇⠕⠛ |
| key-exp | placed | exp | word | no | 1-5 / 1-3-4-6 / 1-2-3-4 | ⠑⠭⠏ |
| key-log | placed | log | word | no | 1-2-3 / 1-3-5 / 1-2-4-5 | ⠇⠕⠛ |
| key-rule | placed | rule | word | no | 1-2-3-5 / 1-3-6 / 1-2-3 / 1-5 | ⠗⠥⠇⠑ |
| axis-x | placed | x | letter | no | 6 / 1-3-4-6 | ⠠⠭ |
| axis-y | dropped | y | letter | no | 6 / 1-3-4-5-6 | ⠠⠽ |
| x:-1 | placed | -1 | number | no | 3-6 / 1 | ⠤⠁ |
| x:1 | dropped | 1 | number | no | 1 | ⠁ |
| y:-1 | dropped | -1 | number | no | 3-6 / 1 | ⠤⠁ |
| y:1 | placed | 1 | number | no | 1 | ⠁ |
| y:2 | dropped | 2 | number | no | 1-2 | ⠃ |

### tangent

Large print: TANGENT. Title braille source: tangent. Kind: graph. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | tangent | word | no | 2-3-4-5 / 1 / 1-3-4-5 / 1-2-4-5 / 1-5 / 1-3-4-5 / 2-3-4-5 | ⠞⠁⠝⠛⠑⠝⠞ |
| key-curve | placed | curve | word | no | 1-4 / 1-3-6 / 1-2-3-5 / 1-2-3-6 / 1-5 | ⠉⠥⠗⠧⠑ |
| key-slope | placed | slope | word | no | 2-3-4 / 1-2-3 / 1-3-5 / 1-2-3-4 / 1-5 | ⠎⠇⠕⠏⠑ |
| axis-x | placed | x | letter | no | 6 / 1-3-4-6 | ⠠⠭ |
| axis-y | dropped | y | letter | no | 6 / 1-3-4-5-6 | ⠠⠽ |
| point-touch | dropped | touch | word | no | 2-3-4-5 / 1-3-5 / 1-3-6 / 1-4 / 1-2-5 | ⠞⠕⠥⠉⠓ |
| x:2 | dropped | 2 | number | no | 1-2 | ⠃ |
| y:2 | placed | 2 | number | no | 1-2 | ⠃ |
| y:4 | dropped | 4 | number | no | 1-4-5 | ⠙ |

### normal

Large print: NORMAL. Title braille source: normal. Kind: graph. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | normal | word | no | 1-3-4-5 / 1-3-5 / 1-2-3-5 / 1-3-4 / 1 / 1-2-3 | ⠝⠕⠗⠍⠁⠇ |
| key-half | placed | half | word | no | 1-2-5 / 1 / 1-2-3 / 1-2-4 | ⠓⠁⠇⠋ |
| key-one | placed | one | word | no | 1-3-5 / 1-3-4-5 / 1-5 | ⠕⠝⠑ |
| key-wide | placed | wide | word | no | 2-4-5-6 / 2-4 / 1-4-5 / 1-5 | ⠺⠊⠙⠑ |
| axis-x | placed | x | letter | no | 6 / 1-3-4-6 | ⠠⠭ |
| axis-y | dropped | y | letter | no | 6 / 1-3-4-5-6 | ⠠⠽ |
| x:-2 | placed | -2 | number | no | 3-6 / 1-2 | ⠤⠃ |
| x:2 | placed | 2 | number | no | 1-2 | ⠃ |

### binomial

Large print: BINOMIAL. Title braille source: binomial. Kind: bars. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | binomial | word | no | 1-2 / 2-4 / 1-3-4-5 / 1-3-5 / 1-3-4 / 2-4 / 1 / 1-2-3 | ⠃⠊⠝⠕⠍⠊⠁⠇ |
| bin-0 | placed | 0 | number | yes | 3-4-5-6 / 2-4-5 | ⠼⠚ |
| bin-5 | placed | 5 | number | yes | 3-4-5-6 / 1-5 | ⠼⠑ |
| bin-10 | placed | 10 | number | yes | 3-4-5-6 / 1 / 2-4-5 | ⠼⠁⠚ |

### paraboloid

Large print: PARABOLOID. Title braille source: paraboloid. Kind: surface. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | paraboloid | word | no | 1-2-3-4 / 1 / 1-2-3-5 / 1 / 1-2 / 1-3-5 / 1-2-3 / 1-3-5 / 2-4 / 1-4-5 | ⠏⠁⠗⠁⠃⠕⠇⠕⠊⠙ |

### saddle

Large print: SADDLE. Title braille source: saddle. Kind: surface. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | saddle | word | no | 2-3-4 / 1 / 1-4-5 / 1-4-5 / 1-2-3 / 1-5 | ⠎⠁⠙⠙⠇⠑ |

### wave

Large print: WAVE. Title braille source: wave. Kind: surface. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | wave | word | no | 2-4-5-6 / 1 / 1-2-3-6 / 1-5 | ⠺⠁⠧⠑ |

### zeta_line

Large print: ZETA LINE. Title braille source: zeta line. Kind: zeta_line. Config `numeric_indicator`: true.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | zeta line | word | no | 1-3-5-6 / 1-5 / 2-3-4-5 / 1 / (space) / 1-2-3 / 2-4 / 1-3-4-5 / 1-5 | ⠵⠑⠞⠁⠀⠇⠊⠝⠑ |
| axis-x | dropped | x | letter | no | 6 / 1-3-4-6 | ⠠⠭ |
| axis-y | placed | y | letter | no | 6 / 1-3-4-5-6 | ⠠⠽ |
| x:20 | dropped | 20 | number | yes | 3-4-5-6 / 1-2 / 2-4-5 | ⠼⠃⠚ |
| x:30 | dropped | 30 | number | yes | 3-4-5-6 / 1-4 / 2-4-5 | ⠼⠉⠚ |
| x:10 | not_attempted | 10 | number | yes | 3-4-5-6 / 1 / 2-4-5 | ⠼⠁⠚ |
| x:40 | not_attempted | 40 | number | yes | 3-4-5-6 / 1-4-5 / 2-4-5 | ⠼⠙⠚ |

Present in config. The generator did not pass it to the braille placer, and it is not in placed_labels or dropped_labels.

### zeta_surface

Large print: ZETA SURFACE. Title braille source: zeta surface. Kind: zeta_surface. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | zeta surface | word | no | 1-3-5-6 / 1-5 / 2-3-4-5 / 1 / (space) / 2-3-4 / 1-3-6 / 1-2-3-5 / 1-2-4 / 1 / 1-4 / 1-5 | ⠵⠑⠞⠁⠀⠎⠥⠗⠋⠁⠉⠑ |

### integral

Large print: INTEGRAL. Title braille source: integral. Kind: area. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | integral | word | no | 2-4 / 1-3-4-5 / 2-3-4-5 / 1-5 / 1-2-4-5 / 1-2-3-5 / 1 / 1-2-3 | ⠊⠝⠞⠑⠛⠗⠁⠇ |
| area-key | placed | area | word | no | 1 / 1-2-3-5 / 1-5 / 1 | ⠁⠗⠑⠁ |
| axis-x | placed | x | letter | no | 6 / 1-3-4-6 | ⠠⠭ |
| axis-y | dropped | y | letter | no | 6 / 1-3-4-5-6 | ⠠⠽ |
| x:1 | placed | 1 | number | no | 1 | ⠁ |
| x:2 | dropped | 2 | number | no | 1-2 | ⠃ |
| x:3 | dropped | 3 | number | no | 1-4 | ⠉ |
| x:4 | dropped | 4 | number | no | 1-4-5 | ⠙ |
| y:4 | placed | 4 | number | no | 1-4-5 | ⠙ |
| y:8 | placed | 8 | number | no | 1-2-5 | ⠓ |
| y:16 | placed | 16 | number | no | 1 / 1-2-4 | ⠁⠋ |

### riemann_left

Large print: LEFT SUM. Title braille source: left sum. Kind: riemann. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | left sum | word | no | 1-2-3 / 1-5 / 1-2-4 / 2-3-4-5 / (space) / 2-3-4 / 1-3-6 / 1-3-4 | ⠇⠑⠋⠞⠀⠎⠥⠍ |
| axis-x | placed | x | letter | no | 6 / 1-3-4-6 | ⠠⠭ |
| axis-y | dropped | y | letter | no | 6 / 1-3-4-5-6 | ⠠⠽ |
| x:1 | placed | 1 | number | no | 1 | ⠁ |
| x:2 | dropped | 2 | number | no | 1-2 | ⠃ |
| x:3 | dropped | 3 | number | no | 1-4 | ⠉ |
| x:4 | dropped | 4 | number | no | 1-4-5 | ⠙ |
| y:4 | placed | 4 | number | no | 1-4-5 | ⠙ |
| y:8 | placed | 8 | number | no | 1-2-5 | ⠓ |
| y:16 | placed | 16 | number | no | 1 / 1-2-4 | ⠁⠋ |

### riemann_right

Large print: RIGHT SUM. Title braille source: right sum. Kind: riemann. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | right sum | word | no | 1-2-3-5 / 2-4 / 1-2-4-5 / 1-2-5 / 2-3-4-5 / (space) / 2-3-4 / 1-3-6 / 1-3-4 | ⠗⠊⠛⠓⠞⠀⠎⠥⠍ |
| axis-x | placed | x | letter | no | 6 / 1-3-4-6 | ⠠⠭ |
| axis-y | dropped | y | letter | no | 6 / 1-3-4-5-6 | ⠠⠽ |
| x:1 | placed | 1 | number | no | 1 | ⠁ |
| x:2 | dropped | 2 | number | no | 1-2 | ⠃ |
| x:3 | dropped | 3 | number | no | 1-4 | ⠉ |
| x:4 | dropped | 4 | number | no | 1-4-5 | ⠙ |
| y:4 | placed | 4 | number | no | 1-4-5 | ⠙ |
| y:8 | placed | 8 | number | no | 1-2-5 | ⠓ |
| y:16 | placed | 16 | number | no | 1 / 1-2-4 | ⠁⠋ |

### riemann_mid

Large print: MID SUM. Title braille source: mid sum. Kind: riemann. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | mid sum | word | no | 1-3-4 / 2-4 / 1-4-5 / (space) / 2-3-4 / 1-3-6 / 1-3-4 | ⠍⠊⠙⠀⠎⠥⠍ |
| axis-x | placed | x | letter | no | 6 / 1-3-4-6 | ⠠⠭ |
| axis-y | dropped | y | letter | no | 6 / 1-3-4-5-6 | ⠠⠽ |
| x:1 | placed | 1 | number | no | 1 | ⠁ |
| x:2 | dropped | 2 | number | no | 1-2 | ⠃ |
| x:3 | dropped | 3 | number | no | 1-4 | ⠉ |
| x:4 | dropped | 4 | number | no | 1-4-5 | ⠙ |
| y:4 | placed | 4 | number | no | 1-4-5 | ⠙ |
| y:8 | placed | 8 | number | no | 1-2-5 | ⠓ |
| y:16 | placed | 16 | number | no | 1 / 1-2-4 | ⠁⠋ |

### polar_cardioid

Large print: CARDIOID. Title braille source: cardioid. Kind: polar. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | cardioid | word | no | 1-4 / 1 / 1-2-3-5 / 1-4-5 / 2-4 / 1-3-5 / 2-4 / 1-4-5 | ⠉⠁⠗⠙⠊⠕⠊⠙ |
| angle-0 | placed | 0 | number | no | 2-4-5 | ⠚ |
| angle-90 | dropped | 90 | number | no | 2-4 / 2-4-5 | ⠊⠚ |
| angle-180 | placed | 180 | number | no | 1 / 1-2-5 / 2-4-5 | ⠁⠓⠚ |
| angle-270 | placed | 270 | number | no | 1-2 / 1-2-4-5 / 2-4-5 | ⠃⠛⠚ |

### polar_rose

Large print: ROSE. Title braille source: rose. Kind: polar. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | rose | word | no | 1-2-3-5 / 1-3-5 / 2-3-4 / 1-5 | ⠗⠕⠎⠑ |
| angle-0 | placed | 0 | number | no | 2-4-5 | ⠚ |
| angle-90 | dropped | 90 | number | no | 2-4 / 2-4-5 | ⠊⠚ |
| angle-180 | placed | 180 | number | no | 1 / 1-2-5 / 2-4-5 | ⠁⠓⠚ |
| angle-270 | placed | 270 | number | no | 1-2 / 1-2-4-5 / 2-4-5 | ⠃⠛⠚ |

### parametric

Large print: PARAMETRIC. Title braille source: parametric. Kind: parametric. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | parametric | word | no | 1-2-3-4 / 1 / 1-2-3-5 / 1 / 1-3-4 / 1-5 / 2-3-4-5 / 1-2-3-5 / 2-4 / 1-4 | ⠏⠁⠗⠁⠍⠑⠞⠗⠊⠉ |
| start | placed | start | word | no | 2-3-4 / 2-3-4-5 / 1 / 1-2-3-5 / 2-3-4-5 | ⠎⠞⠁⠗⠞ |
| axis-x | placed | x | letter | no | 6 / 1-3-4-6 | ⠠⠭ |
| axis-y | dropped | y | letter | no | 6 / 1-3-4-5-6 | ⠠⠽ |
| x:-1 | dropped | -1 | number | no | 3-6 / 1 | ⠤⠁ |
| x:1 | dropped | 1 | number | no | 1 | ⠁ |
| y:-1 | dropped | -1 | number | no | 3-6 / 1 | ⠤⠁ |
| y:1 | placed | 1 | number | no | 1 | ⠁ |

### scatter

Large print: SCATTER. Title braille source: scatter. Kind: scatter. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | scatter | word | no | 2-3-4 / 1-4 / 1 / 2-3-4-5 / 2-3-4-5 / 1-5 / 1-2-3-5 | ⠎⠉⠁⠞⠞⠑⠗ |
| made-up | placed | made up | word | no | 1-3-4 / 1 / 1-4-5 / 1-5 / (space) / 1-3-6 / 1-2-3-4 | ⠍⠁⠙⠑⠀⠥⠏ |
| axis-x | placed | x | letter | no | 6 / 1-3-4-6 | ⠠⠭ |
| axis-y | dropped | y | letter | no | 6 / 1-3-4-5-6 | ⠠⠽ |
| x:2 | dropped | 2 | number | no | 1-2 | ⠃ |
| x:4 | dropped | 4 | number | no | 1-4-5 | ⠙ |
| x:6 | placed | 6 | number | no | 1-2-4 | ⠋ |
| x:8 | placed | 8 | number | no | 1-2-5 | ⠓ |
| y:2 | placed | 2 | number | no | 1-2 | ⠃ |
| y:6 | placed | 6 | number | no | 1-2-4 | ⠋ |
| y:10 | placed | 10 | number | no | 1 / 2-4-5 | ⠁⠚ |

### clt_pop

Large print: POPULATION. Title braille source: population. Kind: histogram. Config `numeric_indicator`: true.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | population | word | no | 1-2-3-4 / 1-3-5 / 1-2-3-4 / 1-3-6 / 1-2-3 / 1 / 2-3-4-5 / 2-4 / 1-3-5 / 1-3-4-5 | ⠏⠕⠏⠥⠇⠁⠞⠊⠕⠝ |
| y-25 | placed | 25 | number | yes | 3-4-5-6 / 1-2 / 1-5 | ⠼⠃⠑ |
| y-50 | dropped | 50 | number | yes | 3-4-5-6 / 1-5 / 2-4-5 | ⠼⠑⠚ |
| bin-0 | placed | 0 | number | yes | 3-4-5-6 / 2-4-5 | ⠼⠚ |
| bin-1 | placed | 1 | number | yes | 3-4-5-6 / 1 | ⠼⠁ |
| bin-2 | placed | 2 | number | yes | 3-4-5-6 / 1-2 | ⠼⠃ |
| bin-3 | placed | 3 | number | yes | 3-4-5-6 / 1-4 | ⠼⠉ |
| bin-4 | dropped | 4 | number | yes | 3-4-5-6 / 1-4-5 | ⠼⠙ |

### clt_n1

Large print: ONE DRAW. Title braille source: one draw. Kind: histogram. Config `numeric_indicator`: true.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | one draw | word | no | 1-3-5 / 1-3-4-5 / 1-5 / (space) / 1-4-5 / 1-2-3-5 / 1 / 2-4-5-6 | ⠕⠝⠑⠀⠙⠗⠁⠺ |
| y-25 | placed | 25 | number | yes | 3-4-5-6 / 1-2 / 1-5 | ⠼⠃⠑ |
| y-50 | dropped | 50 | number | yes | 3-4-5-6 / 1-5 / 2-4-5 | ⠼⠑⠚ |
| bin-0 | placed | 0 | number | yes | 3-4-5-6 / 2-4-5 | ⠼⠚ |
| bin-1 | placed | 1 | number | yes | 3-4-5-6 / 1 | ⠼⠁ |
| bin-2 | placed | 2 | number | yes | 3-4-5-6 / 1-2 | ⠼⠃ |
| bin-3 | placed | 3 | number | yes | 3-4-5-6 / 1-4 | ⠼⠉ |
| bin-4 | dropped | 4 | number | yes | 3-4-5-6 / 1-4-5 | ⠼⠙ |

### clt_n5

Large print: FIVE DRAWS. Title braille source: five draws. Kind: histogram. Config `numeric_indicator`: true.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | five draws | word | no | 1-2-4 / 2-4 / 1-2-3-6 / 1-5 / (space) / 1-4-5 / 1-2-3-5 / 1 / 2-4-5-6 / 2-3-4 | ⠋⠊⠧⠑⠀⠙⠗⠁⠺⠎ |
| y-25 | placed | 25 | number | yes | 3-4-5-6 / 1-2 / 1-5 | ⠼⠃⠑ |
| y-50 | dropped | 50 | number | yes | 3-4-5-6 / 1-5 / 2-4-5 | ⠼⠑⠚ |
| bin-0 | placed | 0 | number | yes | 3-4-5-6 / 2-4-5 | ⠼⠚ |
| bin-1 | placed | 1 | number | yes | 3-4-5-6 / 1 | ⠼⠁ |
| bin-2 | placed | 2 | number | yes | 3-4-5-6 / 1-2 | ⠼⠃ |
| bin-3 | placed | 3 | number | yes | 3-4-5-6 / 1-4 | ⠼⠉ |
| bin-4 | dropped | 4 | number | yes | 3-4-5-6 / 1-4-5 | ⠼⠙ |

### clt_n30

Large print: THIRTY DRAWS. Title braille source: thirty draws. Kind: histogram. Config `numeric_indicator`: true.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | thirty draws | word | no | 2-3-4-5 / 1-2-5 / 2-4 / 1-2-3-5 / 2-3-4-5 / 1-3-4-5-6 / (space) / 1-4-5 / 1-2-3-5 / 1 / 2-4-5-6 / 2-3-4 | ⠞⠓⠊⠗⠞⠽⠀⠙⠗⠁⠺⠎ |
| y-25 | placed | 25 | number | yes | 3-4-5-6 / 1-2 / 1-5 | ⠼⠃⠑ |
| y-50 | dropped | 50 | number | yes | 3-4-5-6 / 1-5 / 2-4-5 | ⠼⠑⠚ |
| bin-0 | placed | 0 | number | yes | 3-4-5-6 / 2-4-5 | ⠼⠚ |
| bin-1 | placed | 1 | number | yes | 3-4-5-6 / 1 | ⠼⠁ |
| bin-2 | placed | 2 | number | yes | 3-4-5-6 / 1-2 | ⠼⠃ |
| bin-3 | placed | 3 | number | yes | 3-4-5-6 / 1-4 | ⠼⠉ |
| bin-4 | dropped | 4 | number | yes | 3-4-5-6 / 1-4-5 | ⠼⠙ |

### tile_linear

Large print: LINEAR. Title braille source: linear. Kind: tile. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | linear | word | no | 1-2-3 / 2-4 / 1-3-4-5 / 1-5 / 1 / 1-2-3-5 | ⠇⠊⠝⠑⠁⠗ |

Tiles draw the title in build_tile, not through Plate._braille.

### tile_quadratic

Large print: QUADRATIC. Title braille source: quadratic. Kind: tile. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | quadratic | word | no | 1-2-3-4-5 / 1-3-6 / 1 / 1-4-5 / 1-2-3-5 / 1 / 2-3-4-5 / 2-4 / 1-4 | ⠟⠥⠁⠙⠗⠁⠞⠊⠉ |

Tiles draw the title in build_tile, not through Plate._braille.

### tile_cubic

Large print: CUBIC. Title braille source: cubic. Kind: tile. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | cubic | word | no | 1-4 / 1-3-6 / 1-2 / 2-4 / 1-4 | ⠉⠥⠃⠊⠉ |

Tiles draw the title in build_tile, not through Plate._braille.

### tile_sine

Large print: SINE. Title braille source: sine. Kind: tile. Config `numeric_indicator`: false.

| Name | Status | Text | Mode | Number sign | Dot numbers | Braille |
|---|---|---|---|---|---|---|
| title | placed | sine | word | no | 2-3-4 / 2-4 / 1-3-4-5 / 1-5 | ⠎⠊⠝⠑ |

Tiles draw the title in build_tile, not through Plate._braille.
<!-- END GENERATED BRAILLE TABLE -->

## What the guidelines ask, and what the plates do

These are the comparisons the review is for. Section numbers are from Guidelines and Standards for Tactile Graphics, 2022, unless a line names the signage guidelines.

**Code.** Unit 6 says technical graphics are transcribed in UEB and, separately, in Nemeth within UEB. When no technical notation is present, Nemeth-within-UEB preparation stays in UEB. These plates use Grade 1 UEB for titles, keys, axis letters, and numbers. They do not switch into Nemeth.

**Contractions.** BANA signage guideline 1.2 says signs are produced in contracted braille. These plates use signage dot sizes and uncontracted words. They are tactile graphics, and the project has not treated them as room signs. Whether the titles should be contracted is open.

**Grade-1 indicator.** The 2022 guidelines say the grade-1 indicator (dots 5-6) is required when a single lowercase letter is a label, and omitted when the letter is capitalized. Axis letters here are capitalized (dot 6, then the letter), which is why the indicator is absent. Titles are whole words, lowercase, with no grade-1 passage indicator.

**Number sign.** Multiple-quadrant axes omit it (6.6.2). Single-quadrant axes keep it (6.6.2.1). The binomial counts keep it, which matches the bar-graph row of the chart. A reader who knows literary braille will feel a digit with no number sign as the same shape as a letter (0 has the shape of j). The linear plate's narration says so.

**Minus sign.** Hyphen, dots 3-6, no dot-5 prefix. Example 6-10 asks for a transcriber's note when the dot-5 prefix is removed (6.6.1.3).

**Where a label sits.** 6.6.2.3 says that on the x-axis, dots 1-2-3 of the first digit align with the tick, and a minus sign sits to the left of the tick; on the y-axis, dots 2-5 of the number align with the tick. The generator does not do that alignment. `try_braille` tries four distances (9, 12, 15, and 18 mm) and a short list of directions from the tick or the point, and drops the label when none of those spots is clear. Dropped names are in the table. The y-axis letter is among the dropped labels on some plates. The word "touch" on the tangent plate is dropped. The cone remains.

**Ticks.** 6.6.2.2 and 3.4.3.4 say tick marks should extend 1/4 inch (6 mm) on each side of the axis. `tick_each_side` in `site/spec.json` is 4 mm. `docs/DESIGN.md` records that choice: on a window about 50 mm tall, 6 mm ticks start to become the drawing. Arrowheads are only on the increasing end of each axis. 6.6.2.2 places arrowheads beyond the grid. There is no full grid.

**Grid.** 3.4.3.9 recommends that grid lines be no closer than 3/8 inch (1 cm) so a grid is not mistaken for an area texture. 6.6.2.2 says grid lines should be the least distinct lines, axes stronger than the grid, and the plotted line the strongest. This set has no grid. The axis is a flat bar 2.0 mm wide and 1.35 mm tall. The cord radius is 1.30 mm, so the cord stands taller than the axis.

**Points.** 6.6.2.2 says a plotted point should not be smaller than 1/8 inch (3 mm) in diameter, and that microcapsule and computer-embossed graphics need about 1/8 inch (3 mm) of blank space around a point so it is distinct from the line it sits on. Bead diameter is 3.1 mm (`bead_radius` 1.55 mm). `docs/DESIGN.md` says the blank around a bead is about 3 mm. Cones that mark a zero or a point of tangency sit on the cord. The design note calls that a deviation, because a gap in the cord would make the function feel broken.

**Keys.** The legend plate is first and carries the texture names. Plates with more than one series also carry a key band (the `key-*` rows in the table). 5.7 describes the order and content of a key on a tactile graphic. The keys here are a short sample of the texture plus a Grade 1 word.

**Clear space.** 2.11: clutter is components too close together, and clarity comes from a break between textures, with an exception where the contrast in height is already clear. 2.18 asks for consistent textures. 2.22 asks for a variety of heights. The set uses one texture per role, listed in `docs/DESIGN.md`.

## Questions

Please answer in the form. Short answers are useful. A correction to a specific row of the table is more useful than a general remark, and a general remark is welcome too.

1. Should math labels on these plates be Grade 1 UEB, or Nemeth within UEB? The build in the table is Grade 1 UEB. US K-12 mathematics is often Nemeth within UEB. BANA's 2022 unit presents both.
2. Is the number-sign split right: omitted on multi-quadrant axes (6.6.2), kept on single-quadrant axes (6.6.2.1), and kept on the binomial counts? The binomial plate is a bar chart. The chart at the front of the unit marks bar graphs "Yes".
3. Is the minus sign (dots 3-6, no dot-5 prefix) acceptable if `docs/DESIGN.md` is the transcriber's note example 6-10 asks for, or do the plates need a different sign?
4. Axis letters are capitalized, so the grade-1 indicator is omitted. Is that the right treatment of x and y?
5. Titles are lowercase, uncontracted, with no grade-1 passage indicator. Signage guideline 1.2 requires contracted braille on signs. Are lowercase uncontracted titles acceptable on these graphics?
6. Labels are placed 9 to 18 mm off the tick, in a direction that misses the cord, and dropped when no such spot exists. 6.6.2.3 describes a different alignment (dots 1-2-3 or dots 2-5 on the tick). Is the placement on these plates acceptable?
7. Ticks extend 4 mm on each side. 6.6.2.2 asks for 6 mm. On a window about 50 mm tall, which length do you want?
8. There is no full grid. Is that a problem, given 3.4.3.9 and 6.6.2.2?
9. Beads are 3.1 mm across. Cones sit on the cord, without the blank space 6.6.2.2 describes for a point on an embossed line. Is that deviation acceptable?
10. The normal plate's key says "half", "one", and "wide" for sigma 0.5, 1, and 1.5. The encoder has no decimal point. Do 0.5 and 1.5 need to be braille digits, on this plate or on a second card?
11. Some axis letters and the word "touch" are in the table as `dropped`. Do the missing axis letters need a key? Is the cone enough where the word "touch" was dropped?
12. Cell pitch is 6.50 mm and dot height is 0.60 mm, inside the signage ranges. What pitch and height do you want on this plastic?
13. Is there a label in the table that would mislead a braille reader? Name the plate and the row.

## Feedback form

| Field | Entry |
|---|---|
| Reviewer name | |
| Role (certified transcriber, TVI, or other) | |
| Credential, if you want it recorded | |
| Date | |
| Did you have a physical print, or only this file? | |
| Commit or date of the packet you reviewed | |

| # | Answer |
|---|---|
| 1 | |
| 2 | |
| 3 | |
| 4 | |
| 5 | |
| 6 | |
| 7 | |
| 8 | |
| 9 | |
| 10 | |
| 11 | |
| 12 | |
| 13 | |

Rows in the table you would change (plate, label name, what it should be):

Anything else:

May a later write-up quote your answers? The study plan says a comment is quoted only with permission, and only if it cannot identify the speaker. Yes or no: ______

Name to attach to a quote, or "no name": ______
