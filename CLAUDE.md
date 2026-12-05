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

## Status (after PRs #5–#10, 4 December 2026)

The six handoff backlog items are done:

- CLT bars: sparse bars 6.2 mm; dense n = 5 / n = 30 bars stay 2.05 mm (TODO(Dresden) asks a TVI). Bins are centered on multiples of 1/5, so bars sit on their ticks. Shared scale 87.9 mm per unit probability.
- AP graphics: polar, parametric, and CLT enlarged. Integral and Riemann already fill the field. Scatter is not enlarged: matched scales (slope 1 reads as 45 degrees) make it height-bound.
- Browser generator builds all twelve AP plates; `tests/test_browser_parity.py` compares each with Python.
- Label fit: edge ticks are recorded as dropped, not skipped silently; polar 90/270 only straight past their own spoke (both dropped); parametric `start` placed after the axes; the y-axis letter gets a second try after the ticks.
- `hero.png` / `hero-grid.png` trimmed. `docs/STORY.md` says thirty-one meshes.

Decisions already taken, to revisit only with a TVI or transcriber:

- Remaining dropped labels stay dropped. Shrinking a graph or narrowing the 9.5 mm print–braille gap to fit one more number was judged worse. Every spoken tour names the tick numbers that are missing; `tests/test_models.py` fails if a dropped tick number goes unmentioned. If a reviewer wants them, a braille key is the least invasive fix.

## Regenerating on macOS

Regeneration here produces float, PNG, PDF, and WAV noise. Regenerate only the plates whose source changed (`tactile-math generate --only a,b` and `render --only a,b`), then revert unrelated diffs (for example `zeta_line` `ymax` in the last digit, `site/screenshots/listen.png`, testing-packet PDFs whose Markdown did not change, narration WAVs whose script did not change). `hero`/`hero_grid` in `render.py` can be called directly with the existing PNGs. After label changes run `python docs/testing/braille_inventory.py --write` and `python docs/testing/render_pdf.py`. After any change to a script, narration, or tone file, run `tactile-math tags`: `tags/manifest.json` holds their SHA-256 and `tests/test_tags.py` fails on drift. QuietFrame bundles a copy of the scripts and manifest; re-sync it there with `scripts/sync_tactile_atlas.py` (Atlas tag v1, external type `dresdengman.github.io:tma1`, golden vector pinned in both repos). `write_site_data(root, metas)` with the committed meta JSON refreshes `config/models.json`. After any meta change run `python docs/teachers/make_overview.py`. `tests/test_artifacts_current.py` rebuilds every plate and fails if committed meta, notes, scripts or STL volume/bounds drift from the generator (floats compared with a tolerance, so the macOS last-digit noise does not fail it).

Human-only work (prints, TVI/transcriber review, VoiceOver/TalkBack/NVDA, student testing, filling `TODO(Dresden)`) is not yours to invent.
