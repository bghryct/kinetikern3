[Kinetikern3](../README.md) ▸ Verification

# Verification

How Kinetikern3 is checked: the engine's unit tests, gates that compare it
with v1 pair by pair, v1's 73-font benchmark, timings, tests that run the
plugins' modules outside the apps, and a self-test that drives each app's
window the way a user does. How the parts fit together is in
[Architecture](architecture.md); how to run the tools is in
[tools/README.md](../tools/README.md).

Each result carries its date, because the engine and the plugins changed
between them. The gates, the benchmark and the timings were measured on
6 October 2026 on an Apple M1 (4 performance and 4 efficiency cores, 16 GB,
macOS 14), unless a later date is given. The engine was then still called
Kinetikern2: it became Kinetikern3 on 14 October 2026. Results marked *final
build* were run on the installed library after the last change of that day.
The load average was 2–6 while they ran, and a run's own threads count
towards it. The results of November 2026 come from an Apple M4 Pro (14
cores, macOS 26).

Lengths are in units per 1000 em unless a font's own units are named. T, the
default threshold, is 5: 10.24 units of a 2,048-UPM font such as the five
system fonts of the gates.

## Engine unit tests

```bash
./build.sh --test                    # the engine's tests first, then the build and the tests outside the apps
cd engine && cargo test --release    # the engine's tests alone
```

The engine has 69 tests (counted on 30 November 2026, with
`grep -c '#\[test\]' engine/src/*.rs`); `cargo test --release` passed all 69
that day. On 11 October 2026 there were 52. They cover:

- v1's model (22: `geometry.rs` 6, `dmat.rs` 4, `profile.rs` 6, `physics.rs`
  6): outline geometry, DMAT disk packing, the adaptive SDF profiles, the
  Pass 1 and Pass 2 physics;
- the window solver's bounds (5, `pass2.rs`; the overhang tail's inverse
  among them) and the spacing zones from the base letters (1, `engine.rs`);
- the designer harness (3: the exact side shifts and pair corrections in
  pair and class mode, an advance that is kept, frozen glyphs left alone) and
  the bare model beside it (1);
- punctuation by convention (2): each side of a mark kerned with its own
  share in pair and class mode, a pair of two marks with the product,
  letters untouched, the default share for marks without their own; a case
  form that takes its base mark's sides;
- connected scripts (19: `api.rs` 11, `contact.rs` 7, `joins.rs` 1): the
  detector (a script joins, a text face does not) and the joined bodies'
  spacing; the contact geometry (the clearance as the shortest line between
  the inks, touch sets and windows against brute force on boxes and a
  diagonal entry, strokes that meet flush, crossings, a changed counter,
  unions); Keep joins (every join and the font's kerning kept through a
  10-unit threshold in pair and class mode, a period clear of the exit
  stroke, a composite kept together with its base, the Looseness fitted to
  the kept sides and the slider as an offset from it); Space joined letters'
  break counts; letters that join by touching; hands that join in part, and
  letters that touch elsewhere that do not; the decoration test, and tabular
  figures keeping their sides in a decorated design; a kerning fix flagged
  when it would make the strokes cross;
- the slant a design's stems show, and when to measure along it (2,
  `slant.rs`);
- tightness by category and the font's fit (6): each case spaced at its own
  tightness when keeping the font's fit, a glyph that follows a category's
  fit through its convention only, staying close (each side moved back to
  the font, a kept advance kept), a category's Looseness counted in full on
  punctuation by convention, capitals to lowercase moving their pairs alone;
- spacing groups that follow a glyph (5): spaced and kerned as its glyph,
  each side like a glyph of its own, the spacing alone with the kerning its
  own, the designer harness not parting a follower from its glyph, glyphs
  that follow each other following nothing;
- a symmetric glyph with equal sides and its advance kept (1), the
  exception tolerance keeping near members in their class (1), and a glyph
  that keeps its kerning (a tabular figure's case) keeping a designer group
  it shares with a kerned glyph, which gets a class of its own (1).

Most of the tests that are not v1's model are in `api.rs`, on small made-up
fonts built from rectangles and polygons.

## Equivalence gates

`tools/kk3_equivalence.py` compares Kinetikern3 with v1's brute force, pair
by pair. Each gate runs five system fonts (Arial, Times New Roman, Verdana,
Georgia, Trebuchet MS) on their first 400 spacing glyphs. The reference gate
also runs 75 core glyphs: A–Z, a–z, 0–9 and `. , : ; ! ? - ' " ( ) / &`.

```bash
"$GPY" tools/kk3_equivalence.py reference   # gates M1/M2: bit-identical to v1
"$GPY" tools/kk3_equivalence.py window      # gate M4: the window solver against reference mode
"$GPY" tools/kk3_equivalence.py classes     # gate M5: class kerning expanded against glyph pairs
```

| Gate | What it checks | Result (final build, 6 October 2026) |
|---|---|---|
| `reference` | Kinetikern3 in reference mode against v1, every pair. | **PASS:** sidebearings and kerning identical on all five fonts, core and 400 glyphs (Arial: 45,357 of 45,357 entries equal). |
| `window` | Window solver against reference. | 1.79–2.72 force evaluations per pair against 6.66–7.22. Pairs that differ by T or more: 6 / 41 / 16 / 50 / 25 (0.004–0.031 %). |
| `classes` | Class kerning expanded to glyph pairs against glyph-pair mode. | **0 pairs differ by T or more** on all five fonts (largest difference 10.2, just under T). 89.4–97.3 % within 1 unit. |

`reference` requires identical sidebearings, bit for bit, and identical
kerning: v1's double-precision value rounded to single precision must equal
Kinetikern3's. It gives Kinetikern3 v1's Pass 2 response (`PARAM_V1_PASS2`),
so the comparison still holds since Pass 2's pair classes came in on
11 October 2026. It needs v1's plugin; `window` and `classes` compare
Kinetikern3 with itself and need only this repository's engine (see
[tools/README.md](../tools/README.md)).

Class compression at 400 glyphs, from the same `classes` run:

| Font | Glyph-pair entries | Class entries (class pairs + exceptions) | Classes R / L |
|---|---|---|---|
| Arial | 35,360 | 23,668 (12,022 + 11,646) | 223 / 197 |
| Times New Roman | 51,869 | 29,710 (17,532 + 12,178) | 235 / 223 |
| Verdana | 35,904 | 21,240 (13,307 + 7,933) | 213 / 196 |
| Georgia | 56,520 | 38,252 (21,804 + 16,448) | 246 / 234 |
| Trebuchet MS | 36,815 | 23,269 (12,178 + 11,091) | 208 / 203 |

## Quality: the 73-font benchmark

v1's 73-font benchmark scores spacing against designers' own.
`tools/kk3_benchmark.py` runs it: v1's `tools/benchmark.py` loads and scores
the fonts (the script imports it; it does not copy it). The sets are 30 Google
Fonts families for tuning, 13 for validation, and 30 macOS system families as
a held-out test. The results are in
[`results/benchmark.json`](../results/benchmark.json).

That file is from 6 October 2026, before the rename: its `engine` field reads
`kinetikern2 2.0.0`, and it has not changed since. Read it with three things
in mind:

- The script needs v1's benchmark code and font cache, which are not in this
  repository (see [tools/README.md](../tools/README.md#kk3_benchmarkpy)).
- It solves with the bare engine at the plugin's defaults: no punctuation by
  convention, no designer harness.
- Since 11 October 2026 Pass 2 treats pairs by class unless `PARAM_V1_PASS2`
  is set (see [The window solver](architecture.md#the-window-solver)), and
  `kk3_benchmark.py` does not set it. A run with today's engine would not
  reproduce these numbers.

The gate compares glyph-pair mode (`pairs`: window solver, script scope,
v1's 0.5-unit rounding) against v1: every gated median within noise (pair
gaps ±0.3, designer-kerned pairs ±0.5, kerning r ±0.01) and sidebearings
bit-identical. It **passes on all three sets**: every gated median moves by
0.003 or less, and sidebearings are bit-identical in all 73 fonts.

| Set | Pair gaps, v1 → kk3 | Designer-kerned pairs, v1 → kk3 | Kern r | Sidebearings |
|---|---|---|---|---|
| Google 1–30 (tuning) | 15.7 → 15.7 | 19.3 → 19.4 | 0.71 → 0.71 | 30/30 identical |
| Google 31–43 (validation) | 17.5 → 17.5 | 21.4 → 21.4 | 0.73 → 0.73 | 13/13 identical |
| System (held-out) | 20.8 → 20.8 | 32.1 → 32.1 | 0.81 → 0.81 | 30/30 identical |

**Large differences:** of 421,648 pairs, 6 differ from v1 by 5 units or more,
all in pairs with several equilibria (v1's value first, then Kinetikern3's):
- Roboto Slab: y? −1.2 → −30.7, v? −2.6 → −31.5
- Georgia: Tx −28.2 → −42.7
- Palatino: v7 −32.2 → 0, y7 −31.8 → 0
- Charter: v7 −43.8 → −13.5

**Reference mode** matches v1 on all 73 fonts: the same sidebearings, the same
kerned pairs, and values within 0.00002 (Kinetikern3's kerning values are
single precision).

**Threshold 5 (`pairs-t5`, `classes`):** the gated medians move by at most
0.14. Sign agreement drops 2.5–5 points only because the benchmark counts a
pair dropped below the threshold as a sign mismatch. Solve time per set falls
from 9.8 / 2.9 / 7.3 s (v1) to 2.9 / 0.9 / 2.2 s (classes).

The benchmark ran before the last two engine changes of that day (memory
accounting and thread priority), which leave the output unchanged; the
reference and class gates above were re-run on the final build.

## Speed

`tools/kk3_speed.py` times a whole-font run with the plugin's defaults:
- class mode;
- threshold 5;
- budget 30,000;
- Auto threads (7 on that M1).

It prints the phases as the progress bar sees them, the work done, the
entries produced and peak memory. `--pairs` runs glyph-pair mode, `--v1` also
times v1 on the same glyphs.

Whole Arial (2,427 spacing glyphs from the TTF), final build. The v1 column
comes from `kk3_speed.py --v1` and a split of the same run into engine and
Python time:

| | v1 | Kinetikern3, classes (default) | Kinetikern3, glyph pairs (`--pairs`) |
|---|---|---|---|
| Pairs | 5,890,329 (every ordered pair) | 1,976,538 in scope; 511,824 class pairs | 1,976,538 in scope |
| Phase 1 | 2.31 s | 2.32–2.44 s | 2.28 s |
| Pair work | 154.7 s (151.6 s engine, 2.0 s decoding the result into Python) | 15.5–15.7 s | 9.6 s |
| **Total** | **157.0 s** | **18.0–18.1 s** (3 runs) | **12.0 s** |
| CPU time of the pair work | 1,019 s | 49.5–50.1 s | 62.5 s |
| Output | 2,055,690 non-zero glyph pairs | 29,991 entries (298,918 before the budget) | 30,000 entries (528,464 before the budget) |
| Peak memory of the process | 1,053 MB | 225–226 MB | 193 MB |

`tools/kk3_cpu.py` gives CPU microseconds per pair on 400-glyph sets, which
holds up better than wall time on a busy machine (final build). For
comparison, the earlier measurement of v1-style solving on the Arial set was
189 µs.

| | Reference mode | Window solver |
|---|---|---|
| Arial | 119.1 µs | 31.5 µs |
| Georgia | 236.7 µs | 91.3 µs |

The self-test times the whole font inside the apps too, on the machine it
runs on: whole Arial took 2.9 s in Glyphs 4.2 and Glyphs 3.5.1 on
22 November 2026, with 13 threads (see [Results](#results)).

## The windows outside the apps

Three scripts in `tests/` run the plugins' modules outside the apps, each
with its app's own Python. `./build.sh --test` runs them after the build,
the RoboFont tests first; it runs all three and fails if any of them
fails. Both load the
plugins as `build.sh` assembled them, engine included: after you edit
`source/`, build again (`./build.sh --no-engine`) before you run them.

### tests/glyphs_window_test.py

This test opens the real Glyphs window invisibly against a mock of the
GlyphsApp API, built from a TTF. It serves the first 400 spacing glyphs of
the font (`tools/kk3_fonts.py` picks them, as the plugin's snapshot does) as
a two-master font with kerning groups, metrics keys, auto-aligned composites,
a space, a few marks, a non-exporting glyph and some existing kerning. It
drives the window through its controls the way a user does: sliders,
fields, pop-ups and buttons are found by what they show and send their
actions, and the test answers the confirmation alert.

`./build.sh --test` runs it with Glyphs 3's Python, or with Glyphs 4's when
Glyphs 3 has none; without either it is skipped with a note. To run it by
hand:

```bash
GPY="$HOME/Library/Application Support/Glyphs 3/Repositories/GlyphsPythonPlugin/Python.framework/Versions/Current/bin/python3"
"$GPY" tests/glyphs_window_test.py [--font Arial.ttf] [--glyphs 400] [--png window.png]
```

For Glyphs 4's Python, use the framework that
`defaults read com.GeorgSeifert.Glyphs4 GSPythonFrameworkPath` names, plus
`/bin/python3`. The test loads the plugin from
`glyphs3/Kinetikern3.glyphsPlugin/Contents/Resources`, `tools/kk3_fonts.py`,
and fontTools and vanilla from Glyphs' Repositories folder (Glyphs 3's, else
Glyphs 4's).

| Option | Default | What it sets |
|---|---|---|
| `--font` | `/System/Library/Fonts/Supplemental/Arial.ttf` | the font the mock is built from |
| `--glyphs` | 400 | spacing glyphs of the mock font |
| `--max-pairs` | 4000 | **Max pairs** for the whole-font run |
| `--max-stall` | 250 | longest tolerated main-thread stall in ms while the window works |
| `--slice-ms` | 25 | longest tolerated slice of outline reading in ms (8 ms plus one glyph) |
| `--timeout` | 300 | seconds to wait for any one step |
| `--png`, `--categories-png` | none | save the window, or the Categories window, as a PNG |

What it checks:
1. Sliced reading of the outlines, Phase 1 and the first preview, with the
   run loop in the event-tracking mode, as during a slider drag.
2. The engine input the snapshot built: spacing set, groups, metrics keys,
   aligned composites, composite bases, tabular figures, scripts.
3. Slider and threshold changes while a slow preview runs: the running job
   is cancelled, at most one job runs, and the preview equals a direct
   engine solve with the settings the controls show.
4. **Apply to Font** for the sample text (Cancel in the alert writes
   nothing), then **Revert Last Apply**; both write in slices from the
   window's timer.
5. **Apply to Font** for the whole font: the master is read again first (the
   sample Apply changed it), the run is cancelled at about 30 % and started
   again. After Apply every written entry, group and sidebearing reads back,
   the mock font's kerning and spacing equal the engine result (Glyphs' key
   precedence), both proof panes show the same spacing, and the other master
   is untouched. Revert restores the mock font exactly.
6. Closing the window invalidates its timers and frees its job, result and
   context; a second window comes back with the saved settings and closes
   while it reads.

On small made-up masters it also checks which glyphs punctuation and figures
by convention reach: superscripts, ordinals, old-style figures and ½ under
the **Figures** switch; a `.sups` or `.oldstyle` form by its encoded or
old-style figure; a set of one width taking no conventions; the fraction
slash as in a fraction where the master has numerators and denominators. It
checks which blank spaces Apply keeps in step: the figure space follows the
zero only without tabular figures. Small caps (`.sc`, `.smcp`, `.c2sc`,
accented) follow the **Small caps** switch only. Canonical twins take their
mark's conventions, and a case form follows its base mark. `.lf` and `.pnum`
figures take their figure's conventions, old-style forms the old-style
figures'. Tabular forms are left alone; a `.lf` set whose figures share one
width takes no conventions (it is still spaced and kerned). A preview is
compared with a direct engine solve under the window's conventions. It also drives the Categories window (a Looseness per
category, keeping the font's fit, staying close to it, the word space,
capitals to lowercase) and checks the **Exceptions** tolerance and a spacing
group that follows a glyph.

Throughout, a 60 Hz heartbeat timer measures the longest main-thread stall
while the window works, every control callback is timed, and the mock
records every write with the undo and interface-update state it happened in.
The test prints PASS, FAIL and INFO lines and exits non-zero when anything
failed.

Results: **155 passed, 0 failed** on 30 November 2026 after the review of
both plugins, 145 that morning (then `tools/kk3_ui_smoke_test.py`); 146 on
22 November; 114 on 11 October 2026, on 400 glyphs
(92 on 3,000 glyphs before the conventions, `--glyphs 3000 --max-pairs
30000`).

### tests/robofont_headless_test.py

This test runs the RoboFont extension's modules outside RoboFont, all but the
windows, on in-memory UFO fonts (fontParts' fontshell over defcon, what
RoboFont edits) with the real engine. The Joins window's rows are checked
with vanilla stubbed.

`./build.sh --test` runs it with RoboFont's own Python, or with `python3`
when RoboFont is not in `/Applications`. To run it by hand, on synthetic fonts
and on any fonts you give it:

```bash
PYTHONHOME=/Applications/RoboFont.app/Contents/Resources \
  /Applications/RoboFont.app/Contents/MacOS/python tests/robofont_headless_test.py [font.ufo | font.ttf …]
```

It needs fontParts, defcon and fontTools, and the engine library in
`robofont/Kinetikern3.roboFontExt/lib`, built for this Python's architecture
(the universal build has both). glyphsLib is optional: without it the
categories are not compared with Glyphs' glyph database. uharfbuzz, which
RoboFont has, is needed to shape the sample with OpenType features; without
it the features test only reads the font's features. It runs, in this order:

1. `test_snapshot`: a synthetic font with what Glyphs knows and a UFO does
   not: unencoded glyphs (`a.sc`, `f_i`, `zero.tf`), an accented letter built
   from components, a ligature built from components, a metrics key from
   Glyphs (glyphsLib's lib keys), kerning groups and kerning. The snapshot
   must read categories, groups, aligned composites, rules and the sample
   text's escapes as the Glyphs plugin would.
2. `test_glyphs_categories`: the snapshot's categories against Glyphs' own
   glyph database (glyphsLib), on the encoded Latin, Greek, Cyrillic,
   punctuation and symbol glyphs: at least 99.5 % the same.
3. `test_ink_x`: the ink measure Apply and Revert use, against the pen, to
   the last bit, on odd shapes (mirrored, rotated, scaled and nested
   components, a contour of off-curve points only, curves reaching past
   their points, open and one-point contours) and on every glyph of the
   fonts given.
4. `test_slant`: an italic measured along its italic angle: the frame,
   results back in the font's frame, then Apply on the slanted ink and an
   exact Revert on a slanted synthetic font.
5. `apply_and_revert` on the synthetic font, without and with the designer
   harness: solve the whole font, plan, Apply, read back (kerning, groups,
   sidebearings on the ink, every composite only moved as a whole, accents
   moving with their base, a blank punctuation space as wide as the period
   keeping the period's new advance, the figure space keeping its own with
   tabular figures and the zero's with proportional ones, the word space
   keeping its share of the n's advance, with the no-break space), Revert,
   and compare every glyph (outlines, components, anchors, advances), the
   kerning and the groups with the font before. They must be identical, every
   coordinate to the last bit and the number type: a `.glif` writes 600 and
   600.0 differently.
6. `test_figure_space`: proportional figures and a blank figure space as wide
   as the zero: Apply gives it the zero's new advance, Revert puts it back.
7. `test_word_spaces`: which spaces the word space setting sets, and to what.
8. `test_follow`: spacing groups that follow a glyph (the comma like the
   period, x's right side like n's, Ograve's right side like o's), spaced
   and kerned as their glyphs, through Apply (sidebearings, kerning groups)
   and an exact Revert.
9. `test_groups`: frozen glyphs keep everything.
10. `test_by_category`: groups by category (figures, punctuation, symbols and
    each script but Latin, at the main settings; a second run adds nothing),
    and a Looseness on Punctuation that opens the punctuation only.
11. `test_conflict`: a Revert that keeps a glyph changed after Apply.
12. `test_keep_joins`: a synthetic connected script. Keep joins keeps every
    join through Apply, read back from the font by ink contact, and the
    font's kerning of a join pair; a period keeps clear of the exit stroke;
    Revert is exact; Space joined letters is counted.
13. `test_joins_window`: the Joins window's rows: the broken join with the
    kerning that mends it, nothing broken by Keep joins, drawing advice,
    Open Proof in context; Spacing QA's rule on crafted findings (a
    consistent joiner, a hairline gap that nearly touches, a partly connected
    hand whose other non-joins are listed as style, a design whose glyphs
    touch by construction, where the line does not meet).
14. `test_decorated`: an underline drawn exactly from edge to edge. The
    detector finds no overlap, the decoration test finds it, every glyph
    keeps both sides and Keep joins keeps the line whole.
15. `test_flush_joins`: a script whose strokes meet exactly flush. The
    detector finds no overlap, the touching rule finds it connected, and Keep
    joins keeps every join.
16. `test_partly_joins`: a hand that joins in part, whose stem letters carry
    exit strokes: found connected, Keep joins keeps every join; letters that
    touch only at the top do not join.
17. `test_tabular`: tabular glyphs (`zero.tf`, and default figures of one
    width) are left as they are: both sides ruled fixed, never kerned; a
    whole-font Apply leaves their sides, advances, groups and kerning. Then
    `zero.tf` in kerning groups it shares with the proportional `zero`: the
    groups stay its own, `zero` leaves them, and no pair with `zero.tf`
    changes its value (with **Replace existing kerning** on and off).
18. `test_monospace`: a font read as monospaced: every glyph keeps its
    advance and is balanced in it, nothing is kerned, through Apply and
    Revert. An aligned composite (`Uacute`) and a glyph whose metrics keys
    follow `U` (`Ugrave`) move with `U`, and the word space keeps its
    advance whatever the word space setting.
19. `test_non_exporting`: glyphs that `public.skipExportGlyphs` lists: out of
    the spacing set by default; with **Non-exporting glyphs** on, spaced and
    kerned with the rest and named by `/name` only.
20. `test_spacing_modes`: **Space symmetrically** (equal sides, the advance
    kept, with the designer harness too, through Apply to the unit),
    **Leave alone** (frozen and never kerned, through Apply), **Symmetric
    glyphs** (it finds the O and not the L), the modes saved in the lib, and
    an exact Revert.
21. `test_italic_frames`: **Follow a glyph** and **Space symmetrically** on an
    italic measured along its slant (12°): a follower's sides are its
    glyph's, and a symmetric glyph's two sides equal, in the engine's
    upright frame; in the font's frame and after Apply they differ as the
    preview shows, within a unit.
22. `test_glyph_kinds`: glyphs read as Glyphs' glyph database has them: the
    florin a currency sign, the ordinal indicators lowercase, `commasuperior`
    by its old private-use code point, and unencoded right-to-left forms
    (`beh-ar.init`, `alef-hb.ss01`) right to left, as the glyph their name
    extends, with their sidebearings kept.
23. `test_width_key`: a glyph whose sides and width follow another's by
    metrics keys (`Dcroat` after `D`) keeps its advance, is balanced on its
    own ink, and moves with `D` on Apply; Revert is exact.
24. `test_word_space_width`: the word space set to a width, in units and in %
    of the n, through Apply and Revert, with the no-break space or without
    it.
25. `test_opentype_features`: a UFO's feature code: its substitution
    features, and the sample set with `smcp`, `onum` and `liga`, each alone
    and together; nothing substitutes with no feature on; edited code is
    compiled anew; code that does not compile is reported, and the sample
    stays as typed.
26. `test_opentype_fallback`: feature code less clean than that: the cut
    without the positioning features and `aalt` (line numbers kept, comments
    and strings untouched, CRLF, `useExtension`, a block left open), code
    that compiles only without them (the features left out, the note), code
    that fails either way (the error that stops the sample first),
    `include()` files read from the UFO's folder, the GDEF classes of
    `public.openTypeCategories`, and text HarfBuzz must not rewrite by itself.
27. `apply_and_revert` on each font given (a real font's GPOS pair kerning
    turned into UFO groups and pairs), without and with the designer harness.

It prints `PASSED` or `FAILED` with the number of failures, and exits
non-zero when anything failed. On 30 November 2026, after the review of both
plugins: **PASSED**, 231 checks on its own fonts, 252 with Arial and 244
with Trattatello. Its results of October 2026 are in
[Earlier reports](#robofont-44-october-2026).

### tests/robofont_window_test.py

This test opens the RoboFont extension's windows outside RoboFont, without
showing them, on in-memory UFO fonts (fontParts' fontshell over defcon): the
main window and its Categories, Spacing Groups and OpenType Features
windows. RoboFont's preferences are a dict, the test answers its alerts, and
it drives the window through its controls and callbacks as a user does.
`./build.sh --test` runs it after the headless test when the Python has
vanilla and PyObjC, as RoboFont's has. To run it by hand:

```bash
PYTHONHOME=/Applications/RoboFont.app/Contents/Resources \
  /Applications/RoboFont.app/Contents/MacOS/python tests/robofont_window_test.py
```

It runs, in this order:

1. `test_font_popup`: the **Font** pop-up moves the window to another open
   font, and the Categories, Spacing Groups and OpenType Features windows
   follow it: their titles, the Categories window's rows and glyph counts,
   the new font's features. The **Along the italic angle** tooltip no longer
   describes the font before.
2. `test_features_click`: check boxes clicked in the Features window's list
   switch features on; one the font lacks stays on for the fonts that have
   it.
3. `test_non_exporting`: **Non-exporting glyphs** on a font that lists glyphs
   in `public.skipExportGlyphs`: the font is read again with them (spaced,
   reachable by `/name`, named in the status line), and without them when
   the box is off again.
4. `test_settings_while_busy`: the **Settings** menu (Paste, Load, Reset) is
   disabled while a whole-font run or an Apply is at work, and enabled again
   after.
5. `test_word_space_saved`: the word space's width is saved as the window
   shows it: Reset Settings clears it, and so does a unit switch with no
   width to convert (a font without an n); otherwise it is kept, in the
   other unit.
6. `test_monospace_word_space`: with **Monospaced** on, the word space keeps
   its advance whatever the word space setting says (the preview, Apply's
   argument, the Categories window's note).
7. `test_old_settings`: settings saved before the newer keys existed
   (Monospaced, Non-exporting glyphs, the word space's width, the features)
   apply without leftovers.

It prints `PASSED` or `FAILED` with the number of failures, and exits
non-zero when anything failed. On 30 November 2026: **PASSED**, 25 checks.

## Inside the apps

The self-test checks an installation inside the app, without a click:

```bash
./build.sh --verify glyphs3 [font]     # in a temporary second Glyphs 3
./build.sh --verify glyphs4 [font]     # in a temporary second Glyphs 4
./build.sh --verify robofont [font]    # in a temporary second RoboFont
```

The test is `kk3_selftest.py`, one for Glyphs (both versions) and one for
RoboFont. A run goes like this:

* **It builds first**, as a plain `./build.sh` does. Add `--native` or
  `--no-engine` for a quicker build.
* **It runs this repository's plugin.** It refuses unless the app's plugins
  folder holds a link to this repository's plugin (`./build.sh --install
  APP`; an installed copy has to go to the Trash first), so the test never
  runs an old copy. It checks every module of the plugin for syntax errors
  first: a syntax error would otherwise only show as ten minutes without a
  report.
* **It never touches an app you have open.** It starts its own instance
  (`open -n`), one at a time, with the test's parameters on the command
  line, in the argument domain: `-com.mirkovelimirovic.Kinetikern3.selfTestFont`
  and the font, `selfTestOut` and a new temporary folder for the results,
  `selfTestQuit`, `selfTestWhole` and `selfTestCancel`, and a key for each
  option below. Nothing is written to your preferences: in a test instance
  the window reads its settings from the argument domain and saves none.
* **It waits.** The test starts a few seconds after launch (4 s in Glyphs,
  5 s in RoboFont) and waits by polling from timers, so nothing blocks the
  main thread. `build.sh` waits up to 10 minutes for `selftest.json` (the
  test gives up after 9) and fails if the instance has not started within a
  minute.
* **It reports.** `build.sh` prints where the report and the images are, the
  summary, the warnings and the errors, and exits non-zero unless the test
  passed. A run passes when it has no errors; warnings do not fail it. The
  test quits its instance when it is done; one that has not quit a minute
  later is terminated.
* **Crashes.** The test writes its verdict (`selftest-before-close.json`)
  before it closes the font, because closing a document can crash the app
  for a cause outside Kinetikern3; if the instance then quits, `build.sh`
  takes that verdict. It reads the crash reports macOS wrote during the run
  (`tools/kk3_crash_report.py`): the known PyObjC crash at a font close is a
  warning, any other crash fails the run.

| Option | What it adds |
|---|---|
| `font` | A `.ttf` or `.otf` (imported), a `.glyphs` file or `.glyphspackage` (Glyphs) or a `.ufo` (RoboFont); the test works on a copy. Default: `/System/Library/Fonts/Supplemental/Arial.ttf`. |
| `--groups` | The spacing-groups stage. |
| `--features` | The OpenType stage must find features that change its sample: a font with `smcp`, `onum`, `case` or `frac` (Trattatello, in macOS). |
| `--connected` | The connected-script stage. The font must be a connected script, such as Great Vibes (OFL, from Google Fonts). |
| `--slant DEG --lean YES\|NO` | A design that leans without declaring an italic angle: the slant its stems show must be `DEG` (within 1°, as Spacing QA measures it), and Spacing QA's rule must measure it along that slant (`YES`) or upright (`NO`). The preview waits for the probe's verdict either way. |
| `--profile` | RoboFont: profiles the main thread from Apply to the end of Revert (`profile.txt` next to the report). |
| `KK3_SETTINGS="connected NO intensity 200 …"` | Put before `./build.sh`: the window's settings for the test, as the window stores them (the stored names are in [Settings](guide.md#settings)). |

`build.sh` expects the apps in `/Applications`; set `GLYPHS3_APP`,
`GLYPHS4_APP` or `ROBOFONT_APP` to an app's path if it is elsewhere.

### What it checks

The stages run in this order. Where RoboFont's test differs, it says so.

1. **Opening.** The test opens the font: a `.glyphs` file or
   `.glyphspackage` (RoboFont: a `.ufo`) is copied to a temporary folder
   first, a `.ttf` or `.otf` is imported. It chooses **Filter ▸
   Kinetikern3…** (RoboFont: **Extensions ▸ Kinetikern3…**) the way a click
   does.
2. **The preview.** It waits for the live preview, and checks that a click
   reaches every control of the window. With `--slant` and `--lean` it
   checks the slant and the verdict.
3. **The sliders**, moved as a user moves them: the Looseness, the
   intensity, the threshold, the designer harness switch, then the Looseness
   back. Each move must bring a new preview, with other spacing or kerning
   where the setting changes it. Where the window matches the Looseness to
   kept joins or frozen glyphs, the slider must move the rest of the font
   from the matched Looseness.
4. **The menu item again.** Choosing it again must bring the same window to
   the front, not open a second one.
5. **Cancel.** It starts a whole-font run, cancels it at about 30 %, checks
   that the window settles, and runs the whole font again.
6. **Apply.** It applies the whole-font result without the confirmation
   dialog, and reads every planned sidebearing and group back, plus 200
   kerning entries. It compares every spacing glyph's ink sidebearings with
   the result. Every composite of the master must have moved as one piece:
   all its points by the same amount, so no accent slid off its letter. In
   Glyphs, composites with a scaled or rotated part may be up to one grid
   unit further off in both checks, the precision Glyphs keeps their
   positions to.
   * A blank punctuation space that was as wide as the period must have the
     period's new advance (Arial's: 569 before). A figure space as wide as a
     proportional zero must have the zero's; any other such space must keep
     its advance (Arial's figure space, with tabular figures: 1139).
   * The word space must keep its share of the n's new advance (the default
     word space setting), and a no-break space as wide with it.
   * Every tabular glyph (Arial's ten default figures) must have its
     sidebearings, advance and kerning groups as before, nothing may be
     planned for it, and the result must kern none of them.
7. **Revert.** It compares the master's whole kerning table, groups and
   sidebearings with the state before Apply (RoboFont: also every outline
   coordinate of every glyph). Every composite's outline must be back
   exactly where it was, and the spaces Apply set back to their advance.
8. **The designer harness**, when the engine build has it, the way a user
   works with it, with **Punctuation** on (the harness is learned on top of
   it):
   - it opens the Designer Harness window;
   - it turns the harness on with its checkbox, and checks that the preview
     moved every glyph side and every listed pair by exactly what was
     planned;
   - it picks the **Letters** filter;
   - it picks **Display** in the window's **Conventions** menu, and checks that
     the preview moved every glyph side by exactly the Display plan, against
     the preview at Display without the harness (the menu moves the
     punctuation's own conventions too); then it picks **Text faces** again;
   - it applies the preview, reads back every glyph the harness shifted, and
     reverts;
   - it turns the harness off with the main window's **Designer harness**
     switch, and checks that every glyph is back to Kinetikern3's own
     spacing.

   It saves `harness.png` and `harness-letters.png`.
9. **Punctuation by convention**, when the engine build has it:
   - it turns **Punctuation** off and on again as a user clicks it. Off,
     every letter keeps its sidebearings and every letter pair its kerning.
     On, each side of each mark moves by exactly what its convention says
     (from the sidebearings the engine measures, along the slant for a
     master measured that way), and the same preview comes back exactly. A
     side that follows another glyph (a metrics key, an aligned component)
     moves with it instead;
   - it turns **Figures** and then **Small caps** off and on again the same
     way. Only the figures and their forms, then only the small caps, may
     move, each by its convention;
   - it picks **Handwriting** in the main window's Conventions menu.
     Pairs with a capital first may only kern deeper, and some
     capital–lowercase pairs must; pairs with a lowercase letter first and
     every letter's sidebearings stay exactly as they were. Pairs whose
     kerning classes hold small caps are left out: their class value follows
     the small caps' conventions, which differ by style. RoboFont's test also
     leaves out a pair with a lowercase letter first whose kerning class
     holds a glyph spaced as a capital (Trattatello puts `T_h` in h's class);
   - it picks **Automatic**, which must follow handwriting for a font that
     joins or leans without an italic angle and text faces otherwise, with
     the same preview exactly.
10. **The connected script** (`--connected`). With **Connected script** off,
    then on as a user turns it on, it waits for Phase 1 and the preview and
    checks, with **Keep joins**, that the join checker finds no join broken,
    that the kept sides keep the master's sidebearings and the sample's pairs
    of two kept sides the master's kerning, and that a period after a joining
    letter keeps its distance (the narrowest white between the inks, from the
    engine's own profiles). It applies the preview, checks the font against
    it, reads the master again and checks by ink contact that every join
    between the sample's letters still touches, reverts (exactly), counts
    what **Space joined letters** breaks, and turns the setting off: every
    glyph must be back to the spacing without joins. It saves
    `connected.png`.
11. **The window's features** (Kinetikern2's issues), as a user uses them;
    every setting is put back after:
    - the main window must not float above other windows;
    - the Looseness field must set the slider;
    - the kerning switch: off, the preview kerns nothing and the intensity
      slider is disabled; on, the same pairs kern again;
    - Toggle and Overlay: the font's lines must break where Kinetikern3's
      do, a click must switch the Toggle pane, and with **Align words** every
      word of the font must start within half a point of Kinetikern3's;
    - **Copy Settings**, changes, **Paste Settings**: every setting must come
      back;
    - a Looseness of +1 for one category (quotes in Arial's sample) must
      loosen its glyphs and leave every letter exactly as it was;
    - **Keep the font's fit** at Looseness 0: the lowercase must average the
      font's own sidebearings within 1 unit;
    - **Stay close to the font's spacing** at 100 %: every free glyph must
      keep the font's sidebearings;
    - the word space as designers set it must show in Kinetikern3's pane at
      once;
    - the word space set to a width: 0.8 of the font's in units, then 30 % of
      the n, must show in Kinetikern3's pane exactly; with the no-break space
      switched off, Apply must leave it out; Apply must set the space to the
      width in units, and Revert put it back;
    - capitals to lowercase at −0.6: the sample's capital–lowercase pairs
      must kern tighter, and every other pair and every sidebearing stay
      exactly.
12. **OpenType features** (the OpenType Features window), on every font.
    Each feature of a list that the font has (`smcp`, `c2sc`, `onum`, `lnum`,
    `pnum`, `tnum`, `case`, `frac`, `numr`, `dnom`, `sups`, `sinf`, `ordn`,
    `zero`, `liga`, `dlig`, `salt`, `swsh`, `titl`, `ss01`, `ss02`, and
    Arabic's `init`, `medi`, `fina`, `isol`, `rlig`) must set the stage's
    sample, with an Arabic line when the font has Arabic, glyph for glyph as
    an Edit tab with that feature selected sets it. Then, with those that
    change it on together, both panes must show the substituted glyphs and
    the preview must space and kern them. With `--features` the font must
    have features that change the sample. It saves `features.png`.
    RoboFont's test compares each feature with HarfBuzz setting the sample
    with that feature alone, on the font's feature code compiled apart from
    the window by ufo2ft (by feaLib when the code compiles only without the
    positioning features and `aalt`, as the window then compiles it). When the
    feature code does not compile even so (Arial's, as RoboFont writes it),
    the Features window must say so. A font like that, or one with none of the
    features, is given a feature of the stage's own (`ss01`: a letter by its
    accented form), and its own feature code back after.
13. **Spacing groups that follow a glyph**: the double quote like the single
    quote, and a letter's right side like another letter's (two whose classes
    differ). The preview must space and kern each exactly as its glyph with
    every glyph of the sample; after Apply the font must give it that glyph's
    sidebearings, kerning groups and kerning (the effective value of every
    pair with the sample's glyphs); Revert must put the font back exactly.
14. **Spacing groups that space symmetrically or leave their glyphs alone**,
    set up as a user sets them in the Spacing Groups window. **Symmetric
    glyphs** must select the symmetric glyphs (never an L, P, F, b or r); a
    group in **Space symmetrically** takes them, one in **Leave alone** takes
    L and r. The preview must give every symmetric glyph of the sample two
    equal sides and kern no glyph left alone, whose sides stay; Apply must
    write the symmetric glyphs' sides equal to the unit and leave the
    left-alone glyphs' sides, groups and kerning as they were; Revert must put
    the font back.
15. **Monospaced**: switched on, the master is read again, every glyph keeps
    its advance, and nothing is kerned; switched off, it is read as before.
16. **Spacing groups** (`--groups`):
    1. It sets up the groups in the Spacing Groups window the way a user
       does. It uses the grid with real mouse events (click, Shift-click,
       Command-click, a dragged rectangle), **All**, **None**, **Invert** and
       the name filter. It picks the "Latin · Uppercase" section from the
       list, then uses **New Group**, the name field and the **Freeze** mode.
       Next it picks "Figures" and sets Looseness +0.4 and 50 % force with the
       sliders. Then it presses **Glyphs in no group**, takes a glyph out of
       its group and puts it back. Each step is checked, and so is what the
       engine receives. Finally it presses **By Category** (the glyphs in no
       group go into groups of their kind at the main settings, the painted
       groups kept) and deletes those groups again: 21 steps in all.
    2. It opens the Spacing Groups and Pairs windows and runs the whole font.
    3. It checks the result: the Looseness fitted to the capitals, frozen
       glyphs at their own sidebearings, and no entries between frozen glyphs.
    4. It measures the font as it is in the Pairs window and saves
       `pairs.png`.
    5. It applies, and checks that the frozen glyphs, their groups and the
       kerning between them did not change. It measures again: the Pairs
       window must read the font again first, and then find it within 8 units
       of the model on average. It saves `groups.png`.
    6. It reverts, and checks that the font is as before.
17. **The report.** It saves `window.png` and `selftest.json`, closes the
    window and the font without saving, and quits the instance.

Throughout, a 60 Hz heartbeat timer in the common run-loop modes measures how
long the main thread is busy at a time. The test's own work (captures,
read-backs) is taken out of the gaps, and its calls into the window (the menu
choice, start, Cancel, Apply, Revert, close) are timed one by one. The
stages in which the window works by itself must each stay under 500 ms
(`selfTestMaxStall`): the preview, the sliders, the second menu choice, the
cancelled and whole-font runs, Apply, Revert, and the harness, punctuation,
connected-script, OpenType, symmetric and left-alone, and spacing-groups
stages. Opening and closing the window, opening the groups windows and
compiling the font's features are timed but not judged. The window stays on
screen for the whole test, so drawing it counts in the stalls and
`window.png` is a screen capture. Each stage's longest gap notes what the
window was doing; `window_ticks_ms` has the window's longest tick per kind of
work, and `gc` Python's collections (a full one over the app's shared
interpreter is a stall of its own, outside the window). RoboFont's test also
keeps, for every gap over 250 ms, the Python stacks the main thread was in
(`long_gaps`), and writes each step to `progress.log` as it goes, so a test
that hangs still says where.

The report, `selftest.json`, holds `ok`, the `steps` with their times,
`max_stall_ms`, `stalls`, `states`, `window_ticks_ms`, `gc`, the `summary`
that `build.sh` prints, `errors` and `warnings` (RoboFont's adds
`long_gaps`). The images of the stages that ran sit next to it: `window.png`,
`harness.png`, `harness-letters.png`, `features.png`, `connected.png`,
`pairs.png` and `groups.png`.

### Results

**After the review of both plugins (30 November 2026, evening).**
**PASSED** in Glyphs 3.5.1 (build 3536) on Arial with `--groups`; in
Glyphs 4.2 (build 4206) on Arial with `--groups` and on Trattatello with
`--features`; and in RoboFont 4.6 (build 2602231550) on Arial with
`--groups` and on Trattatello with `--features`, all with the universal
engine library. The warnings were the known ones: Glyphs 4.2 draws no
outline for 6 of Trattatello's glyphs, which are left as they are;
**Symmetric glyphs** finds no H in Trattatello, so the stage puts H, O, o and
n into a symmetric group by hand; and RoboFont's own alerts on opening Arial
(more than 2,000 glyphs, then *A problem occurred when trying to open this
UFO*), which the test instance dismisses. The results below, from earlier
that day, are the detailed ones.

**Tabular glyphs, the symmetric and left-alone groups and Monospaced
(30 November 2026).** **PASSED** in Glyphs 4.2 (builds 4205 and 4206) and
Glyphs 3.5.1:

- **Arial** with `--groups`, in both: the ten tabular default figures as they
  were after the whole-font Apply, never kerned; **Symmetric glyphs** finds
  465 glyphs (H, O, o, V, v, X, x, A…, never L, P, F, b or r), and the
  sample's get equal sides in the preview and, after Apply, in the font; L and
  r left alone, with their sides, groups and kerning as they were; Revert
  exact; **Monospaced**: 2,674 advances kept, nothing kerned (i +138/+138, W
  +25/+23).
- **Trattatello** with `--features`, in Glyphs 4: a calligraphic face, so
  **Symmetric glyphs** finds 4 glyphs and none of the letters A–Z or a–z;
  H, O, o and n, put into a symmetric group by hand, get equal sides;
  **Monospaced**: 1,499 advances kept, nothing kerned.

The Glyphs window test (then `tools/kk3_ui_smoke_test.py`): 145 passed, 0
failed; the engine's tests (`cargo test --release`): 68 passed.

**The RoboFont extension, caught up (30 November 2026).** The extension
caught up with the Glyphs plugin: tabular glyphs, Space symmetrically and
Leave alone, Monospaced, Non-exporting glyphs, OpenType features in the
sample text, the word space set to a width. **PASSED** in RoboFont 4.6
(build 2602231550), on 13 threads. Advances, widths and the **Monospaced**
sidebearings below are in Arial's own units:

- **Arial** with `--groups`, in 57 s. The preview after 1.9 s (2,795 spacing
  glyphs in RoboFont's import, outlines read in 403 ms); a whole-font run
  cancelled at 32 % stopped in 1 ms; the whole font in 6.0 s (29,927
  entries, 238,909 before the budget). Apply 1.30 s: 0 read-back mismatches,
  1,433 of 1,433 composites moved as drawn. Revert 1.59 s: the kerning, the
  groups, the sidebearings and every outline coordinate of the 2,795 glyphs
  exactly as before. The ten tabular default figures were left as they were
  and never kerned. The punctuation space followed the period (569 → 463),
  the figure space kept its 1139, and the word space followed the n
  (569 → 572, the n 1139 → 1146). Punctuation by convention moved 139 sides
  (+ by +34 and +36, ¿ by +7 and +47; T. −72 → −58, V. −77 → −63);
  Handwriting kerned 97 pairs with a capital first deeper (L Y −76 → −142).
  The word space set to a width: 455 units showed as 455 in Kinetikern3's
  pane, and 30 % of the n as 344; Apply set the space 569 → 455, and Revert
  put back 569. **Symmetric glyphs** found 464 glyphs (H, O, o, V, v, X, x,
  A…), and the sample's got equal sides in the preview and, after Apply, in
  the font; L and r, left alone, kept their sides, groups and kerning.
  **Monospaced**: 2,795 glyphs balanced in their advances, no advance
  changed, nothing kerned (i +138/+138, W +25/+23). The Spacing Groups
  window, driven like a user: 21 of 21 steps; the Looseness fitted to the
  frozen capitals −0.17, no frozen glyph moved; the Pairs window measured
  2,813,967 pairs in 0.1 s, and after Apply a mean difference of 0.2.
  Longest main-thread stall: 110 ms (the preview; limit 500 ms). Arial's
  feature code, as RoboFont writes it from the font's GSUB and GPOS, does
  not compile, not even without `mark`, `mkmk` and `kern` (an unknown
  mark-to-ligature lookup, then a substitution defined twice): the Features
  window says so, and the stage gives the font its own `ss01`, brings it in
  with **Compile Again**, and checks the sample against HarfBuzz with it.
- **Trattatello**, in 107 s. 1,580 spacing glyphs; the whole font in 65.9 s
  (26,103 entries); Apply 1.45 s, 0 mismatches, 401 of 401 composites moved
  as drawn; Revert exact; its ten `.tnum` figures left as they were. Its
  feature code, as RoboFont writes it, compiles only without `aalt`, `cpsp`
  and `kern`: the window compiles it so, and says so. `smcp`, `onum`,
  `tnum`, `case`, `frac`, `numr`, `dnom`, `sups`, `sinf`, `zero`, `liga`,
  `dlig`, `salt`, `swsh` and `titl` each set the sample as HarfBuzz sets it
  with that feature alone, and with 13 of them on together the preview
  spaces the 35 glyphs they substitute; the window compiled the features in
  137 ms. A calligraphic face: **Symmetric glyphs** found 4 glyphs, none of
  them a letter A–Z or a–z (`bar`, `periodcentered` and the click letters
  `clickdental` and `clicklateral`), so the stage put H, O, o and n into the
  symmetric group by hand, and they got equal sides. **Monospaced**: 1,580
  glyphs balanced, nothing kerned. Longest main-thread stall: 92 ms (the
  designer harness).

**The Glyphs 4 port (22 November 2026, 13 threads).** **PASSED** in Glyphs
4.2 (4205) and in Glyphs 3.5.1 (3536):

| Font | Glyphs 4.2 | Glyphs 3.5.1 |
|---|---|---|
| Arial | 2,674 spacing glyphs; whole font 2.9 s, 29,942 entries; Apply 0 mismatches; Revert exact; Arabic init, medi, fina as an Edit tab sets them; longest stall 151 ms | 2,674; 2.9 s, 29,938 entries; Apply 0 mismatches; Revert exact; the same; 91 ms |
| Trattatello, `--features` | 1,505 spacing glyphs (6 that Glyphs 4 draws no outline for left alone); smcp, onum, tnum, case, frac, numr, dnom, sups, sinf, zero, liga, dlig, swsh, titl each as an Edit tab sets them (liga under latn); with them on, the preview spaces the 35 glyphs they substitute; longest stall 176 ms | 1,502; the same features, the same 35 glyphs; 76 ms |

The word space set to a width (in both, on Arial): 455 units shows as 455 in
Kinetikern3's pane, 30 % of the n (1145.5) as 344; Apply sets the space
569 → 455 and Revert puts back 569. Compiling the features takes 34–49 ms
for Trattatello and 0.8–0.9 s for Arial. The Glyphs window test: 146 passed,
0 failed.

Why Glyphs 4 reads some fonts differently from Glyphs 3 (Arial: 29,942
entries against 29,938; Trattatello: 1,505 spacing glyphs against 1,502) is
in [glyphs4/README.md](../glyphs4/README.md).

## Earlier reports

Results of October 2026, kept as they were reported. Much has changed since:
see [What's new](changelog.md).

### Glyphs 3.5.1, October 2026

All on the Apple M1.

**6 October: Arial, final build.** The self-test in a temporary Glyphs 3.5.1
on Arial (2,674 spacing glyphs in Glyphs' import). A 60 Hz heartbeat
measures how long the main thread is busy at a time. **PASSED** in 33.2 s.

| Step | Measured |
|---|---|
| Preview ready | 4.9 s after opening: outlines read in 1,125 ms of main-thread time, Phase 1 2.6 s |
| Cancel at Phase 2, 30 % | stopped in 2.5 ms; the preview result was kept |
| Whole-font run | 17.4 s on 7 threads: 1,951 kerned glyphs, 2,336,295 pairs in scope, 29,988 entries (332,560 before the budget) |
| Apply | 2.42 s in slices: 29,988 kerning entries, 3,398 group sides, 4,002 sidebearings. 0 read-back mismatches; all 2,674 glyphs' ink sidebearings match the result. |
| Revert | 2.07 s in slices: kerning (908 entries), groups and sidebearings of all 2,674 glyphs exactly as before |
| Longest main-thread stall while the window works | 67.6 ms during Apply: one full Python garbage collection (60.3 ms) over the roughly 354,000 objects in Glyphs' shared interpreter. Other stages: preview 38.1, whole-font run 18.5, Revert 33.6 ms. |
| Not judged | Opening the window 341 ms (building the vanilla window); closing 114 ms |

**8 and 9 October: spacing groups and the designer harness.** `--groups`
**PASSED** on Lato and on Arial on 8 October 2026, before **By Category**
(19 steps), and on Arial again on 9 October (15:45) with it (21 steps). On
8 October Lato was run last, on the final plugin of that day (one label of
the harness window was reworded after it).

| Font | Groups window, driven like a user | Frozen / spaced | Whole-font run | Frozen glyphs and kerning between them after Apply | Pairs measured | Longest main-thread stall |
|---|---|---|---|---|---|---|
| Lato (245 glyphs), 8 October | 19 of 19 steps | 68 capitals / 10 figures | 0.4 s, Looseness fitted −0.00 | unchanged | 52,789 pairs in 0.9 s; after Apply, mean difference 1.0 | 120 ms (the harness stage) |
| Arial (2,674 glyphs), 8 October | 19 of 19 steps | 354 capitals / 26 figures | 14.0 s, Looseness fitted −0.17 | unchanged | 2,336,295 pairs in 19.8 s, off the main thread; after Apply, mean difference 0.1 | 228 ms |
| Arial, 9 October | 21 of 21 steps (By Category included) | 354 capitals / 26 figures | 15.1 s, Looseness fitted −0.17 | unchanged | 2,336,295 pairs in 19.3 s, off the main thread; after Apply, mean difference 0.1 | 291 ms (the spacing-groups stage) |

The designer harness stage. Lato ran last, with the second table (416 pairs,
the Display and Handwriting conventions); Arial ran with the first (294
pairs):

| Font | Corrected | Preview against the plan | Display conventions | Apply | Revert, then off |
|---|---|---|---|---|---|
| Lato | 128 glyph sides (stem 97), 416 pairs | every side and every listed pair exact | 554 pairs; every side exact (period −6/−3, hyphen −7/−4, question +14/+8) | 47 shifted glyphs written as previewed (E +2/+14, F +2/+9, A −11/−10) | font as before; every glyph back to the model |
| Arial | 680 glyph sides (stem 95; accented letters and keyed sides follow), 294 pairs | every side and every listed pair exact | (not in that build) | 51 shifted glyphs written as previewed (E +2/+15) | font as before; every glyph back to the model |

The Designer Harness window opened in about 120 ms on both. With the second
table its list leads with F/ +55, E) +47, L) +46, h) +46 in running text, and
with AA, YA, Yq, Fz among letters (`lato-harness.png`,
`lato-harness-letters.png`).

**8 October, evening: the third table and connected scripts.** Lato with
`--groups` and the third table, learned on the GF Latin Kernel: **PASSED**.
The harness corrected 149 glyph sides and 1,925 pairs, every one as planned
(the window leads with L• +77, L° +67, T• +67, L% +66); the Display
conventions 2,506 pairs; Apply wrote the 48 shifted glyphs as previewed and
Revert put the font back; the spacing-groups stage passed all 19 steps; the
longest main-thread stall was 124 ms (`lato-summary-kernel.txt`,
`lato-selftest-kernel.json`, `lato-kernel-harness.png`). Great Vibes (OFL,
1,839 spacing glyphs) with `--connected`: **PASSED**. Its connected-script
stage tested the 8 October join mode (the body spacing that is now **Space
joined letters**) and judged overlaps by boxes, not ink; the Keep joins
stage of 9 October supersedes it. 1,615 of 1,630 letters joined, found in
63 ms; 1,368 join pairs in the sample, none kerned, 761 overlapping as drawn;
a period after a joining letter kept at least 20 units of white between the
inks (Y); Apply as previewed, Revert exact, off restores the spacing without
joins exactly. The harness stage corrected 607 sides and 2,005 pairs exactly
as planned. The whole-font Apply read back 0 mismatches and Revert put all
1,839 glyphs back exactly, after a fix this font prompted: its half-unit
sides (curve extremes on half units, as Great Vibes' caron puts ccaron's
right side at −144.5) read a unit off in Glyphs, which rounds them half away
from zero, so Apply's read-back and Revert now work on the ink
(`greatvibes-connected-summary.txt`, `greatvibes-connected.png`).

The 8 October reports are kept in the repository's history at commit
`a19f573`:
[notes/verification-2026-10-08](https://github.com/bghryct/kinetikern2/tree/a19f5736ab725c62b8a3f63ad4b1769cdb6234a7/notes/verification-2026-10-08).
They hold Lato with its window, groups and pairs images, and Arial as text,
so that its outlines are not published.

**9 and 10 October: connected scripts with Keep joins.**

- **Great Vibes** (the 15:41 build, 9 October): **PASSED**. 56,355 of 56,355
  joins kept, 3,147 kept sides, the Looseness matched to them −0.54; the
  1,444 sample pairs of two kept sides kept the master's kerning; a period
  after a joining letter keeps its distance (closest: A, +12 between the
  inks); all 999 joins between the sample's letters still touch after
  Apply; Revert exact; Space joined letters breaks 26,531.
- **Pacifico** (the 16:25 build, 9 October): **PASSED**. 44,642 of 44,642
  joins kept, 2,199 kept sides, the Looseness matched +0.21; the 1,406 sample
  pairs of two kept sides kept the master's kerning; all 1,170 joins still
  touch after Apply; Revert exact; Space joined letters breaks 5,436.
- **10 October**, with composites that Glyphs aligns in part following their
  base, the Looseness slider as an offset from the kept joins' own, and the
  self-test's composite and slider checks: **PASSED** on Pacifico (44,642 of
  44,642 joins kept), Ephesis (8,815 of 8,815), Ruthie (5,320 of 5,320) and
  Great Vibes (56,355 of 56,355). After Apply every join between the sample's
  letters still touched and every composite had moved as one piece; Revert
  was exact. With Keep joins on, moving the Looseness slider changed the
  spacing of everything that does not join.

**9 October, later: spacing zones from the base letters, italics measured
along their angle, By Category.** With these changes of that day, Arial and
Playfair Display Italic **PASSED** (the Looseness fitted to Playfair's
capitals: −6.00, the limit, measured upright; −0.06 along the angle).

### RoboFont 4.4, October 2026

On the Apple M1, where RoboFont 4.4, an Intel app, ran under Rosetta.

**9 October.** Inside RoboFont (`./build.sh --verify FONT --groups`, with the
extension's own `build.sh` of the time; today
`./build.sh --verify robofont FONT --groups`), on a copy of Owners XXWide
Medium (a UFO of 419 glyphs with 76 kerning groups and 850 pairs): **PASSED**
in 34 s. **Extensions ▸ Kinetikern3…** opened the window (and brought the
same window back when chosen again); the preview in 1.9 s; a whole-font run
cancelled at 35 % stopped in 3 ms; the whole font in 2.7 s (30,000 entries),
applied in 2.1 s: read back 200 kerning entries and every group and
sidebearing, 0 mismatches; Revert (2.8 s) put back the kerning (850 pairs),
the groups and every outline coordinate of all 419 glyphs exactly. The
designer harness moved every side and pair exactly as planned (text faces and
Display conventions), applied and reverted exactly. The Spacing Groups
window, driven like a user, 19 of 19 steps; 126 frozen capitals and the
kerning between them untouched; the Pairs window measured 145,161 pairs.
Longest main-thread stall while Apply worked: 169 ms, Revert 267 ms (limit
500 ms).

On a copy of Great Vibes (`--connected`; 1,973 glyphs, 1,161 of them
composites, TrueType curves), at 15:49: **PASSED**. The whole font in 33.3 s
on 7 threads; Apply 2.36 s (36,495 kerning entries, 0 mismatches), Revert
2.51 s, every outline coordinate of the 1,838 spacing glyphs exactly as
before; the designer harness exact. The connected-script stage, with Keep
joins: 1,613 of 1,625 letters join; 56,207 of 56,207 joins kept, 3,140 kept
sides, the Looseness matched to them −0.55; the 1,444 sample pairs of two
kept sides keep the font's kerning; a period after a joining letter keeps its
distance (closest: A, +12 between the inks); after Apply all 999 joins
between the sample's letters still touch, read back from the font; Revert
exact; Space joined letters breaks 27,147. Longest main-thread stall: 228 ms
(Revert).

Later the same day (`--groups`): Owners again **PASSED**, its Spacing Groups
stage now with By Category (21 of 21 steps); a copy of Freight Micro Light
Italic (a UFO at −12°, measured along its angle) **PASSED**, its Spacing
Groups stage run before By Category was added (19 of 19 steps): Apply and
Revert exact, no frozen glyph moved, the Looseness fitted to its frozen
italic capitals −0.24 (−0.38 measured upright).

The headless tests (then `RobofontPlugin/tests/test_headless.py`), Apply, read-back and
exact Revert with and without the designer harness on: the synthetic test
font; the UFOs of Owners XXWide Medium, Friendship Upright, MirandaHand,
Superpolenta Book Extended (UFO 2) and Amsterdam; Lato and Great Vibes
(TrueType, their GPOS kerning as UFO groups and pairs). A UFO whose glyphs
have neither code points nor names that say what they are (a scan's
`cluster006.alt04`) has nothing to space: the window says so. In the evening
the suite **PASSED** on its synthetic fonts, connected scripts included:
`test_keep_joins` (676 of 676 joins through Apply, read back by ink contact;
the join pair c d kept at −6; Revert exact), `test_joins_window` (a
consistent joiner, a partly connected hand, a decorated design),
`test_decorated` (an underline drawn edge to edge: the detector finds
nothing, the decoration test finds it, all 37 glyphs keep both sides, 1,248
of 1,248 touching pairs kept) and `test_flush_joins` (26 of 26 letters join
by touching, 676 of 676 joins kept), with `test_by_category`,
`test_conflict` and, with glyphsLib, `test_glyphs_categories` (5,320 of 5,323
categories as Glyphs has them).

**10 October.** The Looseness slider became an offset from the Looseness
fitted to kept joins or frozen glyphs, as it was meant to be (it used to be
ignored there). The self-test also moved each slider and checked that every
composite moved as one piece after Apply. Both **PASSED**:

- **Ephesis** (`--connected`): every slider move answered by a new preview,
  the Looseness moving the rest of the font from the joins; 343 of 343
  composites moved as drawn; Revert exact to every outline coordinate; 8,806
  of 8,806 joins kept.
- **Arial**: the whole font in 36.6 s; Apply 4.96 s, 1,433 of 1,433
  composites moved as drawn; Revert 6.66 s, every outline coordinate of 2,795
  glyphs exactly as before; longest main-thread stall 449 ms (the designer
  harness; limit 500 ms).

The headless suite **PASSED**. Run alone, opening Arial.ttf took RoboFont over
two minutes under Rosetta, so a busy machine could push the test past
`build.sh`'s ten minutes.

**11 October: punctuation by convention, the Conventions menu and Pass 2's
pair classes**, with the self-test's new punctuation stage. On Arial:
**PASSED**.

- Punctuation off and on again: every letter and every letter pair stays as
  it was, and each mark's sides move exactly as their convention says. Each
  mark is kerned with its own share: T. −72 → −58, V. −77 → −63, while n.
  and o, stay unkerned.
- Handwriting picked in the main window: 97 pairs with a capital first
  kerned deeper (L Y −76 → −142, T d −75 → −135), every lowercase pair and
  every letter's sidebearings exactly as they were. Automatic follows text
  faces on Arial.
- The designer harness tested with Punctuation on: every side and pair
  exactly as planned, the Display conventions against the preview at Display
  without the harness. Then the whole font in 28.4 s, Apply 5.41 s, Revert
  7.71 s exact. The longest main-thread stall was 346 ms (limit 500 ms).

The run found two faults in the extension, both fixed that day: its build did
not copy `kk3_punctuation.json` into the extension, so the switch would have
said *rebuild the extension*; and its `kk3_bridge` lacked the conventions'
engine flags, so Handwriting changed nothing. (Today both plugins take both
from `source/common`.) The startup has since begun dismissing alerts before
the test opens its font: RoboFont's own *Opening Large Fonts* alert (more
than 2,000 glyphs) had held an earlier run for its ten minutes. The test
reports each dismissed alert: Mechanic's update check, that one, and
RoboFont's note that followed it.

**11 October, later: every punctuation mark and the symbols that sit with
figures** (97 marks known by their characters, from the table), figures by
convention with their own switch, and case forms that take their base mark's
sides. On Arial: **PASSED**, with the same numbers as in Glyphs: 137
punctuation and symbol sides moved exactly as their conventions say (+ by
+34 and +36, ¿ by +7 and +47, « by +9 and +11); Arial's default figures are
tabular and kept their widths with Figures on and off (since 30 November,
tabular glyphs are left alone entirely: see
[Tabular glyphs](spacing-groups.md#tabular-glyphs)); the Punctuation,
Figures and Conventions controls get a click; longest main-thread stall
313 ms (limit 500 ms). The headless suite **PASSED**.

**11 October, night: Apply keeps the punctuation and figure spaces in step.**
On Arial: **PASSED**. Its punctuation space followed the period (569 → 463)
and went back to 569 on Revert. Its figure space kept 1139: Arial's figures
are tabular. On Alice (OFL, proportional figures): **PASSED**. The
punctuation space followed the period (222 → 226) and the figure space the
zero (585 → 552), with the same numbers as in Glyphs, and Revert put back
every outline coordinate. The headless suite **PASSED**, on Arial too.

**11 October, late night: superscripts, subscripts and ordinals under the
Figures switch.** On Arial: **PASSED**. Its ¹ ² ³ share one width and kept
it; the ordinals moved as their conventions say (ª −18/−17, º −22/−20). On
Alice: **PASSED**, with 30 figure sides moved as their conventions say, ¹ ² ³
and the ordinals included. The headless suite **PASSED**.

**12 October: old-style figures, precomposed fractions and the slash in a
fraction.** On Arial: **PASSED**, with ½ ¼ ¾ ⅛ and the ordinals moved as
their conventions say (22 figure sides). On Libre Caslon Text (OFL; its
`.oldstyle`, `.numerator` and `.denominator` forms): **PASSED**, with 99
figure sides and 123 punctuation sides moved as their conventions say, the
fraction slash among them as a slash in a fraction. The headless suite
**PASSED**.

**12 October, later: numerators and denominators under the Figures switch.**
On Libre Caslon Text (`.numerator`, `.denominator`): **PASSED**, with 138
figure sides moved as their conventions say, its numerators and denominators
among them. The headless suite **PASSED**.

**12 October: the Small caps switch.** On Barlow (OFL; its small caps,
accented ones included, and numerators built as components of its
denominators): **PASSED**. 164 small cap sides moved as their conventions
say, every other glyph stayed, and a side that follows another glyph (an
aligned component) moved with it. On Arial and Libre Caslon Text:
**PASSED**. The headless suite **PASSED**.

### The crash investigation

In October 2026 a temporary Glyphs 3 crashed in some self-test runs. The
investigation found two causes, both outside the plugin: a PyObjC 10.2
bug that can crash Glyphs when a font closes (fixed in PyObjC 11.0), and
another plugin's outdated loader, which frees its own module. The
investigation is
[docs/notes/crash-investigation.md](notes/crash-investigation.md); its
scripts are kept in the repository's history, at commit `a19f573`:
[notes/crash-scripts](https://github.com/bghryct/kinetikern2/tree/a19f5736ab725c62b8a3f63ad4b1769cdb6234a7/notes/crash-scripts).
`tools/kk3_crash_report.py` recognizes the one known cause outside
Kinetikern3, which `build.sh --verify` reports as a warning (see
[tools/README.md](../tools/README.md#kk3_crash_reportpy)).
