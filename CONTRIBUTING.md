# Contributing

This is a prototype. The useful contributions are corrections, prints, and transcription review. Invented results are not useful.

## Run the checks

```bash
pip install -e ".[dev]"
# fonts-dejavu-core is required for the large-print tests
pytest -q
```

`pytest` reloads every STL into manifold3d, checks the bed size, checks that braille dots on the linear plate actually rise 0.60 mm, rebuilds the linear plate twice and compares the bytes, and checks the zeta zeros against the published ordinates.

## Add a plate

1. Add an entry to `src/tactile_math/catalog.py`.
2. Add a script to `src/tactile_math/narration.py`. The script must say the plate is a prototype and has not been tested.
3. If the shape is a new kind, add a builder in `src/tactile_math/assemble.py` rather than a one-off mesh.
4. Run `tactile-math all` so the STL, the note, the audio, and the render all match.
5. Do not describe a print you have not made.

## Braille

Do not "fix" a label by contracting it. The set is Grade 1 on purpose. If you are a certified UEB or Nemeth transcriber, open an issue before changing dot patterns, and say so in the pull request. A change from a sighted programmer who looked up a chart is not a review.

## Claims

Do not add participant counts, quotes, school names, accuracy percentages, or awards. The study templates in `testing/` stay empty until a real session exists, and even then the raw data does not belong in git if it can identify a student.
