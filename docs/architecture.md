[Kinetikern3](../README.md) ▸ Architecture

# Architecture

How Kinetikern3 is put together: the Rust engine, the Python modules that
drive it inside Glyphs and RoboFont, and the script that builds the three
plugins from one source. The tests and measurements that check all of this
are in [Verification](verification.md). Lengths are in units per 1000 em
unless a font's own units are named.

The model is v1's, *Kinetic SDF Kerning*:

- **Pass 1, macro rhythm:** each glyph's sidebearings come from a kinetic equilibrium over all glyph triplets, spring tension against bounding repulsion, with margin white measured by DMAT disk packing.
- **Pass 2, micro SDF kerning:** each pair relaxes in a signed-distance contour field sampled by adaptive rays; the pair-specific part becomes kerning, held back by collision and crevice floors.

Every heavy step runs in the engine library, on threads the library owns.
The app's main thread only copies the font in, polls, and writes the result
back, each in slices of a few milliseconds:

```
 App main thread (one NSTimer)                    libkinetikern3 (threads it owns)
 ─────────────────────────────                    ─────────────────────────────────
 SnapshotReader: master or UFO → GlyphSpecs,
   ≤ 8 ms per tick ── packed input ─────────────▶ Phase 1/3  Analyzing SDFs → Context
 poll at 15 Hz (a few atomic loads) ◀─ progress ─ Phase 2/3  Evaluating pairs
                                                  Phase 3/3  Grouping & pruning → Result
 Result read in place (zero-copy views) ◀──────── metrics + kerning entries
 Planner / Applier / Restorer,
   ≤ 8 ms per tick ─────────────────────────────▶ the font (kerning, groups, metrics)
```

## Repository layout

```
.
├── README.md                          the front page
├── LICENSE, NOTICE                    Apache License 2.0
├── build.sh                           builds the engine and the three plugins; tests, installs, verifies
├── engine/                            the Rust crate kinetikern3 (cdylib) → libkinetikern3.dylib
│   ├── README.md
│   ├── Cargo.toml, Cargo.lock
│   ├── build-stamp.txt                hashes of engine/'s sources and of the library built from them (--check)
│   └── src/
│       ├── lib.rs                     the C ABI: #[repr(C)] structs and the kk3_* functions
│       ├── api.rs                     the Rust API for tools that link the engine (Spacing QA, the tests)
│       ├── job.rs                     asynchronous jobs: the library's thread, rayon pools, progress atomics, cancel
│       ├── engine.rs                  Phase 1 (SDF profiles, DMAT, per-side rules, spacing zones) and Pass 1
│       ├── run.rs                     a solve: Pass 1, Pass 2 over the pair scope, threshold, exceptions, budget
│       ├── classes.rs                 kerning classes, and where each member differs from its class
│       ├── pass2.rs                   the pair kernel and the window solver
│       ├── measure.rs                 the font's pairs measured against a solve (the Pairs window)
│       ├── slant.rs                   the slant a design's stems show, and when to measure along it
│       ├── joins.rs                   connected scripts: the detector and the join bands
│       ├── contact.rs                 ink contact of two glyphs: joins, windows, gaps, crossings
│       ├── checker.rs                 the join checker, Keep joins, the decoration test
│       ├── clock.rs                   timings (a zero-time stand-in on WebAssembly)
│       ├── geometry.rs                v1's model: outlines as Bézier segments, raycasting, exact contact shifts
│       ├── profile.rs                 v1's model: adaptive rays into per-glyph SDF profiles, pair bands
│       ├── dmat.rs                    v1's model: DMAT disk packing of a glyph's white
│       └── physics.rs                 v1's model: the Pass 1 and Pass 2 physics
├── source/                            the plugins' modules; build.sh assembles the plugins from them
│   ├── README.md
│   ├── common/                        one copy of what every plugin has
│   │   ├── kk3_bridge.py              ctypes mirror of the C ABI (no app imports: the tools use it too)
│   │   ├── kk3_features.py            the sample text set with OpenType features
│   │   ├── kk3_features_window.py     the OpenType Features window
│   │   ├── kk3_harness.py             the designer harness
│   │   ├── kk3_harness.json           its learned table
│   │   ├── kk3_punctuation.py         punctuation, figures and small caps by convention; the word space
│   │   ├── kk3_punctuation.json       the learned table of the conventions
│   │   ├── kk3_joins_window.py        the Joins window
│   │   └── kk3_ui.py                  closes every window the same way in Glyphs 3, Glyphs 4 and RoboFont
│   ├── glyphs/                        the Glyphs plugin's own (Glyphs 3 and Glyphs 4)
│   │   ├── bundle/Info.plist          the bundle's Info.plist
│   │   ├── bundle/MacOS/plugin        the bundle's executable, which loads plugin.py
│   │   ├── plugin.py                  Filter ▸ Kinetikern3… and the unattended test hook
│   │   ├── kk3_window.py              the main window; one timer drives everything
│   │   ├── kk3_snapshot.py            one master read into engine input, in slices
│   │   ├── kk3_apply.py               plan, Apply and Revert, in slices
│   │   ├── kk3_proof.py               the two TextKit proof panes
│   │   ├── kk3_groups.py              spacing groups: the model, saved in the font's userData
│   │   ├── kk3_groups_window.py       the Spacing Groups window
│   │   ├── kk3_categories_window.py   tightness by category, the font's fit, the word space
│   │   ├── kk3_pairs_window.py        the Pairs window
│   │   ├── kk3_harness_window.py      the Designer Harness window
│   │   ├── kk3_args.py                the parameters of unattended runs
│   │   └── kk3_selftest.py            the in-Glyphs self-test (build.sh --verify glyphs3 or glyphs4)
│   └── robofont/                      the RoboFont extension's own
│       ├── kk3_menu.py                Extensions ▸ Kinetikern3…
│       ├── kk3_startup.py             runs at launch: nothing, except in a test instance
│       ├── kk3_host.py                what the extension asks of RoboFont, in one place
│       ├── kk3_window.py              the main window, with the Font pop-up; one timer drives everything
│       ├── kk3_snapshot.py            one UFO (its default layer) read into engine input, in slices
│       ├── kk3_apply.py               plan, Apply and Revert on the UFO, in slices
│       ├── kk3_proof.py               the two TextKit proof panes
│       ├── kk3_groups.py              spacing groups: the model, saved in the font's lib
│       ├── kk3_groups_window.py       the Spacing Groups window
│       ├── kk3_categories_window.py   tightness by category, the font's fit, the word space
│       ├── kk3_pairs_window.py        the Pairs window
│       ├── kk3_harness_window.py      the Designer Harness window
│       ├── kk3_args.py                the parameters of unattended runs; keeps lib/ on sys.path
│       └── kk3_selftest.py            the in-RoboFont self-test (build.sh --verify robofont)
├── glyphs3/                           built: Kinetikern3.glyphsPlugin for Glyphs 3, and its README.md
├── glyphs4/                           built: the same bundle for Glyphs 4, and its README.md
├── robofont/                          built: Kinetikern3.roboFontExt for RoboFont 4, and its README.md
├── tests/
│   ├── glyphs_window_test.py          drives the Glyphs window outside Glyphs, with Glyphs' Python
│   ├── robofont_headless_test.py      runs the RoboFont modules outside RoboFont, with RoboFont's Python
│   └── robofont_window_test.py        drives the RoboFont windows outside RoboFont, with RoboFont's Python
├── tools/                             equivalence gates, benchmark, timings, learners, crash reports
├── results/benchmark.json             the 73-font benchmark (6 October 2026)
└── docs/                              this documentation; docs/notes/ holds dated design notes
```

A built plugin is one flat folder of modules with the engine library beside
them. `glyphs3/` and `glyphs4/` hold the same files:

```
glyphs3/Kinetikern3.glyphsPlugin/Contents/
├── Info.plist, MacOS/plugin           from source/glyphs/bundle
└── Resources/                         source/common, source/glyphs and libkinetikern3.dylib

robofont/Kinetikern3.roboFontExt/
├── info.plist                         written by build.sh
├── license                            a copy of LICENSE
└── lib/                               source/common, source/robofont and libkinetikern3.dylib
```

The three plugin folders are build output, committed so that people can
install without building. Edit `source/`, never the plugins: see
[How build.sh assembles the plugins](#how-buildsh-assembles-the-plugins) and
[source/README.md](../source/README.md). The other folders have pages of
their own: [engine/](../engine/README.md), [tools/](../tools/README.md), and
for each app [glyphs3/](../glyphs3/README.md), [glyphs4/](../glyphs4/README.md)
and [robofont/](../robofont/README.md).

## Engine: jobs and phases

`kk3_prepare_start` starts **Phase 1** on a thread the library owns. Phase 1:
* builds every glyph's adaptive SDF profiles and DMAT white volumes;
* records what the pair pipeline needs: script, kerning eligibility, existing
  groups, composite base, ink heights;
* resolves the per-side rules:
  * *Free*: Pass 1 decides.
  * *Fixed*: kept as it is.
  * *Follow*: the same or the opposite side of another glyph, plus an offset.
    This is how metrics keys and aligned composites reach the engine.

`kk3_prepare_start2` also takes a connected script's join bands, and
`kk3_prepare_start3` adds the join checker and Keep joins (see
[Connected scripts](connected-scripts.md)).

Phase 1 returns a `Context`. `kk3_solve_start(context, params, mask, n)` then
runs:
- **Pass 1:** a few milliseconds.
- **Phase 2/3**, the pair work.
- **Phase 3/3**, exception compression and the budget.

Each newer entry point takes the arguments of the one before it and one more:
`kk3_solve_start2` the per-glyph options (spacing groups: frozen, symmetric
and following glyphs, Looseness offsets, kerning force, each glyph's category
for the font's fit), `kk3_solve_start3` the designer harness, and
`kk3_solve_start4` punctuation by convention.

A solve returns a `Result`. The design rules for both jobs:

* **Nothing calls back into Python.** Progress is a handful of atomics that
  `kk3_job_poll` reads.
* **Cancel is fast.** `kk3_job_cancel` sets a flag that every work item checks,
  so a job stops within one pair's time.
* **Freeing never blocks.** `kk3_job_free` never waits: a running job is
  cancelled and cleans up after itself. The context is reference counted, so
  the window can drop a running preview at any moment.
* **Panics never reach the app.** Every export catches them; failures come
  back as messages (`kk3_last_error`, and `kk3_job_error` for a job).
* **Worker priority.** The job and worker threads run at user-initiated
  priority, below the app's main thread.
* **Threads.** Each thread count has its own rayon pool, built once and
  shared by all jobs. Auto (`threads = 0`) is every core but one.
* **Results are read in place.** A result is a set of compact arrays (metrics
  per glyph, kerning entries) that `kk3_bridge.Result` reads without copying.
  `value(left, right)` and `values()` resolve glyph pairs on demand, with the
  usual precedence (glyph–glyph, glyph–class, class–glyph, class–class);
  Python never builds an object per pair.

A few exports run on the calling thread instead: `kk3_measure` (the Pairs
window calls it from a Python thread of its own), `kk3_fit_looseness` (Pass 1
only, a few milliseconds per step), `kk3_detect_joins`, `kk3_stem_slant` and
`kk3_lean_wins`.

**Versions and optional features.** `kk3_abi_version()` must equal the
bridge's `ABI_VERSION` (1); it goes up whenever a `#[repr(C)]` layout
changes. The library asserts its structures' sizes when it is compiled for
64 bits, and the bridge checks its ctypes structures against the same sizes
before it loads the library. The bridge binds the newer functions only when the
library has them, and `kk3_features()` returns a bit set of what the library
can do (17 bits, `131071` today). With an older library the windows leave out
what it lacks and say so: *rebuild the plugin (build.sh)* in Glyphs, *rebuild
the extension (build.sh)* in RoboFont.

## Spacing zones

Pass 1 spaces each side by the extreme ink inside its group's zone: baseline
to x-height for lowercase, to cap height for capitals, the median extents of
the group. Ink outside it, the hook of an f, the tail of a j, an accent, may
overhang the advance, as designers draw them. Pass 2 always sees the whole
outline.

* **Which glyphs set a zone.** The median is taken over the base letters: an
  encoded letter without a mark or any other decomposition (a–z, A–Z, æ, ø,
  ß, а–я, α–ω…), or the small cap of one (`a.sc`). The plugins mark them
  (`GLYPH_ZONE`, engine feature 16). With fewer than three marked glyphs in a
  group, every member counts; the tools in `tools/` mark none, so there every
  member counts, as in v1.
* **Other groups.** Punctuation and symbols sit between capitals as much as
  between lowercase, and are spaced over the capitals' zone. Figures and the
  other groups use their own zone, else the lowercase's. A glyph that lives
  mostly outside its zone (quotes, superiors) keeps its own extent.

Until 9 October 2026 the median was taken over every member of the group.
Accented letters, which outnumber the base letters in most fonts, lifted the
lowercase zone to accent height (Arial, in its own units at 2,048 UPM: 1,466
against an x-height of 1,062), and an f's hook and the accents of î ï ĩ set
those sides. f was spaced 25–60 too loose (Arial fo +25.4 → −0.2), and î ï ĩ
some 30 looser than i. Measured on Kinetikern3's a–z pairs against the
designers', the f row (f before every letter) went from +34.9 to +3.6 in
Arial, +61.6 to +19.5 in Georgia and +47.4 to +15.7 in Verdana; with italics
measured along their angle too (see [Italics](guide.md#italics)), Playfair
Display Italic +109 → +7, Source Serif 4 Italic +106 → +12, EB Garamond
Italic +22 → −3. Spacing QA, which reads only the GF Latin Kernel, always had
the right zones.

## Pair scope

A glyph is kerned when all of these hold:
* it is a letter, figure, punctuation mark, or a symbol that sits in text;
* it is not right-to-left, and not a glyph of a joining script (Mongolian,
  Devanagari, Bengali, Gurmukhi and a few others);
* it is not a tabular glyph (see
  [Tabular glyphs](spacing-groups.md#tabular-glyphs)), and the master is not
  read as monospaced (see
  [Monospaced designs](spacing-groups.md#monospaced-designs));
* it is in the job's mask: all glyphs for a whole-font run, the sample
  text's glyphs for the preview, less the glyphs of **Leave alone** spacing
  groups.

The first three come from the flags the snapshot gives each glyph; the
window builds the mask. Arrows, box drawing, math operators and other
technical symbols are spaced but not kerned. Marks and separators are
neither. Pairs are formed only within one script, or with Common or Inherited
glyphs such as punctuation and figures. On Arial (2,427 spacing glyphs as the
tools read the TTF) this cuts the 5,890,329 ordered pairs to 1,976,538.

## Classes and exceptions

`classes.rs` and `run.rs`. A class is one side group: glyphs whose facing
profile is the same, so one value serves all of them. Classes come from, in
order:
1. **Your kerning groups,** kept as they are.
2. **The composite base's group:** an ungrouped glyph joins it when its profile
   matches the base's wherever the base has ink. Á, À and Ä join A; Ą, Ľ and Ơ
   do not.
3. **A shape merge:** classes without a designer group merge when their
   representatives match within 2 units over the spacing zone (n and m on the
   right side, Latin H and Cyrillic Н). Ink outside the zone, such as the
   ascender of h next to n, is recorded as a difference.

Classes never mix glyphs that must be kerned differently: glyphs of
different spacing groups (they may be kerned with different force), frozen
and free glyphs, and a side with a join and a side without one. A frozen
glyph without a kerning group gets a class of its own, written with the
glyph's name, so that Apply never gives a frozen glyph a group.

For every member the class records where its rays differ from the
representative's: an accent above the cap height, a tail below the baseline,
a stem one unit wider. The representative pair of every class pair is solved
in full. Each member pair then gets one of three treatments:

* **Inherited** without evaluation, when no difference lies near the
  partner's ink and its rays and probes are identical to the
  representative's.
* **Verified** otherwise. The verify replays the solver's sign steps and
  accepts the class value only when the final bracket lies inside the target
  window, so it agrees with the solver by construction.
* **Solved** when the verify finds the pair really differs. If the result
  differs from the class value by the threshold or more (or by the
  **Exceptions** tolerance, when that is larger), it becomes an exception;
  closer, the pair takes the class value.

A side that follows another glyph's kerning (a spacing group in Follow mode)
takes no part in forming the classes. It joins its glyph's class afterwards,
its own pairs are never evaluated, and every exception of its glyph is copied
for it before the exceptions are compressed. After the designer harness, which
corrects each glyph on its own, the follower's entries are its glyph's again,
and so are its sides.

Exceptions that agree across every in-scope partner in a class are compressed
into one glyph–class or class–glyph entry. On whole Arial, the 1,868 kerned
glyphs collapse to 1,157 right and 1,105 left classes (6 October 2026).

A class-mode solve takes on at most 10,000,000 class pairs (Arial has about
0.8 million). Each costs about 70 bytes while the solve runs, so a font with
ten thousand distinct shapes in one script, such as a CJK font, would fill the
memory of the app it runs in; the solve fails with a message instead.

## The window solver

`pass2.rs`. The physics is v1's. What changed is the cost of a pair.

**Less work per force evaluation:**
* The merged ray band is built into reusable buffers.
* One-sided rays that provably contribute nothing are skipped.
* The floors are skipped when exact bounds prove they cannot bind.
* Distance queries are skipped, or reuse an earlier query's nearest chunk,
  only where that provably gives the same value.

**Fewer force evaluations per pair.** The solver decides force *signs* from
per-ray bounds, refining only the most uncertain rays:
1. **A threshold-window test.** A pair whose value lies inside the window is 0,
   usually after two cheap decisions.
2. **Doubling steps, then bisection** down to a narrow bracket.
3. **Illinois regula falsi.**

The result is 1.8–2.7 force evaluations per pair, against v1's 6.7–7.2 (see
[Equivalence gates](verification.md#equivalence-gates)).

**Reference mode** (`Solver::Reference`, no threshold, no scope) performs v1's
exact arithmetic, and the equivalence gate checks it bit for bit. Since
11 October 2026 Pass 2 treats pairs by class: by default letters may nest in
each other's hollows, and a capital's overhang reaches over lowercase (see
[Conventions and Pass 2's pair classes](conventions.md#conventions-and-pass-2s-pair-classes)).
`PARAM_V1_PASS2` gives v1's response, every pair class kerned alike and the
crevice floor for every pair; the reference gate sets it. In
multi-equilibrium pairs the window solver can choose a different root than
v1 (see [Known limitations](guide.md#known-limitations)).

## Threshold and budget

**Threshold.** Values whose magnitude is below the threshold become 0. The
default is 5 (10.24 units of a 2,048-UPM font such as Arial), the window's
largest is 20. The engine never goes below v1's 0.5-unit rounding.

**Budget.** The **Max pairs** field: the most entries a whole-font run keeps,
30,000 by default (empty or 0: no limit). It keeps the most important
entries, by this measure:

    importance = |value| / (mean white between the pair + 5 % of the UPM)

* **Weighting:** class pairs are weighted by √(member pairs covered), and
  compressed exceptions by √(pairs covered).
* **Dropping:** an exception whose class pair is dropped goes with it.
* **After the budget** (`run.rs`): Keep joins sets the pairs of two kept sides
  to the font's kerning, a side that kerns as another glyph takes that glyph's
  entries, and the designer harness adds its corrections. None of these is
  ever dropped, and they come on top of the budget.

On whole Arial the budget of 30,000 keeps 29,991 of 298,918 entries: 4,825
class pairs and 25,166 exceptions (6 October 2026).

## Plugin modules

Each plugin is the modules of `source/common` and of its app's folder, side by
side in one folder, with the engine library beside them. The modules are
named `kk3_*` and the Objective-C classes `KK3*`, so that Kinetikern3 runs
next to v1, Kinetikern2 and any other plugin in the app's shared Python
interpreter and Objective-C runtime. The same modules run under Python 3.11
(Glyphs 3.5.1), 3.14 (Glyphs 4.2) and 3.12 (RoboFont 4.6).

### How the window works

Both apps' windows work the same way:

* **One timer.** One NSTimer in the common run-loop modes drives reading,
  job polling, Apply and Revert slices and the layout of the panes, so the
  window keeps working during slider drags, open menus and the confirmation
  alert. Reading, planning, applying and reverting take at most 8 ms per
  tick; while a job runs the timer polls it 15 times a second.
* **One job at a time.** A change of the physics, the threshold or the
  sample text's glyphs replaces the running preview: a slow preview is
  cancelled at once, a fast one may finish first, so that a slider drag keeps
  showing results. A whole-font run disables the controls that would restart
  it and can be cancelled.
* **Apply** plans, asks in an NSAlert (the only modal wait), writes, and keeps
  a `RevertPoint` for **Revert Last Apply**. After an Apply or a Revert the
  next Apply reads the font again first.
* **The snapshot** (`SnapshotReader`) reads in three passes, a few
  milliseconds per tick: it lists every glyph, reads the outline and
  properties of each glyph of the spacing set, then resolves what refers to
  other glyphs by name (composite bases, metrics keys, aligned composites,
  tabular figures). It builds the engine input as it goes. `stem_slant` reads
  the slant of the stems, and `SlantProbe` checks the GF Latin Kernel's
  glyphs upright and along it in the background (Spacing QA's rule).
* **The proof panes** (`kk3_proof`) are TextKit 1 views whose glyphs are
  attachment cells. Kerning goes into each cell's width, because TextKit
  ignores the kerning attribute on attachments. Right-to-left runs are set
  right to left. Only the pairs of the sample text are ever looked at.
* **Apply and Revert** (`kk3_apply`): a `Planner` works out the exact writes
  without touching the font, an `Applier` carries them out, and a `Restorer`
  puts back what the `RevertPoint` saved. All of them step in slices from the
  window's timer; `plan()`, `apply()` and `RevertPoint.restore()` run them to
  the end in one call, for tools and tests. Composites stay rigid: when a base
  glyph's outline moves, the components drawing it move back.

### Shared modules

`source/common` holds the modules that work unchanged in every app:

| Module | What it does |
|---|---|
| `kk3_bridge.py` | ctypes structures, their sizes checked; `Engine`, `GlyphSpec`, `InputPacker`, `Job`, `Context`, `Result`. It imports nothing of either app, so the tools and the tests use it too. See [engine/README.md](../engine/README.md#the-c-abi-and-its-python-mirror). |
| `kk3_features.py` | The sample text set with OpenType features. In Glyphs, each paragraph is set the way an Edit tab with those features selected sets it, by Glyphs' own feature composer (`GSFeatureComposer`). A UFO has no composer: the feature code is compiled by fontTools' feaLib into a stand-in font, and HarfBuzz (uharfbuzz) sets each run with it; RoboFont bundles both. Code that does not compile as it is, but does without the positioning features and `aalt`, is compiled without them. Positioning features never take part: the panes show the font's own kerning and Kinetikern3's. |
| `kk3_features_window.py` | The OpenType Features window. It holds no state: the main window keeps the features switched on. `kk3_features.is_ufo` tells it which app's font it has. |
| `kk3_harness.py`, `kk3_harness.json` | The designer harness: the learned table, the glyphs it applies to, the stem, and each glyph side's shift and the pair corrections for a master, Looseness and strength (`Plan`). |
| `kk3_punctuation.py`, `kk3_punctuation.json` | The word space (its conventions, what each setting makes of it) and punctuation by convention: the learned table, each glyph's mark (by code point, canonical twins included; `.case` punctuation by its base mark; `one.lf` and `one.pnum` by their figure; `one.sups` and `one.sinf` by their superscript and subscript; `one.osf`, `one.numr` and `one.dnom` by their kind; a master's fraction slash as the slash in a fraction where it has numerators and denominators), and the engine's argument: per glyph 6 coefficients, 2 kerning shares and the glyph whose sides it takes (a case form follows its base mark). Figures and small caps by convention are here too. |
| `kk3_joins_window.py` | The Joins window: the join checker's findings as drawn (Spacing QA's rule), what the result shown does to the joins, drawing advice for the kept sides, proofs. A host object opens the proofs: an Edit tab in Glyphs, a Space Center in RoboFont. |
| `kk3_ui.py` | Runs each window's close handler exactly once, on "should close" (the close button, Command-W) or "close", and closes the window through it. In Glyphs 4 a window's close does not always post `NSWindowWillCloseNotification`, so a vanilla window's close callback did not run. Glyphs 3 and RoboFont use the same path. |

### What each app adapts

`source/glyphs` and `source/robofont` hold modules of the same names and the
same interfaces, each written for its app. A Glyphs font has masters; a UFO
is one master, so in RoboFont the font is the unit of work.

| Part | Glyphs (`source/glyphs`) | RoboFont (`source/robofont`) |
|---|---|---|
| Menu item and startup | `plugin.py`, a `GeneralPlugin`, adds **Filter ▸ Kinetikern3…**. `Info.plist` names it (`PyMainFileNames`) and the principal class `Kinetikern3Plugin`. In a test instance it starts the self-test, or a developer's script, 4 seconds after launch. | `kk3_menu.py` is the extension's menu script: **Extensions ▸ Kinetikern3…** (`addToMenu` in `info.plist`). `kk3_startup.py` is its `mainScript`, run at every launch: it does nothing unless this is a test instance, where it starts the self-test 5 seconds later and dismisses any alert, before the test and while it runs (Mechanic's update check, RoboFont's *Opening Large Fonts*); the self-test reports each one. |
| The app | The modules call the GlyphsApp API directly: `Glyphs.defaults`, an Edit tab for proofs, the Macro panel for tracebacks. | `kk3_host.py` answers for RoboFont: the open fonts (fontParts fonts, worked on through their defcon objects), a font's name, the extension's defaults, messages, the Output window, a Space Center. Nothing imports `mojo` at module level, so the model runs outside RoboFont. |
| Settings | `Glyphs.defaults`, keys `com.mirkovelimirovic.Kinetikern3.<key>`, falling back to Kinetikern2's until set. | RoboFont's extension defaults, the same keys and fallback. |
| Spacing groups (`kk3_groups`) | Saved in the font's `userData` under `com.mirkovelimirovic.Kinetikern3.spacingGroups`. | Saved in the font's `lib` under the same key. |
| Snapshot (`kk3_snapshot`) | One master. Outlines come from `layer.completeBezierPath`, components decomposed; Glyphs 4 keeps TrueType curves quadratic, and their points come through the Objective-C runtime (`_quad_points`). Category, script and case come from Glyphs' glyph data, kerning groups from `leftKerningGroup` and `rightKerningGroup`. Metrics keys, which Glyphs evaluates in its own measure, are translated where a master measures differently (italic sidebearings). Composites that Glyphs aligns, or aligns in part, follow their base. | One UFO, its default layer. Outlines are drawn through a pen that decomposes components; quadratic curves go to the engine as cubics. Ink is measured exactly from the points (`ink_x`: the pen's numbers, several times faster). Category, case and script come from the code point, or for an unencoded glyph from the name it extends (`a.sc` → a, `f_f_i` → f), and from `public.openTypeCategories`; kerning groups from `public.kern1` and `public.kern2`; metrics keys where a UFO carries Glyphs' (glyphsLib's lib keys); non-exporting glyphs from `public.skipExportGlyphs`. An accented glyph built the way Glyphs aligns one follows its base; a ligature built from components is spaced as one shape. |
| Apply and Revert (`kk3_apply`) | Kerning keys: a glyph's `id`, a class `@MMK_L_<group>` on the left, `@MMK_R_<group>` on the right. Kerning goes in one entry at a time through the Objective-C setter, with undo registration off: 3.5 µs per entry instead of 33. | Kerning keys: glyph names, a class `public.kern1.<group>` on the left, `public.kern2.<group>` on the right. The work is done on the font's defcon objects. Kerning and groups are written in one batch each. The notifications of the glyphs being edited are held and posted in batches sized from what the previous ones cost RoboFont (6 to 60 glyphs, about 0.15 s of redrawing each, at least every half second). Revert writes the saved values back, exact to the last bit. |
| Main window (`kk3_window`) | The **Master** pop-up chooses among the font's masters. | The **Font** pop-up chooses among the open fonts; the masters of a family are separate UFOs. |
| Test arguments (`kk3_args`) | Read from the argument domain only, so a stray preference can never turn a normal launch into a test run. | The same. It also keeps the extension's `lib` folder on `sys.path`: RoboFont restores `sys.path` after each script it runs. |
| Self-test (`kk3_selftest`) | Behind `./build.sh --verify glyphs3` and `--verify glyphs4`. | Behind `./build.sh --verify robofont`. It can also profile the main thread (`--profile`), keeps the Python stacks of every main-thread gap over 250 ms, and writes its steps to `progress.log` as it goes. |

Six modules exist in both folders as near-identical copies: `kk3_proof`,
`kk3_groups`, `kk3_groups_window`, `kk3_categories_window`,
`kk3_pairs_window` and `kk3_harness_window`. They differ only where they touch
the app: window titles, `userData` or `lib`, an Edit tab or a Space Center,
the Macro panel or the Output window. When you change one, change the other.
What the windows do:

| Module | Role |
|---|---|
| `kk3_groups.py` | The spacing-groups model (plain Python; only `load` and `save` touch the font): groups and their modes, members, per-glyph engine options, sections, `symmetric_glyphs()`; each glyph's category for the Categories window and its fit group. |
| `kk3_groups_window.py` | The Spacing Groups window: the sections list, the glyph grid (a custom NSView), the group rows and their settings. |
| `kk3_categories_window.py` | The Tightness by Category window: a Looseness offset per category, capitals to lowercase and back, Keep the font's fit, Stay close to the font's spacing, the word space. It holds no state: the main window keeps the settings and runs the preview. |
| `kk3_pairs_window.py` | The Pairs window: measurement through the engine (`kk3_measure`, off the main thread), the list and the pair preview. |
| `kk3_harness_window.py` | The Designer Harness window: the pairs the harness changes most, drawn as in the font, as Kinetikern3 sets them, and with the harness. |

## How build.sh assembles the plugins

`build.sh` builds the engine once and assembles the three plugins from
`source/`. Run `./build.sh --help` for its usage. It needs `python3` (any
one: it writes the RoboFont `info.plist` and reads the self-test's report)
and, to build the engine, Rust.

The options are listed in
[Building from source](../README.md#building-from-source); the self-test's in
[Inside the apps](verification.md#inside-the-apps).

The apps are looked for in `/Applications` (`Glyphs 3.app`, `Glyphs 4.app`,
`RoboFont.app`); set `GLYPHS3_APP`, `GLYPHS4_APP` or `ROBOFONT_APP` to an
app's path if it is elsewhere. With `--verify`, the font and the app are
checked before anything is built.

What a run does, in order:

1. **The engine's tests** (`--test`): `cargo test --release` in `engine/`.
2. **The engine library** (unless `--no-engine` or `--check`):
   * By default, universal: `cargo build --release` for
     `aarch64-apple-darwin` (macOS 11.0 and later) and `x86_64-apple-darwin`
     (macOS 10.13 and later), joined with `lipo`. It needs rustup with both
     targets (`rustup target add aarch64-apple-darwin x86_64-apple-darwin`)
     and says which one is missing. It uses rustup's own `rustc` and `cargo`:
     another `rustc` first on the `PATH`, such as Homebrew's, has only its own
     platform's standard library.
   * With `--native`: `cargo build --release` for this Mac (macOS 11.0 and
     later).
   * Then the library's install name is set to `@rpath/libkinetikern3.dylib`:
     ctypes loads it by path, and a neutral name keeps build paths out of the
     binary. That breaks the linker's signature, so the library is signed
     again, ad hoc (`codesign --force --sign -`); Glyphs and RoboFont disable
     library validation for plugins.
   * With `--no-engine`, the library is the one the plugins have (the first
     found in `glyphs3/`, `glyphs4/`, `robofont/`); the run fails if none has
     one.
3. **The plugins**, assembled from `source/`:
   * `glyphs3/Kinetikern3.glyphsPlugin` and `glyphs4/Kinetikern3.glyphsPlugin`:
     `Contents/Info.plist` and `Contents/MacOS/plugin` from
     `source/glyphs/bundle` (`plugin` with its execute permission set), and
     the modules in `Contents/Resources`.
   * `robofont/Kinetikern3.roboFontExt`: the modules in `lib/`, `LICENSE`
     copied as `license`, and `info.plist`, which `build.sh` writes:

     | Key | Value |
     |---|---|
     | `name`, `version` | `Kinetikern3`, `3.0.0` |
     | `developer`, `developerURL` | Mirko Velimirovic, `https://github.com/bghryct/kinetikern3` |
     | `addToMenu` | `kk3_menu.py` as **Kinetikern3…**, no shortcut |
     | `mainScript`, `launchAtStartUp` | `kk3_startup.py`, true |
     | `requiresVersionMajor`, `requiresVersionMinor` | `4`, `0` |
     | `html`, `uninstallScript` | false, empty |
     | `timeStamp` | the time of the last commit (else now), so that two builds of one commit are the same |

   * The modules of a plugin: every `.py` and `.json` file at the top of its
     module folder is deleted, with `__pycache__`; then `source/common/*.py`
     and `source/common/*.json` are copied in, and `source/glyphs/*.py` (both
     Glyphs bundles) or `source/robofont/*.py`. Nothing else in `source/`
     reaches a plugin.
4. **The engine library into each plugin**, atomically: an identical library
   is left alone (`engine unchanged`); otherwise it is copied to a staging
   file in the same folder and renamed over the old one. An app or a tool
   that has the old library loaded keeps the old file, and nothing ever loads
   a half-written one. The same library goes into all three plugins.
5. **The RoboFont headless tests and the Glyphs window test** (`--test`), each
   with its app's own Python; see
   [The windows outside the apps](verification.md#the-windows-outside-the-apps).
   The run stops at the first test that fails.
6. **Installing** (`--install APP`): a symbolic link from the app's plugins
   folder to this repository's plugin. `--install` refuses to replace a real
   folder there (an installed copy rather than a link): move that copy to the
   Trash and run it again. Restart the app to load a new build.

   | App | Link |
   |---|---|
   | Glyphs 3 | `~/Library/Application Support/Glyphs 3/Plugins/Kinetikern3.glyphsPlugin` → `glyphs3/Kinetikern3.glyphsPlugin` |
   | Glyphs 4 | `~/Library/Application Support/Glyphs 4/Plugins/Kinetikern3.glyphsPlugin` → `glyphs4/Kinetikern3.glyphsPlugin` |
   | RoboFont | `~/Library/Application Support/RoboFont/plugins/Kinetikern3.roboFontExt` → `robofont/Kinetikern3.roboFontExt` |

7. **The self-test** (`--verify APP [font]`): see
   [Inside the apps](verification.md#inside-the-apps).

**`--check`** assembles the plugins into a staging folder and compares them
with the committed ones: every file of each plugin except the engine library,
`__pycache__`, `.DS_Store` and `info.plist` (`diff -r -q`); the RoboFont
`info.plist` apart from its `timeStamp`; every module, which must parse as
Python 3.9 (RoboFont 4.4's); and the three engine libraries, which must
exist, be byte for byte the same and be universal (arm64 and x86_64). A
plain `./build.sh` writes `engine/build-stamp.txt` with a hash of the
engine's sources (`Cargo.toml`, `Cargo.lock` and `src/`) and one of the
library it built: `--check` fails when the sources no longer match the
stamp or the libraries are not the one stamped. It does not build the
engine. When something differs it exits
with status 1: *the plugins are not what source/ builds: run ./build.sh (or
./build.sh --no-engine) and commit them*. Run it before you commit.
