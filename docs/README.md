[Kinetikern3](../README.md) ▸ Documentation

# Documentation

The manual of Kinetikern3, page by page. Installing it and a quick start are
on the [front page](../README.md); start reading with [Using
Kinetikern3](guide.md).

## Pages

- [Using Kinetikern3](guide.md): opening the window, its controls and views, OpenType features in the sample, settings, the Pairs window, italics, what Apply writes, known limitations.
- [Tightness, spacing groups and special glyphs](spacing-groups.md): a Looseness for each category, spacing groups and their modes, symmetric and tabular glyphs, monospaced designs, non-exporting glyphs.
- [Conventions and the designer harness](conventions.md): punctuation and figures by convention, the word space, the Conventions menu and Pass 2's pair classes, the designer harness.
- [Connected scripts](connected-scripts.md): scripts whose letters join, Keep joins and Space joined letters, the join checker and the Joins window.
- [Architecture](architecture.md): the repository, the engine's jobs and phases, spacing zones, pair scope, classes and exceptions, the window solver, threshold and budget, the plugin modules, how `build.sh` assembles the plugins.
- [Verification](verification.md): the engine's unit tests, the equivalence gates against v1, the 73-font benchmark, speed, the windows outside the apps, the self-tests inside them.
- [What's new](changelog.md): the changes, newest first.

Each folder has a page of its own: [glyphs3](../glyphs3/README.md),
[glyphs4](../glyphs4/README.md) and [robofont](../robofont/README.md) for
each app's users (install, requirements, what differs in that app);
[source](../source/README.md), [engine](../engine/README.md) and
[tools](../tools/README.md) for developers.

## Design notes

[`notes/`](notes/) holds the design notes written while the features were
built, and the crash investigation of October 2026, each dated and kept as
it was written. They predate the rename of 14 October 2026, so they say
Kinetikern2 and `kk2_` where the plugins now say Kinetikern3 and `kk3_`. The
README sections they cite are now pages of `docs/`,
`tools/kk2_punctuation_learn.py` is `tools/kk3_punctuation_learn.py`, and
`tests/test_headless.py` is `tests/robofont_headless_test.py`.

- [connected-scripts.md](notes/connected-scripts.md), 8 October 2026: why connected scripts and leaning hands fall outside the model, the first join mode (letter bodies spaced, two joining sides not kerned) and measuring along the slant. Superseded the next day by join-checker.md: Keep joins became the default of **Connected script**, and the join mode described here is the **Space joined letters** option.
- [connected-scripts-deep-dive.md](notes/connected-scripts-deep-dive.md), 9 October 2026: "ugly combinatorial pairs", why a change to a joining side breaks joins in whole rows and columns of the pair table, measured on 85 joining scripts of Google Fonts, with the approaches weighed and a recommendation. The recommendation (a join checker first, Keep joins by default) was built the same day (join-checker.md); its "today's join mode" is now **Space joined letters**.
- [join-checker.md](notes/join-checker.md), 9 October 2026, updated to 13 October: the join checker by ink contact and Keep joins as built, how they were checked, and what was left for later. Still how the plugins find and keep joins; the user's account is [Connected scripts](connected-scripts.md).
- [punctuation-by-convention.md](notes/punctuation-by-convention.md), 11 October 2026, extended to 12 October: what designers do with each punctuation mark, the study behind **Punctuation**, the **Conventions** menu and Pass 2's pair classes, then the other marks, the symbols, figures, small caps, the forms that go with them and the blank spaces. Two of its statements were overtaken: Kinetikern3 has set the word space since 14 October ([The word space](conventions.md#the-word-space)), and since 30 November tabular glyphs have been left alone entirely, not only kept at their widths ([Tabular glyphs](spacing-groups.md#tabular-glyphs)).
- [crash-investigation.md](notes/crash-investigation.md), 6 to 13 October 2026, historical: two crashes of a temporary Glyphs 3 during the Kinetikern2 self-test, neither from the plugin's code. One, at a font close, is a bug of PyObjC 10.2 (fixed in PyObjC 11.0); the other, in Python's garbage collector, came from another plugin's outdated loader. `tools/kk3_crash_report.py` tells the known crash from others after a `build.sh --verify` run. The scripts it names under `notes/crash-scripts/` are no longer in the working tree: they are at [commit `a19f573`](https://github.com/bghryct/kinetikern2/tree/a19f5736ab725c62b8a3f63ad4b1769cdb6234a7/notes/crash-scripts).

## Historical material

Older material, kept in the repository's history: the verification reports
and the crash investigation's scripts as they were at commit `a19f573`
(22 November 2026), and Kinetikern2 at its tag.

- [The verification reports of 8 October 2026](https://github.com/bghryct/kinetikern2/tree/a19f5736ab725c62b8a3f63ad4b1769cdb6234a7/notes/verification-2026-10-08): the self-test reports of that day, in Glyphs 3.5.1 with the plugin then named Kinetikern2. Lato with its window, groups, pairs and harness images; Arial as text, so that its outlines are not published; Great Vibes with its connected-script stage. Their results are in [Earlier reports](verification.md#earlier-reports).
- [The crash investigation's scripts](https://github.com/bghryct/kinetikern2/tree/a19f5736ab725c62b8a3f63ad4b1769cdb6234a7/notes/crash-scripts), with the two crash reports it decoded; the investigation itself is [in `notes/`](notes/crash-investigation.md).
- [Kinetikern2](https://github.com/bghryct/kinetikern2/tree/kinetikern2-final), which this repository held until 3 November 2026: the tag `kinetikern2-final` is its last state.
