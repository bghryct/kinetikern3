[Kinetikern3](../README.md) ▸ What's new

# What's new

Newest first. The plugins and the engine still carry version 3.0.0: the two
dated entries above it came after that release without a new number. Lengths
are in units per 1000 em unless a font's own units are named.

## 30 November 2026

### Tabular glyphs, two spacing-group modes, monospaced designs

In the Glyphs plugin, commit `4dbb872`; the RoboFont extension followed the
same day ([below](#the-robofont-extension-catches-up)). From testing on a
four-master grotesk and a two-master display serif:

| Feedback | In Kinetikern3 |
|---|---|
| Tabular figures got kerning groups | **Tabular glyphs** are left as they are: sidebearings, advance and groups stay, and they are never kerned (see [Tabular glyphs](spacing-groups.md#tabular-glyphs)). |
| Symmetric letters (A, O, o, v) got different sidebearings | **Space symmetrically**, a spacing-group mode: each glyph's two sides equal. **Symmetric glyphs** in the Spacing Groups window selects them (see [Spacing groups](spacing-groups.md#spacing-groups) and [Symmetric glyphs](spacing-groups.md#symmetric-glyphs)). |
| A group of glyphs not to touch at all | **Leave alone**, a spacing-group mode: frozen, and never kerned either. |
| Spacing a monospaced design | **Monospaced**: every advance stays, each glyph is balanced in it, nothing is kerned (see [Monospaced designs](spacing-groups.md#monospaced-designs)). |
| Non-exporting glyphs got no kerning | **Non-exporting glyphs** reads them too (see [Non-exporting glyphs](spacing-groups.md#non-exporting-glyphs)). |

In more detail:

- **Tabular glyphs** are `.tf`, `.tosf` and `.tnum` forms, and default
  figures that share one width. Apply gives them no new kerning group and
  no kerning, and leaves the kerning they have; a kerning group they share
  with kerned glyphs stays theirs, and the kerned glyphs get one of their
  own. Until then they kept their advance, but they were put into kerning
  groups and kerned.
- **Space symmetrically** spaces a group as **Space** does; then each glyph's
  two sides take their mean once Pass 1 has them, so the advance stays and
  the ink is centred. Pass 2 kerns from the equal sides, and the designer
  harness's two corrections of the glyph are averaged. **Symmetric glyphs**
  selects the glyphs whose left and right profiles mirror each other, among
  the selected glyphs, or among all the grid shows when none is selected.
- **Leave alone** freezes a group and keeps it out of every solve's kerning:
  its glyphs get no kerning and no kerning group, and the kerning they have
  is kept.
- **Monospaced**, beside the progress bar, keeps every glyph's advance and
  balances the glyph in it, so that its optical margins are even. Nothing is
  kerned. The status line suggests it when 80 % or more of the glyphs share
  one advance.
- **Non-exporting glyphs**, beside it, reads the master's non-exporting
  glyphs too: they are spaced and kerned like the rest, and the sample text
  reaches them by `/name` only.
- **OpenType Features…**, until then **Features…** beside the sample text, is
  a full-size button in the View row above the panes.

Checked on that commit: the self-test passed in Glyphs 4.2 and Glyphs 3.5.1 on
Arial (with `--groups`) and in Glyphs 4.2 on Trattatello (with `--features`);
the Glyphs window test (then `tools/kk3_ui_smoke_test.py`): 145 passed; the
engine's tests (`cargo test --release`): 68 passed. See [Inside the
apps](verification.md#inside-the-apps).

### The RoboFont extension catches up

The RoboFont extension now has everything above, and what the Glyphs plugin
gained on 22 November: OpenType features in the sample, and the word space
set to a width.

- RoboFont has no feature composer like Glyphs'. The extension compiles a
  UFO's feature code with fontTools' feaLib into a stand-in font and sets the
  sample with HarfBuzz (uharfbuzz). RoboFont comes with both.
- When RoboFont opens a `.ttf` or `.otf`, it writes the font's GSUB and GPOS
  as feature code, and that code does not always compile. When it compiles
  only without the features no sample is set with (the positioning features
  and `aalt`), the extension compiles it without them, and the Features
  window says so. When it does not compile at all, the sample is set as
  typed, and the window says why.
- A UFO's non-exporting glyphs are those its `public.skipExportGlyphs`
  lists.

Checked: the self-test passed in RoboFont 4.6 on Arial (with `--groups`) and
on Trattatello. What else differs in RoboFont:
[robofont/README.md](../robofont/README.md).

### Fixed after a review of both plugins

An independent review of the RoboFont catch-up and of the code both plugins
share found these, most of them older than that day:

- **Both apps:**
  - A kerning group that tabular glyphs share with kerned glyphs stays the
    tabular glyphs', with its kerning; the engine gives the kerned glyphs a
    class of their own (`GLYPHOPT_KEEPS_KERNING`), and Apply a group of their
    own. Before, a class kerning written for such a group reached the
    tabular glyphs too.
  - **Monospaced:** Apply moves composites and width-keyed glyphs with their
    base and keeps the word space's advance.
  - The **Settings** menu (Paste, Load, Reset Settings) is disabled while a
    whole-font run or an Apply is at work, as the controls it sets are.
  - A click in the OpenType Features window's list keeps the features the
    current font lacks switched on, for the fonts that have them.
  - The word space's width is saved as the window shows it: Reset Settings
    clears it, and a unit switch in a font without an n no longer keeps a
    width in units as a percentage.
  - The OpenType Features window's status line shows its whole note as a
    tooltip.
  - A spacing group whose id happened to be digits only (about 1 group in
    110) lost its glyphs when the groups were read back from the font, and a
    group or glyph name that reads as a number came back as one (`2025` as
    `2025.0`). Only the numeric fields are read as numbers now, which also
    restores groups saved that way, and new ids never read as numbers.
- **RoboFont:**
  - After the **Font** pop-up moves the window to another font, the
    Tightness by Category window and the **Along the italic angle** tooltip
    follow it.
  - Unencoded right-to-left alternates named after their base
    (`beh-ar.init`) are read as right-to-left, from that base.
  - OpenType features: HarfBuzz no longer changes the sample's characters
    (normalization); features in `include()` files are read; the GDEF glyph
    classes come from `public.openTypeCategories`; and when the feature code
    compiles neither as it is nor without the positioning features, the
    window shows the error that stops the sample.
- **Build and tests:** `--check` also checks that the modules parse as
  Python 3.9 (RoboFont 4.4's) and that the engine library is universal and
  the one built from `engine/` as it is (`engine/build-stamp.txt`); `--test`
  runs the new `tests/robofont_window_test.py` and runs without RoboFont,
  skipping its tests with a message; the tools that compare with v1 find it
  through `KK_V1_ROOT`.

Checked after these fixes: the self-test passed in Glyphs 3.5.1 (Arial, with
`--groups`), in Glyphs 4.2 (Arial, with `--groups`; Trattatello, with
`--features`) and in RoboFont 4.6 (Arial, with `--groups`; Trattatello, with
`--features`); the engine's tests: 69 passed; the RoboFont headless test
(231 checks) and window test (25) and the Glyphs window test (155) passed.
See [Inside the apps](verification.md#inside-the-apps).

### One source, one build script

The repository was reorganized:

- `glyphs3/` and `glyphs4/` hold the Glyphs plugin, one build in two folders
  (it was `plugin/Kinetikern3.glyphsPlugin`), and `robofont/` the RoboFont
  extension (it was `RobofontPlugin/Kinetikern3.roboFontExt`). All three are
  built and committed, so that you can install them without building.
- `source/` holds the plugins' modules: `source/common` one copy of those
  every plugin shares, `source/glyphs` and `source/robofont` what each app
  has of its own. The Glyphs modules used to live inside the bundle and the
  RoboFont ones in `RobofontPlugin/source/lib`, each plugin with its own copy
  of the shared ones.
- One `build.sh` builds the three plugins; `RobofontPlugin/build.sh` is gone.
  The engine is built universal by default, and `--native` builds it for this
  Mac alone. `--install` and `--verify` name the app (`glyphs3`, `glyphs4` or
  `robofont`, and `--install all`), `--no-engine` works for all three
  plugins, `--check` is new, and `--test` runs the engine's tests, the
  RoboFont headless and window tests and the Glyphs window test. `--universal`,
  `--glyphs 4` and the RoboFont script's `--engine DIR` are gone. See
  [Building from source](../README.md#building-from-source).
- `tests/` holds the tests that run the plugins outside the apps:
  `tests/glyphs_window_test.py` (it was `tools/kk3_ui_smoke_test.py`),
  `tests/robofont_headless_test.py` (it was
  `RobofontPlugin/tests/test_headless.py`) and the new
  `tests/robofont_window_test.py`.
- `docs/` holds this documentation, which the README used to hold whole, and
  `docs/notes/` the dated design notes and the crash investigation, which
  were in `notes/`. The verification reports of 8 October 2026 and the crash
  investigation's scripts left the working tree: [Historical
  material](README.md#historical-material) links them at an earlier commit.

## 22 November 2026: Glyphs 4

Commit `f2e7e02`, merged the same day as
[pull request #17](https://github.com/bghryct/kinetikern3/pull/17). The same
bundle runs in Glyphs 4.2 (Python 3.14, PyObjC 12) as in Glyphs 3.5.1
(Python 3.11, PyObjC 10), with the same engine, window and tools. Four things
changed underneath, and Kinetikern3 handles them:

- **Quadratic outlines.** Glyphs 4 keeps a TrueType outline's quadratic
  curves, and PyObjC returns only the control point of a quadratic element,
  so the outline reader asks the Objective-C runtime for its points. Before
  that, Glyphs 4 read 595 of Arial's 2,674 spacing glyphs: every glyph with a
  curve was left out.
- **No `LTR`.** Glyphs 4 has `GSLTR` and no longer `LTR`; the kerning calls
  use `GSLTR`.
- **Closing a window.** In Glyphs 4, closing a window does not always reach a
  vanilla window's close callback, so every Kinetikern3 window now runs its
  close handler once on its own, and closes itself through it.
- **A glyph's character.** Glyphs 4's `characterForGlyph_` returns the code
  point, a number, not the character; the OpenType features code turns it
  into the character.

Glyphs 4 also reads some fonts differently from Glyphs 3, outside
Kinetikern3, so a whole-font run can differ by a few entries (Arial: 29,942
in Glyphs 4, 29,938 in Glyphs 3, from the quadratic outlines). Glyphs to
which Glyphs 4.2 gives an empty outline are left as they are, and the status
line counts those of the spacing set. The full account is in
[glyphs4/README.md](../glyphs4/README.md).

Added with the Glyphs 4 port, in the Glyphs plugin (the RoboFont extension
followed on 30 November):

| Request | In Kinetikern3 |
|---|---|
| OpenType feature toggles in the preview | **Features…** beside the sample text (since 30 November **OpenType Features…**, in the View row): the sample is set with the font's features as an Edit tab sets it (Glyphs' own feature composer), so both panes show small caps, old-style figures, case forms, fractions or a stylistic set, and the preview spaces and kerns those glyphs (see [OpenType features](guide.md#opentype-features)). |
| Set the word space, or the space character alone, as you want | **Word space ▸ Set to a width** in the Categories window: a width in font units or as a percentage of the n's advance; **The no-break space too** off changes the space character alone (see [The word space](conventions.md#the-word-space)). |

`build.sh` gained `--glyphs 4`, with which `--install` and `--verify` used
Glyphs 4 (today `--install glyphs4` and `--verify glyphs4`), and
`--features`, with which the self-test's OpenType stage must find features
that change its sample.

Checked: the self-test passed in Glyphs 4.2 and Glyphs 3.5.1 on Arial and
Trattatello. It checks each feature against an Edit tab with that feature
selected, and takes the word space set to a width through Apply and Revert.
The Glyphs window test (then `tools/kk3_ui_smoke_test.py`): 146 passed. See
[Inside the apps](verification.md#inside-the-apps).

## Kinetikern3 3.0.0

14 October to 3 November 2026, in the Glyphs plugin and the RoboFont
extension.

Kinetikern3 is Kinetikern2 with the issues filed against it
([this repository's issues](https://github.com/bghryct/kinetikern3/issues))
worked through. It installs next to Kinetikern2, with a bundle, menu item,
Objective-C classes, engine library and preference keys of its own. Each
setting starts from Kinetikern2's until you change it, and it reads a font's
Kinetikern2 spacing groups while the font has none of its own.

| Issue | In Kinetikern3 |
|---|---|
| [#5](https://github.com/bghryct/kinetikern3/issues/5) Main window always on top | A normal window that other windows can come in front of (the Joins window too). |
| [#8](https://github.com/bghryct/kinetikern3/issues/8) Text input for the sliders | A field beside each slider (Looseness, intensity, threshold, harness strength, text size): type a value, press Return. |
| [#9](https://github.com/bghryct/kinetikern3/issues/9) Not tight enough for a hairline | The Looseness runs from −3 to +2 (it was −1 to +1). Designers' own fits for hairline and thin fonts sit between −0.4 and +0.2; a tight display setting can need −2 to −3. |
| [#12](https://github.com/bghryct/kinetikern3/issues/12) Spacing without kerning | The **SDF Kerning Intensity** checkbox turns kerning off and on and keeps the intensity. |
| [#14](https://github.com/bghryct/kinetikern3/issues/14) Text size | A **Text size** slider and field (8–400 pt); pinch to zoom in the panes. |
| [#6](https://github.com/bghryct/kinetikern3/issues/6) Toggle and overlay views | **View:** **Side by side**; **Toggle**, one pane that a click or the space bar switches between the font and Kinetikern3; **Overlay**, the font over Kinetikern3, in red or both translucent. Toggle and Overlay break the font's lines where Kinetikern3's break, and **Align words** starts each of the font's words where Kinetikern3's does. |
| [#10](https://github.com/bghryct/kinetikern3/issues/10) Harness window goes blank | Not reproduced here. The Designer Harness window now follows the font when it is read again, keeps the selected pair, and shows a message instead of a blank pane if a drawing fails. |
| [#11](https://github.com/bghryct/kinetikern3/issues/11) Save and load settings | The **⋯** menu: **Copy Settings**, **Paste Settings** (as JSON, like RMX Tools), **Save Settings…**, **Load Settings…** and **Reset Settings**. |
| [#13](https://github.com/bghryct/kinetikern3/issues/13) Tightness by category | **Categories…**: a Looseness for each category (capitals, lowercase, small caps, figures, quotes, brackets, dashes, punctuation, symbols…) on top of the main one. |
| [#7](https://github.com/bghryct/kinetikern3/issues/7) Keep the font's general fit | **Categories…**: **Keep the font's fit** starts each kind of letter at the font's own tightness; **Stay close to the font's spacing** (0–100 %) moves every side back toward the font's. |
| [#16](https://github.com/bghryct/kinetikern3/issues/16) Inconsistent kerning of quotes; fewer exceptions | A spacing group can **follow a glyph**: its glyphs are spaced and kerned like the glyph you name, the double quote like the single quote, or each side like a glyph of its own (left like o, right like n). The **Exceptions** field beside the ignore threshold makes exceptions only where a glyph of a kerning class differs from its class by that much: with the threshold at 3 and Exceptions at 8, the all-glyph sample of the Glyphs window test (then `tools/kk3_ui_smoke_test.py`; 400 glyphs of Arial) goes from 17,322 exceptions to 9,335. |
| [#2](https://github.com/bghryct/kinetikern3/issues/2) Punctuation, E and F in light weights, the space | Kinetikern2 added punctuation, figures and small caps by convention, and the designer harness (E and F in light weights 41 % closer to their designers). Kinetikern3 adds the **word space**: in step with the n, or as designers of well-rated fonts set it (see [The word space](conventions.md#the-word-space)). |
| [#4](https://github.com/bghryct/kinetikern3/issues/4) Apache license | Apache License 2.0 (see [License](../README.md#license)). |
| [#1](https://github.com/bghryct/kinetikern3/issues/1) Automation | [Spacing QA](https://bghryct.github.io/KKQA/) checks the spacing of existing fonts (all of Google Fonts) with this engine. |

Most of these came on 14 October 2026, the day Kinetikern3 became a plugin of
its own; #16 came on 1 November. On 3 November came **Capitals to
lowercase** and **Lowercase to capitals** in the Categories window: how tight
a capital sits to a lowercase letter (Ha, To, Wo) and a lowercase letter to a
capital (aH, oT), through those pairs' kerning (see [Tightness by
category](spacing-groups.md#tightness-by-category)).

Since this release, the same bundle runs in **Glyphs 4** (see [22 November
2026: Glyphs 4](#22-november-2026-glyphs-4)). The ports of
[#3](https://github.com/bghryct/kinetikern3/issues/3) to FontLab and Sinter
are not part of this release. RoboFont has its port
([robofont/](../robofont/README.md)).
