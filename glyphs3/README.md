[Kinetikern3](../README.md) ▸ Glyphs 3

# Kinetikern3 for Glyphs 3

This folder holds Kinetikern3 for Glyphs 3, built and ready to install.
Kinetikern3 spaces and kerns a whole font with a multi-threaded Rust engine,
and shows its result live beside the font as it is.

The bundle here is the same build as the one in
[glyphs4/](../glyphs4/README.md): one bundle runs in Glyphs 3 and in Glyphs 4.
It is kept in two folders so that each app's users can see which one to take.
For RoboFont, see [robofont/](../robofont/README.md).

## Requirements

- macOS 11 or later.
- Glyphs 3, with the **Python** and **Vanilla** modules installed from the
  **Modules** tab of the Plugin Manager (**Window ▸ Plugin Manager**).
- An Apple silicon or Intel Mac. The bundle carries its own engine library,
  and a plain `./build.sh` builds it for both. There is nothing else to
  install.

Tested with Glyphs 3.5.1 (build 3536; Python 3.11, PyObjC 10.2) on macOS 26.
The self-test results are in
[Inside the apps](../docs/verification.md#inside-the-apps). How the same
bundle runs in Glyphs 4:
[What is different in Glyphs 4](../glyphs4/README.md#what-is-different-in-glyphs-4).

## Install

1. Download the repository (on GitHub, **Code ▸ Download ZIP**; see
   [Install](../README.md#install) on the front page) and unzip it; this
   folder is `glyphs3/` in it.
2. Double-click `Kinetikern3.glyphsPlugin`. Glyphs asks whether to install
   the plugin and places it in its Plugins folder. Or copy
   `Kinetikern3.glyphsPlugin` into
   `~/Library/Application Support/Glyphs 3/Plugins/` yourself.
3. Restart Glyphs 3.

With Glyphs 4 on the same Mac, a double-click opens the plugin in whichever
Glyphs the Finder picks. To be sure that it goes into Glyphs 3, copy it into
the Glyphs 3 Plugins folder yourself, or Control-click it and choose
**Open With** ▸ **Glyphs 3**.

To update, quit Glyphs, replace `Kinetikern3.glyphsPlugin` in the Plugins
folder with the new one, and start Glyphs again.

Kinetikern3 installs next to v1 (*Kinetic SDF Kerning*) and Kinetikern2. Its
bundle, menu item, Python modules, Objective-C classes, engine library and
preference keys all have names of their own. Each setting starts from
Kinetikern2's until you change it, and Kinetikern3 reads a font's Kinetikern2
spacing groups while the font has none of its own.

If you work in this repository, use `./build.sh --no-engine --install glyphs3`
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

## Documentation

- [Using Kinetikern3](../docs/guide.md): the window, its controls and views,
  OpenType features, settings, the Pairs window, italics, what Apply writes,
  known limitations.
- [Tightness, spacing groups and special glyphs](../docs/spacing-groups.md)
- [Conventions](../docs/conventions.md): punctuation, figures and the word
  space by convention, the designer harness.
- [Connected scripts](../docs/connected-scripts.md)
- [What's new](../docs/changelog.md)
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
`glyphs4/`. Edit `source/`, rebuild, and commit the rebuilt plugins with your
change. See [source/README.md](../source/README.md) and
[Building from source](../README.md#building-from-source).

```bash
./build.sh --no-engine                      # after editing source/: assemble the plugins, keep their engine library
./build.sh --no-engine --install glyphs3    # link this folder's bundle into Glyphs 3's Plugins folder
./build.sh --verify glyphs3 [font]          # build, then run the self-test in a temporary second Glyphs 3
./build.sh --check                          # before you commit: the plugins hold what source/ builds
```

Restart Glyphs 3 to load a new build. The engine library is replaced
atomically, so a running Glyphs keeps the one it loaded. `--install glyphs3`
refuses to replace an installed copy (a real folder rather than a link): move
that copy to the Trash and run the command again.

`--verify glyphs3 [font]` runs the in-Glyphs self-test. Like every `build.sh`
run, it builds first; add `--no-engine` to keep the engine library instead of
building it. It never touches a Glyphs you have open: it starts a temporary
second Glyphs 3 (`open -n`) with the test's parameters on its command line,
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
- `KK3_SETTINGS="connected NO intensity 200 …" ./build.sh --verify glyphs3 …`:
  the window's settings for the test, as the window stores them (the stored
  names are in [Settings](../docs/guide.md#settings)).
- `GLYPHS3_APP`: the path to Glyphs 3 when it is not
  `/Applications/Glyphs 3.app`.

If the temporary Glyphs crashes, `build.sh` shows what crashed, and the run
fails. The one exception is a known PyObjC crash while the font is closed: it
comes from PyObjC before 11.0, which Glyphs 3.5's Python module ships, and
the test writes its verdict before it closes the font, so that crash is only
a warning (see the
[crash investigation](../docs/notes/crash-investigation.md)).

What each stage checks: [Inside the apps](../docs/verification.md#inside-the-apps).
`./build.sh --test` also runs `tests/glyphs_window_test.py`, which drives the
window outside Glyphs with Glyphs' own Python:
[The windows outside the apps](../docs/verification.md#the-windows-outside-the-apps).

## License

Apache License 2.0: see [LICENSE](../LICENSE) and [NOTICE](../NOTICE).
