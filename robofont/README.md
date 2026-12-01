[Kinetikern3](../README.md) ▸ RoboFont

# Kinetikern3 for RoboFont

This folder holds Kinetikern3 for RoboFont 4, built and ready to install:
`Kinetikern3.roboFontExt`. It runs the same engine as the Glyphs plugin and
has the same window, controls and tools: the live preview, Apply and
**Revert Last Apply**, tightness by category, spacing groups, punctuation,
figures and small caps by convention, the word space, OpenType features in
the sample text, the designer harness, connected scripts and the Joins
window, italics, the Pairs window, and a self-test inside the app. The pages
under [docs/](../docs/README.md) describe them for both apps, starting with
[Using Kinetikern3](../docs/guide.md). This page covers what RoboFont does
differently, and how to test and build the extension. For Glyphs, see
[glyphs3/](../glyphs3/README.md) and [glyphs4/](../glyphs4/README.md).

Lengths on this page are in units per 1000 em unless a font's own units are
named.

## Requirements

- RoboFont 4.0 or later. The extension carries its own engine. RoboFont 4.6
  has the Python packages the extension uses: fontTools, defcon, fontParts
  and vanilla, and uharfbuzz for the OpenType features. Without uharfbuzz,
  the sample text is set as typed, and the OpenType Features window says so.
- An Apple silicon or Intel Mac. A plain `./build.sh` builds the engine
  library for both. RoboFont 4.6 runs natively on Apple silicon. RoboFont 4.4
  is an Intel app: on Apple silicon it runs under Rosetta and needs the
  library's Intel half.

Tested with RoboFont 4.6 (build 2602231550, Python 3.12) on macOS 26 on
Apple silicon, on 30 November 2026, and before that with RoboFont 4.4 on an
Apple M1 under Rosetta, in October 2026. See [Test results](#test-results).

## Install

1. Download the repository (on GitHub, **Code ▸ Download ZIP**; see
   [Install](../README.md#install) on the front page) and unzip it; this
   folder is `robofont/` in it.
2. Double-click `Kinetikern3.roboFontExt`. RoboFont asks to install it.
3. Open a font and choose **Extensions ▸ Kinetikern3…**.

You can also copy `Kinetikern3.roboFontExt` into
`~/Library/Application Support/RoboFont/plugins/` yourself. RoboFont loads
extensions when it starts, so restart it after you copy the extension.

If you work in this repository, use
`./build.sh --no-engine --install robofont` instead. It links this folder's
extension into RoboFont's plugins folder rather than copying it, so RoboFont
loads the extension from your clone; `--no-engine` keeps the engine library
the extension comes with, so no Rust is needed. Restart RoboFont to load it,
and again after each new build. `--install robofont` refuses to replace an
installed copy (a real folder rather than a link): move that copy to the
Trash and run the command again.

Kinetikern3 runs next to any other extension, Kinetikern2's included.
Everything it puts into RoboFont's shared Python interpreter and Objective-C
runtime has a name of its own (`kk3_*` modules, `KK3*` classes), and so do
its menu item and its preference keys.

## Open the window

Open a font and choose **Extensions ▸ Kinetikern3…**. RoboFont 4.6 lists the
item directly in the Extensions menu, among the other extensions' items. The
window, *Kinetikern3 — Family Style*, starts on the font of the frontmost
font window, reads it in the background, and sets the sample text twice: the
font as it is, and Kinetikern3's live spacing and kerning. Choosing
**Extensions ▸ Kinetikern3…** again brings that font's window to the front.
With no font open, Kinetikern3 says *Open a font first.*

[Using Kinetikern3](../docs/guide.md) explains the window, starting with
[Opening the window](../docs/guide.md#opening-the-window). Where the guide
says **Master**, the RoboFont window has **Font**: see
[Fonts, not masters](#fonts-not-masters).

## How it differs from the Glyphs plugin

RoboFont works on UFOs, so the extension does what the Glyphs plugin does
with the UFO's own means.

### Fonts, not masters

A UFO is one master. The window's **Font** pop-up lists the open fonts by
family and style name, and Kinetikern3 reads, previews and applies to the
one chosen. For a family, choose each master in turn: each UFO has its own
kerning groups, kerning and spacing groups. When you choose another font, the
window moves to it, and that font's spacing groups, kerning and Revert point
come with it; the sample text is then set with that font's feature code. The
font you leave keeps its own Revert point.

### Kerning groups and kerning

The kerning groups are the UFO's: a glyph's left side is its `public.kern2`
group, and its right side its `public.kern1` group. A UFO allows a glyph one
group per side. When a glyph is in more than one, Kinetikern3 uses the first
by group name and lists those glyphs in the Output window.

New groups are named after the glyph they grew from (`public.kern1.T`), with
`.kk3` added when that name is taken (then `.kk3.2`, and so on). Kerning
pairs are written with the UFO's keys and precedence (glyph–glyph,
glyph–group, group–glyph, group–group): a class on the left of a pair is
`public.kern1.<group>`, on the right `public.kern2.<group>`.

### Glyph categories

Glyphs looks a glyph's category up in its glyph database; a UFO has none.
The extension takes the category from the glyph's code point. For an
unencoded glyph, it takes the code point of the name the glyph extends
(`a.sc` → a, `f_f_i` → f). For a name that the Adobe Glyph List does not
know, it takes the category of the glyph the name extends
(`Jacute.sc` → `Jacute`) or, for a composite, of its first component.

It follows Glyphs' own departures from the Unicode categories: spacing
accents and modifier marks are marks; % & @ § ¶ † ‡ ‰ ′ ″, µ and the
letterlike signs are symbols; the fraction slash is a figure; format
characters are separators. A glyph that the font's `public.openTypeCategories`
calls `mark` is a mark. On the encoded Latin, Greek, Cyrillic, punctuation
and symbol glyphs of Glyphs' glyph database, this gives Glyphs' category for
more than 99.5 % (5,320 of 5,323 on 9 October 2026).

### Metrics keys and composites

- **Metrics keys** are honoured where a UFO carries Glyphs' (exported by
  glyphsLib: `com.schriftgestaltung.Glyphs.glyph.leftMetricsKey` and the
  like, a layer's key before the glyph's). RoboFont does not evaluate them,
  so Apply writes the sides they give, as the engine resolved them. A glyph
  that a re-spaced glyph reaches through such a key, or as an aligned
  composite, is re-spaced with it: `Ntilde` moves with `N`.
- **An accented glyph built the way Glyphs aligns one** follows its base, as
  an aligned composite does in Glyphs: no contours of its own, one component
  that is not a mark, at the origin and neither scaled nor slanted, marks
  anywhere, the base's advance, and its base in the spacing set. Apply puts
  it where Glyphs' alignment would: its base component back at the origin,
  its marks moved with the base's outline, the base's new advance. glyphsLib's
  component data can turn this off (alignment −1 in
  `com.schriftgestaltung.Glyphs.ComponentInfo`).
- **Every other composite** is spaced as one shape and stays rigid: when a
  base glyph moves, the components drawing it move back by the same amount,
  so nothing slides apart.
- **A ligature built from components** (`f_i`) is spaced as one shape too.
  Its components keep the places the designer gave them (Glyphs would align
  them).

### OpenType features

RoboFont has no feature composer like the one that sets an Edit tab in
Glyphs. The extension compiles the UFO's feature code, with the files it
includes, with fontTools' feaLib into a stand-in font that has the UFO's
glyphs in its glyph order and the code's GSUB. HarfBuzz (uharfbuzz) then sets
the sample text with that font. Included files are read from the folder the
UFO is in, as the UFO specification has it (and as ufo2ft reads them), else
from inside the UFO.

HarfBuzz sets each run under its script and in its direction, with the
features you switch on and none of those it would apply by itself (ccmp,
liga, calt, init, medi, fina…): as with Glyphs' composer, only the features
switched on substitute. `init`, `medi`, `fina` and `isol`, when you switch
them on, apply by joining position in a script that joins.

RoboFont turns the GSUB and GPOS of a `.ttf` or `.otf` it opens into feature
code, and that code does not always compile: a `mark` feature can name
lookups that RoboFont could not write, and an `aalt` can carry script
statements. When the feature code does not compile, the extension compiles it
again without the positioning features (`kern`, `mark`, `mkmk`, `cpsp`…) and
`aalt`, which no sample text is set with. The OpenType Features window then
says which features were left out, and why. Trattatello's feature code, as
RoboFont 4.6 writes it, compiles only without `aalt`, `cpsp` and `kern`.
Feature code that does not compile even then leaves the sample text as typed,
and the window says why; Arial's, as RoboFont 4.6 writes it, is such code.
After you edit the feature code, click **Compile Again** in the OpenType
Features window.

How the features are used: [OpenType features](../docs/guide.md#opentype-features).

### Non-exporting glyphs

A UFO's non-exporting glyphs are those its `public.skipExportGlyphs` list
names. With **Non-exporting glyphs** on (in the progress row), they are
spaced and kerned like the rest, the sample text reaches them by `/name`
only, and Apply writes their sidebearings, groups and kerning. See
[Non-exporting glyphs](../docs/spacing-groups.md#non-exporting-glyphs).

### Italics

A font that leans by its italic angle (`italicAngle` in the UFO's font info,
3° or more and under 60°) is measured along it, as in Glyphs. The engine sees
the outlines sheared upright about half the x-height, and its sidebearings
come back in the font's frame: sidebearings and kerning are horizontal
offsets, which a shear keeps. Apply, Revert and the proofs work on the
outlines as drawn. The switch is in the progress row. It names the font's
angle (**Along the 12° italic angle**) and is disabled for an upright font.

A font that declares no italic angle but whose stems lean is measured along
that slant where Spacing QA's rule says so, as in Glyphs. The engine reads
the stems' slant (`kk3_stem_slant`), a check in the background compares the
kernel's glyphs upright and along it (`kk3_lean_wins`), and the font is read
again along the slant when that wins. The switch then reads
**Along the 21.5° slant of its stems**, and a click on it decides instead.
See [Italics](../docs/guide.md#italics).

### Undo and Revert

RoboFont's undo is per glyph and does not cover kerning and groups, so it
does not cover an Apply either. **Revert Last Apply** puts back everything an
Apply changed, every coordinate to the last bit. A move there and back is
not always exact in floating point (509.521 + 3 − 3 is 509.52099999999996,
which a `.glif` would keep), so Revert writes the saved values back instead.

When something was changed after the Apply, Revert asks first:
**Keep Later Changes**, **Revert Everything** or **Cancel**. As in Glyphs, a
window closed after an Apply hands its Revert point to the next window
opened for the same font, and a Revert point does not survive closing the
font.

### Redrawing

RoboFont redraws its whole font overview whenever glyphs change, and draws
the cells of the changed glyphs anew. So Apply and Revert hold the
notifications of the glyphs they edit and post them in batches, sized from
what the previous batches cost RoboFont: 30 glyphs at first, then 6 to 60,
for about 0.15 s of redrawing each, and at least every half second. RoboFont
then redraws a few times a second instead of after every slice of work.
Kerning is written in one batch (the table rebuilt, two notifications however
many pairs change), and groups likewise.

### Pairs, proofs and messages

- **Looking at a pair** opens a Space Center (Glyphs: an Edit tab). In the
  Pairs and Designer Harness windows, double-click a pair or click
  **Open in Space Center**: the Space Center shows the pair alone, between H
  and between o. **Open Proof** in the Joins window opens its proofs in a
  Space Center too.
- **Errors** go to RoboFont's Output window (Glyphs: the Macro panel), and
  the status line says *see the Output window*. When the menu item itself
  fails, the Output window comes to the front.
- **A font with nothing to space.** A UFO whose glyphs have neither code
  points nor names that say what they are (a scan's `cluster006.alt04`) has
  nothing to space. The window says *… has no exporting letters, figures,
  punctuation or symbols to space.*

### Settings and spacing groups

The window's settings are kept in RoboFont's extension defaults, under
`com.mirkovelimirovic.Kinetikern3.` keys. The spacing groups are kept in the
font's lib, under `com.mirkovelimirovic.Kinetikern3.spacingGroups`, and saved
with the UFO. Each setting starts from Kinetikern2's
(`com.mirkovelimirovic.Kinetikern2.` keys) until you change it, and a font
with Kinetikern2's spacing groups and none of Kinetikern3's starts from
those. Kinetikern3 never changes Kinetikern2's.

## Testing

### Outside RoboFont: the headless tests

`tests/robofont_headless_test.py` tests everything but the windows outside
RoboFont; the Joins window's rows are checked with vanilla stubbed. It works
on in-memory UFOs (fontParts' fontshell over defcon, what RoboFont edits)
with the real engine library from `robofont/Kinetikern3.roboFontExt/lib`, so
build first. `./build.sh --test` runs it after the build, with RoboFont's own
Python when RoboFont is in `/Applications`, else with `python3`. To run it
yourself, with fonts of your own:

```bash
PYTHONHOME=/Applications/RoboFont.app/Contents/Resources \
  /Applications/RoboFont.app/Contents/MacOS/python tests/robofont_headless_test.py Lato-Regular.ttf GreatVibes-Regular.ttf
```

Any `python3` with fontParts, defcon and fontTools runs it too, if the engine
library has that Python's architecture (the universal build has both). Two
tests need more. Comparing the categories with Glyphs' glyph database needs
glyphsLib with its glyph data; RoboFont's own copy of glyphsLib has none, so
with RoboFont's Python that test is skipped. Shaping the sample with
OpenType features needs uharfbuzz; without it, the features test only reads
the font's features.

A `.ufo` given is opened in memory and never saved. A `.ttf` or `.otf` is
turned into a UFO, its GPOS pair kerning into UFO groups and pairs. The test
prints a line for each check and `PASSED` or `FAILED` at the end, and exits
non-zero on a failure. What it checks, test by test:
[tests/robofont_headless_test.py](../docs/verification.md#testsrobofont_headless_testpy).

### Inside RoboFont: the self-test

`./build.sh --verify robofont [font]` runs the self-test inside RoboFont.
Like every `build.sh` run, it builds first; add `--no-engine` to keep the
engine library instead of building it. It never touches a RoboFont you have
open: it starts a temporary second RoboFont (`open -n`) with the test's
parameters on its command line, in the argument domain, so nothing is
written to your preferences, and the test uses a clipboard of its own. It
refuses unless RoboFont's plugins folder holds a link to this extension
(`--install robofont`), so the test never runs an old copy. It checks the
modules for syntax errors first, as one would otherwise show only as ten
minutes without a report, and runs one temporary instance at a time. It waits
up to 10 minutes for the report, prints a summary and where the report and
its images are, and exits non-zero unless the test passed. The test quits its
instance when it is done.

- `font`: a `.ufo` (or `.ufoz`), which the test copies to a temporary folder
  first, or a `.ttf` or `.otf`, which RoboFont imports. The default is
  `/System/Library/Fonts/Supplemental/Arial.ttf`.
- `--groups`: adds the spacing-groups stage.
- `--features`: the OpenType stage must find features of the font's own that
  change its sample (`smcp`, `onum`, `case`, `frac`…): a UFO whose feature
  code has them, or Trattatello, in macOS, whose GSUB and GPOS RoboFont
  writes as feature code when it opens the font.
- `--connected`: adds the connected-script stage. The font must be a
  connected script, such as Great Vibes (OFL, from Google Fonts).
- `--slant DEG --lean YES|NO`: for a design that leans without declaring an
  italic angle. The slant its stems show must be `DEG` (within 1°), and
  Kinetikern3 must measure it along that slant (`YES`) or upright (`NO`).
- `--profile`: profiles what runs on the main thread from Apply to the end of
  Revert (the window, RoboFont and other extensions alike), into
  `profile.txt` next to the report.
- `KK3_SETTINGS="connected NO intensity 200 …" ./build.sh --verify robofont …`:
  the window's settings for the test, as the window stores them (the stored
  names are in [Settings](../docs/guide.md#settings)).
- `ROBOFONT_APP`: the path to RoboFont when it is not
  `/Applications/RoboFont.app`.

RoboFont runs `kk3_startup.py` at every launch. It does nothing unless the
launch is a test instance, and then starts the test 5 seconds after launch.
In a test instance it also dismisses any alert, before the test and while it
runs, as nobody answers one there: Mechanic's update check, for one, and
RoboFont's own *Opening Large Fonts* alert for a font of more than 2,000
glyphs, which once held a run for its full ten minutes. The report lists each
alert it dismissed as a warning.

The test then:

1. Opens the font, chooses **Extensions ▸ Kinetikern3…** as a click does, and
   waits for the preview. It checks that a click reaches every control of the
   window, moves each slider and waits for the new preview (with Keep joins,
   the Looseness moves the rest of the font from the one matched to the
   joins), and chooses the menu item again: the open window must come to the
   front, not a second one.
2. Starts a whole-font run, cancels it at about 30 %, checks that the window
   settles, and runs the whole font again.
3. Applies the result without the confirmation dialog and reads the font
   back: 200 kerning entries, every group and sidebearing, every composite
   moved as one piece, every tabular glyph left as it is, and the
   punctuation, figure and word spaces. Then **Revert Last Apply**: the
   kerning, the groups, the sidebearings and every outline coordinate must be
   exactly as before.
4. Tests the designer harness, when the engine has it: its window, the
   conventions, Apply and Revert.
5. Turns the **Punctuation**, **Figures** and **Small caps** switches off and
   on again: letters untouched, each mark's sides as its convention says.
   Then the **Conventions** menu: **Handwriting** kerns capitals deeper and
   leaves lowercase pairs and the letters' sidebearings alone, and
   **Automatic** follows text faces for a font that neither joins nor leans.
6. With `--connected`, the connected-script stage: Keep joins keeps every
   join, the kept sides, the font's kerning between two kept sides and a
   period's distance; Apply, then the font read back with every join between
   the sample's letters still touching (by ink contact); an exact Revert;
   what Space joined letters breaks, counted; the setting off again.
7. Tests the window's features: the kerning switch, Toggle and Overlay, Copy
   and Paste Settings, a category's Looseness, Keep the font's fit, Stay
   close to the font's spacing, the word space as designers set it and set
   to a width (in font units and in % of the n, with the no-break-space
   switch, through Apply and Revert), and capitals to lowercase.
8. Tests the OpenType features. Each feature of a list (`smcp`, `c2sc`,
   `onum`, `lnum`, `pnum`, `tnum`, `case`, `frac`, `numr`, `dnom`, `sups`,
   `sinf`, `ordn`, `zero`, `liga`, `dlig`, `salt`, `swsh`, `titl`, `ss01`,
   `ss02`, and Arabic's `init`, `medi`, `fina`, `isol`, `rlig`) that the font
   has must set the stage's sample as HarfBuzz sets it with that feature
   alone, from the font's feature code compiled apart from the window by
   ufo2ft (or by feaLib without the positioning features and `aalt`, when the
   code compiles only so). Then, with those that change the sample on
   together (`frac` without `numr` and `dnom`, which compete with it), the
   preview must space and kern the glyphs they substitute. A font with none
   of them, or whose feature code does not compile even so (the OpenType
   Features window must then say so), gets a feature of the stage's own
   (`ss01`: a by its accented form) and its own feature code back afterwards.
9. Tests spacing groups that follow a glyph; spacing groups that space
   symmetrically or leave their glyphs alone (**Symmetric glyphs**, the
   **Mode** pop-up, Apply and Revert); and **Monospaced**.
10. With `--groups`, the spacing-groups stage: in the Spacing Groups window,
    driven like a user, it freezes the capitals, spaces the figures looser
    with half the kerning force and presses **By Category**. It opens the
    Spacing Groups and Pairs windows, runs the whole font, applies, checks
    that the frozen glyphs, their groups and the kerning between them did not
    change, measures the pairs, reverts, and checks that the font is as
    before.
11. Saves `window.png` (and the `harness`, `harness-letters`, `features`,
    `connected`, `pairs` and `groups` images of the stages that ran) and
    `selftest.json`, closes the window and the font without saving, and
    quits.

Throughout, a 60 Hz heartbeat measures how long the main thread is busy at a
time. While the window works by itself (the preview, whole-font runs, and
Apply and Revert, which write in slices), the longest stall must stay under
500 ms. Opening and closing the window are reported but not judged.

If the temporary RoboFont crashes, `build.sh` shows what crashed, and the run
fails. What the stages check, in both apps:
[Inside the apps](../docs/verification.md#inside-the-apps).

## Developing

This folder holds the extension as `build.sh` builds it:

| Path | What it is |
|---|---|
| `Kinetikern3.roboFontExt` | The extension, version 3.0.0. |
| `Kinetikern3.roboFontExt/info.plist` | Its name and version; the menu item **Kinetikern3…** (`kk3_menu.py`); the script RoboFont runs at launch (`kk3_startup.py`); the RoboFont it needs, 4.0 or later. `build.sh` writes it. |
| `Kinetikern3.roboFontExt/lib/` | The Python modules (from `source/common` and `source/robofont`); the learned tables of the designer harness and of the punctuation conventions, `kk3_harness.json` and `kk3_punctuation.json`; the engine, `libkinetikern3.dylib`. |
| `Kinetikern3.roboFontExt/license` | A copy of the Apache License 2.0. |

Do not edit the files inside it. `build.sh` assembles the extension from
`source/common` (the modules every plugin shares, and the two learned
tables) and `source/robofont` (RoboFont's own modules). It adds the engine
library and a copy of the license, and writes `info.plist`, whose time stamp
is that of the last commit. Edit
`source/`, rebuild, and commit the rebuilt plugins with your change. See
[source/README.md](../source/README.md),
[Building from source](../README.md#building-from-source) and
[How build.sh assembles the plugins](../docs/architecture.md#how-buildsh-assembles-the-plugins).

```bash
./build.sh --no-engine                      # after editing source/: assemble the plugins, keep their engine library
./build.sh                                  # the engine too, universal (needs rustup with both macOS targets)
./build.sh --native                         # the engine for this Mac's architecture only (see below)
./build.sh --test                           # the engine's tests first; after the build, the headless tests and the Glyphs window test
./build.sh --no-engine --install robofont   # link this folder's extension into RoboFont's plugins folder
./build.sh --verify robofont [font]         # build, then run the self-test in a temporary second RoboFont
./build.sh --check                          # before you commit: the plugins hold what source/ builds
```

Every build writes all three plugins (`glyphs3/`, `glyphs4/` and `robofont/`)
with one engine library. A universal build needs rustup's Rust with both
macOS targets (`rustup target add aarch64-apple-darwin x86_64-apple-darwin`).
On Apple silicon, `--native` builds the engine for arm64 only, and a RoboFont
that runs as an Intel app cannot load that: RoboFont 4.4 under Rosetta, for
one, or any RoboFont on an Intel Mac. Use the default universal build for
anything you commit or share. The engine library is replaced atomically, so a
running RoboFont keeps the one it loaded; restart RoboFont to load a new
build.

An older engine library, without the connected-script mode, the designer
harness or spacing groups, still works: the extension leaves out what the
engine lacks. The harness's label then says *harness unavailable: rebuild the
extension (build.sh)*. For Connected script, the same note shows only in the
tooltip of the **Joins…** button, and the checkbox is disabled. Spacing
groups are not applied. `./build.sh --check` fails when the three plugins'
engine libraries differ.

The modules in `source/common` are the same files in every plugin:
`kk3_bridge` (the engine), `kk3_harness` and `kk3_punctuation` with their
tables, `kk3_features` and `kk3_features_window` (the sample text set with
the font's features: Glyphs' feature composer in Glyphs, feaLib and HarfBuzz
in RoboFont), `kk3_joins_window` (a host object opens its proofs: a Space
Center here, an Edit tab in Glyphs) and `kk3_ui` (every window closed the
same way in every app). What is RoboFont's, in `source/robofont`:

| Module | Role |
|---|---|
| `kk3_host` | What the extension asks of RoboFont, in one place: the fonts that are open, a font's name, the extension's preferences, messages, the Output window, a Space Center on a few pairs. |
| `kk3_args` | The parameters of unattended runs (`build.sh --verify`), read from the argument domain only; keeps the extension's folder on `sys.path`. |
| `kk3_snapshot` | A UFO read into engine input, in slices: outlines decomposed with a pen, ink measured exactly from the points (curve extremes solved only where a curve reaches past its on-curve points), categories, groups, composites, metrics keys, tabular figures, non-exporting glyphs, the italic angle and the slant of the stems. |
| `kk3_apply` | Plan, Apply and Revert on the UFO: defcon underneath, notifications held glyph by glyph and posted in batches, kerning written in one batch, Revert exact to the last bit. |
| `kk3_window` | The main window, with the **Font** pop-up. |
| `kk3_selftest` | The self-test inside RoboFont (`build.sh --verify robofont`). |
| `kk3_menu`, `kk3_startup` | The menu item; the script RoboFont runs at launch, which starts the self-test in a test instance only. |
| `kk3_groups`, `kk3_proof`, `kk3_categories_window`, `kk3_groups_window`, `kk3_harness_window`, `kk3_pairs_window` | The spacing-groups model, the proof panes, and the Categories, Spacing Groups, Designer Harness and Pairs windows: close copies of the Glyphs plugin's, with RoboFont's means (the font's lib, a Space Center). A change to one of them usually belongs in its Glyphs twin too. |

Every module of both plugins, and its role:
[Plugin modules](../docs/architecture.md#plugin-modules).

## Test results

The RoboFont results are in [Verification](../docs/verification.md):
[Results](../docs/verification.md#results) for 30 November 2026
(RoboFont 4.6), and
[RoboFont 4.4, October 2026](../docs/verification.md#robofont-44-october-2026)
for the earlier runs.

## License

Copyright 2026 Mirko Velimirovic. Licensed under the
[Apache License, Version 2.0](../LICENSE); the extension carries a copy as
`license`. See also [NOTICE](../NOTICE).
