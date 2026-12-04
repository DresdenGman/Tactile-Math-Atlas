# Screen-reader scripts

Step-through for the gallery (`site/index.html`), the plate generator (`site/generate.html`), and the listen page (`site/listen.html`). The expected column is the role, name, and state in the markup after the page's own script has run. It is not a transcript of a screen reader. The observed column is blank. This repository has no recording of VoiceOver, TalkBack, or NVDA on these pages. `site/listen.html` says the same thing.

Any session with a student follows [docs/USER_TESTING_PROTOCOL.md](../USER_TESTING_PROTOCOL.md). Do not test with a minor unless a parent or guardian has given written consent, the student has given assent, and either of them can stop the session. This script is for the maintainer or another adult checking the pages.

Serve the repository root and open the pages under `site/`. The `index.html` at the repository root is a refresh stub whose body is one link. Test `site/index.html`, not that stub.

```bash
python3 -m http.server 8000
# http://localhost:8000/site/index.html
# http://localhost:8000/site/generate.html
# http://localhost:8000/site/listen.html
```

Write the words you heard in Observed, including a role word the reader added or left out. If a step does nothing, write "nothing". Leave Pass empty until you have decided what the step was for.

Pages below were read on 2026-12-03. A later version of the reader can move a gesture. Record the reader version in the log at the end.

## Commands, from the vendor pages

VO means the VoiceOver modifier. On a Mac that is Caps Lock, or Control-Option, together. On an iPhone with a keyboard it is the same pair, or Caps Lock, as set under Settings, Accessibility, VoiceOver, Typing, Modifier Keys.

### VoiceOver on macOS

Source: Apple, "Get started with VoiceOver on Mac" (https://support.apple.com/guide/voiceover/get-started-with-voiceover-vo4be8816d70/mac), "VoiceOver navigation commands on Mac" (https://support.apple.com/guide/voiceover/navigation-commands-cpvokys04/mac), "VoiceOver interaction commands on Mac" (https://support.apple.com/guide/voiceover/interaction-commands-cpvokys07/mac), "VoiceOver search commands on Mac" (https://support.apple.com/guide/voiceover/search-commands-cpvokys08/mac), "Use the VoiceOver rotor on Mac" (https://support.apple.com/guide/voiceover/voiceover-rotor-mchlp2719/mac), "VoiceOver text commands on Mac" (https://support.apple.com/guide/voiceover/text-commands-cpvokys06/mac).

| Action | Keys |
|---|---|
| Turn VoiceOver on or off | Command-F5. Or hold Command and press Touch ID three times. |
| Move to the next item | VO-Right Arrow |
| Move to the previous item | VO-Left Arrow |
| Activate the item under the VoiceOver cursor | VO-Space bar |
| Interact with a group | VO-Shift-Down Arrow |
| Stop interacting | VO-Shift-Up Arrow |
| Next heading | VO-Command-H |
| Previous heading | VO-Command-Shift-H |
| Next link | VO-Command-L |
| Previous link | VO-Command-Shift-L |
| Next graphic | VO-Command-G |
| Next control | VO-Command-J |
| Open the rotor | VO-U, then Left or Right Arrow to a list, Up or Down Arrow to an item, Return or Space to jump |
| Read the contents of the VoiceOver cursor | VO-A |

The Apple text-command page defines VO-A as reading the item under the cursor. This script does not treat VO-A as "read the rest of the page".

The pages listen for a bare arrow key on the listen slider. They do not listen for VO-Right Arrow. VO-Right Arrow moves the VoiceOver cursor.

### VoiceOver on iPhone

Source: Apple, "Use VoiceOver gestures on iPhone" (https://support.apple.com/guide/iphone/use-voiceover-gestures-iph3e2e2281/ios), "Use VoiceOver in apps on iPhone" (https://support.apple.com/guide/iphone/use-voiceover-in-apps-iphe4ee74be8/ios), "About the VoiceOver rotor on iPhone or iPad" (https://support.apple.com/en-us/111796).

| Action | Gesture |
|---|---|
| Select and speak an item | Tap it, or drag a finger over the screen |
| Next item | Swipe right |
| Previous item | Swipe left |
| Activate | Double-tap |
| Speak the entire screen from the top | Two-finger swipe up |
| Speak from the selected item | Two-finger swipe down |
| Pause or continue | Two-finger tap |
| Move into a group | Two-finger swipe right |
| Move out of a group | Two-finger swipe left |
| Rotor | Rotate two fingers. Lift to choose. Then swipe down for the next item of that kind, swipe up for the previous. Headings, links, form controls, and buttons are rotor options for web content. |
| Drag a slider | Tap the slider, then swipe up or down with one finger. Or double-tap and hold until three rising tones, then drag. |

Safari: set the rotor to headings, links, or form controls, then swipe up or down.

### TalkBack

Source: Google, "Use TalkBack gestures" (https://support.google.com/accessibility/android/answer/6151827) and "Navigate your device with TalkBack" (https://support.google.com/accessibility/android/answer/6006598). The gesture page splits "Version 9.1 & up" from "Version 8.2 & lower". Record your TalkBack version and use the matching column. The sequences below are the 9.1 column unless a step says otherwise.

| Action | Gesture (9.1 and up) |
|---|---|
| Next item | Swipe right |
| Previous item | Swipe left |
| Explore by touch | Drag one finger |
| Activate | Double-tap |
| Pause or resume speech | Two-finger tap |
| TalkBack menu | Swipe down then right, or three-finger tap where multi-finger gestures work |
| Read from next | Two-finger triple tap. On 8.2 and lower the page lists "Read from next" without that multi-finger gesture. |
| Read from the focused item | TalkBack menu, swipe right to "Read from focused item", double-tap |
| Move a slider up | Swipe up, or swipe right then left |
| Move a slider down | Swipe down, or swipe left then right |
| Scroll | Two-finger swipe |

To see whether the device has multi-finger gestures, three-finger tap while TalkBack is on. The TalkBack menu means it does.

### NVDA with Firefox or Chrome

Source: NV Access, NVDA 2026.3.2 User Guide (https://download.nvaccess.org/releases/2026.3.2/documentation/userGuide.html) and the Commands Quick Reference for that release (https://download.nvaccess.org/releases/stable/documentation/keyCommands.html). The guide lists Firefox and Chrome among browse-mode applications. Use the same keys in both, and write down which browser you used. Announcements can still differ.

The NVDA modifier is Insert, and numpad Insert, unless you have turned on Caps Lock as well.

| Action | Keys |
|---|---|
| Say all, desktop layout | NVDA+Down Arrow |
| Say all, laptop layout | NVDA+A |
| Next heading | H (Shift+H for the previous) |
| Heading level 1, 2, or 3 | 1, 2, or 3 |
| Next link | K |
| Next button | B |
| Next edit field | E |
| Next checkbox | X |
| Next combo box | C |
| Next form field | F |
| Next graphic | G |
| Next landmark | D |
| Move through the page | Down Arrow and Up Arrow, in browse mode |
| Next focusable control | Tab |
| Toggle browse mode and focus mode | NVDA+Space |
| Leave focus mode, if it was entered automatically | Escape |
| Elements list | NVDA+F7 |

In browse mode, Enter or Space switches to focus mode on a control that requires it. Tabbing to an edit field does this automatically. Escape returns to browse mode when the switch was automatic. The guide describes that behavior for controls that require focus mode. It does not name `role="slider"`. Whether this slider switches by itself is one of the questions below.

## Log header

Fill this once, then again if you change machine or browser.

| Field | Entry |
|---|---|
| Date | |
| Page URL | |
| Operating system and version | |
| Browser and version | |
| Screen reader and version | |
| VoiceOver modifier, or NVDA layout (desktop or laptop) | |
| TalkBack version, if used (9.1 and up, or 8.2 and lower) | |

## Gallery

Markup: `site/index.html` plus the cards `site/gallery.js` builds from `site/models.json`. The card container is empty in the HTML and is filled when `models.json` loads. Run the steps after the cards are on the page. JavaScript has to be on.

`#cards` has `aria-live="polite"`. The dialog starts with the `hidden` attribute. A `hidden` element is out of the accessibility tree until the dialog opens.

### G1. Skip link

| Reader | Do this |
|---|---|
| VoiceOver macOS | Move with VO-Right Arrow until you reach it, or Tab to it. Activate with VO-Space bar. |
| VoiceOver iOS | Swipe right until you reach it. Double-tap. |
| TalkBack | Swipe right until you reach it. Double-tap. |
| NVDA | Tab, or K until the link. Press Enter. |

Expected: link, name "Skip to the gallery". The target is `<main id="gallery">`. That element has no `tabindex` and no accessible name of its own. The heading inside it is "The set".

Observed: 

Where focus or the cursor landed: 

### G2. Page title and status

From the skip link, or from the top of the page, move to the next items.

| Reader | Next item |
|---|---|
| VoiceOver macOS | VO-Right Arrow |
| VoiceOver iOS | Swipe right |
| TalkBack | Swipe right |
| NVDA | Down Arrow |

Expected, in order, from the HTML:

1. Paragraph, "Prototype · testing planned".
2. Heading level 1, "Tactile Math Atlas".
3. Paragraph, "Raised graphs you can print, with a spoken tour and a tone that moves left to right as the curve rises and falls."
4. Paragraph, "These pictures are renders of the files, not photographs of prints. No student has used this set. The study plan is in the repository and has not been run."
5. Navigation landmark, name "Site" (`<nav aria-label="Site">`). Inside it, four links: "Gallery" with `aria-current="page"`, "Make a plate", "Listen", and "Source" (the last one points at the GitHub repository).

Observed: 

### G3. Headings

| Reader | Do this |
|---|---|
| VoiceOver macOS | VO-Command-H, repeatedly. Or VO-U, the Headings list. |
| VoiceOver iOS | Rotor to Headings, then swipe down. |
| TalkBack | Reading control for headings if you use one (swipe up then down to change reading control, then swipe down). Or move item by item. |
| NVDA | H, then 1, then 2, then 3. |

Expected headings, in order: level 1 "Tactile Math Atlas"; level 2 "The set"; then one level 3 per card, the `title` field in `site/models.json`, in that file's order. Thirty-one cards. The level 3 text is repeated for the linear, quadratic, and cubic plates and their tiles: two headings "LINEAR", two "QUADRATIC", two "CUBIC". The sine tile's heading is "SINE". The trig plate's heading is "SINE COSINE".

Observed (first five headings, then any heading whose text did not match): 

### G4. First card, legend

Move into the first card. VoiceOver on the Mac may need VO-Shift-Down Arrow before the items inside a group are reachable one by one. iOS: two-finger swipe right to move into a group. Leave a group with VO-Shift-Up Arrow, or a two-finger swipe left.

Expected, from `gallery.js` and the legend object in `site/models.json`:

| Item | Role and name |
|---|---|
| Image | `alt` "LEGEND: The key to every other plate: how the textures, the home dome, the notch, and the empty label window work." |
| Heading | Level 3, "LEGEND" |
| Paragraph | "texture key" |
| Link | "LEGEND STL" |
| Link | "LEGEND spoken" |
| Button | "LEGEND 3D" |

The legend object has `"sonify": null`, so the script does not add a tone link. The swap frame is the other card with no tone link.

Observed: 

### G5. Every card

For each following card, the image `alt` is `{title}: {summary}`, the level 3 heading is `title`, the paragraph is `formula`, and the controls are `{title} STL`, `{title} spoken`, `{title} tone` when `sonify` is not null, and `{title} 3D`.

| # | Title | Formula | Tone link |
|---|---|---|---|
| 1 | LEGEND | texture key | no |
| 2 | LINEAR | y = x | yes |
| 3 | QUADRATIC | y = x^2 | yes |
| 4 | CUBIC | y = x^3 | yes |
| 5 | SWAP FRAME | tile bay | no |
| 6 | SINE COSINE | y = sin x and y = cos x | yes |
| 7 | EXP AND LOG | y = exp(x) and y = ln(x) | yes |
| 8 | TANGENT | y = x^2 and the tangent line at x = 1 | yes |
| 9 | NORMAL | normal densities, sigma 0.5, 1, and 1.5 | yes |
| 10 | BINOMIAL | Binomial(n = 10, p = 0.5) | yes |
| 11 | PARABOLOID | z = x^2 + y^2 | yes |
| 12 | SADDLE | z = x^2 - y^2 | yes |
| 13 | WAVE | z = sin(x) cos(y) | yes |
| 14 | ZETA LINE | (formula under the table) | yes |
| 15 | ZETA SURFACE | (formula under the table) | yes |
| 16 | INTEGRAL | integral of x^2 from 0 to 4 = 64/3 | yes |
| 17 | LEFT SUM | left Riemann sum of x^2 on [0, 4], n = 4 | yes |
| 18 | RIGHT SUM | right Riemann sum of x^2 on [0, 4], n = 4 | yes |
| 19 | MID SUM | midpoint Riemann sum of x^2 on [0, 4], n = 4 | yes |
| 20 | CARDIOID | r = 1 + cos theta | yes |
| 21 | ROSE | r = cos(2 theta), four petals | yes |
| 22 | PARAMETRIC | x = cos t, y = sin t, t from 0 to 2 pi | yes |
| 23 | SCATTER | synthetic points, least-squares line y = x + 1 | yes |
| 24 | POPULATION | made-up skewed population on 0, 1, 2, 3, 4 | yes |
| 25 | ONE DRAW | sampling distribution of the mean, n = 1 | yes |
| 26 | FIVE DRAWS | sampling distribution of the mean, n = 5 | yes |
| 27 | THIRTY DRAWS | sampling distribution of the mean, n = 30 | yes |
| 28 | LINEAR | y = x | yes |
| 29 | QUADRATIC | y = x^2 | yes |
| 30 | CUBIC | y = x^3 | yes |
| 31 | SINE | y = sin x | yes |

Card 14 formula, character for character from site/models.json: |zeta(1/2 + i t)| for t from 10 to 40. Card 15: log(1 + |zeta(sigma + i t)|) on part of the critical strip.

Cards 2 and 28 share the link names "LINEAR STL", "LINEAR spoken", "LINEAR tone", and "LINEAR 3D". Cards 3 and 29 share the QUADRATIC names. Cards 4 and 30 share the CUBIC names. The image alts differ, because the summaries differ. Card 2's summary begins "The identity line, the first graph in the chain." Card 28's summary is "Drop-in tile of the identity, for the swap frame."

Card 23's large print on the plate says MADE UP. The card heading is still "SCATTER", which is the `title` field. The formula says the points are synthetic.

Check at least cards 2, 5, and 28 against the table.

Observed mismatches: 

### G6. Open and close the 3D dialog

On card 2, activate the button "LINEAR 3D".

| Reader | Activate |
|---|---|
| VoiceOver macOS | VO-Space bar |
| VoiceOver iOS | Double-tap |
| TalkBack | Double-tap |
| NVDA | Enter, in browse mode, or Space |

`openViewer` moves focus to the button whose text is "Close", and sets `#viewer-title` to the model's `title`. The dialog is `role="dialog"`, `aria-modal="true"`, `aria-labelledby="viewer-title"`.

Expected when it opens: dialog, accessible name "LINEAR". Focus on a button named "Close".

The canvas starts as `aria-label="3D preview"`. After the STL loads, the script sets the label to "3D view of LINEAR. Drag is not enabled in this preview; it is a still of the file." The STL loader is fetched from `unpkg.com` when you press the button. If that fetch throws, the title text becomes "LINEAR — 3D view needs a network connection. The still image is on the card." and the canvas label stays "3D preview".

Move to the canvas and record its name. Then press Escape. The page listens for Escape on `document` and hides the dialog (`hidden`, class `open` removed). Also activate "Close" on a second try, and click or tap the backdrop (the listener closes the dialog when the event target is the dialog element itself).

Observed on open: 

Canvas name: 

Observed on Escape: 

Observed on Close: 

### G7. Footer

Expected: paragraph, "Dresden Goehner. Code MIT. Models and media CC BY 4.0. Braille on these plates is Grade 1 UEB. An experimental Nemeth option exists in the generator and is not what these plates use. A certified transcriber has not reviewed either."

Observed: 

## Generator

Markup: `site/generate.html` and `site/generator.js`. On load the script calls `form.requestSubmit()`, which draws the default curve and writes the status paragraph.

### M1. Skip link and heading

Same four reader commands as G1 and G2.

Expected: link "Skip to the form", target `#form`. Then paragraph "Teacher tool". Heading level 1 "Make a plate". The lede begins "Type a function of x." The status paragraph begins "No student has used a plate from this page." Navigation "Site" with "Make a plate" carrying `aria-current="page"`. There is no "Source" link on this page.

Observed: 

### M2. Form fields, in source order

NVDA: E for the next edit, C for the combo box, X for the checkbox, B for the next button. Tab reaches each focusable control. VoiceOver: VO-Right Arrow, or the rotor list for form controls. iOS rotor: Form Controls. TalkBack: swipe right.

The labels wrap the controls, so the accessible name is the label text. A wrapped combo box's name may also include its selected option. The function-of-x fields sit in a group, a `fieldset` with the legend "Your function of x". When an AP plate is chosen, the group is disabled, so its fields are dimmed and leave the tab order.

| Control | Name | State after load |
|---|---|---|
| Combo box | Plate | selected "Your function of x". Two option groups follow: "AP Calculus", eight plates, and "AP Statistics", four plates. |
| Combo box | Braille code for the tick numbers | selected "UEB Grade 1, the default". Other option: "Nemeth, experimental". |
| Group | Your function of x | enabled |
| Edit | Expression | value `sin(x)` |
| Edit | Large-print title | value `SINE`, `maxlength` 24 |
| Edit | Braille title, Grade 1 words | value `sine`, `maxlength` 18 |
| Edit | Math label, readout only | value `y = x^2` |
| Combo box | Line texture | selected "Smooth cord". Other options: "Beads", "Crossbars". |
| Edit, number | x min | `-3.14` |
| Edit, number | x max | `3.14` |
| Edit, number | y min | `-1.4` |
| Edit, number | y max | `1.4` |
| Checkbox | Same scale on both axes | checked |
| Button | Update drawing | |
| Button | Download STL | |

Observed: 

### M3. Status after the automatic submit

`#message` is `role="status"`. `#summary` is a paragraph with no live-region role. After a successful submit the script sets:

- Message: "The drawing is updated. Download builds the watertight STL. That can take a few seconds."
- Summary: "Whole-number x ticks that will be labeled, besides the origin: -2, 2. Y ticks: -1, 1. A tick at 0 is the origin dome, not a number. The braille numbers omit the number sign, because the window uses more than one quadrant."
- `#mathcells`: "UEB on this page encodes words and whole-number ticks. It does not encode y = x^2. Switch the braille code to Nemeth to see that experimental cell sequence. The sequence is a readout, not braille on the downloaded plate."

When an AP plate is chosen, the page builds it before drawing. The message is first "Building the plate so the drawing can be traced from the solid. That can take a few seconds." and then "The drawing is traced from the built solid. Download saves that STL." The summary is that plate's catalog summary followed by a sentence about the braille code. The "Listen to this curve" link is hidden for the polar, parametric, scatter, and sampling plates.

That summary is `describe()` for the default window and the default code, UEB. The window crosses zero on both axes, so `usesNumericIndicator` is false. `chooseTicks` keeps the integers inside the open interval and the summary drops 0. The math-label paragraph is the experimental Nemeth readout. With UEB selected it does not encode the expression. It is not braille on the downloaded plate.

Move to each paragraph and record the text. Also record what, if anything, was spoken when the page finished loading, before you moved.

Spoken on load, before any move: 

Message text: 

Summary text: 

### M4. The drawing

The canvas is `role="img"`. After `draw()`, the label is "Flat drawing of a plate for y = sin(x). This is not a render of the STL."

| Reader | Find a graphic |
|---|---|
| VoiceOver macOS | VO-Command-G (Find the next graphic). |
| VoiceOver iOS | Rotor to Images, swipe down. |
| TalkBack | Swipe right until the image. |
| NVDA | G |

Expected name: the sentence above.

Observed: 

### M5. Listen link, then the two headings

Link name "Listen to this curve". `href` is `listen.html` plus the current expression and bounds.

Heading level 2 "What the file contains", then a list of four items (120 mm square, home dome, large print and Grade 1 braille, axes and ticks). The fourth item also says that choosing Nemeth switches the tick numbers to the experimental encoder, and that the encoder is not a certified transcription. Heading level 2 "How the solid is built".

The paragraph `#library` starts as "The geometry library is loading in this browser." The worker then sets it to "The geometry library is loaded in this browser. No network call is required to build a plate." If the worker reports failure, the text is "The geometry library did not load. " plus the error string. `#library` has no live-region role.

Observed link: 

Observed library paragraph: 

Was the change announced without you moving to it: 

### M6. A bad expression, then restore

Focus Expression. Select the value and delete it. Activate "Update drawing".

Expected message, from `compile`: "empty expression". The button "Download STL" is disabled in the `catch` path.

Then set Expression back to `sin(x)` and activate "Update drawing" again. Expected message returns to the sentence in M3.

Observed for the empty expression: 

Observed after restore: 

### M7. Download

Activate "Download STL". The script sets the message to "Building the plate. The page may pause while the solid is joined." When the worker finishes, the message is one sentence of this shape, from `generator.js`:

"Downloaded sine.stl. Status {status}. Volume {volume} cubic millimeters. Bounds x {x0} to {x1}, y {y0} to {y1}, z {z0} to {z1} millimeters. Labels placed: {names}. Dropped: {names}."

The file name `sine` is `slug("sine")`. The numbers and the label names come from that build. Write the whole sentence you heard. Do not copy a volume from anywhere else.

The browser test in `tests/browser/site.spec.js` expects `status` to end with `NoError` for this download. That is an automated geometry check. It is not a screen-reader result.

Observed: 

## Listen

Markup: `site/listen.html` and `site/listen.js`. Headphones make the left-to-right pan easier to hear. The page says so in `#how`.

On load, `apply(false)` builds `sin(x)` on x from -3.14 to 3.14 and y from -1.4 to 1.4, then calls `setX` with `fromKey` false. `spoken()` uses JavaScript `toFixed`. For this default, the string it writes is:

`x = -3.14, y = -0.00, below the x-axis`

`Math.sin(-3.14)` is a small negative number, so the side word is "below the x-axis", and `toFixed(2)` on that y is the characters `-0.00`. The HTML that ships in the file, before the script runs, has `aria-valuetext="x = -3.14"` and `aria-valuenow="-3.14"`. After the script, `aria-valuetext` is the longer string, `aria-valuenow` is `-3.1400` (`toFixed(4)`), `aria-valuemin` is `-3.14`, and `aria-valuemax` is `3.14`.

`#live` is updated on that first call only when `performance.now()` is already past 400 ms, because `fromKey` is false and `lastLive` starts at 0. If the script runs sooner, `#live` stays empty and `aria-valuetext` still changes. `#live` is `role="status"`, `aria-live="polite"`, `aria-atomic="true"`, and it has the `visually-hidden` class (clipped, not `display: none`). Record whether the live region was empty or filled before you pressed a key.

`#readout` is the same words, visible, with `aria-hidden="true"`. The SVG `#plot` is `aria-hidden="true"`.

### L1. Skip link, title, form

Expected skip link: "Skip to the graph", target `#trace`.

Heading level 1 "Listen to a curve". The status paragraph begins "No blind or low-vision student has used this page."

Navigation "Site", current page "Listen".

Form: Expression `sin(x)`, x min `-3.14`, x max `3.14`, y min `-1.4`, y max `1.4`, button "Update the curve".

`#message` is `role="status"` and is empty after a successful `apply`. `#summary` is:

"The curve is y = sin(x), from x = -3.14 to 3.14 and y = -1.4 to 1.4. Dragging chooses x. The tone is the curve's y, not the height of your finger."

Observed: 

### L2. The instructions and the slider

Move to `#how`, then to the slider.

Expected paragraph `#how`: "Drag left and right on the graph, or focus it and use Left and Right arrow keys. Shift makes a smaller step. Home and End jump to the ends. Up and Down move a larger step. The horizontal position chooses x. The sound is the curve's y at that x, not how high your finger is on the screen. Headphones make the left-to-right pan easier to hear."

Expected slider: `role="slider"`, `aria-orientation="horizontal"`, name "Position along the curve", `aria-describedby="how"`, value text `x = -3.14, y = -0.00, below the x-axis`, minimum -3.14, maximum 3.14.

| Reader | Move to the slider |
|---|---|
| VoiceOver macOS | VO-Right Arrow, or Tab. The description may or may not be spoken when it takes focus. |
| VoiceOver iOS | Swipe right, or rotor to Form Controls. |
| TalkBack | Swipe right. |
| NVDA | Tab, or the arrow keys in browse mode. G will not land here: the SVG is `aria-hidden`. |

Observed name and value: 

Was the `#how` paragraph spoken as the slider's description: 

### L3. Right arrow, one step

Focus the slider. Press the Right Arrow key by itself, not VO-Right Arrow.

The page handler: step = (xmax − xmin) / 40 = 6.28 / 40 = 0.157. New x = -2.983. `spoken()` returns:

`x = -2.98, y = -0.16, below the x-axis`

`setX` is called with `fromKey` true, so `#live` is set to that same string on this key, and `aria-valuetext` is set to it, and `aria-valuenow` becomes the x value with four decimal places.

NVDA: if the Right Arrow moves the browse cursor instead of changing the value, press NVDA+Space or Enter while the slider is focused, then try the Right Arrow again. Record which of those you needed. Escape leaves automatic focus mode.

VoiceOver macOS: if the bare Right Arrow is taken by VoiceOver, record that and do not substitute a different key in the log.

| Reader | Also try, and record it separately |
|---|---|
| VoiceOver iOS | The Apple slider gesture: tap the slider, then swipe up, and again swipe down. Then double-tap and hold until three rising tones, and drag sideways. |
| TalkBack | The slider gestures: swipe up, and swipe down. Then swipe right then left, and swipe left then right. |

The page does not listen for swipe-up or swipe-down. It listens for ArrowUp and ArrowDown as a larger step along x, and for pointer events whose x position sets x. Whether a system slider gesture delivers any of those events is not known here.

Observed for the bare Right Arrow (who spoke, slider or live region or both): 

Observed for the system slider gesture: 

### L4. The other keys

From the position L3 left you in, or after reloading so you start at x = -3.14, press each key once and record the value text. These are the strings `spoken()` returns from the default start, computed with the same `toFixed` the page uses:

| Key | x the handler requests | Value text |
|---|---|---|
| Shift+Right Arrow | -3.1086 (step is the span divided by 200) | `x = -3.11, y = -0.03, below the x-axis` |
| Up Arrow, or Page Up | -2.512 (step is the span divided by 10) | `x = -2.51, y = -0.59, below the x-axis` |
| Down Arrow, or Page Down | one page step toward xmin | write the text you hear; from the start, xmin is already the minimum, so the value stays the start string |
| Home | -3.14 | `x = -3.14, y = -0.00, below the x-axis` |
| End | 3.14 | `x = 3.14, y = 0.00, above the x-axis` |

`Math.sin(3.14)` is a small positive number, so End is "above the x-axis" and y formats as `0.00`.

Shift is read as `event.shiftKey` on the arrow keys. Up Arrow and Page Up share one branch. Down Arrow and Page Down share one branch.

Observed:

| Key | Observed |
|---|---|
| Shift+Right Arrow | |
| Up Arrow | |
| Page Up | |
| Down Arrow | |
| Home | |
| End | |

### L5. Drag

Pointer down on the slider starts a drag. While the pointer is down, `setX` is called with `fromKey` false, so `#live` updates only when 400 ms have passed since the last live update. `aria-valuetext` updates on every move. Pointer up calls `setX` with `fromKey` true, so the live region updates again at the end.

Drag slowly from the left edge to the right edge. Record whether you heard a stream, a few updates, or only the release.

Observed: 

### L6. Play across, and stop

Button "Play across": the script sets x to xmin, then takes 80 steps to xmax, one every 70 ms, each with `fromKey` true, so the live region and `aria-valuetext` are rewritten every step.

Button "Stop sound": clears the timer, stops the tone, and sets `#message` to "Sound is stopped. Move the trace or press Play across to start it again."

Expected: a burst of value updates, then that message if you activate Stop. Write what you actually heard, and whether the burst was intelligible.

Observed, Play across: 

Observed, Stop sound: 

### L7. The rest of the page

Heading level 2 "What the sounds mean", six list items (pitch about 220 Hz to 880 Hz, stereo, hiss, click, two bright notes, three rising or falling notes).

Heading level 2 "Where this idea comes from", with links "Desmos audio trace", "Perkins", "SAS Graphics Accelerator", and "Highcharts sonification".

Heading level 2 "What has not been done". The paragraph includes the sentence "Some screen readers may speak both." and a TODO(Dresden) asking for the exact announcement. Your observed column is the note that TODO is waiting on.

Link "Make a plate of this curve". Footer: "Dresden Goehner. A prototype. Not a user study."

Observed: 

### L8. One change of curve

Set Expression to `x*x`, x min `-2`, x max `2`, y min `-1`, y max `4`. Activate "Update the curve".

`apply(true)` calls `setX` with `fromKey` true. `spoken()` at x = -2 for y = 4 (because `x*x` at -2 is 4, and 4 is not above `ymax` 4) is:

`x = -2.00, y = 4.00, above the x-axis`

The summary becomes "The curve is y = x*x, from x = -2 to 2 and y = -1 to 4. Dragging chooses x. The tone is the curve's y, not the height of your finger."

`#message` is cleared to the empty string.

If the minimum is not less than the maximum, the message is "The minimum must be less than the maximum." and the curve is left as it was.

Observed: 

## Questions to settle

Write the answer you got. Leave the Decision column for TODO(Dresden). Do not fill Decision from a guess.

| # | Question | What you observed | Decision |
|---|---|---|---|
| 1 | On the listen page, after a Right Arrow, did you hear the slider's `aria-valuetext`, the `#live` region, both, or neither? | | TODO(Dresden) |
| 2 | During a drag, `#live` is throttled to 400 ms and `aria-valuetext` is not. What did you hear while the finger or pointer was moving, and what did you hear on release? | | TODO(Dresden) |
| 3 | `#readout` is visible and `aria-hidden="true"`. Did the reader speak it? | | |
| 4 | The SVG inside the slider is `aria-hidden="true"`. Did the reader announce a graphic there? | | |
| 5 | The slider's `aria-describedby` points at the long `#how` paragraph. Was that paragraph spoken on focus, and was it repeated on each arrow key? | | |
| 6 | VoiceOver's slider gesture and TalkBack's slider gesture are up and down. This page maps left and right to x, and maps Up Arrow to a larger step along x. What did the up and down gestures do? | | |
| 7 | On NVDA, did the slider enter focus mode by itself when you Tabbed to it, or only after NVDA+Space or Enter? | | |
| 8 | On the gallery, `#cards` is `aria-live="polite"` and the cards are inserted by script. What was announced when they appeared? | | |
| 9 | "LINEAR STL" is the name of two links (the plate and the tile). Same for QUADRATIC and CUBIC. Could you tell the plate from the tile by the link name alone? | | |
| 10 | Gallery image alts are `{title}: {summary}` and do not contain the word "render". The status paragraph says the pictures are renders. Did the alt sound like a photograph? | | |
| 11 | On the generator, `#message` is `role="status"` and `#summary` is not a live region. After Update drawing, which sentence was spoken without you moving to it? | | |
| 12 | `#library` is not a live region. Did you hear it change from "loading" to "loaded" without moving to it? | | |
| 13 | Each skip link points at an element with no `tabindex`. Where did activation land? | | |

Question 1 is the decision `site/listen.html` already names: whether the live region should stay. The page has not been checked. This script is the check.
