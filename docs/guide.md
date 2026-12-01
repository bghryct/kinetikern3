[Kinetikern3](../README.md) ▸ Using Kinetikern3

# Using Kinetikern3

This page explains the Kinetikern3 window: how to open it, what each control
does, how to compare the font with Kinetikern3, how to set the sample with
OpenType features, how to keep and share settings, the Pairs window, italics,
what Apply writes into the font, and what Kinetikern3 cannot do yet.

The window is the same in Glyphs 3, Glyphs 4 and RoboFont 4. Where RoboFont
differs, this page says so briefly; [robofont/README.md](../robofont/README.md)
has the details. A UFO is one master, so where this page says "master",
RoboFont works on the font chosen in the window.

Lengths on this page are in units per 1000 em unless a font's own units are
named. Arial has 2048 units per em, so its default ignore threshold of 5 per
1000 em is 10.24 of its own units.

Other pages cover the rest of the window:
[Tightness, spacing groups and special glyphs](spacing-groups.md) (the
Categories and Spacing Groups windows, tabular glyphs, monospaced designs,
non-exporting glyphs), [Conventions and the designer harness](conventions.md)
(punctuation, figures, small caps, the word space, the harness) and
[Connected scripts](connected-scripts.md) (joining scripts and the Joins
window).

On this page:

- [Opening the window](#opening-the-window)
- [Controls](#controls)
- [Views](#views)
- [OpenType features](#opentype-features)
- [Settings](#settings)
- [Pairs, loosest to tightest](#pairs-loosest-to-tightest)
- [Italics](#italics)
- [What Apply writes](#what-apply-writes)
- [Known limitations](#known-limitations)

## Opening the window

**Glyphs 3 and Glyphs 4.** Open a font and choose **Filter ▸ Kinetikern3…**.
The window works on the master the font window shows. Choosing
**Filter ▸ Kinetikern3…** again brings that font's window to the front: each
font has one Kinetikern3 window.

**RoboFont.** Open a font and choose **Extensions ▸ Kinetikern3…**. The item
sits directly in the **Extensions** menu: RoboFont makes a submenu only for an
extension with several items or help pages. The window works on the current
font, and choosing the item again brings that font's window to the front.
Where Glyphs has a **Master** menu, the window has a **Font** menu that lists
the open fonts (see [Master, threads and budget](#master-threads-and-budget)).

With no font open, Kinetikern3 says *Open a font first.*

The window is a normal window: the font window and other windows can come in
front of it. It remembers its size and position. Its title names the font,
for example *Kinetikern3 — Arial* (in RoboFont, the family and style name).
Closing it closes the windows it opened too (Spacing Groups, Pairs, Designer
Harness, Joins, Tightness by Category, OpenType Features). Closed while Apply
or Revert is writing, it finishes writing first (a second or two at most),
so that the master is never left half written.

When it opens, the window:

1. reads the master's outlines in slices of a few milliseconds, so the app
   keeps responding (*Reading outlines* in the progress row). With
   **Connected script** on, it then looks for a connected script's joins
   (*Looking for joins…*);
2. runs Phase 1 in the background (*Phase 1/3: Analyzing SDFs*);
3. shows two panes over the sample text:
   - **Left:** the font as it is, with its own spacing and kerning.
   - **Right:** Kinetikern3's live result, its sidebearings and kerning.

The status line under the panes then reports the result (see
[The status line](#the-status-line)).

The sample text takes several paragraphs, and the `/glyphname` escapes of
Glyphs' Edit view and RoboFont's Space Center (`/T/o /f/parenright`). A name
ends at a space (which the escape takes with it), at the next `/`, at other
white space or at a line break. A name the window does not know (not a glyph
of the font, or a non-exporting glyph while **Non-exporting glyphs** is off)
is set as typed. Scrolling any of the three text areas scrolls the other
two. The window keeps the sample text between sessions. The default sample
has `Hamburgefonstiv HOHOHOHO nonononono`, capital pairs
(`AVATAR TYPE WAVE LT`), a pangram and a line of escapes
(`/T/o/T/a/T/e /V/A/V/o /P/A /r/period …`); replace it with any text.

The window has these rows, top to bottom:

- the spacing, kerning and conventions controls;
- **Master** (RoboFont: **Font**), **Threads**, **Max pairs**,
  **Categories…**, **Connected script**, the **⋯** menu and **↻**;
- **Apply to**, **Replace existing kerning**, the buttons that open the other
  windows, **Revert Last Apply** and **Apply to Font**;
- the progress row: the progress bar, **Monospaced**, **Non-exporting
  glyphs**, **Along the italic angle** and **Cancel**;
- the View row: **View**, **OpenType Features…** and **Text size**;
- the two panes, the sample text and the status line.

## Controls

Every slider has a field beside it: type a value and press Return. The
controls are listed row by row, as the window has them.

### Spacing, kerning and conventions

- **Looseness / Tightness.** How tight Pass 1 spaces: the ratio of its spring
  tension to its bounding repulsion, which sets the rest gap of each rhythm
  group. It runs from −3 (tight) to +2 (loose). 0 (ratio 3.86, the default)
  is v1's tuned median over 30 Google Fonts families. Designers' own fits for
  hairline and thin fonts sit between −0.4 and +0.2; a tight display setting
  can need −2 to −3. The label under the slider shows the resulting spring,
  repulsion and rest gaps. When the Looseness is fitted to frozen glyphs or
  kept joins, the slider is an offset from that fit, and the label says so
  (*0 = the frozen glyphs' Looseness*, then the fitted value).
- **SDF Kerning Intensity.** The check box turns kerning off and on. Off, the
  preview shows Kinetikern3's spacing alone, and Apply writes the spacing
  alone, as at 0 %: with **Replace existing kerning** on, Apply then removes
  the kerning between the glyphs it spaces. The intensity keeps its value for
  when kerning is on again. The slider and field set the coupling β of
  Pass 2's contour field, 0–200 %; 100 % (the default) is v1's calibration
  against designers' kerning. The label under the slider shows β.
- **Ignore threshold (per 1000 em).** 0–20, default 5. Kerning values smaller
  than this are left out of the preview and of Apply. The threshold applies
  to the final value, *after* the engine's own calibrated dead zone (1.5 % of
  the UPM on the raw contrast, from v1), not instead of it. When the font does
  not have 1000 units per em, the label also gives the value in the font's
  units. At 0 every non-zero kern is kept.
- **Exceptions.** Beside the ignore threshold, in units per 1000 em. A glyph
  of a kerning class gets an exception of its own only where its kerning
  differs from its class's by this much or more; closer, it takes the class's
  value. Empty (the default; the empty field shows *as left*, the threshold
  to its left): the ignore threshold. Raise it for fewer exceptions without
  leaving out small kerning (see
  [Classes and exceptions](architecture.md#classes-and-exceptions)). With the
  threshold at 3 and Exceptions at 8, the all-glyph sample of the Glyphs
  window test (400 glyphs of Arial) goes from 17,322 exceptions to 9,335.
  When Exceptions is above the threshold, the threshold's label adds it
  (*exceptions past 8*).
- **Designer harness.** Off by default. On: corrections toward what designers
  of well-spaced fonts do, applied after the solve, in the preview, the
  whole-font run and Apply. The slider and field beside it set the strength,
  0–100 % of what the data say (default 100 %). The label under them says
  what the harness corrects for this master and whose conventions the
  spacing follows, for example *harness off · text faces' conventions*. See
  [Designer harness](conventions.md#designer-harness).
- **Punctuation.** Punctuation by convention, on by default: each punctuation
  mark's sides set the way designers of well-spaced fonts set them, and each
  mark kerned with its own share of what its shape suggests. It covers every
  mark Latin text uses (guillemets, low quotes, ¡ ¿, § ¶ † ‡…) and the symbols
  that sit with figures ($ € £ # + × …). A mark's case form takes its base
  mark's sides. In a master with numerators and denominators, the fraction
  slash takes the conventions of a slash in a fraction. Off: punctuation is
  spaced and kerned from its shape alone, and the designer harness leaves it
  alone too. See [Punctuation by convention](conventions.md#punctuation-by-convention).
- **Figures.** Figures by convention, on by default: proportional figures (the
  default ones, or `.lf` / `.pnum` forms) spaced the way designers space them.
  From their shapes alone the model sets them 6–26 units per side too tight.
  The switch also covers what goes with figures: old-style figures, fractions
  (precomposed, and the numerators and denominators of a typed one),
  superscripts, subscripts and ordinals. Tabular figures are left as they are
  either way (see [Tabular glyphs](spacing-groups.md#tabular-glyphs)). See
  [Figures by convention](conventions.md#figures-by-convention).
- **Small caps.** Small caps by convention, on by default: small caps
  (`a.sc`, `a.smcp`, `A.c2sc`, accented ones by their letter) spaced the way
  designers space them beside the capitals they follow. The model is already
  about as close to them as to the lowercase, so the gain is small. Off: small
  caps are spaced from their shapes alone. See
  [Figures by convention](conventions.md#figures-by-convention).
- **Conventions.** The menu under the switches: **Automatic** (the default),
  **Text faces**, **Display** or **Handwriting**. It sets the punctuation's
  conventions, the harness's punctuation, and how far a capital reaches over
  its neighbour; the word space **As designers set it** follows it too.
  **Automatic** follows handwriting for a connected script or a master whose
  stems lean without an italic angle, else text faces. See
  [Conventions and Pass 2's pair classes](conventions.md#conventions-and-pass-2s-pair-classes).
- **Harness…** opens the Designer Harness window: the pairs the harness
  changes most, drawn with and without it (see
  [Designer harness](conventions.md#designer-harness)).

### Master, threads and budget

- **Master.** The master that is read, solved and written. The window starts
  on the master the font window shows; choosing another reads it.
  In RoboFont, this is the **Font** menu. A UFO is one master, so the menu
  lists the open fonts and the window works on the one chosen. For a family,
  choose each master's UFO in turn: each has its own groups and kerning.
  Choosing another font moves the window to it, with that font's spacing
  groups, kerning, revert point and OpenType features; if that font has a
  Kinetikern3 window of its own, that window comes to the front instead. The
  menu follows the fonts you open and close (see
  [Fonts, not masters](../robofont/README.md#fonts-not-masters)).
- **Threads.** *Auto* (the default) uses all cores but one (*Auto (7 of 8
  cores)* on an M1), or pick 1 to all. It takes effect from the next job.
- **Max pairs.** The budget of a whole-font run: at most this many kerning
  entries, the least important left out (see
  [Threshold and budget](architecture.md#threshold-and-budget)). The kept
  joins' and the designer harness's entries come on top of it. Default
  30,000; empty or 0 means no limit. The note beside it warns when there is
  no limit (*unlimited: large files*) and above 100,000 (*large: big files*):
  large source files, slow exports. The sample-text preview has no budget.
- **Categories…** opens Tightness by Category (see
  [Tightness by category](spacing-groups.md#tightness-by-category)): a
  Looseness for each category, capitals to lowercase (and lowercase to
  capitals), **Keep the font's fit**, **Stay close to the font's spacing**,
  and the word space (also set to a width of your own). Its title counts the
  adjustments in use, for example *Categories (2)…*, and its tooltip lists
  them.
- **Connected script.** For scripts whose letters join (see
  [Connected scripts](connected-scripts.md)): finds the joins in the master's
  own spacing and kerning. A font whose letters do not join is spaced as
  usual, so it is on by default. The menu beside it:
  - **Keep joins** (the default) keeps every joining side's sidebearing and
    the master's kerning between two joining sides, so every join stays as
    drawn and the rest of the font is spaced around the letters (see
    [Keep joins](connected-scripts.md#keep-joins)).
  - **Space joined letters** spaces the letter bodies without their join
    strokes and lets two joining letters overlap with no kerning. Joins can
    break; **Joins…** counts them (see
    [Space joined letters](connected-scripts.md#space-joined-letters)).

  A design whose glyphs touch by construction (a line or a grid through every
  glyph) keeps every side that touches (see
  [Designs whose glyphs touch by construction](connected-scripts.md#designs-whose-glyphs-touch-by-construction)).
- **⋯** (the action menu): **Copy Settings**, **Paste Settings**, **Save
  Settings…**, **Load Settings…** and **Reset Settings** (see
  [Settings](#settings)).
- **↻** reads the master again: after you edit outlines in the app. The
  OpenType features are compiled again too, when one is on.

### Apply and the other windows

- **Apply to.** **Glyphs in sample text** (the default) applies the preview.
  **Whole font** runs every glyph with progress and Cancel, then applies; a
  finished whole-font run that still matches the settings is applied as it
  is.
- **Replace existing kerning.** On by default. Removes the master's existing
  entries between the glyphs and groups that get new kerning. Existing pairs
  across scripts, which the engine never evaluates, are kept, and so is the
  kerning between frozen glyphs. Off: existing glyph pairs stay and keep
  overriding new class pairs (the dialog counts them).
- **Spacing Groups…** opens the group picker (see
  [Spacing groups](spacing-groups.md#spacing-groups)): space parts of the font
  with their own Looseness and kerning force or with both sides equal, freeze
  them, leave them alone, or space and kern them like a glyph you name.
- **Pairs…** opens the Pairs window (see
  [Pairs, loosest to tightest](#pairs-loosest-to-tightest)).
- **Joins…** opens the Joins window of a connected script (see
  [The Joins window](connected-scripts.md#the-joins-window)): joins broken,
  nearly touching, fragile or crossing as drawn, what the preview does to the
  joins, drawing advice for the kept sides, and proofs in an Edit tab
  (RoboFont: a Space Center). Its title gives the checker's count: *650 joins
  kept…*, or *121 joins break…*; with **Connected script** on, *No joins*
  when the font's letters do not join.
- **Revert Last Apply** puts the kerning, groups and sidebearings back as
  they were before the last Apply (see [Undo and Revert](#undo-and-revert)).
- **Apply to Font** plans the writes, asks once in a dialog that lists what
  will change, then writes in slices with a progress bar (see
  [What Apply writes](#what-apply-writes)).

### The progress row

- **The progress bar** shows the current step: *Reading outlines*, *Looking
  for joins…*, *Phase 1/3: Analyzing SDFs*, *Phase 2/3: Evaluating pairs*
  (with the seconds elapsed in a whole-font run), *Phase 3/3: Grouping &
  pruning*, *Planning*, *Applying*, *Reverting*. A preview shows its progress
  (*Preview — …*) only when it takes longer than a quarter of a second.
- **Monospaced.** For a monospaced design: the master is read again, every
  glyph keeps its advance and is balanced in it, and nothing is kerned (see
  [Monospaced designs](spacing-groups.md#monospaced-designs)). Off by
  default; the status line suggests it when 80 % or more of the glyphs share
  one advance. While it is on, the kerning switch and the intensity are
  disabled.
- **Non-exporting glyphs.** Reads the master's non-exporting glyphs too (see
  [Non-exporting glyphs](spacing-groups.md#non-exporting-glyphs)): they are
  spaced and kerned like the rest, the sample text reaches them by `/name`
  (they never take a character), and Apply writes their sidebearings, groups
  and kerning. Off by default. Switching it reads the master again.
- **Along the italic angle.** On an italic master (italic angle 3° or more,
  under 60°), measures its spacing along the angle (see [Italics](#italics)).
  On by default. The check box names the master's angle (*Along the 12°
  italic angle*) and is disabled for an upright master (and for an angle of
  60° or more, an error in the font). On a master that declares no angle but
  whose stems lean, it reads *Along the 21.5° slant of its stems*, and
  Spacing QA's rule sets it (see
  [Designs that lean without an italic angle](#designs-that-lean-without-an-italic-angle));
  a click overrides the rule for that master.
- **Cancel** stops reading, Phase 1, a preview, a whole-font run or the
  planning of an Apply. Once Apply or Revert has started writing, it runs to
  the end. Stopped before Phase 1 is done, the window waits for **↻**.

### View and text size

- **View:** **Side by side**, **Toggle** or **Overlay** (see [Views](#views)).
- **OpenType Features…** opens the list of the font's features the sample is
  set with (see [OpenType features](#opentype-features)). The tags switched
  on show in the panes' captions, and the button counts them:
  *OpenType Features (2)…*.
- **Text size.** The point size of the proofs, 8–400 pt (slider or field;
  default 48 pt). Pinch in a pane to zoom.

### The status line

The status line under the panes reports the last result:

- the master, the glyphs spaced, and how many glyphs of the sample were
  kerned (after a whole-font run: the glyphs kerned, the pairs in scope and
  the class pairs solved);
- the entries, split into class pairs and exceptions, and the entries that
  kept joins and the designer harness add after the budget;
- how many entries the budget dropped (whole-font run);
- timings and the number of threads;
- after a whole-font run, where the word space sits (see
  [The word space](conventions.md#the-word-space)).

After a preview, notes follow where they apply:

- a connected script: the join mode, what was found, and how many joins are
  kept;
- *monospaced: every advance kept, each glyph balanced in it, nothing
  kerned*; or, when 80 % or more of the glyphs share one advance, a
  suggestion to use **Monospaced**;
- the tabular glyphs left as they are, with the first three named (see
  [Tabular glyphs](spacing-groups.md#tabular-glyphs));
- the glyphs left alone by spacing groups;
- the non-exporting glyphs spaced and kerned;
- Glyphs only: glyphs whose contours Glyphs 4.2 draws no outline for, which
  are left as they are (see
  [What is different in Glyphs 4](../glyphs4/README.md#what-is-different-in-glyphs-4)).

During a whole-font run, the controls that would restart it are disabled.
The sample text stays editable, and the panes keep rendering.

## Views

**View** sets how the font and Kinetikern3 are compared:

- **Side by side** (the default): the font as it is on the left, Kinetikern3
  on the right.
- **Toggle:** one pane. A click in it, or the space bar once the pane has the
  focus, switches between the font and Kinetikern3. The **Font as it is** /
  **Kinetikern3** switch beside **View** shows which, and switches too.
- **Overlay:** the font drawn over Kinetikern3, in red (**Font in red**, the
  default) or both at half strength (**Both translucent**). Where a glyph
  shows twice, the two spacings differ.

In Toggle and Overlay the font's lines break where Kinetikern3's do, so each
word stays where it is when you switch. In Overlay, **Align words** (on by
default) starts each of the font's words where Kinetikern3's starts: what
differs inside a word is then its spacing and kerning alone, not what built
up before it on the line. Toggle shows that drift.

## OpenType features

**OpenType Features…**, in the View row above the panes, lists the font's
substitution features, each with a switch: small caps, old-style or tabular
figures, case-sensitive forms, fractions, superscripts, ordinals, ligatures,
stylistic sets (by their names in the font), Arabic's positional forms.
Switching one on sets the sample text again with it, as an Edit tab with that
feature selected sets it.

- **Both panes show the result.** The font as it is on the left, with its own
  spacing and kerning; Kinetikern3 on the right. The preview solves the
  glyphs the features substitute like the rest of the sample, so `a.sc`,
  `one.osf` or `parenleft.case` are spaced (by convention where there is one:
  small caps, old-style figures, case forms) and kerned with their
  neighbours, and an Apply to **Glyphs in sample text** writes them.
- **Only substitutions.** Positioning features (kern, mark, cpsp…) are left
  out: the panes show the font's kerning on the left and Kinetikern3's on the
  right. `aalt` is left out too, and so is an inactive feature.

### How Glyphs sets the sample

Glyphs' own feature composer, the one the Edit view uses, runs the font's
compiled features over each paragraph, script run by script run (an Arabic
word under `arab`, a Latin one under `latn`), as browsers and layout
applications do. An Edit tab with no script chosen uses the font's default
script instead, so a feature the font declares under one script alone can
differ there: Trattatello's `liga` is declared under `latn` only, and
Kinetikern3 shows its ffi and T_h where such a tab does not.

The features are compiled when the first one is switched on (34 ms for
Trattatello, about a second for Arial, whose `mark` feature is large; the
status line says so meanwhile), and again after **↻** or **Compile Again**
(after you edit the feature code).

### How RoboFont sets the sample

A UFO has no feature composer. fontTools' feaLib compiles the font's feature
code (with the files it includes) into a stand-in font that has the code's
substitutions alone, and HarfBuzz sets each run with it: under its script, in
the script's direction, with the features switched on and none of those
HarfBuzz would apply by itself. In a script that joins, `init`, `medi`,
`fina` and `isol` switched on are applied by joining position, as a reader
gets them. RoboFont has both fontTools and HarfBuzz.

When the feature code does not compile as it is, it is compiled again
without the positioning features and `aalt`, which no sample is set with. A
`.ttf` or `.otf` that RoboFont opened has its GSUB and GPOS as feature code,
and its `mark` feature can name lookups RoboFont could not write. The
Features window then says which features were left out, and why. See
[OpenType features](../robofont/README.md#opentype-features) on the RoboFont
page.

### The Features window

- **None** switches every feature off: the sample as it is typed (characters
  by the cmap, `/name` escapes).
- **Text defaults** switches on what browsers and layout applications apply
  to running text (ccmp, locl, rlig, rclt, calt, clig, liga, rvrn), those of
  them the font has; the other switches stay as they are.
- **Compile Again** compiles the font's features again and sets the sample
  with them: after you edit the feature code.

The window's note names the glyphs that the features switched on bring into
the sample. The features on are kept with the window's settings (a tag the
font lacks does nothing there), and in Copy and Save Settings (the
`features` key).

## Settings

The **⋯** menu keeps the window's settings as JSON:

```json
{"kinetikern3": 1, "looseness": -0.4, "kerning": true, "intensity": 100.0, "threshold": 5.0, ...}
```

- **Copy Settings** and **Paste Settings** go through the clipboard, so a
  setting can be passed around as text.
- **Save Settings…** and **Load Settings…** use a `.json` file.
- **Reset Settings** goes back to Kinetikern3's defaults. **Paste Settings**
  brings back settings you copied before.

Every setting of the window's controls is in it, with the Categories
window's settings and the OpenType features switched on. The sample text,
the master (RoboFont: the font) and the font's spacing groups stay out: the
window keeps the sample text in the app's preferences, and the spacing groups
belong to the font.

Paste and Load set each control as a click would, so the preview follows.
They leave out keys they do not know (from a later version, say) and values
of the wrong kind, and the status line names what they left out. A number
outside its range is brought into it. **Connected script**, its mode and
**Along the italic angle** are set only when they change, as each starts the
engine again; **Monospaced** and **Non-exporting glyphs** come last, as each
reads the master again. JSON without the `"kinetikern3"` key is not taken:
the status line says it holds no Kinetikern3 settings.

The keys:

| Key | Control | Values |
|---|---|---|
| `kinetikern3` | the format | `1` |
| `looseness` | **Looseness / Tightness** | −3 to 2 |
| `kerning` | the **SDF Kerning Intensity** check box | `true`, `false` |
| `intensity` | its slider | 0 to 200 (%) |
| `threshold` | **Ignore threshold** | 0 to 20 |
| `exceptions` | **Exceptions** | 0 (empty: the threshold) to 200 |
| `harness` | **Designer harness** | `true`, `false` |
| `harnessStrength` | its strength | 0 to 100 (%) |
| `conventions` | **Conventions** | `"auto"`, `"text"`, `"display"`, `"handwriting"` |
| `punctuation`, `figures`, `smallCaps` | **Punctuation**, **Figures**, **Small caps** | `true`, `false` |
| `connected` | **Connected script** | `true`, `false` |
| `joinMode` | its menu | `"keep"`, `"space"` |
| `alongSlant` | **Along the italic angle** | `true`, `false` |
| `monospace` | **Monospaced** | `true`, `false` |
| `nonExporting` | **Non-exporting glyphs** | `true`, `false` |
| `maxPairs` | **Max pairs** | a number; 0: no limit |
| `threads` | **Threads** | 0 (Auto), or a number of threads |
| `applyTo` | **Apply to** | `"sample"`, `"whole"` |
| `replaceKerning` | **Replace existing kerning** | `true`, `false` |
| `textSize` | **Text size** | 8 to 400 (pt) |
| `view` | **View** | `"side"`, `"toggle"`, `"overlay"` |
| `overlay` | Overlay's colours | `"red"`, `"translucent"` |
| `alignWords` | **Align words** | `true`, `false` |
| `keepFit` | **Keep the font's fit** | `true`, `false` |
| `stayClose` | **Stay close to the font's spacing** | 0 to 100 (%) |
| `categories` | each category's Looseness | the categories that are not 0, each −1.5 to 1.5: `{"quotes": 0.5}` |
| `wordSpace` | **Word space** | `"keep"` (As it is), `"step"` (In step with the n), `"convention"` (As designers set it), `"custom"` (Set to a width) |
| `wordSpaceValue` | its width | a number (up to 4 em in font units, or 400 % of the n), or `null` before one is set |
| `wordSpaceUnit` | its unit | `"units"` (font units), `"n"` (% of the n) |
| `wordSpaceNbsp` | **The no-break space too** | `true`, `false` |
| `capsToLowercase`, `lowercaseToCaps` | **Capitals to lowercase**, **Lowercase to capitals** | −1.5 to 1.5 |
| `features` | the OpenType features switched on | a list of tags: `["smcp", "onum"]` |

The category keys are `capitals`, `lowercase`, `smallcaps`, `letters`
(letters without case), `figures`, `quotes`, `brackets`, `dashes`,
`punctuation` (other punctuation), `symbols` and `other` (marks and other).

Besides the JSON, the window remembers its settings between sessions in the
app's preferences: in Glyphs its defaults, in RoboFont the extension
defaults, each key under `com.mirkovelimirovic.Kinetikern3.`. Some of these
stored keys differ from the JSON's: `tightness` (`looseness`), `size`
(`textSize`), `scope` (`applyTo`: 0 for the sample text, 1 for the whole
font), `replace` (`replaceKerning`), `overlayStyle` (`overlay`: 0 red,
1 translucent), `harnessStyle` (`conventions`) and `categoryOffsets`
(`categories`, as JSON text); `view` (0 side by side, 1 toggle, 2 overlay)
and `joinMode` (0 keep, 1 space) keep their names but store an index, and
`features` stores its list as JSON text. The sample text is stored as
`sample`. `KK3_SETTINGS` for `build.sh --verify`
takes these stored names and values: `KK3_SETTINGS="tightness 0.5"`, not
`looseness`. Each setting starts from Kinetikern2's (under
`com.mirkovelimirovic.Kinetikern2.`) until you change it.

## Pairs, loosest to tightest

**Pairs…** measures the font as it is now against Kinetikern3. For every pair
in scope, it compares the white the eye sees now — right sidebearing + left
sidebearing + kerning — with the white Kinetikern3 gives it. The font's
overall tightness is taken out first, so the list shows what departs from the
font's *own* rhythm.

To measure:

1. In **Pairs of**, choose **Glyphs in the sample text**, **The whole font**
   or **One section** (then the section in the menu beside it: the sections
   of the Spacing Groups window).
2. Choose **Loosest first** or **Tightest first**, and how many pairs to
   **Show**: 50, 100 (the default), 250 or 500.
3. Click **Measure**.

A line above the list then gives the pairs measured, how much looser or
tighter than Kinetikern3 the font is overall, and the mean difference after
that. For each pair the list gives Δ (how much looser, +, or tighter, −, the
font sets the pair than Kinetikern3 does at the font's own overall
tightness), the gap now and Kinetikern3's, and both kerning values (*Kerning
now → model*). Switching between Loosest first and Tightest first needs no
new measurement.

A preview draws the selected pair as it is in the font and as Kinetikern3
would set it. Double-click a pair, or click **Open in Edit Tab**, to look at
it in Glyphs: the tab shows the pair alone, between H and between o
(`/a/b /H/a/b/H /o/a/b/o`). In RoboFont the button is **Open in Space
Center**.

The engine measures all pairs of a whole font off the main thread, in a
fraction of a second (Arial's 2.3 million pairs: 0.1 s in the self-test of
30 November 2026). The whole font and a section need a whole-font result:
without one, **Measure** runs the whole-font job first, and the list follows
when it is done (whole Arial: 3–6 s on an Apple M4 Pro in November 2026,
about 18 s on the Apple M1 of the [speed measurements](verification.md#speed)).
After an Apply or a Revert, Measure reads the master again first.

## Italics

Kinetikern3's model is built on upright letters: it measures the white
between letters with disks and a distance field, which a slanted design
fools, so that it looks crammed. Measured upright, an italic comes out too
loose and uneven. On a master that leans by its italic angle (3° or more,
under 60°: a larger angle is an error in the font), **Along the italic
angle** (on by default) gives the engine the outlines sheared upright about
half the x-height, where the eye judges a leaning letter's sides and Glyphs
measures italic sidebearings. Sidebearings and kerning are horizontal
offsets, which a shear keeps, so the results apply to the slanted outlines as
they are; Apply, Revert and the proofs work on the outlines as drawn. In
RoboFont the angle is the font's `italicAngle` (font info), and the check box
is in the same row.

What it does, on the 171 italics of the Google Fonts library (Spacing QA,
the declared italic angle, each italic against its designer's spacing,
medians):

- the gaps of the GF Latin Kernel's pairs: 29.8 → 21.3 from the designer's
  (163 of 171 closer);
- sidebearings: 29.9 → 13.4 (164 of 171);
- kerning correlation: 0.46 → 0.70;
- best-fit Looseness: −0.39 → +0.05 (measured upright, every italic looked
  too tight to the model).

Uprights of the same families: 14.5 and 8.7. It does worse on Molle and
Kristi, scripts with a declared angle, and on Josefin Slab Italic (+4.5); for
such a script, switch it off.

### Designs that lean without an italic angle

Many hands lean without declaring an italic angle (calligraphic italics,
scripts drawn on a slant). The window reads the slant their stems show — the
first ink run of l i h n m u r k b p between a quarter and three quarters of
the x-height, the median of at least four near-straight stems that agree, 3°
or more — with the same detector Spacing QA uses (the engine's
`kk3_stem_slant`).

Whether to measure along it is Spacing QA's rule too (`kk3_lean_wins`). After
the master is read, a check in the background reads the GF Latin Kernel's
glyphs upright and along the slant, fits each to the master's own spacing (a
connected script to its kept joins), solves pair by pair with the designer
harness and measures the master's spacing against it. The slant wins:

- where it leaves at most 80 % of the shape error upright; or
- where upright the model cannot follow the master at all — its fit stops at
  the limit of the Looseness range, or lies beyond ±2.5, outside what fonts
  use (their 1st to 99th percentiles fall within about ±1.5) — and along the
  slant it can.

When the check says so, the window reads the master again along the slant.
The check box's tooltip says what the check found, and a click decides for
that master instead.

Examples:

- Tangerine (no italic angle, its stems at 13.8°) fits at −2.92 upright and
  −0.57 along its slant, so it is measured along it.
- Explora (no italic angle, its stems at 21.5°): upright the fit stops at
  −6.00; along the slant it is −0.95, and the master is measured along it, as
  Spacing QA measures the family.
- Most leaning hands fit as well upright and stay upright: of the 163
  handwriting families on Google Fonts that Spacing QA measures upright
  although their stems lean, the shape error along the slant is a median 11 %
  higher.

In Glyphs, fitting the Looseness to Playfair Display Italic's own capitals
gave −6.00 (the limit) measured upright and −0.06 along the angle.

## What Apply writes

**Apply to Font** first plans every write without touching the font, then
asks once in a dialog that lists what will change, then writes in slices
with a progress bar. This section describes Glyphs; RoboFont writes the same
things with the UFO's own means (see [In RoboFont](#in-robofont)).

### Kerning

Apply writes kerning in Glyphs' own keys, with Glyphs' precedence
(glyph–glyph, glyph–class, class–glyph, class–class):

- class pairs use `@MMK_L_<group>` / `@MMK_R_<group>`;
- exceptions are glyph–class, class–glyph or glyph–glyph entries;
- values are rounded to whole units; a class pair that rounds to 0 is not
  written, but an exception of 0 is written as 0, because it cancels a class
  value.

With **Replace existing kerning** on, Apply removes the master's existing
entries between the glyphs and groups that get new kerning, except pairs
across scripts and pairs between frozen glyphs. With kerning off (the **SDF
Kerning Intensity** check box), Apply writes no kerning, and with **Replace
existing kerning** on it removes the kerning between the glyphs it spaces.

### Kerning groups

- **Your kerning groups are kept.** A glyph without a group on a side joins
  the engine's class for that side. A new group takes its key glyph's name,
  with `.kk3` added if that name is already in use: by a group, or by a
  kerning key in any master.
- **Groups belong to the glyph, not the master.** In a multi-master font, the
  dialog says how many glyphs join existing groups and so change kerning in
  the other masters.
- **Frozen glyphs** (spacing groups in **Freeze** or **Leave alone**) keep
  their groups. A free glyph that shared a kerning group with frozen glyphs
  leaves it for a group of its own; the dialog counts them.
- **A side that kerns like another glyph** (a spacing group in **Follow a
  glyph** with **Kerning** on) moves into that glyph's kerning group, out of
  a group of its own if it had one; the dialog counts them.
- **Glyphs that are not kerned** join no group and keep the groups they
  have: tabular glyphs, glyphs left alone, and every glyph of a master read
  as monospaced.

### Sidebearings

Free sides move by whole units to the engine's values, worked out on the ink
of the outline, as the engine measures it. Glyphs reports sidebearings
rounded half away from zero, so a side that sits on a half unit (a curve
extreme at −144.5 reads −145, at 6.5 reads 7) would land a unit off if the
move were worked out from what Glyphs reports. Apply sets `reported + move`
instead, and checks the result on the ink.

- **Sides that Glyphs computes:** sides driven by a metrics key or an
  auto-aligned component are refreshed by Glyphs (`syncMetrics`,
  `alignComponents`). The engine solved with those same rules, so the
  kerning fits the spacing the font really gets.
- **Keeping their advance:** glyphs with a width metrics key, and the glyphs
  those keys follow (every glyph of a master read as monospaced). The engine
  balances them in their advance; Apply moves the outline and puts the width
  back. The designer harness leaves their sides alone.
- **Frozen glyphs:** left as they are.
- **Tabular glyphs:** left as they are (see
  [Tabular glyphs](spacing-groups.md#tabular-glyphs)).
- **Untouched:** right-to-left glyphs, glyphs of joining scripts (Mongolian,
  Devanagari, Bengali, Gurmukhi and a few others) and box-drawing characters
  keep their sidebearings, and none of them is kerned.

### Spaces

- **The word space:** with **In step with the n**, **As designers set it** or
  **Set to a width**, Apply sets it in whole units, from the n's advance as
  Apply leaves it, and a blank no-break space as wide goes with it unless
  **The no-break space too** is off (see
  [The word space](conventions.md#the-word-space)).
- **The punctuation and figure spaces:** a blank punctuation space exactly as
  wide as the period gets the period's new advance; a blank figure space as
  wide as the zero gets the zero's, where the figures are proportional (see
  [The punctuation and figure spaces](conventions.md#the-punctuation-and-figure-spaces)).

Apply sets the spaces after the sidebearings, the dialog names each space it
sets, and Revert puts them back.

### Composites stay rigid

When a base glyph's outline moves, the components that draw it move back by
the same amount, so an accent never slides off its letter.

- **Which components Glyphs places itself.** Apply asks each component
  (`isAligned()`), not its automatic-alignment flag. Glyphs 3 leaves that
  flag on for components it cannot align, and those stay where they were
  put. A mark without anchors, a part of a layer that also has paths, and the
  second glyph of `;` are examples. Apply holds all of them in place.
- **Composites aligned in part.** Glyphs keeps the base at x 0 but places
  nothing else; Aacute built without anchors is one. Such a composite follows
  its base the way an aligned composite does: the accent, its own paths and
  its advance move with the base.
  - Its left side stays with the base, even under a left metrics key. Glyphs
    cannot move that base, so meeting the key would slide the accent off the
    letter.
  - Its right side follows its right key (`syncRightMetrics`).
- **Scaled or turned components.** Glyphs keeps component positions on the
  font's grid, so a scaled or rotated component can be held only to within
  the grid: a rotated arrow may end up a fraction of a unit off. Revert puts
  it back exactly.

### Sample-text scope

With **Apply to** set to **Glyphs in sample text**, Apply re-spaces the
glyphs of the sample text, the glyphs the preview kerned, and the glyphs
their metrics keys and aligned components follow. For example, Ñ in the
sample also moves N, as the right pane showed. With OpenType features on, the
glyphs they substitute are part of the sample.

### The confirmation dialog

Before anything is written, the dialog lists:

- the kerning: class pairs, exceptions (or glyph pairs);
- the existing entries **Replace existing kerning** removes, or, with it
  off, the existing glyph pairs that keep overriding new class pairs;
- the frozen glyphs left as they are;
- the glyphs that join kerning groups, and how many of them join existing
  groups that the other masters share;
- the glyphs that move into the kerning group of the glyph they follow, and
  those that leave a group they shared with frozen glyphs;
- how many glyphs get new sidebearings;
- each space Apply sets;
- that undo does not cover Apply.

Click **Apply** to write, or **Cancel** to leave the font as it is.

### Undo and Revert

Apply writes with undo registration off: 3.5 µs per kerning entry instead
of 33. It clears the undo history of the kerning and of the glyphs it
writes, and the dialog says so. **Revert Last Apply** is the undo. It moves
every outline back to exactly where it was on the ink, half-unit sides
included.

- **Changes made after the Apply:** Revert puts back only what is still as
  Apply left it. If something was changed since, it asks: **Keep Later
  Changes**, **Revert Everything** or **Cancel**.
- **Closing the window:** a window closed after an Apply hands its revert
  point to the next window opened for the same document. Closing the
  document discards it.
- **Applying again:** after an Apply or a Revert, the next Apply reads the
  master again and reruns Phase 1 first, because groups and sidebearings
  changed.
- **An error halfway:** if Apply stops on an error, Revert Last Apply undoes
  what was written.

### In RoboFont

RoboFont works on UFOs, so Apply writes the same things with the UFO's own
means:

- **Kerning keys and groups are the UFO's.** A glyph is its name; a class on
  the left of a pair is `public.kern1.<group>` (its glyphs' right side), on
  the right `public.kern2.<group>`, with the same precedence. New groups are
  named after the glyph they grew from (`public.kern1.T`), with `.kk3` added
  when that name is taken.
- **Metrics keys:** RoboFont does not evaluate them. Where a UFO carries
  Glyphs' keys (exported by glyphsLib), the engine follows them and Apply
  writes the sides they give.
- **Composites:** an accented glyph built the way Glyphs aligns one (its base
  at the origin, marks on it, the base's advance) follows its base. Every
  other composite is spaced as one shape and stays rigid. A ligature built
  from components (`f_i`) is spaced as one shape too, its components where
  the designer put them.
- **Undo:** RoboFont's undo is per glyph and does not cover kerning and
  groups, so it does not cover an Apply either. **Revert Last Apply** puts
  back every coordinate an Apply changed, to the last bit.
- **Redrawing:** Apply and Revert post RoboFont's glyph notifications in
  batches, so RoboFont redraws a few times a second instead of after every
  slice of work.

See [How it differs from the Glyphs plugin](../robofont/README.md#how-it-differs-from-the-glyphs-plugin)
for the details.

## Known limitations

- **Right-to-left scripts are not kerned yet.** Hebrew, Arabic and other
  right-to-left glyphs are left out of kerning, and their sidebearings are
  kept. v1 kerned right-to-left glyphs in left-to-right order, which is wrong
  for them; leaving them alone is the safe choice until there is a
  right-to-left pair order. The proofs do set right-to-left text right to
  left. Joining scripts (Devanagari, Bengali, Gurmukhi, Mongolian and a few
  others) keep their sidebearings too and are not kerned: their headlines and
  strokes run through the advance edges, which the model's clearance would
  open. Box-drawing and block characters keep theirs and are not kerned.
- **Connected scripts need some spacing first.** The joins are learned from
  the master's own spacing and kerning: a script whose letters do not yet
  meet where they join (a font just drawn, all sidebearings at their
  defaults) has none to find, and is spaced as usual. Space at least half the
  lowercase a–z so that each joins most of its partners, then read the master
  again (**↻**). A script that declares an italic angle is measured along it
  (see [Italics](#italics)); one that declares none is measured along the
  slant its stems show where Spacing QA's rule says so, else as drawn. See
  [Limits](connected-scripts.md#limits) on the Connected scripts page.
- **Scripts that join through contextual alternates.** The plugins find joins
  between the glyphs as drawn, without features: a script whose letters join
  only through calt alternates and connector glyphs (TypeTogether's
  Playwrite) is not seen as connected here. Spacing QA, which sets the pairs
  inside words with their features, sees and keeps those joins.
- **Joins stay manual.** Keep joins keeps the joins as drawn and says where
  the bodies sit (drawing advice); redrawing a join stroke, choosing
  alternates and writing the calt that picks them stay with the designer.
- **Multiple equilibria.** Some pairs have more than one equilibrium gap. The
  window solver picks its root by force signs; v1 searched from the Pass 1
  gap. Most of the time they agree, but on 0.004–0.031 % of pairs the values
  differ by the threshold or more, sometimes by a lot (Georgia T next to x:
  −42.7 against v1's −28.2). Reference mode with v1's Pass 2 response
  (`PARAM_V1_PASS2`, as the reference gate sets it) reproduces v1 exactly if
  you need it (tools only; see [The window solver](architecture.md#the-window-solver)).
- **Whole-font time.** On the Apple M1 of the
  [speed measurements](verification.md#speed) (7 threads), whole Arial takes
  about 18 s in the default class mode and 12 s in glyph-pair mode. The
  planned 7–13 s is met only by glyph-pair mode, which produces 528,464
  entries before the budget, against 298,918. Class mode does less work in
  total (64 CPU-seconds against 78), but it is not spread evenly across
  threads.
  - **The tail:** Phase 2 runs on about 6.8 cores until it is 92 % done, then
    on a single core for its last 9 s. One thread is left finishing a run of
    expensive class pairs, whose member pairs run one after another
    (`run_classes`, member step).
  - **The likely gain:** spreading that work over all cores would bring class
    mode to roughly 10 s on that machine. That is an estimate, not a
    measurement.
- **The budget keeps mostly exceptions.** On whole Arial it keeps 25,166
  exceptions and only 4,825 class pairs. Many exceptions belong to class
  pairs whose own value is below the threshold. The importance ranking
  deserves a review on fonts with designer groups.
- **Apply and Revert are not instant.** On Arial they take about 2 s each in
  Glyphs on an Apple M1, in slices with progress. Glyphs' own sidebearing
  setter accounts for most of it, and Cancel cannot stop them once writing
  has started.
- **Undo.** Apply is not on the app's undo stack; Revert Last Apply is the
  undo. A revert point does not survive closing the document.
- **Other masters.** In Glyphs, joining an existing kerning group changes
  that glyph's kerning in every master, because groups belong to the glyph.
  The dialog says so, but cannot keep the other masters' old values. (In
  RoboFont each UFO has its own groups.)
- **Long sample texts.** The panes' layout costs main-thread time: an
  all-glyph sample of 3,000 glyphs stalled for 156 ms once in the Glyphs
  window test (see [The windows outside the apps](verification.md#the-windows-outside-the-apps)).
- **Aligned composites, little tested in Glyphs 3.** Arial's composites, as
  Glyphs 3 imports them, are never aligned. The composite paths are tested on
  one italic `.glyphs` source with 324 composites: 14 aligned, about 160
  aligned in part, the rest not aligned. A whole-font Apply there re-aligned
  only two of the 14. Glyphs 4 marks the composites of an imported TrueType
  font as auto-aligned: on Trattatello the Glyphs 4.2 self-test moved all 401
  as drawn through a whole-font Apply, and Revert put them back.
