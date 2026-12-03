# Prior art

What this project learned from, with links. Code and meshes here are original. Where a license was checked, it is named. Where it was not, the file says so, and nothing was copied.

## Tactile math you can already print

**Joan Horvath and Rich Cameron, Nonscriptum.** OpenSCAD models for calculus, trigonometry, and geometry, CC BY 4.0, meant to be edited as text so a blind or low-vision user can own the file and not only the print. The activity guide is explicit that Desmos already covers a lot of accessible graphing, and that their models belong with the books.

- https://github.com/whosawhatsis/Geometry
- https://tada.wssb.wa.gov/activities/advanced/3DPrintable_STEM_Resources.html
- https://www.nonscriptum.com/

This repository takes the text-first idea (a function in, a plate out) and does not take their models. Attribution if you use theirs: Joan Horvath and Rich Cameron, plus the repository link, as their license asks.

**Tactile Universe, University of Portsmouth.** Astronomy models, lesson plans, and a holder, published under Creative Commons, with notes on how to be in a room with blind and low-vision visitors.

- https://tactileuniverse.org/models/

The lesson-next-to-the-mesh habit, and the idea that a model needs a way to sit in the hand, are from this kind of project. The dovetail chain is not their holder.

**See3D.** A printing service and a directory, not a single model. Their resource list is a map of the field.

- https://see3d.org/common-models/

**tactile-graphics/3d-printing-tools.** Apache-2.0 toolchain from a bitmap to OpenSCAD to STL. A different route: trace a picture, rather than sample an equation. Not vendored.

- https://github.com/tactile-graphics/3d-printing-tools

**Makers Making Change, 3D-Printed Braille Labels.** OpenSCAD labels, including Nemeth numbers, plus a print guide. The license file was not at the path this repo checked, so none of their code is included. The idea that a braille label is its own small print, with its own settings, is credited here.

- https://github.com/makersmakingchange/3D-Printed-Braille-Labels

## Libraries and standards, not models

**BTactile.** A metalibrary of tactile graphics and prints for touch readers, including material for secondary and college classes. Some entries are in European languages.

- https://btactile.com/about
- Listed from https://accessiblegraphics.org/anzagg/3d-printing/repositories/

**APH Tactile Graphics Image Library**, and the wider American Printing House catalog (Graphic Aid for Mathematics, Draftsman, and the rest). Free account, real production graphics, not a GitHub repo.

- https://www.aph.org/

**Benetech and the DIAGRAM Center.** Image-description guidelines, including math diagrams, and the people who sat on tactile standards groups. The specific math-diagram page is a description guide, not a 3D file.

- https://diagramcenter.org/specific-guidelines-g.html
- https://diagramcenter.org/about/working-groups.html

**BANA.** The two documents the dimensions in `docs/DESIGN.md` actually follow:

- Guidelines and Standards for Tactile Graphics, 2022: https://www.brailleauthority.org/sites/default/files/tg/Tactile%20Graphics%20Standards%20and%20Guidelines%202022.pdf
- Guidelines for the Creation of Braille Signage, approved October 2023: https://www.brailleauthority.org/sites/default/files/2024-01/BANA%20Guidelines%20for%20the%20Creation%20of%20Braille%20Signage%20Approved%2010-2023.pdf
- Size and spacing overview, including the paper figures from NLS Specification 800: https://www.brailleauthority.org/size-and-spacing-braille-characters

**ICEB, The Rules of Unified English Braille.** The letter dots.

- https://www.iceb.org/ueb.html

## Sound with a graphic

**Desmos audio trace.** Pitch is height, stereo position is left to right, noise when the value is negative, a pop at an intersection. Perkins teaches it next to a tactile graph, not instead of one.

- https://help.desmos.com/hc/en-us/articles/37064105800333-Audio-Trace
- https://www.perkins.org/resource/understanding-desmos-sonification-lessons/

The tone files here use that mapping. They do not use Desmos audio.

**TactileLink, iF Design.** A 3D-printed frame plus sonification for raised-line graphics in a classroom where one teacher cannot sit with every student. An award-winning argument that the audio and the object are one design.

- https://ifdesign.com/en/winner-ranking/project/tactilelink/702033

This project does not have their sensing layer. The empty label window is the humble version of "the object should be able to start the audio later."

## Awards worth knowing about, not awards this project has

Listed so a student designer can see the bar. None of these were given to this repository.

- Cooper Hewitt National High School Design Competition, 2018 brief "make the everyday accessible." Winners Emily Bryson and Natasja Enriquez, Art-Share, a tactile art kit. https://www.cooperhewitt.org/design-competition/ and https://www.cooperhewitt.org/2018-design-competition/
- iF DESIGN STUDENT AWARD. https://ifdesign.com/en/if-design-student-award
- Index Award, "design to improve life." https://theindexproject.org/award

## What was reused, and what was not

| Source | License seen | Used how |
|---|---|---|
| DejaVu Sans Bold | Bitstream Vera, plus public-domain DejaVu changes | Letter outlines. Notice in `NOTICE.md`. Font file not vendored. |
| Inter | SIL OFL | Poster type only. Font not vendored. |
| eSpeak NG | GPL-3.0, run as a separate program | Narration WAVs. |
| manifold3d, NumPy, mpmath, Matplotlib, Trimesh, Pillow, PyYAML | Their own licenses, installed from PyPI | Libraries, not copied source. |
| Three.js | MIT, loaded from a CDN | Optional 3D view. Not vendored. |
| Nonscriptum, Tactile Universe, Makers Making Change, tactile-graphics/3d-printing-tools | CC BY 4.0, CC, Apache-2.0, license not confirmed | Read. Not copied. |

No STL in `models/stl/` comes from another repository.
