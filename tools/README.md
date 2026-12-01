[Kinetikern3](../README.md) ▸ Tools

# Tools

The scripts in `tools/` measure the engine against v1 and time it, learn the
two tables the plugins ship (the designer harness and punctuation by
convention), and read the crash reports of a self-test run. None of them is
part of a plugin. Most need things that are not in this repository: see
[What the tools need](#what-the-tools-need). Their results are in
[Verification](../docs/verification.md). Lengths are in units per 1000 em
unless a font's own units are named.

Run them from the repository's folder. The tools that read fonts run with
Glyphs 3's own Python:

```bash
GPY="$HOME/Library/Application Support/Glyphs 3/Repositories/GlyphsPythonPlugin/Python.framework/Versions/Current/bin/python3"
```

| File | What it is for | Python |
|---|---|---|
| [`kk3_fonts.py`](#kk3_fontspy) | Fonts read into engine inputs, for the other tools and the Glyphs window test | Glyphs' |
| [`kk3_equivalence.py`](#kk3_equivalencepy) | The equivalence gates against v1 | Glyphs' |
| [`kk3_benchmark.py`](#kk3_benchmarkpy) | v1's 73-font benchmark | Glyphs' |
| [`kk3_speed.py`](#kk3_speedpy) | Whole-font timings | Glyphs' |
| [`kk3_cpu.py`](#kk3_cpupy) | CPU time per pair | Glyphs' |
| [`kk3_crash_report.py`](#kk3_crash_reportpy) | What crashed a temporary app during `./build.sh --verify` | any `python3` |
| [`kk3_harness_data.sh`](#kk3_harness_datash) | Spacing QA checks at other weights, for the harness | `bash`, `python3` |
| [`kk3_harness_learn.py`](#kk3_harness_learnpy) | Learns the designer harness | `python3` with numpy |
| [`kk3_punctuation_learn.py`](#kk3_punctuation_learnpy) | Learns punctuation by convention | `python3` with numpy |
| [`m0_spike.py`](#m0_spikepy) | Facts about the Glyphs 3 API | Glyphs 3's, inside Glyphs 3 |

## What the tools need

* **The built plugin.** The font tools load `kk3_bridge` and the engine
  library from `glyphs3/Kinetikern3.glyphsPlugin/Contents/Resources`, as
  `./build.sh` assembles it. To try another build of the engine without
  putting it into the plugins, set `KK3_DYLIB` to its path:

  ```bash
  KK3_DYLIB=engine/target/release/libkinetikern3.dylib "$GPY" tools/kk3_speed.py
  ```

* **fontTools.** `kk3_fonts.py` adds `fonttools/Lib` from Glyphs 3's
  Repositories folder (`~/Library/Application Support/Glyphs 3/Repositories`)
  to the path.
* **v1, Kinetic SDF Kerning,** for every comparison with v1: the tools need
  v1's code and data (its plugin, and for the benchmark its benchmark code
  and font cache), which are not in this repository. Set `KK_V1_ROOT` to
  v1's checkout (the folder with `tools/benchmark.py` and
  `plugin/Kinetic SDF Kerning.glyphsPlugin`). Without it,
  `kk3_benchmark.py`, `kk3_equivalence.py reference` and `kk3_speed.py --v1`
  stop and say what to set; the other gates and timings need only this
  repository and Glyphs' Python.
* **Spacing QA** (a project of its own) and google/fonts' tag file
  `tags/all/families.csv`, which holds the reviewers' `/Quality/Spacing`
  ratings, for learning the two tables.

## kk3_fonts.py

A module for the other tools, not run on its own. It loads a TrueType or
OpenType font, or one font of a collection, with fontTools into Kinetikern3
engine inputs, the way the plugin's snapshot reads a Glyphs master: the
spacing set is the glyphs whose character is a letter, number, punctuation
or symbol, and each glyph gets its script, kerning eligibility (arrows, box
drawing, math operators and other technical symbols are spaced but not
kerned), composite base, rhythm group and, for tabular figures, a fixed
advance. It does not mark the base letters, so the engine takes each spacing
zone from every member of its group, as v1 does. It also gives v1's inputs
for comparisons, and `run_job` waits for an engine job.

`tests/glyphs_window_test.py` uses it too, to pick the glyphs of its mock
font.

## kk3_equivalence.py

Kinetikern3 against v1's brute force, pair by pair: the equivalence gates.

```bash
"$GPY" tools/kk3_equivalence.py reference   # gates M1/M2: bit-identical to v1
"$GPY" tools/kk3_equivalence.py window      # gate M4: the window solver against reference mode
"$GPY" tools/kk3_equivalence.py classes     # gate M5: class kerning expanded against glyph pairs
```

* **Reads** five system fonts from `/System/Library/Fonts/Supplemental`
  (Arial, Times New Roman, Verdana, Georgia, Trebuchet MS), their first 400
  spacing glyphs; `reference` also their 75 core glyphs.
* **Options:** `--fonts` (other fonts), `--limit` (400), `--threshold` (T, in
  font units: 10.24, which is 5 of a 2,048-UPM font), `--radius` (the class
  interaction radius as a multiple of the rest gap, 1).
* **Prints** a line per font. `reference` requires identical sidebearings,
  bit for bit, and kerning equal to v1's double-precision value rounded to
  single precision; it gives Kinetikern3 v1's Pass 2 response
  (`PARAM_V1_PASS2`), prints `PASS` or `FAIL` and exits 1 on a failure.
  `window` and `classes` print their measures (force evaluations per pair,
  pairs that differ by T or more, class compression) and judge nothing.
* **Needs** v1's plugin for `reference`; `window` and `classes` compare
  Kinetikern3 with itself.

Results: [Equivalence gates](../docs/verification.md#equivalence-gates).

## kk3_benchmark.py

Kinetikern3 on v1's 73-font benchmark, with designers' spacing as the
reference, next to v1 itself.

```bash
"$GPY" tools/kk3_benchmark.py                                 # all sets, the default modes
"$GPY" tools/kk3_benchmark.py --set system --modes v1,pairs
```

* **Sets** (`--set`): `google` (30 Google Fonts families, for tuning),
  `google-reserve` (13, for validation), `system` (30 macOS system families,
  held out).
* **Modes** (`--modes`; the default is the first four):

  | Mode | What it runs |
  |---|---|
  | `v1` | v1's engine (`benchmark.py`'s `Runner`) |
  | `pairs` | glyph pairs, window solver, script scope, threshold 0.5 (v1's rounding) |
  | `pairs-t5` | glyph pairs, window solver, threshold 5 |
  | `classes` | class kerning, threshold 5 (the cache has no designer groups: the classes come from shape matches only) |
  | `reference` | glyph pairs, v1's solver, no scope (diagnostics) |

* **The gate:** `pairs` within noise of `v1` on every set (medians): pair gaps
  ±0.3, designer-kerned pairs ±0.5, kerning r ±0.01, and sidebearings
  bit-identical. The script exits 1 when the gate fails.
* **Reads** v1's benchmark code, which it imports (`benchmark.py`: the same
  cached font cases, with outlines, designer sidebearings and CoreText
  kerning; `score()` and `summarize()`), its font cache and its final tuned
  results: v1's code and data, which are not in this repository.
  Kinetikern3 gets the glyph inputs v1 gets, every glyph kerned, the script
  from its character, and the plugin defaults that v1's benchmark defines
  (`PLUGIN_DEFAULTS` at slider 0).
* **Writes** `results/benchmark.json` in this repository (`--out` for another
  file). A run of some of the sets updates those sets in the saved report.
  `--threads` sets the engine's threads (0: auto).

It solves with the bare engine: no punctuation by convention, no designer
harness. It does not set `PARAM_V1_PASS2`, so since 11 October 2026, when
Pass 2 began to treat pairs by class, its Kinetikern3 modes no longer run
v1's Pass 2 response, `reference` included. The saved
`results/benchmark.json` is from 6 October 2026, before that and before the
rename (its `engine` field reads `kinetikern2 2.0.0`). Results:
[Quality: the 73-font benchmark](../docs/verification.md#quality-the-73-font-benchmark).

## kk3_speed.py

Whole-font timings of Kinetikern3 and, with `--v1`, of v1. It prints the
phases as the plugin's progress bar would see them, the work the engine did
and skipped, the entries it produced, and peak memory.

```bash
"$GPY" tools/kk3_speed.py                                       # whole Arial, the plugin's defaults
"$GPY" tools/kk3_speed.py --font X.ttf --budget 0 --threshold 5
"$GPY" tools/kk3_speed.py --v1                                  # also time v1 on the same glyphs
```

| Option | Default | |
|---|---|---|
| `--font` | `/System/Library/Fonts/Supplemental/Arial.ttf` | the font |
| `--threshold` | 5 | the threshold |
| `--budget` | 30000 | the budget (0: none) |
| `--threads` | 0 | threads (0: auto, every core but one) |
| `--pairs` | off | glyph-pair mode instead of classes |
| `--no-scope` | off | pairs across scripts too |
| `--radius` | the engine's (1) | the class interaction radius, as a multiple of the rest gap |
| `--limit` | 0 | read only the first N spacing glyphs (0: all) |
| `--v1` | off | also time v1, which needs v1's plugin |

It writes nothing. Results: [Speed](../docs/verification.md#speed).

## kk3_cpu.py

CPU seconds per configuration, which hold up better than wall time on a busy
machine. For each font, its first 400 spacing glyphs: Phase 1's CPU time,
then reference mode and the window solver (glyph pairs, no scope, threshold
10.24 units), each with CPU seconds, CPU microseconds per pair and wall time.

```bash
"$GPY" tools/kk3_cpu.py [font …]     # default: Arial and Georgia
```

It writes nothing and needs only this repository's engine. Results:
[Speed](../docs/verification.md#speed).

## kk3_crash_report.py

What crashed a temporary Glyphs or RoboFont during a `./build.sh --verify`
run: the crash reports macOS wrote since the run began, in
`~/Library/Logs/DiagnosticReports`. For each new report it prints the time,
the exception and the crashing thread's top frames. `build.sh` runs it after
every self-test; you can run it by hand:

```bash
python3 tools/kk3_crash_report.py BEFORE_LIST APP_PREFIX [--wait SECONDS] [--dir FOLDER]
```

`BEFORE_LIST` is a file with the names of the crash reports that were there
before the run, one per line; `APP_PREFIX` is the app's name as the reports
begin with it (`Glyphs 3`, `Glyphs 4`, `RoboFont`). With `--wait` it waits up
to that many seconds for a new report, since macOS writes it a few seconds
after the crash. It exits with 0 when there is no new report, 3 when there is
only the known PyObjC crash, and 4 for another crash; `build.sh --verify`
makes 3 a warning and 4 a failure.

One cause is known to come from outside Kinetikern3. PyObjC before 11.0
checks whether an argument is a block before checking that it is a PyObjC
object. When Objective-C passes nil to a method that a Python class
implements, it reads memory next to Python's `None` and, in some launches,
dereferences 0x388. Glyphs 3.5's Python 3.11 module ships PyObjC 10.2, and
Glyphs sends `setWindowController_(None)` to each Python palette when a font
window closes, so closing a font can crash it. Kinetikern3 has no palette.
The investigation:
[docs/notes/crash-investigation.md](../docs/notes/crash-investigation.md).

It needs any `python3` and nothing else.

## kk3_harness_data.sh

The observations the designer harness is learned from beyond Spacing QA's
library scan, which checks each family at Regular: the reference variable
families checked at their other weights, from 100 to 900, from the fonts
Spacing QA has cached. The reference families are text faces rated well
spaced: Sans Serif or Serif, upright, proportional, Latin primary, rated 70 or
more on `/Quality/Spacing`, with a weight axis that spans 200 or more.

```bash
tools/kk3_harness_data.sh ../SpacingQA/data families.csv weights/
```

* **Reads** Spacing QA's data folder (its `index.json` and cached fonts) and
  `families.csv`, google/fonts' `tags/all/families.csv`.
* **Writes** into the output folder a job list (`jobs.txt`) and one Spacing
  QA report per family and weight (`<family>@<weight>.json`).
* **Needs** Spacing QA built (`cargo build --release` in `SpacingQA`) in the
  folder that contains this repository: it runs
  `../SpacingQA/target/release/spacingqa check` six at a time. About 1,200
  checks; 10 minutes on 6 M1 cores.

Then learn the harness with `kk3_harness_learn.py`.

## kk3_harness_learn.py

Learns the designer harness: where Kinetikern3 consistently spaces
differently from designers, as corrections the plugins apply after a solve.

```bash
python3 tools/kk3_harness_learn.py --reports ../SpacingQA/data/reports \
    --weights weights/ --families families.csv \
    --out source/common/kk3_harness.json
```

* **Reads** Spacing QA's reports: for each ordered pair of the 88 scored
  glyphs of the GF Latin Kernel, the designer's gap minus the bare model's
  (Kinetikern3 without the harness, with punctuation by convention on) at the
  font's best-fit Looseness, with the font's overall offset removed. Only
  reports checked with the plugins' current punctuation table
  (`source/common/kk3_punctuation.json`) are used. Observations are the
  reference fonts at Regular and, for variable families, at the other weights
  `kk3_harness_data.sh` checked (`--weights`). `--families` gives the
  reviewers' ratings.
* **Fits** each observation's residuals, split by median polish into a term
  for each glyph side and what is left of each pair. Side terms are fitted
  robustly (Huber) as `a + b·L + c·w + d·L·w`, with L the font's best-fit
  Looseness and w = ln(stem / 85), the stem of `I` (else `l`) at that weight,
  each family weighted once. Pair terms are fitted after the side terms and
  kept where the median is 8 or more (`--pair-min`) and 60 % of the
  observations agree on its sign (`--pair-agree`). Half the families are held
  out to check how much closer to the designers the model gets. For display
  and handwriting faces (`--categories`) the families rated at or above
  `--min-quality` (70) give a correction of the punctuation alone, on top of
  the text table. `--pair-glyphs text` keeps pair corrections between letters
  and the punctuation of running text only.
* **Writes** the table to `--out`, with an id made of the date and a hash.
  Without `--out` it learns and reports but writes nothing.
* **Needs** `python3` with numpy, Spacing QA's reports and `families.csv`.

The plugins ship the table as `source/common/kk3_harness.json`: after you
learn it again, rebuild the plugins (`./build.sh --no-engine`) and commit them
with it. How the harness works:
[Designer harness](../docs/conventions.md#designer-harness).

## kk3_punctuation_learn.py

Learns punctuation by convention, the table behind the plugins' Punctuation,
Figures and Small caps switches. For each style (text, display and
handwriting faces), punctuation mark and side, a shift

    c_style + m · s/50 + r · ρ/50

where s is the side's own sidebearing as Kinetikern3 sets it (Pass 1) and ρ
the font's letter rhythm (the median Pass 1 sidebearing of its lowercase).
And per mark and side, the share of Pass 2's kerning that designers keep.

```bash
python3 tools/kk3_punctuation_learn.py --data 'DIR/*.jsonl' --reports ../SpacingQA/data/reports \
    --families families.csv --out kk3_punctuation.json
python3 tools/kk3_punctuation_learn.py … --more-data 'DIR2/*.jsonl'                       # the rest of the punctuation
python3 tools/kk3_punctuation_learn.py … --small-data 'DIR3/*.jsonl' --base kk3_punctuation.json   # superscripts, subscripts, ordinals
```

* **Reads** one JSON line per font from Spacing QA's `punctuation-data` (run
  over the Google Fonts library and, as a check never used for fitting, other
  fonts): the engine's Pass 1 sidebearings and, for every ordered pair of the
  GF Latin Kernel's scored glyphs, the designer's gap, the model's
  sidebearing gap, the interaction contrast and its kerning under several
  variants. `--reports` gives each family's category, `--families` the
  reviewers' ratings.
* **Fits** the side shifts and the shares in turn, three rounds, on the
  families rated 70 or more (`--min-quality`), cross-validated by family and
  checked on the other fonts. `--more-data` (from `punctuation-data
  --all-punctuation`) adds every other mark Latin text uses without changing
  the kernel's 36 marks. `--small-data` (from `--small-forms`) and
  `--feature-data` (from `--feature-forms`) add to a finished table given with
  `--base` without changing anything in it.
* **Writes** the table to `--out`.
* **Needs** `python3` with numpy, and Spacing QA's measurements, reports and
  `families.csv`.

The plugins ship the table as `source/common/kk3_punctuation.json`, and
Spacing QA uses the same table: after you learn it again, put it there,
rebuild the plugins (`./build.sh --no-engine`) and commit them with it. How
the conventions work:
[Punctuation by convention](../docs/conventions.md#punctuation-by-convention).

## m0_spike.py

Facts about the Glyphs 3 API that Kinetikern3's Apply and snapshot rely on.
It imports a font without a window, measures outline reading, kerning writes
(through the Python wrapper, directly through Objective-C, and as a bulk
dictionary), group writes, undo and metrics propagation, writes the facts as
JSON and quits Glyphs.

It runs inside a temporary Glyphs 3 instance, never yours, through the
plugin's developer-script hook, so link the plugin first
(`./build.sh --no-engine --install glyphs3`):

```bash
open -n -a "Glyphs 3" --args -ApplePersistenceIgnoreState YES \
    -com.mirkovelimirovic.Kinetikern3.devScript  $PWD/tools/m0_spike.py \
    -com.mirkovelimirovic.Kinetikern3.devOut     /tmp/m0.json \
    -com.mirkovelimirovic.Kinetikern3.devFont    /System/Library/Fonts/Supplemental/Arial.ttf
```

About four seconds after launch the plugin runs the script. It needs Glyphs 3:
it imports `LTR` from GlyphsApp, which Glyphs 4 no longer has. While it runs,
`./build.sh --verify` refuses to start: it allows one temporary instance at a
time.
