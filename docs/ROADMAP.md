# Roadmap

Version 0.1 is the chain, the tones, the renders, and the honesty about what is missing. Round 2 should be a print and a reader, not more plates.

## Round 2, in an order that earns the next step

1. **Print the legend and the linear plate** on a named printer, with the nozzle, layer height, and filament written into the note. Photograph the print and label the photo as a photo. TODO(Dresden): this has to be you, or someone with the printer.
2. **Fit the dovetail.** If it binds, change `dovetail_clearance` from the measurement, not from a guess, and regenerate. Same for the tile pins.
3. **A braille reader and, if possible, a certified transcriber.** Questions to ask, not answers to assume: Is 6.5 mm between cells readable, or do you want 6.2? Is 0.60 mm tall enough on this plastic? Are lowercase titles acceptable? Should the axis numbers be Nemeth? The dropped y labels on three plates need a decision.
4. **A key card for the normal plate** with 0.5, 1, and 1.5 in braille, if the reader wants digits rather than "half / one / wide."
5. **Replace eSpeak** with a voice a listener can stand for ten minutes. A human recording needs a person, a license, and consent. Do not drop in a commercial voice and call it open.
6. **One browser, one kernel.** The page in `site/generate.html` is a second mesh writer. It should either be clearly demoted or call the same Python generator (a small local server, or Pyodide if the manifold build can run there).
7. **The study in `docs/USER_TESTING_PROTOCOL.md`**, only after steps 1–3. Empty CSVs stay empty until then.
8. **The tag**, only after the audio is worth playing: an NFC sticker in the window, a phone shortcut that maps an id to a WAV. QuietFrame stays a proposal until there is a real interface to attach to.

## Later, if the plates survive contact with a reader

- Both arrowheads, and 6 mm ticks, on a larger sheet for students who want the BANA picture rather than the compact one.
- Decimal braille, checked, for graph labels that need it.
- A second color that is only the cord, which means two pauses or two extruders, not the single pause at z = 4 mm.
- Smoother zeta surfaces and a printed note of the layer height that actually holds a 0.60 mm dot.
- Languages other than English, each with a reader of that braille.
- Submission to BTactile or See3D only after a transcriber and a print exist. A render is not the object they catalog.

## Explicitly not the plan

More functions for their own sake. A claim that the tone file is as good as Desmos. A claim that the plates have been tested because the protocol exists.
