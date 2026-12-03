# Design

Version 0.1. Decisions, the standards they lean on, and the places they fall short. Math notes for each plate are also in `models/notes/`.

## One plate, then the function

The body is 120 × 120 × 4 mm. Right-hand dovetails stick out about 5.2 mm, so the bounding box is about 125 × 120 mm. That fits the brief of a ~120 mm plate and a 150 mm test limit in CI.

Every full plate has the same chrome:

- A notch on the near edge, right of center, so "toward you" is a touch fact.
- A clipped far-right corner, so a plate turned 180 degrees does not feel the same.
- A home dome at the near left, smaller than an origin dome.
- Braille title, then large print above it.
- A 20 mm scale bar and the large-print digits 20.
- An empty square frame, 18 mm, for a future sticker. The STL does not contain a QR code or an NFC antenna.
- Two dovetails. The pair sits at y = 38 mm and y = 86 mm, not symmetric, so a flipped plate will not chain. The slot is 0.35 mm larger per side than the tongue. This clearance is a guess for a 0.4 mm nozzle. TODO(Dresden): print two plates and write down whether they slide. If they do not, change `dovetail_clearance` in `src/tactile_math/spec.py` and regenerate. Do not sand braille to make a joint fit.

The swap frame is the same chrome plus a bay. Tiles are 74 × 52 × 3.2 mm, with three holes and a larger clipped corner than the bay's solid corner, so the corner cannot bind. Radial pin clearance is 0.50 mm (pin radius 1.85, hole radius 2.35). Also untested.

## Textures

BANA's tactile-graphics guidance asks for a small number of line styles, used consistently, with the plotted line stronger than the axis and a key somewhere the reader can find (Guidelines and Standards for Tactile Graphics, 2022, sections 2.18, 2.22, 5.7, 6.6.2.2). This set uses five, and the legend plate is plate one:

| Texture | Feel | Role |
|---|---|---|
| Flat bar, 2.0 mm wide, 1.35 mm tall | Low, rectangular | Axes and ticks |
| Round cord, radius 1.30 mm | Tall, smooth | The main function |
| Beads, diameter 3.1 mm, 6.4 mm apart | Separate bumps | A second function |
| Crossbars, 7 mm long, every 4.2 mm | A ladder | A reference line, usually y = x |
| Cone | A point | A zero, or the point of tangency |
| Dome | A round bump | The origin, where both axes exist |

Beads are at least 3 mm across, which is the BANA floor for a point symbol on an embossed graphic (6.6.2.2). The blank space around a bead is about 3 mm. Cones sit on the cord on purpose: a tangent has to touch the curve, and a zero is the cord meeting the axis. BANA asks for blank space around a point on microcapsule graphics. Height does the separating here, because cutting a gap in the cord would make the function feel broken. That is a deviation, and a transcriber may disagree.

Ticks extend 4 mm on each side of the axis. BANA 6.6.2.2 asks for 6 mm. On a window about 50 mm tall, 6 mm ticks start to become the drawing. Arrowheads are only on the increasing end of each axis, to save that same margin. Both are written down here so they are not silent.

There is no full grid. A light grid is easy to confuse with an area texture (BANA 3.4.3.9).

## Braille

Constants in `spec.py`:

| | This set | Signage range (ADA 703.3.1 and BANA signage, 2023) | Paper nominal (NLS Spec 800, 2008, §3.2) |
|---|---|---|---|
| Dot diameter | 1.55 mm | 1.5–1.6 | 1.44 |
| Dot height | 0.60 mm | 0.6–0.9 | 0.48 |
| Within a cell | 2.40 mm | 2.3–2.5 | 2.34 |
| Between cells | 6.50 mm | 6.1–7.6 | 6.2 |
| Between lines | 10.16 mm | 10.0–10.2 | 10.0 |

The brief asked for a dot height around 0.5 mm, which is the paper figure. These objects are rigid plastic, so the generator uses 0.60 mm, the bottom of the signage range. Dots are spherical caps, not cylinders, because the signage guideline asks for a domed profile (guideline 5.1).

Cell pitch is 6.50 mm rather than the paper 6.2 mm so fused filament has less chance of bridging neighbors. A transcriber who wants literary pitch can change one constant and regenerate. TODO(Dresden): ask a braille reader which pitch they actually prefer before a study. Do not guess from a successful-looking render.

Labels are Grade 1 UEB, lowercase, uncontracted. There is no grade-1 passage indicator. Axis letters are capitalized (dot 6, then the letter), which is why they do not also carry the grade-1 indicator. Negatives use the hyphen, dots 3-6, without a dot-5 prefix. BANA's Cartesian example calls that omission out and asks for a transcriber's note (2022, example 6-10, rule 6.6.1.3). This file is that note. It is not a certification.

Multi-quadrant graphs omit the numeric indicator on the axes (6.6.2). The binomial counts and the zeta magnitudes are one-quadrant plots, so they keep it (6.6.2.1). A reader who knows literary braille will feel the digit for 0 as the same shape as the letter j. That is what the omission does. The scripts say so on the linear plate.

Some labels are dropped when they would land on a cord. The note for each plate lists them under "Labels that did not fit." The y-axis letter is dropped on the exponential, tangent, and normal plates. The word "touch" is dropped on the tangent plate; the cone is still there. TODO(Dresden): a transcriber should decide whether a missing y label needs a key instead.

Large print is DejaVu Sans Bold. The generator refuses a size whose capital I is thinner than 1.5 mm. Titles are sized to fit an 88 mm width at a 7.2 mm cap, which clears that stem. The 9.5 mm gap between braille and raised print is the signage separation (guideline 5.3), applied to the title pair. Tick labels are not given another 9.5 mm from the axis, because a graph would not fit. They are kept off the cord by a smaller pad. That is the tactile-graphics rule (clear space, section 2.11) rather than the signage rule, and the two are not the same document.

Nemeth Code is not implemented. BANA 2022 presents both UEB and Nemeth for technical graphics. US high-school math is often Nemeth inside UEB. TODO(Dresden): decide with a teacher of the visually impaired before anyone calls these labels finished.

## Math, per plate

Scales are in the generated notes. Isotropic plates use the same millimeters per unit on both axes, so a slope of 1 is 45 degrees. Where the window is not square in math units, the drawing is letterboxed rather than stretched.

- **Linear.** y = x on [−2, 2]. The teaching picture is the diagonal.
- **Quadratic.** y = x². The minimum is the origin. y goes slightly below 0 so the axis is not the edge of the window.
- **Cubic.** y = x³. The flatness at the origin is the inflection, f″(0) = 0.
- **Sine and cosine.** One period, −π to π, isotropic, so the wave is long relative to its height. That is the true shape, not an exaggerated textbook sketch. Sine is the cord. Cosine is the beads.
- **Exponential and log.** exp(x) and ln(x), plus y = x as the ladder. Log is only drawn for x > 0. The exponential leaves the top of the window. Equal scales are what make the mirror claim true. `log` in the expression language is the natural log.
- **Tangent.** y = x² and y = 2x − 1. They meet at (1, 1). The derivative of x² is 2x.
- **Normal.** Three densities, means 0, σ = 0.5 (ladder, braille "half"), σ = 1 (cord, "one"), σ = 1.5 (beads, "wide"). Heights are the actual density values, so the narrow bell is tall. Vertical scale is fit to the window. The area under each curve is 1. A finger cannot total that area. The plate shows height and spread only. The words half / one / wide are a compromise: a decimal in braille plus the 9.5 mm gap did not fit in the key band. TODO(Dresden): if a reader needs the digits 0.5 and 1.5 in braille, the key has to move to a second plate.
- **Binomial.** P(K = k) for n = 10, p = 0.5. Bar height is proportional to the probability, with a 1.7 mm minimum so a near-zero bar still exists. That floor exaggerates the tails. The cord behind the bars is the Normal(5, 2.5) density in its own lane, not a wire floating over the blocks. Blocks encode probability as vertical height. The cord encodes the same idea as position on the plate. The narration says both.
- **Paraboloid.** z = x² + y². The center is the floor. Relief is 12 mm. The horizontal scale and the height scale are not equal. The post at the near left has rings at about one third, two thirds, and the full relief.
- **Saddle.** z = x² − y². The cone marks the pass. It is a finder, not a spike in the function. Display height shifts the raw range so the low corners sit on the floor of the relief.
- **Wave.** z = sin(x) cos(y) on [−π, π]². The tone file is the slice nearest y = 0.
- **Zeta line.** |ζ(½ + it)| for t from 10 to 40, mpmath at 12 decimal places, 501 samples. Zeros are local minima below 0.2, not typed in from a table. The test checks they land within 0.15 of 14.134725, 21.022040, 25.010858, 30.424876, 32.935062, and 37.586178. Vertical scale is fit to the window. This is a picture of the modulus.
- **Zeta surface.** σ from 0.12 to 0.92, t from 12 to 30, a 48 × 36 grid. Height is log(1 + |ζ|), then stretched to 12 mm. The log is there so the trenches are not drowned by peaks. The pole at s = 1 is outside the window. It is a visualization. It is not a computation of new zeros and not an argument about the Riemann hypothesis.

Expressions are parsed with a small allow-list (`expr.py`). The generator does not call Python `eval`.

## Sound

Each trace is a stereo WAV. Time runs left to right. Frequency runs two octaves from 196 Hz, mapped across the vertical range of that file. A quiet noise layer plays while the value is negative, and a short click marks a sign change. Bar charts are separate notes. Several series on one plate play in order, with a gap, not on top of each other.

This mapping is the one Desmos documents for audio trace, and the one Perkins School for the Blind teaches against tactile graphs. The samples are not copied from either. A fixed file cannot follow a finger that pauses. That would need a sensor or a teacher pressing play. Round 2, not this version.

Spoken files are eSpeak NG, en-us, 148 words per minute. They are intelligible and flat. They are not a substitute for a person.

## QuietFrame, as a proposal

QuietFrame already treats spoken output as the interface for a blind or low-vision user. These plates already have stable ids and a WAV per id.

A possible later link: a sticker or an NFC tag in the empty window carries the id. A phone, or a future QuietFrame companion, plays `audio/narration/<id>.wav` and then the tone file. This repository does not read tags, does not talk to the glasses, and does not claim the current hardware has an NFC radio or a particular audio jack. The window is empty so that claim cannot be smuggled in as geometry.

## Generator

`manifold3d` does the booleans. Curves are tubes of spheres and cylinders. Surfaces are heightfields with sides and a floor, checked for positive volume. STL triangles are sorted so two runs write the same bytes. The linear plate is rebuilt twice in the tests.

The browser tool in `site/generate.html` uses the same braille table and the same plate size, and writes a simpler mesh. It is a preview for a teacher. `tactile-math custom` is the tested path.

Large-print outlines come from DejaVu through Matplotlib's font path. See `NOTICE.md`.

## What the renders are

`media/renders/` is a software rasterizer: flat shading, two lights, a soft shadow from the silhouette. No GPU. The caption on each image says it is not a photograph. The hero sheet repeats the per-image caption, which is slightly noisy. The geometry is the same file the tests load.
