# CLAUDE.md

Project memory for Claude Code working on **Tactile Math Atlas**.

Repository: https://github.com/DresdenGman/Tactile-Math-Atlas  
Owner: Dresden Goehner (`DresdenGman`).

This file was written for the 3 December 2026 handoff (America/Los_Angeles). If `main` has moved past `b6d399dba94cfb32ff725053620a725208d43712`, re-read the tree before trusting any SHA-specific sentence in the accompanying `HANDOFF.md`.

A sibling design-math project, Form Follows Force, is a separate repository and a separate chat.

## What this is

Parametric, 3D-printable tactile math plates for blind and low-vision students, with spoken tours and a fixed left-to-right sonification of each curve. A static site includes a gallery, a browser plate builder, and a finger-tracked listen page.

Nothing has been printed or tried with a student. Renders are renders. Do not write as if they were photographs or user-tested devices.

## Commands

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
# fonts-dejavu-core required for large-print extrusion; espeak-ng optional for narration
pytest -q tests docs/testing
npm ci
npx playwright install --with-deps chromium
npx playwright test
tactile-math all
tactile-math generate
tactile-math generate --braille-code nemeth   # experimental; do not replace committed UEB plates by default
tactile-math render
tactile-math validate
python3 -m http.server 8000   # http://localhost:8000/site/
```

CI (`.github/workflows/ci.yml`) runs on `push` and `pull_request`:

- `test`: Python 3.12, `pip install -e ".[dev]"`, `pytest -q tests docs/testing`
- `browser`: Node 22, `npm ci`, Playwright Chromium, `npx playwright test`, uploads screenshots and axe JSON

Both jobs must be green before a merge.

## Conventions

- Python package in `src/tactile_math/`. Pin versions follow `pyproject.toml` / `requirements.txt`.
- Plate catalog: `src/tactile_math/catalog.py` plus AP plates in `ap_plates.py`. After generator changes, regenerate STL, notes, and renders rather than editing those artifacts by hand unless you have a documented reason.
- Shared geometry and braille tables live in `site/spec.json`. Keep Python and the browser builder in agreement, and keep `tests/test_browser_parity.py` passing.
- Default braille is **UEB Grade 1**. Nemeth is an experimental flag, not a certified transcription, and not what the committed plates use.
- Frequency on histogram / sampling plates is encoded by **bar length, not emboss height**, on a shared scale.
- The listen page may track a finger; Python WAV files must not be described as doing so.
- Do not enable GitHub Pages unless Dresden asks.
- Do not delete leftover `cursor/*` branches unless Dresden asks.

## Hard rules

- Never fabricate measured data, user tests, quotes, awards, or personal experiences.
- Numbers in docs must come from code that was actually run, or must be clearly labeled as specifications (not measurements).
- Leave `TODO(Dresden)` in place. Do not write first-person application prose for Dresden.
- Label renders as renders and datasheet or specification values as such.
- The expression parser (`src/tactile_math/expr.py`) must not use Python `eval`.
- Pages and README must continue to say the plates are untested with BLV students and with real screen readers until a real test is recorded in the repo.
- Confirm merge permission with Dresden in this chat. The previous standing rule was: merge only after a human look at the renders and green CI on GitHub (`test` and `browser`, `mergeable_state` clean).

## Current backlog (see HANDOFF.md for detail)

1. Widen CLT / sampling-distribution bars (~1–2 mm, too thin).
2. Enlarge graphics on the twelve AP plates.
3. Add those twelve plates to the browser generator, with tests.
4. Label-fit issues (integral/Riemann ticks; re-check parametric `start` and cardioid `270°`; verify trig `-pi`/`pi` vs edge skipping in `assemble.py`).
5. Reduce excess whitespace in `hero.png`.
6. Fix stale “Nineteen meshes” wording in `docs/STORY.md` without adding personal narrative.

Human-only work (prints, TVI/transcriber review, VoiceOver/TalkBack/NVDA, student testing, filling `TODO(Dresden)`) is not yours to invent.
