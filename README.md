# Tactile Math Atlas

**A graph you can read with your hands, hear left to right, and have explained aloud.**

Twenty-seven 3D-printable plates and four swap-in tiles for blind and low-vision high-school and college students, from y = x to the Riemann zeta function, AP Calculus, and AP Statistics. Every plate has the same layout, a spoken tour, and a tone file that plays the curve. One command rebuilds every file from code.

![Six plates, rendered from the generated meshes](media/renders/hero.png)

> [!IMPORTANT]
> **Every picture on this page is a render of a mesh, not a photograph of a print.** Nothing here has been printed and measured, reviewed by a certified braille transcriber, walked with VoiceOver, TalkBack or NVDA by a person, or tried with a blind or low-vision student. The plan for that is [docs/USER_TESTING_PROTOCOL.md](docs/USER_TESTING_PROTOCOL.md). Until a real test is recorded in this repository, treat the plates as a design proposal.

---

## The idea in three pictures

### 1. Learn the layout once

A sighted reader takes in a graph at a glance. A tactile reader builds it up piece by piece with the fingers, so a plate that is new in *layout* costs time before any maths happens. Here every plate uses the same layout. The notch faces you, the home dome is near left, the title is in the same place, and the axes are always the low flat bars. After the first plate, a new plate is only a new curve.

![The fixed layout, called out on the linear plate](media/readme/anatomy.png)

<table>
<tr>
<td width="46%"><img src="media/renders/legend-top.png" alt="Legend plate, top view render: each texture next to its braille name"></td>
<td>

**The texture code.** A legend plate starts the chain and names each texture in braille.

| Texture | Means |
|---|---|
| Smooth cord | The main function |
| Beads | A second function |
| Ladder of crossbars | A reference line, often y = x |
| Low flat bar | An axis; ticks cross it |
| Cone | A special point: a zero, or where a tangent touches |

The cord is taller and rounder than everything else, so the finger finds the function before the scaffolding.

</td>
</tr>
</table>

### 2. Hear the same curve

Each plate has a tone file that plays its curve left to right. Pitch follows height, a hiss plays while the value is below the axis, and the sound pans from the left ear to the right. That mapping is the one [Desmos audio trace](https://help.desmos.com/hc/en-us/articles/37064105800333-Audio-Trace) documents. The synthesis code is original. The plot below is computed from the committed WAV file. It is not a recording of anyone listening.

![Sine and cosine plate beside a spectrogram of its tone file](media/readme/listen.png)

The WAV files play a fixed sweep and do not follow a finger. The [listen page](site/listen.html) does: drag across the graph or use the arrow keys, and the tone follows x.

### 3. Have it explained, including what is missing

Every plate has a spoken tour in [`audio/scripts/`](audio/scripts) (eSpeak narration in [`audio/narration/`](audio/narration)). The tour walks the hand from the home dome along the curve. When a braille number did not fit, the tour says so instead of leaving it out silently. From the left Riemann sum tour:

> *"Only 1 has a braille number. There was no clear room for 2, 3, and 4, so count the ticks from 1."*

A label that would crowd its neighbours is dropped rather than squeezed. The generator records every dropped label in the plate's print note, for example [`models/notes/riemann_left.md`](models/notes/riemann_left.md), and `tests/test_models.py` fails if a tour forgets to mention a missing tick number.

---

## Design choices

### Probability is shown by length, not height

On the sampling-distribution plates, each bar lies flat and grows *up the plate*. Probability is bar length, on one shared scale across all four plates (87.9 mm per unit of probability, a value set in the generator). Raised bars of different heights are hard to compare by touch. Lengths on a shared ruler can be compared side by side. The 25 and 50 ticks are in the same place on every plate, so the narrowing of the mean's distribution can be felt plate to plate.

<table>
<tr>
<td align="center"><img src="media/renders/clt_pop-top.png" alt="Population plate, top view render"><br><sub><b>Population</b><br>made-up, skewed right</sub></td>
<td align="center"><img src="media/renders/clt_n1-top.png" alt="One-draw plate, top view render"><br><sub><b>Mean of 1 draw</b></sub></td>
<td align="center"><img src="media/renders/clt_n5-top.png" alt="Five-draw plate, top view render"><br><sub><b>Mean of 5 draws</b></sub></td>
<td align="center"><img src="media/renders/clt_n30-top.png" alt="Thirty-draw plate, top view render"><br><sub><b>Mean of 30 draws</b><br>narrow, centred on 1.05</sub></td>
</tr>
</table>

The distributions are exact convolutions, not simulations. Bins are one fifth wide and centred on multiples of one fifth, so each bar sits on its tick. The population is synthetic, and the plates and tours say so.

### One curve, several approximations

The integral and the three Riemann sums share a curve, a window, and a scale, so the left sum (14), the midpoint sum (21) and the right sum (30) can be compared directly against the exact area of 64/3.

<table>
<tr>
<td align="center"><img src="media/renders/integral-top.png" alt="Integral plate, top view render"><br><sub><b>Integral</b><br>dotted area = 64/3</sub></td>
<td align="center"><img src="media/renders/riemann_left-top.png" alt="Left Riemann sum plate, top view render"><br><sub><b>Left sum</b> = 14<br>the zero interval is an open frame</sub></td>
<td align="center"><img src="media/renders/riemann_mid-top.png" alt="Midpoint Riemann sum plate, top view render"><br><sub><b>Midpoint sum</b> = 21</sub></td>
<td align="center"><img src="media/renders/riemann_right-top.png" alt="Right Riemann sum plate, top view render"><br><sub><b>Right sum</b> = 30</sub></td>
</tr>
</table>

### Equal scales when the shape is the lesson

On linear, quadratic, cubic, and scatter, x and y use the same millimetres per unit, so slope 1 feels like 45 degrees. That is why scatter is not drawn larger: with equal scales it is limited by the plate's height. Where the window forces unequal scales, the print note says so.

### Plates chain, and tiles swap

Dovetails on the left and right edges join one plate to the next, in teaching order. Four smaller tiles (linear, quadratic, cubic, sine) drop into a swap frame on three pins. The clipped corner means a plate or tile fits only one way round. The dovetail clearance (0.35 mm per side) is a drawing, not a fitted print.

<table>
<tr>
<td align="center" width="25%"><img src="media/renders/frame.png" alt="Swap frame render"><br><sub><b>Swap frame</b></sub></td>
<td align="center" width="25%"><img src="media/renders/tile_linear.png" alt="Linear tile render"><br><sub>Linear tile</sub></td>
<td align="center" width="25%"><img src="media/renders/tile_quadratic.png" alt="Quadratic tile render"><br><sub>Quadratic tile</sub></td>
<td align="center" width="25%"><img src="media/renders/tile_sine.png" alt="Sine tile render"><br><sub>Sine tile</sub></td>
</tr>
</table>

### Everything is generated, from one specification

```mermaid
flowchart LR
  spec["site/spec.json<br/>geometry + braille tables"] --> py["Python generator<br/>src/tactile_math"]
  cat["catalog.py + ap_plates.py<br/>31 plates and tiles"] --> py
  py --> stl["STL + print notes"]
  py --> tour["spoken tour + narration"]
  py --> tone["tone file"]
  py --> img["renders + layout plans"]
  py --> models["config/models.json"]
  spec --> js["browser builder<br/>site/js"]
  models --> js
  js --> dl["STL download in the browser"]
  py -. "tests/test_browser_parity.py<br/>compares every AP plate" .- js
```

The Python package and the browser builder read the same specification and use the same geometry library (manifold3d 3.5.5). A parity test builds each AP plate both ways and compares volume, bounding box, every braille dot, and which labels were placed or dropped. A teacher's expression goes through a small parser that does not call Python `eval`.

---

## The atlas

Suggested order, left to right along the chain. Click a picture for full size. Each plate also has a top view, `media/renders/<id>-top.png`, and a layout plan, `media/plans/<id>.png`.

#### Foundations

<table>
<tr>
<td align="center" width="25%"><a href="media/renders/legend.png"><img src="media/renders/legend.png" alt="Legend render"></a><br><sub><b>Legend</b><br>the texture key</sub></td>
<td align="center" width="25%"><a href="media/renders/linear.png"><img src="media/renders/linear.png" alt="Linear render"></a><br><sub><b>Linear</b><br>y = x, equal scales</sub></td>
<td align="center" width="25%"><a href="media/renders/quadratic.png"><img src="media/renders/quadratic.png" alt="Quadratic render"></a><br><sub><b>Quadratic</b><br>y = x², minimum at the origin</sub></td>
<td align="center" width="25%"><a href="media/renders/cubic.png"><img src="media/renders/cubic.png" alt="Cubic render"></a><br><sub><b>Cubic</b><br>y = x³, flat inflection</sub></td>
</tr>
</table>

#### Functions

<table>
<tr>
<td align="center" width="33%"><a href="media/renders/trig.png"><img src="media/renders/trig.png" alt="Sine and cosine render"></a><br><sub><b>Sine and cosine</b><br>cord and beads, one period</sub></td>
<td align="center" width="33%"><a href="media/renders/exp_log.png"><img src="media/renders/exp_log.png" alt="Exponential and log render"></a><br><sub><b>Exp and log</b><br>mirror images across y = x</sub></td>
<td align="center" width="33%"><a href="media/renders/tangent.png"><img src="media/renders/tangent.png" alt="Tangent render"></a><br><sub><b>Tangent</b><br>y = x² and its tangent at x = 1</sub></td>
</tr>
<tr>
<td align="center" width="33%"><a href="media/renders/normal.png"><img src="media/renders/normal.png" alt="Normal family render"></a><br><sub><b>Normal</b><br>σ = 0.5, 1, 1.5</sub></td>
<td align="center"><a href="media/renders/binomial.png"><img src="media/renders/binomial.png" alt="Binomial render"></a><br><sub><b>Binomial</b><br>n = 10, p = 0.5, with a normal cord</sub></td>
<td align="center"><a href="media/renders/zeta_line.png"><img src="media/renders/zeta_line.png" alt="Zeta line render"></a><br><sub><b>Zeta line</b><br>|ζ(½ + it)|, t = 10 to 40, cones at zeros</sub></td>
</tr>
</table>

#### Surfaces

<table>
<tr>
<td align="center" width="25%"><a href="media/renders/paraboloid.png"><img src="media/renders/paraboloid.png" alt="Paraboloid render"></a><br><sub><b>Paraboloid</b><br>z = x² + y², a bowl</sub></td>
<td align="center" width="25%"><a href="media/renders/saddle.png"><img src="media/renders/saddle.png" alt="Saddle render"></a><br><sub><b>Saddle</b><br>z = x² − y²</sub></td>
<td align="center" width="25%"><a href="media/renders/wave.png"><img src="media/renders/wave.png" alt="Wave render"></a><br><sub><b>Wave</b><br>z = sin x · cos y</sub></td>
<td align="center" width="25%"><a href="media/renders/zeta_surface.png"><img src="media/renders/zeta_surface.png" alt="Zeta surface render"></a><br><sub><b>Zeta surface</b><br>log(1 + |ζ|) on the critical strip</sub></td>
</tr>
</table>

#### AP Calculus BC, Unit 9: polar and parametric

<table>
<tr>
<td align="center" width="33%"><a href="media/renders/polar_cardioid.png"><img src="media/renders/polar_cardioid.png" alt="Cardioid render"></a><br><sub><b>Cardioid</b><br>r = 1 + cos θ on a polar grid</sub></td>
<td align="center" width="33%"><a href="media/renders/polar_rose.png"><img src="media/renders/polar_rose.png" alt="Rose render"></a><br><sub><b>Rose</b><br>r = cos 2θ, four petals</sub></td>
<td align="center" width="33%"><a href="media/renders/parametric.png"><img src="media/renders/parametric.png" alt="Parametric circle render"></a><br><sub><b>Parametric</b><br>unit circle, start bead, direction arrows</sub></td>
</tr>
</table>

#### AP Statistics: scatter and sampling

<table>
<tr>
<td align="center" width="33%"><a href="media/renders/scatter.png"><img src="media/renders/scatter.png" alt="Scatter render"></a><br><sub><b>Scatter</b><br>eight made-up points and y = x + 1</sub></td>
<td align="center" width="33%"><a href="media/renders/clt_pop.png"><img src="media/renders/clt_pop.png" alt="Population render"></a><br><sub><b>Population</b><br>made-up, values 0 to 4</sub></td>
<td align="center" width="33%"><a href="media/renders/clt_n30.png"><img src="media/renders/clt_n30.png" alt="Thirty draws render"></a><br><sub><b>Thirty draws</b><br>the mean's distribution</sub></td>
</tr>
</table>

The AP unit names follow the College Board course descriptions cited in [docs/DESIGN.md](docs/DESIGN.md). Integral and Riemann sums: Calculus AB/BC Unit 6. Polar and parametric: Calculus BC Unit 9. Scatter: Statistics, Fall 2026 Unit 5 (Fall 2019 Unit 2). Sampling: Statistics, Fall 2026 Unit 2, topic 2.12 (Fall 2019 Unit 5).

Everything in one image: [media/renders/hero-grid.png](media/renders/hero-grid.png).

---

## Try it in a browser

<table>
<tr>
<td width="50%" valign="top"><img src="media/readme/browser-make.png" alt="Screenshot of the Make a plate page building the left Riemann sum plate"><br><sub><b>Make a plate</b> (<code>site/generate.html</code>): type a function of x or pick one of the twelve AP plates, preview the layout, and download a watertight STL. The page reports which labels it placed and which it dropped. Tick numbers can switch to the experimental Nemeth encoder.</sub></td>
<td width="50%" valign="top"><img src="media/readme/browser-listen.png" alt="Screenshot of the Listen to a curve page with sin(x)"><br><sub><b>Listen to a curve</b> (<code>site/listen.html</code>): drag a finger or use the arrow keys. Pitch follows the curve (about 220 to 880 Hz on this page), a hiss means negative, a click is a tick, and short phrases mark zeros and turning points.</sub></td>
</tr>
</table>

**Plate tags** (`site/tag.html`): in Chrome on Android, hold the phone to a plate's NFC sticker and the page names the plate, plays its spoken tour, then its tone. A teacher can write a tag from the same page. On a phone with no app, the tag's first record opens the plate's tour as text, which a screen reader reads. [QuietFrame](https://github.com/DresdenGman/QuietFrame) can speak the same tour on its host computer from a USB reader. Format and placement: the NFC section of [docs/DESIGN.md](docs/DESIGN.md). Not yet tried with a real tag.

```bash
python3 -m http.server 8000
# open http://localhost:8000/site/
```

Screenshots taken by the Playwright tests. Both pages say on screen that they have not been used by a blind or low-vision student or checked by a person with a screen reader. The automated accessibility check is axe-core.

---

## Quick start

The STL files in [`models/stl/`](models/stl) were written by the generator. To rebuild everything, including renders:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
# Large-print letters need DejaVu Sans Bold (Debian/Ubuntu: sudo apt-get install fonts-dejavu-core)
# Narration audio is optional (sudo apt-get install espeak-ng)
tactile-math all
```

`tactile-math generate` writes STL, notes, scripts, and tones. `tactile-math render` writes the pictures. `tactile-math tags` writes the NFC tag messages and `tags/manifest.json`. A teacher's own plate from an expression:

```bash
tactile-math custom \
  --expr "sin(x)+0.3*x" --title "SINE PLUS" --braille "sine plus" \
  --xmin -6.28 --xmax 6.28 --ymin -2 --ymax 2 \
  --out models/custom
```

The figures on this page that are not plain renders are rebuilt with `python docs/figures/make_readme_figures.py`.

### Print, short version

- FDM, 0.4 mm nozzle, 0.16 or 0.20 mm layers, PLA, label side up, no supports.
- Optional filament change at z = 4.0 mm, so the cord, braille, and print come out in a second colour.
- Braille is on the top face. Do not mirror the file.
- Bodies are 120 × 120 × 4 mm. The right-hand dovetails add about 5 mm. The set fits a 150 mm bed.

Per-plate scale, placed labels, and dropped labels are in [`models/notes/`](models/notes). These are specifications, not measurements of a print.

For teachers: [`docs/teachers/PLATE_OVERVIEW.md`](docs/teachers/PLATE_OVERVIEW.md) lists every plate by course topic, with its size, its solid volume and an upper-bound filament mass computed from the mesh, and links to its STL, note, tour and tone.

---

## Braille and accessibility choices

| | Value on these plates | Source of the range |
|---|---|---|
| Dot base diameter | 1.55 mm | 2010 ADA Standards 703.3.1; [BANA braille signage guidelines](https://www.brailleauthority.org/sites/default/files/2024-01/BANA%20Guidelines%20for%20the%20Creation%20of%20Braille%20Signage%20Approved%2010-2023.pdf) (Oct 2023) |
| Dot height | 0.60 mm | same |
| Dot spacing in a cell | 2.40 mm | same; a little more open than literary paper (NLS Spec. 800, about 2.34 mm) |
| Cell spacing | 6.50 mm | same; paper is about 6.2 mm |
| Line spacing | 10.16 mm | the classic 0.400 inch |
| Print to braille gap | 9.5 mm | design choice |
| Large print | DejaVu Sans Bold, capital I stem ≥ 1.5 mm | design choice |

All values are design specifications. None have been measured on a print. The slightly open spacing is meant to make a 0.4 mm nozzle less likely to bridge two dots.

- **Words** are Grade 1 Unified English Braille: uncontracted, lowercase, no grade-1 passage indicator.
- **Axis numbers** on graphs with more than one quadrant omit the numeric indicator, following the [BANA Guidelines and Standards for Tactile Graphics, 2022](https://www.brailleauthority.org/sites/default/files/tg/Tactile%20Graphics%20Standards%20and%20Guidelines%202022.pdf), 6.6.2. Single-quadrant labels, including the binomial counts, keep the number sign (6.6.2.1).
- **Nemeth** is available as an experiment: `tactile-math generate --braille-code nemeth`. It is checked against numbered examples from the BANA Nemeth Code 2022, but it is not a certified transcription, and it is not what the committed plates use.
- **Known deviations**, including ticks shorter than the 6 mm BANA asks for on each side of an axis, are listed in [docs/DESIGN.md](docs/DESIGN.md).

A certified transcriber has not reviewed any of this.

---

## Status

| | |
|---|---|
| Generator, STL files, layout plans, spoken tours, narration, tone files, renders | Built. Regenerated by one command. CI runs pytest and Playwright on every push. |
| Browser builder for curves of x and the twelve AP plates | Built. Matches the Python generator in a parity test. |
| A physical print, a measured dovetail fit | Not yet. Checklist: [docs/testing/PRINT_AND_SELF_TEST.md](docs/testing/PRINT_AND_SELF_TEST.md). |
| Review by a TVI or a certified braille transcriber | Not yet. Packet: [docs/testing/TVI_TRANSCRIBER_REVIEW.md](docs/testing/TVI_TRANSCRIBER_REVIEW.md). |
| VoiceOver, TalkBack, NVDA walk-through by a person | Not yet. Script: [docs/testing/SCREEN_READER_SCRIPT.md](docs/testing/SCREEN_READER_SCRIPT.md). |
| Testing with students | Not started. Plan: [docs/USER_TESTING_PROTOCOL.md](docs/USER_TESTING_PROTOCOL.md). |
| NFC tags: tag format, tag page, QuietFrame tag reader | Software built and tested with simulated readers. No tag written or read yet; no phone, USB reader, or student has tried it. Criteria and the physical checks left: [docs/nfc/ACCEPTANCE.md](docs/nfc/ACCEPTANCE.md). The glasses have no NFC radio. |

Printable packets are in [docs/testing/pdf/](docs/testing/pdf/). The sheets are blank. They are not results.

## Why this exists

Dresden Goehner leads [QuietFrame](https://github.com/DresdenGman/AIGlasses_for_navigation) (formerly AIGlasses; renamed 2026-11-26), an open-source low-cost navigation project for blind and low-vision people. He noticed the blind-path problem in late 2024 and started building in early 2025. His records for that project: 20+ units built, 64 users across 3 communities, 85 feedback responses. Those numbers are about QuietFrame. They are not results of this repository.

Tactile Math Atlas is a separate prototype, started because graphs are still mostly something you have to see. Other work, for context only: the [Grid Extreme Risk Toolkit](https://github.com/DresdenGman/Grid-Extreme-Risk-Toolkit-GERT-), the ColdSnap paper (under review), EPSILON, and [dresdengoehner.com](https://www.dresdengoehner.com/).

TODO(Dresden): why math, in your own words.

Prior work this set is in conversation with is in [docs/PRIOR_ART.md](docs/PRIOR_ART.md). Nothing here copies another project's models.

## Repository

| Path | What |
|---|---|
| `src/tactile_math/` | The generator |
| `site/spec.json` | Geometry and braille tables shared by Python and the browser |
| `config/models.json` | Every plate's parameters, written by the generator |
| `models/stl/`, `models/notes/` | Print files and print notes |
| `audio/` | Spoken scripts, eSpeak narration, tone files |
| `tags/` | NFC tag messages (Atlas tag v1) and their manifest |
| `media/renders/`, `media/plans/` | Mesh renders and top-down layout plans |
| `media/readme/` | Figures for this page, from `docs/figures/make_readme_figures.py` |
| `media/promo/` | Poster, infographic, banner |
| `site/` | Gallery, plate builder, listen page, tag page |
| `docs/` | Design, prior art, story, study plan, roadmap, testing packets |
| `docs/teachers/` | Plate overview for teachers, from `make_overview.py` |
| `testing/` | Empty CSV templates for a future study |
| `tests/` | Manifold, braille, narration, browser parity, reproducibility, committed files match a fresh build |

## License

Code: MIT, `LICENSE`. Models, renders, audio, and docs: CC BY 4.0, `LICENSE-MODELS.md`. Font and speech notices: `NOTICE.md`. Cite with `CITATION.cff`.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Do not add test results, quotes, school names, or participant counts. There are none yet.
