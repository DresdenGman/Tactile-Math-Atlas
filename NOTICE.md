# Notices

## DejaVu Sans Bold

Large-print letters on the plates are extruded from DejaVu Sans Bold, from the
Ubuntu package `fonts-dejavu-core`. The font file is not included in this
repository.

DejaVu fonts are based on the Bitstream Vera Fonts. Bitstream Vera is
copyright 2003 Bitstream, Inc. DejaVu changes are in the public domain.
The font license allows derivative works. See
https://dejavu-fonts.github.io/ and the `LICENSE` file shipped with the
package on your machine (`/usr/share/fonts/truetype/dejavu/`).

## Inter

The poster, infographic, and banner are set in Inter, copyright The Inter
Project, SIL Open Font License. The font is not bundled. The PNGs are the
only Inter-derived files in the repository.
https://github.com/rsms/inter

## eSpeak NG

Narration WAV files were synthesized with eSpeak NG 1.51, voice `en-us`,
invoked as a separate program (GPL-3.0). The voice is a placeholder, not a
human recording, and not a claim about how a student should sound.
https://github.com/espeak-ng/espeak-ng

## Runtime libraries

The generator imports NumPy, manifold3d, mpmath, Matplotlib, Trimesh, Pillow,
and PyYAML. Each stays under its own license. Matplotlib is used to read
font outlines; the letter shapes themselves come from DejaVu, not from
Matplotlib's sample art.

## Website

`site/` loads Three.js from a CDN when a 3D view is opened. Three.js is MIT.
It is not vendored here. If the network is unavailable, the still image remains.
