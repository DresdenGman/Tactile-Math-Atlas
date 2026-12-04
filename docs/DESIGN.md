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
- Two dovetails. The pair sits at y = 38 mm and y = 86 mm, not symmetric, so a flipped plate will not chain. The slot is 0.35 mm larger per side than the tongue. This clearance is a guess for a 0.4 mm nozzle. TODO(Dresden): record whether the dovetails slide.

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

There is no full grid on the Cartesian plates. A light grid is easy to confuse with an area texture (BANA 3.4.3.9). The two polar plates are the exception: a cardioid and a rose need rings and rays, or the angle cannot be felt. Those rings and rays use the low axis texture. The cord stays taller. The integral plate uses a field of raised dots for the region under the curve, which is an area texture, kept lower than the cord.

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

Cell pitch is 6.50 mm rather than the paper 6.2 mm so fused filament has less chance of bridging neighbors. A transcriber who wants literary pitch can change one constant and regenerate. TODO(Dresden): preferred dot pitch and height.

Labels are Grade 1 UEB, lowercase, uncontracted. There is no grade-1 passage indicator. Axis letters are capitalized (dot 6, then the letter), which is why they do not also carry the grade-1 indicator. Negatives use the hyphen, dots 3-6, without a dot-5 prefix. BANA's Cartesian example calls that omission out and asks for a transcriber's note (2022, example 6-10, rule 6.6.1.3). This file is that note. It is not a certification.

Multi-quadrant graphs omit the numeric indicator on the axes (6.6.2). The binomial counts and the zeta magnitudes are one-quadrant plots, so they keep it (6.6.2.1). A reader who knows literary braille will feel the digit for 0 as the same shape as the letter j. That is what the omission does. The scripts say so on the linear plate.

Some labels are dropped when they would land on a cord. The note for each plate lists them under "Labels that did not fit." The y-axis letter is tried beside the arrowhead and, if that fails, once more a little lower after the tick numbers are placed, so it never takes a tick number's place. It is still dropped on the exponential, tangent, integral, scatter, and parametric plates. The word "touch" is dropped on the tangent plate; the cone is still there. TODO(Dresden): whether dropped axis labels need a key.

Large print is DejaVu Sans Bold. The generator refuses a size whose capital I is thinner than 1.5 mm. Titles are sized to fit an 88 mm width at a 7.2 mm cap, which clears that stem. The 9.5 mm gap between braille and raised print is the signage separation (guideline 5.3), applied to the title pair. Tick labels are not given another 9.5 mm from the axis, because a graph would not fit. They are kept off the cord by a smaller pad. That is the tactile-graphics rule (clear space, section 2.11) rather than the signage rule, and the two are not the same document.

## UEB by default, Nemeth as an experiment

The committed plates are Grade 1 UEB. BANA's 2022 tactile-graphics guidance presents technical graphics in UEB and, separately, in Nemeth within UEB. In US K-12, mathematics is often Nemeth. This repository still does not choose between them.

`tactile-math generate --braille-code ueb|nemeth` and the same flag on `custom` and `all` select the code. The default is `ueb`. `site/spec.json` carries `"braille_code": "ueb"` and a `nemeth` sign table written from the Python constants. The browser page has the same control. On that page, Nemeth changes the tick numbers. For a function of x, a math-label field shows the cell sequence and does not emboss it. For an AP plate with a `nemeth_label`, Nemeth also embosses that label, as the Python `--braille-code nemeth` build does.

The encoder follows The Nemeth Braille Code for Mathematics and Science Notation 2022, Braille Authority of North America. The file used here is the PDF the BANA Nemeth page linked as the 2022 code, updated April 2025:

- https://www.brailleauthority.org/nemeth-code
- https://www.brailleauthority.org/sites/default/files/2025-01/Nemeth_2022_3.pdf

Dot numbers are Appendix D of that PDF. The tests name the examples they copy: 3-5, 3-6, 3-11, 3-12, 3-13, 3-14, 3-15, 3-19, 3-25, 3-50, 3-51, 3-53, 3-84 (the `c = -4` portion), 10-14, 13-1, and 14-64. `y = x^2` and `64/3` are compositions of those rules, and the tests say so. Rule 3 §3.1.2 puts Nemeth digits in the lower part of the cell. §3.3.1 puts a numeric indicator at the start of a numeral and after a minus that starts a line or follows a space. §3.4.1 drops the indicator when a number is unspaced after a plus sign, a superscript indicator, a fraction indicator, or an operation minus. Signs of comparison are spaced. The fraction indicators are the simple horizontal pair from Rule 13.

What the encoder does not do: UEB/Nemeth switch indicators (`_%` and `_:`), Greek letters, radicals, matrices, spatial arithmetic, subscripts, and parentheses after a function name. A plate label is the Nemeth cells alone, not a Nemeth passage inside a UEB sentence. A transcriber may want the switch indicators. Axis letters stay a dot-6 capital plus the letter, which is the Nemeth single capitalization indicator (Rule 5 and Appendix D item 63, dot 6) and the same cell the UEB plates already use.

Nothing in the tests is a certification. A certified transcriber has not reviewed the encoder or the plates.

TODO(Dresden): UEB or Nemeth for the math labels, with a teacher of the visually impaired.

## AP plates

These twelve plates use the same chrome as the rest of the chain. They have not been printed. No student has used them. The sampling plates are full plates, not swap-frame tiles, because a histogram and its numerals do not fit the 74 by 52 mm tile.

Course names were checked against College Board pages fetched for this revision:

- AP Calculus AB and BC Course and Exam Description, Effective Fall 2019, https://apstudents.collegeboard.org/sites/default/files/2019-05/ap-calculus-ab-bc-course-and-exam-description.pdf and the unit table on https://apcentral.collegeboard.org/courses/ap-calculus-ab . Unit 6 is Integration and Accumulation of Change. Topic 6.2 is Approximating Areas with Riemann Sums. Unit 8 is Applications of Integration. Unit 9, BC only, is Parametric Equations, Polar Coordinates, and Vector-Valued Functions. Topic 9.1 is parametric equations. Topic 9.7 is polar coordinates.
- AP Statistics Course and Exam Description, Effective Fall 2026, https://apcentral.collegeboard.org/media/pdf/ap-statistics-course-and-exam-description.pdf . Unit 5 is Regression Analysis. Topic 5.5 is Least-Squares Regression. Unit 2 is Probability, Random Variables, and Probability Distributions. Topic 2.12 is Sampling Distributions and the Central Limit Theorem.
- The Fall 2019 Statistics description, https://apstudents.collegeboard.org/sites/default/files/2019-05/ap-statistics-course-and-exam-description.pdf , called the regression material Unit 2, Exploring Two-Variable Data, and put sampling distributions for sample means in Unit 5, topic 5.7. Both names are in the plate notes.

The integral and the three Riemann plates share y = x² on [0, 4]. The integral of x² there is 64/3. Left endpoints give 0, 1, 4, 9 and the sum 14. Right endpoints give 1, 4, 9, 16 and the sum 30. Midpoints give 0.25, 2.25, 6.25, 12.25 and the sum 21. The rectangles are flat slabs. The cord is the curve. The first left rectangle has height 0, so that interval is an open frame whose top rail clears the cord. A filled rectangle under 6 mm is drawn at 6 mm, and each filled rectangle is at least 3 mm taller than the previous one, so a few short rectangles are taller than the true sample.

The cardioid is r = 1 + cos θ. The rose is r = cos(2θ), with a negative r drawn in the opposite direction. The parametric plate is x = cos t, y = sin t. Arrows outside the cord point along (−sin t, cos t). A bead marks t = 0. The word "start" sits off the cord, to the right of the bead and just above the x-axis arrowhead, nearer the bead than any direction arrow. The tone follows t, not left-to-right x, because the circle is not a function of x. Pitch still follows y.

The scatter points are (1, 3), (2, 2), (3, 3), (4, 6), (5, 7), (6, 6), (7, 7), (8, 10). They were chosen. The residuals from y = x + 1 are +1, −1, −1, +1, +1, −1, −1, +1, which sum to 0 and are orthogonal to x, so the least-squares line is exactly y = x + 1. The large print says MADE UP. The braille says made up.

The population is the weights 9, 5, 3, 2, 1 on the values 0, 1, 2, 3, 4. The mean is 21/20. The variance is 579/400. Sampling distributions are the exact n-fold convolution of those weights, in integers. There is no random seed. The population and the n = 1, 5, and 30 plates share one vertical scale, described below.

The graph on these twelve plates uses the open field between the title and the scale bar, so the drawing is not confined to a small band in the middle. The title, notch, home dome, label window, and scale bar stay in the same places as on the earlier plates.

Bar length for the sampling plates is distance up the plate from a baseline, on one shared scale (50 percent is full length) for the population and for n = 1, 5, and 30. Bins are one fifth wide and centered on multiples of one fifth, so a bar for a value of exactly 0, 1, 2, 3, or 4 sits on its tick (bins whose left edge was the multiple drew those bars 0.1 to the right). The bars are a flat slab with bumps, not the axis line (sections 2.18 and 6.6.2.2: the data mark is a different texture from the axis, and it is the thing you measure). The gap between adjacent bar slots is at least 2 mm (section 2.11). Bar width is not data. On the population and n = 1 plates the five bars are far apart, so each is 6.2 mm wide, matching the 6 mm raised width of the Riemann rectangles. On the n = 5 and n = 30 plates neighboring bins touch, and on the shared 0 to 4 axis a one-fifth bin is a 4.1 mm slot, so those bars stay 2.05 mm wide with a 2.05 mm gap. A coarser bin would widen them, but bins of 1/4 or 1/3 alias the n = 5 lattice (means fall on multiples of 1/5) and make a false spike, and 2/5 leaves n = 30 with four bars. Whether 2 mm bars can be told apart by touch needs a print and a reader. TODO(Dresden): confirm with a TVI or transcriber.

The integral's dots fill from just after x = 0 to just before x = 4. They stay lower than the cord. Large print AREA and braille "area" name them (section 5.7). There is no unlabeled swatch above the graph. Riemann rectangles keep at least a 2 mm gap and a raised width of at least 6 mm. The zero left-endpoint interval is an open stippled frame: its top rail clears the cord by 2 mm, and domes on that rail are a different texture from the filled slabs (sections 2.11, 2.18, and 6.6.2.2). A filled rectangle under 6 mm is drawn at 6 mm, and each filled rectangle is at least 3 mm taller than the one before it, so the short ones are not to scale. The cord is round and taller than the slabs (6.6.2.2).

The polar grid is two rings and eight spokes, thinner and lower than the cord, so it is not an area texture and not the curve (3.4.3.9, 6.6.2.2). An angle number is placed only straight past the end of its own spoke. On both polar plates 90 and 270 do not fit there (the scale bar and the title clearance), so they are listed as dropped rather than slid beside a neighboring spoke. Scatter points are domes at least 3 mm across, and the ladder stops about 3 mm short of each dome (6.6.2.2). The word "start" on the parametric plate sits off the cord (2.11).

The browser builder generates these twelve meshes too, in `site/js/ap-plates.js`, from the catalog entries in `config/models.json`. The sampling distributions are the same exact convolution, in BigInt, so n = 30 does not lose precision. `tests/test_browser_parity.py` builds each plate with those modules in Node and compares it with Python: volume to 1e-4 cubic millimeters, bounding box, every braille dot, the placed and dropped labels, and the vertex count. The vertex count is exact on nine plates. The cardioid, rose, and parametric plates are allowed 20 vertices, because V8's `Math.cos` and `Math.sin` differ from the platform libm in the last bit on a few percent of the samples. A Nemeth build of four of the plates is compared the same way. `tests/test_ap.py` builds the twelve plates in Python and checks the manifold, the bounding box, and the title dots.

## Math, per plate

Scales are in the generated notes. Isotropic plates use the same millimeters per unit on both axes, so a slope of 1 is 45 degrees. Where the window is not square in math units, the drawing is letterboxed rather than stretched.

- **Linear.** y = x on [−2, 2]. The teaching picture is the diagonal.
- **Quadratic.** y = x². The minimum is the origin. y goes slightly below 0 so the axis is not the edge of the window.
- **Cubic.** y = x³. The flatness at the origin is the inflection, f″(0) = 0.
- **Sine and cosine.** One period, −π to π, isotropic, so the wave is long relative to its height. That is the true shape, not an exaggerated textbook sketch. Sine is the cord. Cosine is the beads.
- **Exponential and log.** exp(x) and ln(x), plus y = x as the ladder. Log is only drawn for x > 0. The exponential leaves the top of the window. Equal scales are what make the mirror claim true. `log` in the expression language is the natural log.
- **Tangent.** y = x² and y = 2x − 1. They meet at (1, 1). The derivative of x² is 2x.
- **Normal.** Three densities, means 0, σ = 0.5 (ladder, braille "half"), σ = 1 (cord, "one"), σ = 1.5 (beads, "wide"). Heights are the actual density values, so the narrow bell is tall. Vertical scale is fit to the window. The area under each curve is 1. A finger cannot total that area. The plate shows height and spread only. The words half / one / wide are a compromise: a decimal in braille plus the 9.5 mm gap did not fit in the key band. TODO(Dresden): whether 0.5 and 1.5 need to be braille digits.
- **Binomial.** P(K = k) for n = 10, p = 0.5. Bar height is proportional to the probability, with a 1.7 mm minimum so a near-zero bar still exists. That floor exaggerates the tails. The cord behind the bars is the Normal(5, 2.5) density in its own lane, not a wire floating over the blocks. Blocks encode probability as vertical height. The cord encodes the same idea as position on the plate. The narration says both.
- **Paraboloid.** z = x² + y². The center is the floor. Relief is 12 mm. The horizontal scale and the height scale are not equal. The post at the near left has rings at about one third, two thirds, and the full relief.
- **Saddle.** z = x² − y². The cone marks the pass. It is a finder, not a spike in the function. Display height shifts the raw range so the low corners sit on the floor of the relief.
- **Wave.** z = sin(x) cos(y) on [−π, π]². The tone file is the slice nearest y = 0.
- **Zeta line.** |ζ(½ + it)| for t from 10 to 40, mpmath at 12 decimal places, 501 samples. Zeros are local minima below 0.2, not typed in from a table. The test checks they land within 0.15 of 14.134725, 21.022040, 25.010858, 30.424876, 32.935062, and 37.586178. Vertical scale is fit to the window. This is a picture of the modulus.
- **Zeta surface.** σ from 0.12 to 0.92, t from 12 to 30, a 48 × 36 grid. Height is log(1 + |ζ|), then stretched to 12 mm. The log is there so the trenches are not drowned by peaks. The pole at s = 1 is outside the window. It is a visualization. It is not a computation of new zeros and not an argument about the Riemann hypothesis.

Expressions are parsed with a small allow-list (`expr.py`). The generator does not call Python `eval`.

## Sound

Each trace is a stereo WAV. Time runs left to right. Frequency runs two octaves from 196 Hz, mapped across the vertical range of that file. A quiet noise layer plays while the value is negative, and a short click marks a sign change. Bar charts are separate notes. Several series on one plate play in order, with a gap, not on top of each other.

This mapping is the one Desmos documents for audio trace, and the one Perkins School for the Blind teaches against tactile graphs. The samples are not copied from either. The file is a fixed sweep. It does not follow a finger. A sensor, or a teacher pressing play, would be a later version.

Spoken files are eSpeak NG, en-us, 148 words per minute. They are intelligible and flat. They are not a substitute for a person.

## NFC tags and QuietFrame

A plate can carry an NFC sticker. Reading it makes a voice explain the plate. The format, "Atlas tag v1", is one NDEF message with two records:

1. A URI record: the GitHub page of the plate's tour, `audio/scripts/<id>.txt`. A phone with no app opens it, and a screen reader reads it. GitHub Pages is off, so the address does not depend on it.
2. An NFC Forum external-type record, type `dresdengman.github.io:tma1`, payload the plate id. The tag page and QuietFrame use this record. They never speak or display text from the tag, only the vetted tour for a known id.

`tactile-math tags` writes `tags/manifest.json` and `tags/ndef/<id>.ndef`. The longest message is 132 bytes (computed), under the 137-byte limit used here; an NTAG213 has 144 bytes of user memory (NXP datasheet). The manifest records the SHA-256 of each plate's script, narration, and tone file, so a reader can tell when its copy is stale. `tests/test_tags.py` rebuilds the manifest and fails if the committed one differs.

Where the sticker goes, from `site/spec.json` (specification, not tried on a print): a sticker of 12 mm or less inside the label window, whose opening is 14.4 mm; or one of 22 mm or less on the underside, centred below the window, 1.0 mm from the edges and clear of the dovetail sockets; on a tile, 12 mm or less on the underside. The plate geometry does not change. The window stays an empty frame so the sticker is a choice, not something the STL claims.

`site/tag.html` reads and writes tags with Web NFC, which only Chrome on Android offers, on an https page. It plays the narration and then the tone. Without Web NFC it offers a plate list instead.

QuietFrame can speak a tag's tour on its host computer, from a USB reader or from any reader that posts to its service. That code lives in the QuietFrame repository, with its own documentation. The glasses themselves have no NFC radio, and nothing here says they do. A handheld reader built from the glasses' ESP32 board and a PN532 module is a written proposal there, not built.

The criteria this work was held to are in [docs/nfc/ACCEPTANCE.md](nfc/ACCEPTANCE.md). No tag has been written or read, and no phone, reader, or student has tried any of this. TODO(Dresden): the physical checks in section F of that file.

## Generator

`manifold3d` does the booleans. Curves are tubes of spheres and cylinders. Surfaces are heightfields with sides and a floor, checked for positive volume. STL triangles are sorted so two runs write the same bytes. The linear plate is rebuilt twice in the tests.

The browser tool in `site/generate.html` uses the same braille table and the same plate size. For a function of x it writes the cartesian plate without a legend key or marked points. For the twelve AP plates it follows the Python builders step for step. The parity test above is a comparison of two programs, not a print test. `tactile-math custom` and `tactile-math generate` still write the committed files.

Large-print outlines come from DejaVu through Matplotlib's font path. See `NOTICE.md`.

## What the renders are

`media/renders/` is a software rasterizer: flat shading, two lights, a soft shadow from the silhouette. No GPU. The caption on each image says it is not a photograph. The hero sheet repeats the per-image caption, which is slightly noisy. The geometry is the same file the tests load.
