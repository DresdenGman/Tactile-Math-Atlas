# Roadmap

Version 0.1 was the original chain, the tones, the renders, and the honesty about what is missing. Version 0.2 adds an experimental Nemeth flag and twelve AP plates. The print and the reader from the list below have still not happened. Nothing has been printed. No student has used a plate.

## Round 2, in an order that earns the next step

1. **Print the legend and the linear plate** on a named printer, with the nozzle, layer height, and filament written into the note. Photograph the print and label the photo as a photo. TODO(Dresden): record printer, filament, and layer height.
2. **Fit the dovetail.** If it binds, change `dovetail_clearance` from the measurement, not from a guess, and regenerate. Same for the tile pins.
3. **A braille reader and, if possible, a certified transcriber.** Questions to ask, not answers to assume: Is 6.5 mm between cells readable, or do you want 6.2? Is 0.60 mm tall enough on this plastic? Are lowercase titles acceptable? Should the axis numbers be Nemeth? The dropped y labels on three plates need a decision.
4. **A key card for the normal plate** with 0.5, 1, and 1.5 in braille, if the reader wants digits rather than "half / one / wide."
5. **Replace eSpeak** with a voice a listener can stand for ten minutes. A human recording needs a person, a license, and consent. Do not drop in a commercial voice and call it open.
6. **One browser, one kernel.** The page in `site/generate.html` is a second mesh writer. It should either be clearly demoted or call the same Python generator (a small local server, or Pyodide if the manifold build can run there).
7. **The study in `docs/USER_TESTING_PROTOCOL.md`**, only after steps 1–3. Empty CSVs stay empty until then.
8. **The tag.** The software exists: the tag format, `site/tag.html`, and QuietFrame's tag reader (see the NFC section of `docs/DESIGN.md`). What remains is physical: write real stickers, read them with real phones and a USB reader, and measure the distance. The list is section F of `docs/nfc/ACCEPTANCE.md`.

## What version 0.2 added, before that print

A `--braille-code ueb|nemeth` flag, the same field in `site/spec.json`, and the same control on the browser page. Nemeth covers the numbers, the short expressions, and the simple fractions the tests name. It is not certified. The committed plates stay UEB.

Twelve more plates: a dotted integral, left, right, and midpoint Riemann sums, a cardioid, a four-petal rose, a parametric circle with direction arrows, a synthetic scatterplot with its least-squares line, and four sampling-distribution plates (population, n = 1, n = 5, n = 30) from an exact convolution. The browser builds those meshes too, and `tests/test_browser_parity.py` compares them with the Python ones.

TODO(Dresden): whether these plates belong in the chain before a reader has tried the first fifteen.

## Later, if the plates survive contact with a reader

- Both arrowheads, and 6 mm ticks, on a larger sheet for students who want the BANA picture rather than the compact one.
- Decimal braille, checked, for graph labels that need it.
- A second color that is only the cord, which means two pauses or two extruders, not the single pause at z = 4 mm.
- Smoother zeta surfaces and a printed note of the layer height that actually holds a 0.60 mm dot.
- Languages other than English, each with a reader of that braille.
- Submission to BTactile or See3D only after a transcriber and a print exist. A render is not the object they catalog.

## Explicitly not the plan

More functions for their own sake. A claim that the tone file is as good as Desmos. A claim that the plates have been tested because the protocol exists.
