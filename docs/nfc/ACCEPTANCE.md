# NFC tags and QuietFrame speech: acceptance criteria

Status: criteria written 2026-12-04, before the work. Each item names the check that proves it. "Test" means an automated test that runs in CI. "Human" means a check only a person with the hardware can do. Those are listed in section F and are not claimed by any software change.

## What is being built

A plate carries an NFC tag. Reading that tag makes a voice explain the plate. There are four ways to read it:

1. **Phone, no app.** The tag's first record is a web address. Android and recent iPhones open a tag's web address on their own. The address is the plate's spoken tour as text, which a screen reader reads aloud.
2. **Atlas tag page** (`site/tag.html`). In Chrome on Android, Web NFC reads the tag and the page plays the plate's narration, then its tone file. The same page can write tags for a teacher.
3. **QuietFrame on its host computer.** A USB NFC reader on the computer running QuietFrame feeds the tag to QuietFrame, which speaks the tour through its existing speech output.
4. **QuietFrame over HTTP.** Any reader (a phone page, a future handheld ESP32 + PN532 reader) can post the tag to the QuietFrame service.

The glasses have no NFC radio. Nothing in either repository may say or imply that they do. Path 4's handheld reader is a documented proposal, not built firmware.

## A. Honesty and scope

| # | Criterion | Check |
|---|---|---|
| A1 | No text in either repository says the glasses read NFC, or that any tag, phone, reader, or student has been tried. | Review of every changed doc and page; test greps the new pages for an "untested" notice |
| A2 | Every new page and doc says: not yet tried with a real tag, phone, reader, or a blind or low-vision student; read range not measured. | Test (Atlas page, QuietFrame doc) |
| A3 | Numbers are either produced by code in this change (byte counts, hashes) or labelled as datasheet or specification values. | Review |
| A4 | `TODO(Dresden)` items are added for every physical check in section F. No existing `TODO(Dresden)` is removed or filled. | Test counts `TODO(Dresden)` before/after; review |
| A5 | Plate geometry and committed STL files do not change. | `git diff --stat main -- models/stl` is empty |

## B. Tag format ("Atlas tag v1"), owned by the Atlas repository

| # | Criterion | Check |
|---|---|---|
| B1 | One NDEF message per plate or tile, two records, in this order: (1) a well-known URI record (`U`) for the plate's tour text; (2) an NFC Forum external-type record, type `dresdengman.github.io:tma1`, payload the plate id in ASCII. | Test decodes every committed tag |
| B2 | All 31 ids (27 plates, 4 tiles) have a tag. Every message is at most 137 bytes, so it fits an NTAG213 (144 bytes of user memory, datasheet value) with its TLV wrapper and terminator. | Test |
| B3 | The browser page reads tags only from `tags/manifest.json`, never from its own copy. The records it hands to Web NFC, re-encoded by the Python encoder, equal the manifest message byte for byte. (Web NFC builds the raw bytes itself, so the browser does not write raw bytes.) | Playwright captures the records; Python re-encodes and compares |
| B4 | Encoding is deterministic, and decode(encode(x)) returns x for every id. A golden vector for `linear` (hex) is pinned in both repositories. | Test in both repositories |
| B5 | `tactile-math tags` writes `tags/manifest.json` and `tags/ndef/<id>.ndef`. The manifest records schema version, id, title, URL, message hex, byte length, and the SHA-256 of the tour script, narration WAV, and tone WAV. | Test: regenerating produces the committed files byte for byte; every hash matches its file |
| B6 | The URI works today without GitHub Pages (Pages stays off): it is the GitHub page of `audio/scripts/<id>.txt` on `main`. | Test: every target path exists in the repository |
| B7 | The id in record 2 matches `^[a-z0-9_]{1,40}$` and names an id in the catalog. | Test |
| B8 | Placement is specified and checked against `site/spec.json`: (a) a sticker of at most 12 mm inside the 14.4 mm opening of the label window, or (b) a sticker of at most 22 mm on the underside, centred below the window, clear of the dovetail sockets, notch, and edges; (c) tiles take a sticker of at most 12 mm on the underside. | Test computes the clearances from the spec |

## C. Atlas tag page (`site/tag.html`)

| # | Criterion | Check |
|---|---|---|
| C1 | "Scan a plate" starts Web NFC only on a user gesture. A read tag is announced by title in a polite live region, then the narration WAV and the tone WAV play in order. | Playwright with a mocked `NDEFReader` |
| C2 | "Stop" stops all audio at once. Reading a different plate switches to it. The same plate read again within 3 seconds is ignored (a phone often reads a tag twice). | Playwright |
| C3 | Unknown id, wrong record type, or malformed record: an assertive announcement "This tag is not a Tactile Math Atlas plate." Nothing from the tag is put into the page as HTML; at most the id, as text, after validation. | Playwright, including a payload containing markup |
| C4 | Write mode: the teacher picks a plate, presses Write, and holds a tag to the phone. The page writes the two records from the manifest (see B3), then says it is done. The page never makes a tag read-only. | Playwright checks the records passed to `write`; test greps that `makeReadOnly` is never called |
| C5 | Without Web NFC (iPhone, desktop, Firefox): the page says so plainly and offers a plate list that plays the same tour. `tag.html?plate=<id>` selects a plate. | Playwright |
| C6 | Accessibility: axe-core reports zero violations in the start, playing, error, write, and unsupported states. Every control works from the keyboard with a visible focus. The page works at 320 px wide. | Playwright + axe; screenshot committed |
| C7 | The page is linked from the gallery, the plate builder, and the listen page, and follows the existing site's style. | Playwright |

## D. QuietFrame

| # | Criterion | Check |
|---|---|---|
| D1 | `aiglasses/tactile.py` parses NDEF bytes, hex, a tour URL, or a bare id into a plate id, or returns a typed rejection. Bounds-checked: no exception escapes on any input. | Seeded fuzz test, 20,000 random and mutated messages |
| D2 | Only vetted local text is ever spoken. The tour text comes from a bundled copy of the Atlas scripts (`aiglasses/data/tactile_atlas/`), whose SHA-256 values are checked against the bundled manifest when it loads. Text from the tag is never passed to speech. | Test: a tag whose URI and payload carry arbitrary sentences never reaches the speech sink |
| D3 | `scripts/sync_tactile_atlas.py --atlas <checkout>` recreates the bundle byte for byte, with a CC BY 4.0 attribution notice. | Test against a fixture checkout; review |
| D4 | Playback speaks one sentence at a time through the existing `SpeechSink`. A different plate takes over at the next sentence boundary. The same plate read again (after a 2-second debounce) stops the tour. Stop works at any time. Thread-safe. | Tests with a fake sink and fake clock |
| D5 | An unknown or malformed tag speaks one fixed sentence, "This tag is not a known math plate.", at most once every 5 seconds. | Test |
| D6 | HTTP: `GET /api/tactile/plates`, `POST /api/tactile/tag`, `POST /api/tactile/stop`. Request body at most 2 KB. In hardware mode, tag and stop require `X-Device-Token` (constant-time compare) and use the existing per-device rate limit. | TestClient tests for each case, including wrong token, oversized body, and bad JSON |
| D7 | Privacy: the tag's UID is never accepted, stored, or logged. Event history records only `tactile_tour`, the plate id, and the action. | Test: event history and logs after a scan contain no UID and no raw payload |
| D8 | CLI `quietframe-tactile`: `--list`, `--plate`, `--payload`, `--stop-after`, and `--reader usb` (optional `nfc` extra, nfcpy). Without nfcpy, a clear install message and exit code 2. Uses the existing `AIGLASSES_TTS` choice. | Tests, with nfcpy mocked for the reader loop |
| D9 | Navigation guidance is untouched: no change to `guidance.py`, `pipeline.py`, or `vision.py`; the locked perception-eval counts are unchanged. The docs say tours are for a desk, not for walking. | `git diff --stat main` on those files is empty; CI eval step passes |
| D10 | A "Tactile plates" page at `/tactile`, linked from the dashboard footer (kept off the navigation-safety dashboard itself): pick a plate, play, stop, see recent tag events. Same CSP as the dashboard (no inline script or style). | TestClient checks the CSP header, the link, and that the static files load |
| D11 | `docs/TACTILE_MATH_ATLAS.md` covers the four paths, setup for each, HTTPS for a phone on the network (Web NFC needs a secure page), and the handheld-reader proposal. The handheld reader is a PN532 on the XIAO's I2C bus at address 0x24, which does not clash with the ToF sensor at 0x29 (datasheet values). That part is marked unbuilt. | Review; test greps for the "not built" and "untested" notices |
| D12 | `ruff` is clean and `pytest` passes on Python 3.10 to 3.13, as the existing CI runs it. | QuietFrame CI green |

## E. Both repositories

| # | Criterion | Check |
|---|---|---|
| E1 | The external type `dresdengman.github.io:tma1` and the `linear` golden vector are identical in both repositories. | One test in each |
| E2 | Atlas README, DESIGN, and status table: QuietFrame moves from "a proposal" to "software built, not tried with a real tag, reader, or student". QuietFrame README links the new doc. | Review |
| E3 | Atlas CI (`test`, `browser`) and QuietFrame CI are green with a clean merge state. Each change is a pull request; merged only on Dresden's go-ahead. | GitHub |

## F. Human-only checks (TODO(Dresden))

None of these are done by the software work, and no doc may say they are.

1. Buy NTAG213 stickers (12 mm for the window and tiles, 22 mm for the underside) and write the linear and legend tags from `site/tag.html` on an Android phone.
2. Read both tags with Android (no app), an iPhone XS or newer (no app), and the tag page. Note phone models and OS versions.
3. Measure read distance through the 4 mm slab for the underside sticker and from above for the window sticker.
4. Run `quietframe-tactile --reader usb` with a supported USB reader (for example an ACR122U, listed by nfcpy), and record the reader model.
5. Have a screen-reader user try the tag page with TalkBack, and the GitHub tour page with VoiceOver.
6. Ask the TVI whether the window or the underside is the better place for a tag.
