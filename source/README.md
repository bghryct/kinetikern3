[Kinetikern3](../README.md) ▸ Source

# The plugins' source

`source/` holds the Python modules of the two plugins: the Glyphs plugin, one
bundle for Glyphs 3 and Glyphs 4, and the RoboFont extension. `build.sh`
assembles the plugins in `glyphs3/`, `glyphs4/` and `robofont/` from them. The
engine they drive is in [engine/](../engine/README.md).

## How it is organized

```
source/
├── common/      one copy of what every plugin has: 7 modules and 2 learned tables
├── glyphs/      what the Glyphs plugin has of its own, and bundle/ (Info.plist, MacOS/plugin)
└── robofont/    what the RoboFont extension has of its own
```

* **`common/`**: `kk3_bridge` (the engine), `kk3_features` and
  `kk3_features_window` (the sample set with OpenType features),
  `kk3_harness` with `kk3_harness.json` (the designer harness),
  `kk3_punctuation` with `kk3_punctuation.json` (punctuation, figures and small
  caps by convention, the word space), `kk3_joins_window` (the Joins window)
  and `kk3_ui` (closing windows).
* **`glyphs/`**: `plugin.py` (the menu item and the test hook), `kk3_window`,
  `kk3_snapshot`, `kk3_apply`, `kk3_proof`, `kk3_groups`, the Spacing Groups,
  Categories, Pairs and Designer Harness windows, `kk3_args` and
  `kk3_selftest`; and `bundle/`, the bundle's `Info.plist` and its executable,
  `MacOS/plugin`, which loads `plugin.py`.
* **`robofont/`**: the same modules, written for RoboFont, without
  `plugin.py`; and three of its own: `kk3_menu` (the menu script),
  `kk3_startup` (run at launch) and `kk3_host` (what the extension asks of
  RoboFont).

Each module starts with a docstring that says what it does. A line for each
is in [Repository layout](../docs/architecture.md#repository-layout), and how
they work together in [Plugin modules](../docs/architecture.md#plugin-modules).

## Where a module goes

* **In `common/`** when the same file works in every app. Such a module
  imports nothing of either app at module level, or copes with both itself:
  `kk3_features` imports GlyphsApp's constants when it can and runs without
  them; `kk3_joins_window` takes a host object that opens its proofs (an Edit
  tab in Glyphs, a Space Center in RoboFont); `kk3_features_window` asks
  `kk3_features.is_ufo` and imports `kk3_host` only for a UFO.
* **In `glyphs/` and `robofont/`** when it needs the app. Give it the same
  name and the same interface in both folders, so that the shared modules and
  the tests can call either.
* **Data files** (`.json`) go in `common/`: `build.sh` copies `*.py` and
  `*.json` from `common/`, but only `*.py` from the app folders.
* **A name lives in one place.** A module in an app folder with the name of a
  module in `common/` would replace it in the plugin.
* **Names of their own.** Modules are named `kk3_*` and Objective-C classes
  `KK3*`: each app runs every plugin in one Python interpreter and one
  Objective-C runtime, next to v1, Kinetikern2 and anything else. An
  Objective-C class is defined once per process (`_class(name, factory)`
  looks it up first).
* **Three Pythons.** The modules run under Python 3.11 (Glyphs 3.5.1), 3.14
  (Glyphs 4.2) and 3.12 (RoboFont 4.6).

Six modules exist in both app folders as near-identical copies: `kk3_proof`,
`kk3_groups`, `kk3_groups_window`, `kk3_categories_window`,
`kk3_pairs_window` and `kk3_harness_window`. They differ only where they touch
the app. When you change one, change the other.

## Building the plugins

`glyphs3/`, `glyphs4/` and `robofont/` are build output. They are committed
so that people can install the plugins without building. Never edit them:
edit `source/`, rebuild, and commit the rebuilt plugins with your change.

```bash
./build.sh --no-engine     # after editing source/: assemble the plugins, keep their engine library (takes a second)
./build.sh                 # the engine too, universal
./build.sh --check         # before you commit: fails if a committed plugin differs from what source/ builds
```

| From `source/` | Into |
|---|---|
| `common/*.py`, `common/*.json`, `glyphs/*.py` | `glyphs3/Kinetikern3.glyphsPlugin/Contents/Resources/` and the same in `glyphs4/` |
| `glyphs/bundle/Info.plist`, `glyphs/bundle/MacOS/plugin` | `Contents/Info.plist`, `Contents/MacOS/plugin` of both Glyphs bundles |
| `common/*.py`, `common/*.json`, `robofont/*.py` | `robofont/Kinetikern3.roboFontExt/lib/` |

`build.sh` also puts the engine library beside the modules in all three, and
writes the RoboFont extension's `info.plist` and its `license`. Everything it
does: [How build.sh assembles the plugins](../docs/architecture.md#how-buildsh-assembles-the-plugins).

To try a change in an app, link the plugin once and restart the app after
each build; Glyphs and RoboFont load plugins when they start:

```bash
./build.sh --no-engine --install glyphs3     # or glyphs4, robofont, all
```

## Running the tests

```bash
./build.sh --test                     # the engine's tests, the build, then the tests outside the apps
./build.sh --verify glyphs3 [font]    # the self-test inside a temporary Glyphs 3; also glyphs4, robofont
```

`--test` runs `tests/robofont_headless_test.py` and
`tests/robofont_window_test.py` with RoboFont's own Python and
`tests/glyphs_window_test.py` with Glyphs' own Python. Both load the plugins
as `build.sh` assembled them, so build before you run them by hand:

```bash
PYTHONHOME=/Applications/RoboFont.app/Contents/Resources \
  /Applications/RoboFont.app/Contents/MacOS/python tests/robofont_headless_test.py [font.ufo | font.ttf …]
PYTHONHOME=/Applications/RoboFont.app/Contents/Resources \
  /Applications/RoboFont.app/Contents/MacOS/python tests/robofont_window_test.py

GPY="$HOME/Library/Application Support/Glyphs 3/Repositories/GlyphsPythonPlugin/Python.framework/Versions/Current/bin/python3"
"$GPY" tests/glyphs_window_test.py [--font Arial.ttf] [--glyphs 400]
```

What each test checks:
[The windows outside the apps](../docs/verification.md#the-windows-outside-the-apps);
the self-test's stages and options:
[Inside the apps](../docs/verification.md#inside-the-apps).

## How the Glyphs and RoboFont code differ

The two apps' modules do the same work with each app's own means. The
details are in [What each app adapts](../docs/architecture.md#what-each-app-adapts),
and what differs for users in [robofont/README.md](../robofont/README.md).

* **Masters and fonts.** In Glyphs the window works on one master of a font,
  which its **Master** pop-up chooses, and the snapshot reads that master's
  layers. A UFO is one master: the RoboFont window works on one of the open
  fonts, which its **Font** pop-up chooses, and the snapshot reads the font's
  default layer. A family's masters are separate UFOs, each with its own
  groups and kerning.
* **`kk3_host`.** The Glyphs modules call the GlyphsApp API directly
  (`Glyphs.defaults`, `font.newTab`, the Macro panel). The RoboFont modules
  ask `kk3_host` instead: the open fonts (fontParts fonts, worked on through
  their defcon objects), a font's name, the extension's defaults, messages,
  the Output window, a Space Center. `kk3_host` imports `mojo` only inside its
  functions, so the model runs outside RoboFont: the headless tests use
  fontParts' fontshell.
* **What a font knows.** Glyphs gives each glyph's category, script and case
  from its glyph database; the RoboFont snapshot works them out from the code
  point, or from the name an unencoded glyph extends (`a.sc` → a), and from
  `public.openTypeCategories`. Kerning groups are `leftKerningGroup` and
  `rightKerningGroup` in Glyphs, `public.kern2` and `public.kern1` in a UFO.
  Kerning keys are a glyph's `id` and `@MMK_L_` / `@MMK_R_` classes in
  Glyphs, glyph names and `public.kern1.` / `public.kern2.` groups in a UFO.
  Settings live in `Glyphs.defaults` or RoboFont's extension defaults, the
  spacing groups in the font's `userData` or `lib`.
* **Writing.** Glyphs refreshes the sides that metrics keys and aligned
  components drive; RoboFont evaluates neither, so Apply writes the sides
  they give. In RoboFont, Apply and Revert hold the notifications of the
  glyphs they edit and post them in batches, and Revert writes the saved
  values back rather than moving outlines back: a move there and back is not
  always exact in floating point (a coordinate of 509.521 font units moved 3
  units and back is 509.52099999999996, which a `.glif` would keep).
* **Entry points.** In Glyphs, `plugin.py` is a `GeneralPlugin` that adds
  **Filter ▸ Kinetikern3…** and, in a test instance, starts the self-test.
  In RoboFont, `kk3_menu.py` is the menu script (**Extensions ▸
  Kinetikern3…**) and `kk3_startup.py` the script run at launch, which does
  nothing except in a test instance.
* **`sys.path`.** `plugin.py` appends the bundle's `Resources` folder once.
  RoboFont puts an extension's `lib` folder on `sys.path` only while one of
  its scripts runs, so `kk3_args.keep_path()` puts it back for good, and
  `kk3_window` imports every module the windows use while the menu script
  runs.
