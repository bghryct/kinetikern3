[Kinetikern3](../README.md) ▸ Glyphs 4

# Kinetikern3 for Glyphs 4

This folder holds Kinetikern3 for Glyphs 4, built and ready to install.
Kinetikern3 spaces and kerns a whole font with a multi-threaded Rust engine,
and shows its result live beside the font as it is.

The bundle here is the same build as the one in
[glyphs3/](../glyphs3/README.md): one bundle runs in Glyphs 3 and in Glyphs 4.
It is kept in two folders so that each app's users can see which one to take.
What Glyphs 4 changed underneath, and how Kinetikern3 handles it, is in
[What is different in Glyphs 4](#what-is-different-in-glyphs-4). For
RoboFont, see [robofont/](../robofont/README.md).

## Requirements

- macOS 12 or later, as Glyphs 4 needs (the plugin itself needs macOS 11).
- Glyphs 4, with the **Python** and **Vanilla** modules installed from the
  **Modules** tab of the Plugin Manager (**Window ▸ Plugin Manager**).
- An Apple silicon or Intel Mac. The bundle carries its own engine library,
  and a plain `./build.sh` builds it for both. There is nothing else to
  install.

Tested with Glyphs 4.2 (builds 4205 and 4206; Python 3.14, PyObjC 12.2) on
macOS 26. The self-test results are in
[Inside the apps](../docs/verification.md#inside-the-apps).

## Install

1. Download the repository (on GitHub, **Code ▸ Download ZIP**; see
   [Install](../README.md#install) on the front page) and unzip it; this
   folder is `glyphs4/` in it.
2. Double-click `Kinetikern3.glyphsPlugin`. Glyphs asks whether to install
   the plugin and places it in its Plugins folder. Or copy
   `Kinetikern3.glyphsPlugin` into
   `~/Library/Application Support/Glyphs 4/Plugins/` yourself.
3. Restart Glyphs 4.

With Glyphs 3 on the same Mac, a double-click opens the plugin in whichever
Glyphs the Finder picks. To be sure that it goes into Glyphs 4, copy it into
the Glyphs 4 Plugins folder yourself, or Control-click it and choose
**Open With** ▸ **Glyphs 4**.

To update, quit Glyphs, replace `Kinetikern3.glyphsPlugin` in the Plugins
folder with the new one, and start Glyphs again.

Kinetikern3 installs next to v1 (*Kinetic SDF Kerning*) and Kinetikern2. Its
bundle, menu item, Python modules, Objective-C classes, engine library and
preference keys all have names of their own. Each setting starts from
Kinetikern2's until you change it, and Kinetikern3 reads a font's Kinetikern2
spacing groups while the font has none of its own.

If you work in this repository, use `./build.sh --no-engine --install glyphs4`
instead. It links this folder's bundle into the Plugins folder rather than
copying it, and keeps the engine library the bundle comes with (see
[Developing](#developing)).

## Open the window

Open a font and choose **Filter ▸ Kinetikern3…**. The window starts on the
master that the font window shows (**Master** picks another), reads it in the
background, and sets the sample text twice: the font as it is, and
Kinetikern3's live spacing and kerning. Choosing **Filter ▸ Kinetikern3…**
again brings that font's window to the front. With no font open, Kinetikern3
says *Open a font first.*

[Using Kinetikern3](../docs/guide.md) explains the window, starting with
[Opening the window](../docs/guide.md#opening-the-window).

## What is different in Glyphs 4

One bundle runs in Glyphs 3 (3.5, Python 3.11, PyObjC 10) and Glyphs 4 (4.2,
Python 3.14, PyObjC 12), with the same engine, window and tools. Four things
changed underneath, and Kinetikern3 handles them:

- **Quadratic outlines.** Glyphs 4 keeps a TrueType outline's quadratic
  curves in a layer's `completeBezierPath`; Glyphs 3 handed them over as
  cubic curves. PyObjC (10.2 and 12.2 alike) returns only the control point
  of a quadratic element, so the outline reader calls
  `elementAtIndex:associatedPoints:` through the Objective-C runtime for
  those elements (`_quad_points` in `source/glyphs/kk3_snapshot.py`, under a
  microsecond each). Before that, Glyphs 4 read 595 of Arial's 2,674 spacing
  glyphs: every glyph with a curve was left out.
- **No `LTR`.** Glyphs 4 has `GSLTR` (0, as in Glyphs 3.2 and later) and no
  longer `LTR`. The kerning calls use `GSLTR`, and `LTR` only in a Glyphs 3
  older than 3.2.
- **Closing a window.** In Glyphs 4, `NSWindow.close` does not always post
  `NSWindowWillCloseNotification`, so a vanilla window's close callback did
  not run, and the window kept its engine result. Every Kinetikern3 window
  now runs its close handler once, on "should close" (the close button,
  Command-W) or on "close", and closes itself through it
  (`source/common/kk3_ui.py`).
- **A glyph's character.** To set the sample text with the font's features
  (**OpenType Features…**), Kinetikern3 asks the font for each glyph's
  character (`characterForGlyph_`). Glyphs 4 answers with the code point, a
  number, which `source/common/kk3_features.py` turns into the character.

Glyphs 4 also reads some fonts differently from Glyphs 3, outside
Kinetikern3, so a whole-font run can differ by a few entries (Arial: 29,942
in Glyphs 4, 29,938 in Glyphs 3, from the quadratic outlines):

- On importing a TrueType font, Glyphs 4 marks composites as auto-aligned
  (401 in Trattatello; none in Glyphs 3), and its glyph data puts a few
  glyphs in other categories (Trattatello's `ff.alt` and `st.swash` become
  ligatures): 1,505 spacing glyphs there against 1,502.
- Glyphs 4.2 gives some TrueType contours an empty layer outline and zero
  bounds, although each path draws (12 glyphs of Trattatello: `circumflex`,
  `Upsilon`, `I.alt2`, `commainferior`…; 6 of them are spacing glyphs:
  `Upsilon`, `afii10145`, `I.alt2`, `Z.alt2`, `germandbls.alt2` and
  `Psi.alt1`). Kinetikern3 leaves them as Glyphs gives them (blank: not
  spaced, not written by Apply). The status line counts those of the spacing
  set and names the first three: *6 glyphs with contours Glyphs draws no
  outline for (Upsilon, afii10145, I.alt2 …): left as they are*.

## Documentation

- [Using Kinetikern3](../docs/guide.md): the window, its controls and views,
  OpenType features, settings, the Pairs window, italics, what Apply writes,
  known limitations.
- [Tightness, spacing groups and special glyphs](../docs/spacing-groups.md)
- [Conventions](../docs/conventions.md): punctuation, figures and the word
  space by convention, the designer harness.
- [Connected scripts](../docs/connected-scripts.md)
- [What's new](../docs/changelog.md), the Glyphs 4 port included:
  [22 November 2026: Glyphs 4](../docs/changelog.md#22-november-2026-glyphs-4).
- [Every page](../docs/README.md)

## Developing

This folder holds the bundle as `build.sh` builds it:

| Path | What it is |
|---|---|
| `Kinetikern3.glyphsPlugin` | The plugin: bundle identifier `com.mirkovelimirovic.Kinetikern3`, version 3.0.0. |
| `Kinetikern3.glyphsPlugin/Contents/Resources/` | `plugin.py` and the `kk3_*.py` modules; the learned tables of the designer harness and of the punctuation conventions, `kk3_harness.json` and `kk3_punctuation.json`; the engine, `libkinetikern3.dylib`. |

The bundle is a build output: do not edit the files inside it. `build.sh`
assembles it from `source/common` (the modules every plugin shares) and
`source/glyphs` (the Glyphs modules, and `bundle/` with `Info.plist` and
`MacOS/plugin`), adds the engine library, and writes the same bundle into
`glyphs3/`: a change for Glyphs 4 is a change for Glyphs 3 too. Edit
`source/`, rebuild, and commit the rebuilt plugins with your change. See
[source/README.md](../source/README.md) and
[Building from source](../README.md#building-from-source).

```bash
./build.sh --no-engine                      # after editing source/: assemble the plugins, keep their engine library
./build.sh --no-engine --install glyphs4    # link this folder's bundle into Glyphs 4's Plugins folder
./build.sh --verify glyphs4 [font]          # build, then run the self-test in a temporary second Glyphs 4
./build.sh --check                          # before you commit: the plugins hold what source/ builds
```

Restart Glyphs 4 to load a new build. The engine library is replaced
atomically, so a running Glyphs keeps the one it loaded. `--install glyphs4`
refuses to replace an installed copy (a real folder rather than a link): move
that copy to the Trash and run the command again.

`--verify glyphs4 [font]` runs the in-Glyphs self-test. Like every `build.sh`
run, it builds first; add `--no-engine` to keep the engine library instead of
building it. It never touches a Glyphs you have open: it starts a temporary
second Glyphs 4 (`open -n`) with the test's parameters on its command line,
in the argument domain, so nothing is written to your preferences. It refuses
unless the Plugins folder holds a link to this bundle, so the test never runs
an old copy, and only one temporary instance runs at a time. It waits up to
10 minutes for the report, prints a summary and where the report and its
images are, and exits non-zero unless the test passed. The test quits its
instance when it is done.

- `font`: a `.ttf` or `.otf`, which the test imports, or a `.glyphs` file or
  `.glyphspackage`, which it copies first. The default is
  `/System/Library/Fonts/Supplemental/Arial.ttf`.
- `--groups`: adds the spacing-groups stage: the Spacing Groups window driven
  like a user, a whole-font run with frozen capitals, the Pairs window.
- `--features`: the OpenType stage must find features that change its
  sample, so the font needs `smcp`, `onum`, `case` or `frac` (Trattatello, in
  macOS, has them).
- `--connected`: adds the connected-script stage. The font must be a
  connected script, such as Great Vibes (OFL, from Google Fonts).
- `--slant DEG --lean YES|NO`: for a design that leans without declaring an
  italic angle. The slant its stems show must be `DEG`, and Kinetikern3 must
  measure it along that slant (`YES`) or upright (`NO`).
- `KK3_SETTINGS="connected NO intensity 200 …" ./build.sh --verify glyphs4 …`:
  the window's settings for the test, as the window stores them (the stored
  names are in [Settings](../docs/guide.md#settings)).
- `GLYPHS4_APP`: the path to Glyphs 4 when it is not
  `/Applications/Glyphs 4.app`.

If the temporary Glyphs crashes, `build.sh` shows what crashed, and the run
fails.

What each stage checks: [Inside the apps](../docs/verification.md#inside-the-apps).
`./build.sh --test` also runs `tests/glyphs_window_test.py`, which drives the
window outside Glyphs: with Glyphs 3's Python when Glyphs 3 has one, else
with the Python that Glyphs 4 is set to use, and without either it skips that
test. See
[The windows outside the apps](../docs/verification.md#the-windows-outside-the-apps).

## License

Apache License 2.0: see [LICENSE](../LICENSE) and [NOTICE](../NOTICE).
