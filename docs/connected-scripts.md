[Kinetikern3](../README.md) ▸ Connected scripts

# Connected scripts

Kinetikern3 never lets two glyphs' ink overlap. Connected scripts are drawn
to overlap where the letters join, and a join fixes where the next letter
sits: the exit stroke of one letter has to meet the entry stroke of the
next, within a window of a median 22 units per 1000 em on Google Fonts'
scripts. A sidebearing serves every partner of its side, so a change to a
joining side moves all its joins, and two moved sides add up on their pair:
spacing the letters by their bodies broke a median 11 % of a script's joins,
in whole rows and columns of the pair table (see the
[deep dive](notes/connected-scripts-deep-dive.md)). **Connected script**
therefore keeps the joins by default.

Lengths on this page are in units per 1000 em.

The controls are in the main window (see [Controls](guide.md#controls)):

- **Connected script**, on by default. It finds the joins in the master's own
  spacing and kerning. A font whose letters do not join is spaced as usual,
  so the setting can stay on.
- The menu beside it: **Keep joins** (the default) or **Space joined
  letters**.
- **Joins…**, which opens the Joins window.

Turning **Connected script** on or off, or choosing the other mode, looks
for the joins again and runs Phase 1 again; the preview follows. In the
window's settings they are `connected` and `joinMode` (`keep` or `space`;
see [Settings](guide.md#settings)). For a connected script, **Automatic** in
the conventions menu follows handwriting's conventions (see
[Conventions and Pass 2's pair classes](conventions.md#conventions-and-pass-2s-pair-classes)).

## Is the font connected?

Kinetikern3 tries these rules in turn, on the master as it is spaced and
kerned:

1. **Letters that overlap.** At least half its lowercase a–z overlap at
   least half of their a–z partners at some height. The test needs at least
   10 of the a–z.
2. **Letters that touch.** Failing that, and unless the glyphs touch by
   construction (below), at least half the a–z touch at least half of the
   a–z set after them: strokes that meet flush, without overlapping, join
   too.
3. **A hand that joins only in part.** Failing both, at least 1 in 6 of the
   a–z pairs join above the baseline zone (0.15 of the x-height, measured as
   the top of the x's ink), and at least 1 in 5 of the pairs of two stem
   letters (a d h i l m n u before b h i j k l m n p r u: n n, m i, u n …),
   which print and display faces never join. On Google Fonts this rule adds
   26 scripts whose exit strokes reach some partners but not others
   (Ephesis, Beau Rivage, Ruthie …). Display faces whose letters touch
   elsewhere (Metal Mania: 0.15 of its stem pairs) and print hands whose a
   and d flick into the next letter (0.12 of all pairs) stay unjoined.

Text faces are never connected, nor are scripts and casual hands whose
strokes reach past the advance but stop short of the next letter. A design
whose glyphs touch by construction is a case of its own (see
[Designs whose glyphs touch by construction](#designs-whose-glyphs-touch-by-construction)).

A note says what was found. It shows in the status line, in the tooltip of
the **Joins…** button and at the top of the Joins window:

- *… of … letters join* (the overlap rule);
- *… of … lowercase letters join, touching without overlapping*;
- *joins in part: … of … lowercase pairs and … of … pairs of two stem
  letters (n n, m i, u n …), which print faces never join, join above the
  baseline*;
- *its glyphs touch by construction (a line, a grid or an effect through
  every glyph): every side that touches is kept*;
- *no joins: its letters do not join as a script's do*. The **Joins…** button
  then reads **No joins**.

## Which sides join

Every side with a join band joins: the heights where it overlaps most of its
a–z partners, or where it reaches past its advance (on the right) or before
its origin (on the left). So does every side that touches an a–z letter in
the master as spaced and kerned (see [The join checker](#the-join-checker));
a side that joins without a band of its own gets one from the heights where
it touches. Every letter is measured against the basic a–z, so accented and
alternate letters count like their bases.

## Keep joins

**Keep joins** is the default. Every joining side keeps its sidebearing, and
every pair of two joining sides keeps the master's kerning, exactly: a
glyph–glyph exception where class kerning, the threshold or **Max pairs**
would give it another value, an exception of 0 included. Every join stays as
drawn.

- **Sides kept together.** A glyph whose advance is kept (a glyph with a
  width metrics key) keeps both sides when either is kept, since the two add
  up to its advance. A side that follows another glyph's (an aligned
  composite, a metrics key) is kept together with it: when the tail of an
  accent touches the next letter (Kolker Brush's Eogonek), its base keeps
  that side too, so the composite stays on its base. Tabular glyphs are left
  as they are anyway (see [Tabular glyphs](spacing-groups.md#tabular-glyphs)).
- **The rest of the font.** Kinetikern3 spaces and kerns everything else —
  punctuation, figures, capitals that do not join, a letter next to a period
  (it keeps clear of the exit stroke) — at the tightness of the kept
  lowercase letters. The Looseness is fitted to them: the note under the
  Looseness slider says *0 = the kept joins' Looseness* and gives the fitted
  value, and the slider moves the rest of the font from there. With **Keep
  the font's fit** on (in the Categories window), the fits of each category
  take its place.
- **The designer harness** leaves the kept sides and pairs alone, and the
  sides of any glyph that keeps its advance (see
  [Designer harness](conventions.md#designer-harness)).
- **The budget.** The kept pairs' entries come on top of **Max pairs**, as
  the harness's do; the status line counts them apart (see
  [Threshold and budget](architecture.md#threshold-and-budget)).

What Kinetikern3 would have done to the kept sides is shown as drawing
advice in the Joins window (see [Drawing advice](#drawing-advice)).

## Space joined letters

**Space joined letters** spaces each joining side's body, the side without
its join band, in Pass 1, so the join stroke overhangs like the hook of a j.
A pair whose facing sides both join gets no kerning, and two joining letters
overlap. Joins whose strokes stop meeting break; the **Joins…** button and
the Joins window count them. This is the join mode of 8 October 2026 (see
[the first design notes](notes/connected-scripts.md)).

## Designs whose glyphs touch by construction

A line, a grid, a background or an effect through every glyph (underline,
charted and guide-line fonts) makes every glyph touch its neighbours,
figures included, while a script's figures stand apart from its letters.
When at least 60 % of the sides of the default figures 0–9 touch at least
half the a–z as the master sets them (with at least 5 of the figures and 13
of the a–z present), every side that touches an a–z letter is kept, letter
or not, so the line stays whole.

The test runs inside the join checker of a connected font, and also when the
overlap rule finds no joins (an underline drawn exactly from edge to edge),
before the touching rule. The join note then says *its glyphs touch by
construction (a line, a grid or an effect through every glyph): every side
that touches is kept*, and the Joins window says *the line does not meet*
where it breaks. Such a design does not count as a connected script for
**Automatic** conventions.

## The join checker

The join checker finds joins by ink contact, not boxes. It keeps each
glyph's ink on scanlines one unit per 1000 em apart, so the offsets at which
two glyphs touch, and the room a join has to close and to open, are read
off in one pass (`engine/src/contact.rs`). Against exact outline geometry on
118 Google Fonts scripts it agrees on 99.8 % of joins. Ink on neighbouring
scanlines touches too, so strokes that meet flush along a horizontal cut
join; within one unit either way counts as touching.

It measures the ink of every glyph with an outline, in Phase 1, and finds
the pairs of a letter and a basic a–z letter, either way round, that touch
as the master sets them (in a design whose glyphs touch by construction, of
any glyph and an a–z letter). The checker, Keep joins and the decoration
test are in `engine/src/checker.rs`; the overlap rule and the join bands in
`engine/src/joins.rs`.

## The Joins window

**Joins…** opens the Joins window (`source/common/kk3_joins_window.py`, the
same file in Glyphs and RoboFont). The button's title gives the checker's
count, of the basic a–z joins when the font has them: *650 joins kept…*, or
*121 joins break…*.

At the top, a summary: how many a–z pairs join as drawn, with the join note,
and how many are broken, nearly touching, fragile or crossing; for a partly
connected hand, how many of its non-joins are listed as style; then what the
preview or the whole-font result does to the joins between letters (kept,
broken, and any a–z pairs it makes cross). Under it, three views:
**Findings (as drawn)**, **Under the preview** and **Drawing advice**. Each
lists rows with **Pair / side**, **Finding**, **Value** and **Note**.
**Refresh** checks again. With **Connected script** off, or for a font whose
letters do not join, the window says so instead.

### Findings (as drawn)

The basic a–z pairs as the master sets them (as drawn, without features),
judged as Spacing QA judges them:

- **Broken.** A side joins when it joins at least half its a–z partners. Two
  joining sides that do not meet make a broken join (*broken: the strokes do
  not meet*, with how far apart they are) when their strokes stay 3 units
  apart or more along the shortest line between them. For a stroke that ends
  above or below its partner, that line is shorter than the gap along the
  text. Closer, along that line or along the text, they *nearly touch: a
  hairline gap*.
- **Partly connected hands.** That rule holds in a script where fewer than 1
  in 20 pairs of two joining sides fail to meet. In a partly connected hand
  (1 in 20 or more) only a pair whose sides both join at least 75 % of their
  partners is broken. Its other non-joins are listed as *not joined: partly
  connected*, with the note *style, not flagged*.
- **What would join it.** A broken join shows the kerning that would join it
  (*kern … joins it*, a change that leaves 5 units of room to open where the
  contact allows), or why kerning does not: *the kern that joins it
  makes the strokes cross: a longer stroke or an alternate*, *too far for
  kerning: a longer stroke or an alternate* (more than 100 units), or *no
  small kern joins it*.
- **Fragile and crossing joins.** Then fragile joins (*fragile: little room to
  open*: less than 5 units of room to open) and crossing strokes (*the
  strokes cross (enclosed white)*: white that neither letter has alone, or a
  counter changed by more than 1 %).

In a design whose glyphs touch by construction, a broken join reads *the
line does not meet*.

### Under the preview

What the result shown (the preview, or the whole-font result) does to every
join between a letter and an a–z letter. Keep joins breaks none, and the
view says *Nothing breaks.* With Space joined letters it lists the sides
that break the most (*breaks … joins*, with how far the side moved) and the
a–z pairs that break, with the change of their offset.

### Drawing advice

With Keep joins: for each kept side, the sidebearing Kinetikern3 would give
its body, relative to the font's own body rhythm (the median kept a–z side).
The summary says how much closer together or further apart the model would
set the bodies overall. Sides within 5 units of the rhythm are not listed.

- Negative: *the body sits further out*. It sits further from its neighbour
  than the other letters' bodies do: shorten the exit or entry stroke that
  reaches out, and the advance follows.
- Positive: *the body sits closer in*: lengthen the stroke.

This is advice, not edits: Kinetikern3 changes no outline.

### Proofs

Select rows and click **Open Proof**, or double-click a row, for an Edit tab
of the pairs in context, n + pair + n, a line per row (up to 24 rows at a
time). A side's row sets the side against every a–z letter. In RoboFont the
proof opens in a Space Center (see [robofont/README.md](../robofont/README.md)).

## When the joins are found

The joins are found on the main thread when the setting is turned on or the
master is read, a step per timer tick, with *Looking for joins…* on the
progress bar. The master's kerning is read in slices of 8 ms, and each of
the four tests (the overlap rule, the decoration test, the touching rule
and the test for a hand that joins in part, each tried only when the one
before finds nothing) runs on a tick of its own. Even a big font that does
not join (Lato 2.015: 62,000 kerning pairs, every test run) never held
Glyphs for more than about 75 ms at once; in one go it was 0.6 s. Phase 1
then measures every glyph with an outline for the checker.

## Spacing QA

[Spacing QA](https://bghryct.github.io/KKQA/) uses the same detector,
checker and decoration test, with two differences:

- It sets every a–z pair inside a word (n + pair + n, the default
  features), so it also sees joins made by contextual alternates and
  connector glyphs (TypeTogether's Playwrite), which the plugins cannot. It
  applies the touching rule and the test for a hand that joins in part to
  those shaped pairs.
- It skips a design whose glyphs touch by construction
  (`spacing/decorated`).

It keeps the joins the same way.

## Limits

These are also listed under [Known limitations](guide.md#known-limitations).

- **Connected scripts need some spacing first.** The joins are learned from
  the master's own spacing and kerning. A script whose letters do not yet
  meet where they join (a font just drawn, all sidebearings at their
  defaults) has none to find, and is spaced as usual. Space at least half
  the lowercase a–z so that each joins most of its partners, then read the
  master again (**↻**). A script that declares an italic angle is measured
  along it; one that declares none is measured along the slant its stems
  show where Spacing QA's rule says so, else as drawn (see
  [Italics](guide.md#italics)).
- **Scripts that join through contextual alternates.** The plugins find
  joins between the glyphs as drawn, without features: a script whose
  letters join only through calt alternates and connector glyphs
  (TypeTogether's Playwrite) is not seen as connected here. Spacing QA,
  which sets the pairs inside words with their features, sees and keeps
  those joins.
- **Joins stay manual.** Keep joins keeps the joins as drawn and says where
  the bodies sit (drawing advice). Redrawing a join stroke, choosing
  alternates and writing the calt that picks them stay with the designer.
- **Other joining scripts.** Connected script is about scripts whose
  lowercase a–z join. Right-to-left scripts, and joining scripts such as
  Devanagari, Bengali, Gurmukhi and Mongolian, keep their sidebearings and
  are not kerned at all.

## Tests

- **Engine unit tests** (`cargo test --release` in `engine/`) cover the
  detector, the contact geometry against brute force, Keep joins (every join
  and the font's kerning through a 10-unit threshold, a period clear of the
  exit stroke, the Looseness fitted to the kept sides), Space joined
  letters' break counts, letters that join by touching, hands that join in
  part, the decoration test, and a kerning fix flagged when it would make
  the strokes cross (see [Engine unit tests](verification.md#engine-unit-tests)).
- **The in-app self-test** has a connected-script stage:
  `./build.sh --verify APP FONT --connected`, where FONT is a connected
  script, such as Great Vibes from Google Fonts. It checks with Keep joins
  that no join breaks, that the kept sides and pairs keep the master's
  sidebearings and kerning, and that every join between the sample's letters
  still touches after Apply; it reverts, and counts what Space joined
  letters breaks (see [Inside the apps](verification.md#inside-the-apps)).
- **The RoboFont headless tests** (`tests/robofont_headless_test.py`) include
  `test_keep_joins`, `test_joins_window`, `test_decorated`,
  `test_flush_joins` and `test_partly_joins` (see
  [The windows outside the apps](verification.md#the-windows-outside-the-apps)).

## Design notes

Dated notes, kept as they were written. They predate the rename, so they
say Kinetikern2 and name the engine's functions `kk2_…`; where they differ
from this page, this page describes the plugins as they are.

- [notes/connected-scripts.md](notes/connected-scripts.md) (8 October 2026):
  the first join mode, the bodies spaced and two joining sides not kerned,
  now **Space joined letters**; the slant.
- [notes/connected-scripts-deep-dive.md](notes/connected-scripts-deep-dive.md)
  (9 October 2026): what makes ugly combinatorial pairs in connected
  scripts, measured on Google Fonts, and the approaches weighed.
- [notes/join-checker.md](notes/join-checker.md) (9 October 2026): the join
  checker and Keep joins as built, and how they were checked.
