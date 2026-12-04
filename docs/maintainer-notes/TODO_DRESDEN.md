# Notes for Dresden

This file is not part of the public story. The short `TODO(Dresden)` lines in the other docs are the only placeholders a reader of those pages should see. The longer notes are here so a public page does not coach the author.

| Placeholder | Where it appears | What to do with it |
|---|---|---|
| TODO(Dresden): why math, in your own words. | `README.md`, `docs/STORY.md` | One or two sentences on why this is math rather than another QuietFrame feature. If the reason is the admissions portfolio, that can be said plainly. Do not invent a classroom scene. |
| TODO(Dresden): QuietFrame, in your own words. | `docs/STORY.md` | Optional. The numbers already in the story are the ones you authorized (20+ units, 64 users, 3 communities, 85 responses). They stay attached to QuietFrame, not to this repo. |
| TODO(Dresden): one-line bio. | `docs/STORY.md` | `CITATION.cff` currently has your name and no bio line. |
| TODO(Dresden): record whether the dovetails slide. | `docs/DESIGN.md` | Print two plates. If they bind, change `dovetail_clearance` in `src/tactile_math/spec.py` and regenerate. Do not sand the braille to make the joint fit. |
| TODO(Dresden): preferred dot pitch and height. | `docs/DESIGN.md` | Ask a braille reader. The current pitch is 6.50 mm and the height is 0.60 mm. Both are inside the rigid-signage range. Literary paper is closer to 6.2 mm and 0.48 mm. |
| TODO(Dresden): whether dropped axis labels need a key. | `docs/DESIGN.md` | Each plate's note lists its dropped labels under "Labels that did not fit", and its spoken tour names the missing tick numbers. The y-axis letter is still absent on the exponential, tangent, integral, scatter, and parametric plates; polar 90 and 270 on the cardioid and rose; the braille 50 on the four sampling plates; the word "touch" on the tangent plate (the cone is still there). The agent rounds kept these dropped rather than shrink a graph or narrow the 9.5 mm print–braille gap. A braille key is the least invasive fix if a reviewer wants them. |
| TODO(Dresden): UEB or Nemeth for the math labels, with a teacher of the visually impaired. | `docs/DESIGN.md`, and the open question in `README.md` | US K-12 math is often Nemeth inside UEB. This set is Grade 1 UEB. Do not call the labels finished before that decision. |
| TODO(Dresden): whether 0.5 and 1.5 need to be braille digits. | `docs/DESIGN.md` | The normal plate says half, one, and wide. A decimal plus the 9.5 mm gap did not fit in the key band. A second card is the straightforward fix. |
| TODO(Dresden): confirm with a TVI or transcriber. | `docs/DESIGN.md` (sampling plates) | Whether the 2.05 mm bars on the n = 5 and n = 30 plates can be told apart by touch. The population and n = 1 bars are 6.2 mm. Wider n = 5 and n = 30 bars would need coarser bins or a different horizontal scale; DESIGN says why each was not chosen. |
| TODO(Dresden): record printer, filament, and layer height. | `docs/ROADMAP.md` | After a real print. Label any photo as a photograph. |
| TODO(Dresden): the physical checks in section F of that file. | `docs/DESIGN.md` (NFC section) | Buy NTAG213 stickers (12 mm for the window and tiles, 22 mm for the underside). Write the linear and legend tags from `site/tag.html` on an Android phone. Read them with Android (no app), an iPhone XS or newer (no app), and the tag page. Measure the read distance through the 4 mm slab and from above the window. Try `quietframe-tactile --reader usb` with a USB reader nfcpy lists (for example an ACR122U). Ask the TVI: window or underside? Note phone and reader models. |
| TODO(Dresden): write the linear and legend tags from this page on an Android phone, read them with Android, an iPhone, and this page, and note the phone models and how close the phone had to be. | `site/tag.html` | Same checks as above, from the page's side. Write down anything TalkBack says that is confusing. |
| TODO(Dresden): name the supervising adult. | `docs/USER_TESTING_PROTOCOL.md` | Before anyone is invited. School permission is theirs to get. |
| TODO(Dresden): where paper consent forms will be kept. | `docs/USER_TESTING_PROTOCOL.md` | Not in git. The CSV files stay coded. |
| TODO(Dresden): confirm each deadline on the official site before entering. | `docs/COMPETITIONS.md` | The table is a check from 2026-12-03, not an application. Do not send renders as if they were photos of a tested device. |

There are no user-test results to write up. The protocol and the empty CSVs are a plan.
