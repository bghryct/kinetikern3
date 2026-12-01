# Kinetikern3

Kinetikern3 spaces and kerns a whole font in Glyphs 3, Glyphs 4 and
RoboFont 4. Pass 1 gives every glyph its sidebearings from the rhythm of the
whole font; Pass 2 kerns each pair from the white between its two outlines,
and the kerning is written as class pairs with exceptions. A live preview
sets your sample text as the font has it and as Kinetikern3 would set it,
while a multi-threaded Rust engine works in the background.

## Which folder for which app

| App | Folder | Menu item |
|---|---|---|
| Glyphs 3 | [`glyphs3/`](glyphs3/README.md): `Kinetikern3.glyphsPlugin` | **Filter ▸ Kinetikern3…** |
| Glyphs 4 | [`glyphs4/`](glyphs4/README.md): `Kinetikern3.glyphsPlugin` | **Filter ▸ Kinetikern3…** |
| RoboFont 4 | [`robofont/`](robofont/README.md): `Kinetikern3.roboFontExt` | **Extensions ▸ Kinetikern3…** |

The two Glyphs folders hold the same build: one bundle runs in Glyphs 3 and
Glyphs 4, kept in two folders so that each app's users can see which one to
take. Each folder's README is the page for that app's users: requirements,
install, what differs in that app.

## Install

You need one of:

- **Glyphs 3** on macOS 11 or later, or **Glyphs 4** on macOS 12 or later,
  with the **Python** and **Vanilla** modules installed from the **Modules**
  tab of the Plugin Manager (**Window ▸ Plugin Manager**);
- **RoboFont 4**.

Each plugin carries its own engine: there is nothing else to install. Tested
on macOS 26 with Glyphs 3.5.1 (Python 3.11), Glyphs 4.2 (Python 3.14) and
RoboFont 4.6 (Python 3.12).

1. Download the repository (on GitHub: **Code ▸ Download ZIP**) and unzip it, or clone it. The ZIP unpacks to a folder called `kinetikern2-main`: the repository kept Kinetikern2's name (see [History](#history)), and it holds Kinetikern3.
2. Double-click the bundle in the folder for your app: the app offers to install it. Or copy the bundle into the app's plugins folder yourself:
   - Glyphs 3: `~/Library/Application Support/Glyphs 3/Plugins/`
   - Glyphs 4: `~/Library/Application Support/Glyphs 4/Plugins/`
   - RoboFont: `~/Library/Application Support/RoboFont/plugins/`
3. Restart Glyphs. RoboFont loads a double-clicked extension at once; restart it only when you copied the extension into its plugins folder yourself.

If **Filter ▸ Kinetikern3…** (RoboFont: **Extensions ▸ Kinetikern3…**) is
not there after the restart, check that Glyphs has the Python and Vanilla
modules, and look for the error in Glyphs' Macro panel or RoboFont's Output
window. If Kinetikern3 says *The Kinetikern3 engine could not be loaded*, the
message gives the reason.

With Glyphs 3 and Glyphs 4 on one Mac, macOS opens a double-clicked plugin in
one of the two: copy it into the right Plugins folder to be sure.

Kinetikern3 installs next to Kinetikern2 and v1 (*Kinetic SDF Kerning*): its
bundle, menu item, Python modules, Objective-C classes, engine library and
preference keys have names of their own.

**From a clone,** link the repository's builds into the apps instead:

```bash
git clone https://github.com/bghryct/kinetikern2.git
cd kinetikern2
./build.sh --no-engine --install glyphs4     # or glyphs3, robofont, all
```

`--install` links the plugin in your clone into the app's plugins folder
(`all`: every app installed), so that a `git pull` updates it; `--no-engine`
keeps the engine library the plugins come with, so no Rust is needed. If you
installed a copy before, move it to the Trash first. Restart the app now, and
after each `git pull`.

## Quick start

1. Open a font and choose **Filter ▸ Kinetikern3…** (RoboFont: **Extensions ▸ Kinetikern3…**). The window reads the master the font window shows (**Master** picks another; in RoboFont, **Font** picks one of the open fonts), analyses it in the background, then shows the sample text twice: the font as it is on the left, Kinetikern3's live result on the right.
2. Type your text in the sample text under the panes. It takes several paragraphs, and `/glyphname` inserts a glyph by name: `/T/o /f/parenright`.
3. Set the rhythm with **Looseness / Tightness**, from −3 (tight) to +2 (loose), where 0 is the model's own spacing, and the kerning with **SDF Kerning Intensity** (its checkbox turns kerning off). The right pane follows.
4. In **Apply to**, choose **Glyphs in sample text** (what the preview shows) or **Whole font**. **Replace existing kerning**, on by default, removes the existing kerning between the glyphs and groups that get new kerning. With kerning off, it removes the existing kerning between the glyphs Apply spaces: to change only the spacing and keep your kerning, switch **Replace existing kerning** off too.
5. Save the font first, or try a copy. Click **Apply to Font**. For the whole font, every glyph is solved first, with a progress bar and **Cancel**. A dialog lists what will change: click **Apply**, and the kerning, kerning groups and sidebearings are written.
6. To undo it, click **Revert Last Apply**: the app's own Undo does not cover an Apply. The revert point survives closing the Kinetikern3 window, not closing the font.

## What it does

- **Spacing and class kerning for the whole font:** every glyph's sidebearings, and kerning as class pairs plus exceptions, sized by an ignore threshold and a pair budget (**Max pairs**), in background jobs with **Cancel**: [Controls](docs/guide.md#controls), [Classes and exceptions](docs/architecture.md#classes-and-exceptions).
- **Tightness by category:** a Looseness for capitals, lowercase, figures, quotes and the other categories, how tight a capital sits to a lowercase letter, the font's own fit kept: [Tightness by category](docs/spacing-groups.md#tightness-by-category).
- **Spacing groups** with their modes: **Space**, **Space symmetrically**, **Freeze**, **Leave alone** and **Follow a glyph**: [Spacing groups](docs/spacing-groups.md#spacing-groups).
- **Symmetric glyphs:** a button in the Spacing Groups window that selects the glyphs whose two sides mirror each other: [Symmetric glyphs](docs/spacing-groups.md#symmetric-glyphs).
- **Tabular glyphs** left as they are: sidebearings, advance and kerning groups kept, never kerned: [Tabular glyphs](docs/spacing-groups.md#tabular-glyphs).
- **Monospaced designs:** every advance kept, each glyph balanced in it, nothing kerned: [Monospaced designs](docs/spacing-groups.md#monospaced-designs).
- **Non-exporting glyphs** spaced and kerned like the rest, when you switch them on: [Non-exporting glyphs](docs/spacing-groups.md#non-exporting-glyphs).
- **Punctuation, figures and small caps by convention,** as designers of well-spaced fonts space them, for text, display or handwriting faces: [Punctuation](docs/conventions.md#punctuation-by-convention), [Figures](docs/conventions.md#figures-by-convention), [Conventions](docs/conventions.md#conventions-and-pass-2s-pair-classes).
- **The word space** in step with the n, as designers set it, or set to a width: [The word space](docs/conventions.md#the-word-space).
- **OpenType features in the sample:** small caps, old-style figures, fractions or a stylistic set in both panes, spaced and kerned: [OpenType features](docs/guide.md#opentype-features).
- **The designer harness:** corrections toward what designers of well-spaced fonts do, at a strength you choose: [Designer harness](docs/conventions.md#designer-harness).
- **Connected scripts:** joins kept as drawn, the rest spaced around them, and a checker for broken, fragile and crossing joins: [Connected scripts](docs/connected-scripts.md).
- **Italics** measured along their angle, and designs that lean without one along their stems' slant when that fits the font better (the rule of [Spacing QA](https://bghryct.github.io/KKQA/), which checks the spacing of existing fonts with this engine): [Italics](docs/guide.md#italics).
- **The Pairs window:** the font's pairs from loosest to tightest against Kinetikern3: [Pairs, loosest to tightest](docs/guide.md#pairs-loosest-to-tightest).
- **Apply and Revert Last Apply:** kerning, groups and sidebearings written in slices, composites kept rigid, everything put back on Revert: [What Apply writes](docs/guide.md#what-apply-writes).

## Documentation

- [Using Kinetikern3](docs/guide.md): the window, its controls and views, OpenType features, settings, the Pairs window, italics, what Apply writes, known limitations.
- [Tightness, spacing groups and special glyphs](docs/spacing-groups.md): categories, spacing groups and their modes, symmetric, tabular, monospaced and non-exporting glyphs.
- [Conventions and the designer harness](docs/conventions.md): punctuation, figures and the word space by convention, the Conventions menu, the designer harness.
- [Connected scripts](docs/connected-scripts.md): Keep joins, Space joined letters, the join checker and the Joins window.
- [Architecture](docs/architecture.md): the engine's jobs and phases, classes and exceptions, the window solver, threshold and budget, the plugin modules, how `build.sh` assembles the plugins.
- [Verification](docs/verification.md): the tests, the gates against v1, the 73-font benchmark, speed, the self-tests inside the apps.
- [What's new](docs/changelog.md), newest first; [the index of `docs/`](docs/README.md), with the dated design notes.

Per folder: [glyphs3](glyphs3/README.md), [glyphs4](glyphs4/README.md) and
[robofont](robofont/README.md) for each app's users; [source](source/README.md),
[engine](engine/README.md) and [tools](tools/README.md) for developers.

## Building from source

You need macOS with the Xcode command line tools (`xcode-select --install`:
the linker, `lipo`, `install_name_tool`, `codesign`), and Rust 1.74 or later
from [rustup](https://rustup.rs) with both macOS targets:
`rustup target add aarch64-apple-darwin x86_64-apple-darwin`. The plugins run
on the apps' own Python; `build.sh` itself needs a `python3` (the command line
tools have one) to write the RoboFont extension's `info.plist` and read the
self-test's report.

```bash
./build.sh            # the engine, universal, and the three plugins
./build.sh --test     # the same, with the engine's tests first and the plugins' tests after
./build.sh --check    # before you commit: do glyphs3/, glyphs4/ and robofont/ hold what source/ builds?
```

| Option | What it does |
|---|---|
| *(none)* | Builds the engine for Apple silicon and Intel (arm64 + x86_64), assembles `glyphs3/`, `glyphs4/` and `robofont/` from `source/`, and puts the engine library into each. |
| `--native` | Builds the engine for this Mac's architecture only (quicker). |
| `--no-engine` | Keeps the engine library the plugins have and assembles the rest (no Rust needed). |
| `--check` | Leaves the plugins as they are: fails unless all three hold what `source/` builds, their modules parse as Python 3.9 (RoboFont 4.4's), and the engine library is one and the same in all three, universal, and the one built from `engine/` as it is (`engine/build-stamp.txt`). |
| `--test` | Runs the engine's tests (`cargo test --release`) first; after the build, `tests/robofont_headless_test.py` and `tests/robofont_window_test.py` (with RoboFont's Python, or a `python3` that has fontParts and defcon; skipped without either) and `tests/glyphs_window_test.py` (with Glyphs' Python; skipped without it). It fails if any of them fails. |
| `--install APP` | Links APP's plugin into APP's plugins folder: `glyphs3`, `glyphs4`, `robofont`, or `all` (each one installed on this Mac). |
| `--verify APP [font]` | Then runs the in-app self-test in a temporary second instance of APP (`glyphs3`, `glyphs4` or `robofont`). Default font: `/System/Library/Fonts/Supplemental/Arial.ttf`; any `.ttf`, `.otf` or `.glyphs`, and in RoboFont a `.ufo`. |
| `--groups` | With `--verify`: also the spacing-groups stage. |
| `--features` | With `--verify`: the OpenType stage must find features that change its sample (a font with smcp, onum, case or frac, such as Trattatello in macOS). |
| `--connected` | With `--verify`: also the connected-script stage (the font must be a connected script). |
| `--slant DEG --lean YES\|NO` | With `--verify`, for a design that leans without an italic angle: its stems' slant must be DEG, and it must be measured along it (`YES`) or upright (`NO`). |
| `--profile` | With `--verify robofont`: profiles the main thread from Apply to the end of Revert. |
| `-h`, `--help` | Prints the options. |

For `--verify`, `KK3_SETTINGS="connected NO intensity 200"` sets the window's
settings for the test, as the window stores them (the stored names are in
[Settings](docs/guide.md#settings)). `GLYPHS3_APP`, `GLYPHS4_APP` and
`ROBOFONT_APP` say where an app is when it is not in `/Applications`.

Edit `source/`, never the plugin folders: every build replaces their modules
with those of `source/`. The built plugins are committed so that people can
install them without building: after editing `source/`, run
`./build.sh --no-engine` and commit the plugins with your change. Which
folder of `source/` a module goes in:
[Where a module goes](source/README.md#where-a-module-goes). `--check`
does not build the engine, so after a change to `engine/` run a plain
`./build.sh` and commit the new library and `engine/build-stamp.txt` too. See [How build.sh assembles the
plugins](docs/architecture.md#how-buildsh-assembles-the-plugins).

`--verify` never touches an app you have open: it starts its own instance
with the test's parameters in the argument domain, so nothing is written to
your preferences. The app's plugins folder must link to this repository's
build (`--install APP` makes the link). `build.sh` waits up to 10 minutes for
the test's report, prints a summary and exits non-zero unless the test
passed. What it checks: [Inside the apps](docs/verification.md#inside-the-apps).

## Repository layout

```
kinetikern2/
├── README.md, LICENSE, NOTICE
├── build.sh                 builds, checks, tests, installs and verifies the plugins
├── glyphs3/                 README.md; Kinetikern3.glyphsPlugin for Glyphs 3 (built, committed)
├── glyphs4/                 README.md; the same bundle, for Glyphs 4
├── robofont/                README.md; Kinetikern3.roboFontExt for RoboFont 4 (built, committed)
├── source/
│   ├── common/              one copy of the modules every plugin shares
│   ├── glyphs/              the Glyphs modules; bundle/: Info.plist and MacOS/plugin
│   └── robofont/            the RoboFont modules
├── engine/                  the Rust engine: Cargo.toml; src/, built into libkinetikern3.dylib
├── tests/                   the Glyphs window test, the RoboFont window and headless tests
├── tools/                   equivalence gates, benchmark, timings, learners, crash reports
├── results/benchmark.json   the 73-font benchmark
└── docs/                    the documentation; notes/: dated design notes
```

Every file: [Repository layout](docs/architecture.md#repository-layout).

## History

- **v1, *Kinetic SDF Kerning*,** is the model: Pass 1 and Pass 2 (see [Architecture](docs/architecture.md)), which Kinetikern3 keeps unchanged. It is not in this repository; the tools that compare with it need its code and data ([tools/README.md](tools/README.md)).
- **Kinetikern2** rebuilt v1 around the Rust engine: whole-font runs as background jobs, class kerning, Apply in slices with its own revert, the live preview, and a port to RoboFont. This repository held it until 3 November 2026; the tag [`kinetikern2-final`](https://github.com/bghryct/kinetikern2/tree/kinetikern2-final) is its last state.
- **Kinetikern3** became a plugin of its own on 14 October 2026, renamed from Kinetikern2 so that both install side by side, and worked through the issues filed against Kinetikern2 ([Kinetikern3 3.0.0](docs/changelog.md#kinetikern3-300)). On 3 November 2026 it moved to the repository's root.

The repository is still named `kinetikern2` for that history.
`results/benchmark.json` was run on 6 October 2026, before the rename, so its
`engine` field reads `kinetikern2 2.0.0`.

## License

Copyright 2026 Mirko Velimirovic. Licensed under the [Apache License, Version
2.0](LICENSE); see also [NOTICE](NOTICE). The RoboFont extension carries a
copy of the license as `license`. Kinetikern2 has been under the Apache
License 2.0 too since 1 November 2026; its earlier releases came with the MIT
License.
