[Kinetikern3](../README.md) ▸ Conventions and the designer harness

# Conventions and the designer harness

Kinetikern3 spaces and kerns every glyph from its outline. Where the outlines
alone and designers part ways, conventions learned from well-spaced Google
Fonts families take over: for punctuation, for figures and what goes with
them, for small caps, and for how far Pass 2 lets a capital reach over its
neighbour. The word space has no outline to read, so Kinetikern3 keeps it in
step with the n, or sets it the way you choose. The designer harness then
corrects what is left, after the solve.

Lengths on this page are in units per 1000 em unless a font's own units are
named.

The controls are in the main window (see [Controls](guide.md#controls)):

- the switches **Punctuation**, **Figures** and **Small caps**, on by default;
- under them, the conventions menu, a pop-up that shows **Automatic** by
  default (the Designer Harness window has the same menu, labelled
  **Conventions**);
- **Designer harness**, off by default, with its strength and **Harness…**.

The word space is set in the Categories window (**Categories…**). RoboFont
has the same controls and the same tables; [robofont/README.md](../robofont/README.md)
says what differs there.

On this page:

- [Punctuation by convention](#punctuation-by-convention)
- [Figures by convention](#figures-by-convention), with superscripts,
  old-style figures, fractions and small caps
- [The word space](#the-word-space), with the punctuation and figure spaces
- [Conventions and Pass 2's pair classes](#conventions-and-pass-2s-pair-classes)
- [Designer harness](#designer-harness)

## Punctuation by convention

Kinetikern3 reads every glyph by its shape, and punctuation is where that
reading and designers part most. Measured against 1,594 Google Fonts
families, pairs with a punctuation mark sit about 1.7 times as far from
their designers as pairs of letters (sans serifs 1.9: 28.2 against 14.6;
handwriting 1.3). Two things account for most of it:

- **Each mark's sides.** Designers space a period, a hyphen, quotes or a
  parenthesis by conventions of their own, relative to the letters around
  them, that the shapes alone do not give.
- **Kerning, mark by mark.** Designers tuck a period or a comma well under a
  T, V, Y or r: about 0.7 of what the shapes suggest. They hardly kern a
  hyphen, a dash or a quote (about a third), and two marks side by side
  hardly at all.

**Punctuation** (on by default) does both, for every mark Latin text uses
and for the symbols that sit with figures. It is saved as `punctuation` in
the window's settings (see [Settings](guide.md#settings)).

### What the switch does

1. **Each side, in Pass 1.** Each side of a mark moves by
   `c + m·s/50 + r·ρ/50`. Here s is the side's own sidebearing as the model
   sets it, and ρ is the font's letter rhythm: the median sidebearing of its
   lowercase as the model sets it (of all its letters when it has no
   lowercase). This blends the model's reading of the mark with the font's
   own rhythm, in the proportion designers follow for that mark. c depends
   on the conventions (text faces, display, handwriting: the conventions
   menu); m and r are shared. The shift comes before the per-side rules, so
   metrics keys, auto-aligned composites, frozen glyphs and kept joins keep
   theirs.
2. **Kerning, in Pass 2.** Each side of a mark keeps its own share of the
   kerning its shape suggests, and a pair takes the product of its two
   facing sides' shares (a letter's is 1):

   | Mark | Left, right | Mark | Left, right |
   |---|---|---|---|
   | period | 0.70, 0.55 | hyphen | 0.35, 0.35 |
   | comma | 0.65, 0.55 | en, em dash | 0.30, 0.35 |
   | colon, semicolon | 0.60, 0.45; 0.55, 0.40 | quotes ‘ ’ “ ” | 0.30–0.40, 0.50 |
   | ellipsis | 0.60, 0.35 | ' " | 0.40, 0.40–0.45 |
   | parenleft, parenright | 0.65, 0.55; 0.50, 0.50 | degree, bullet, · | 0.05, 0.20–0.25 |

   Marks and symbols without a share of their own keep 0.3 on each side.
3. **Case forms.** A mark's case form (`parenleft.case`,
   `guillemetleft.case`) takes its base mark's sides. Designers raise it for
   capitals and do not space it again: in the 145–182 Google Fonts families
   whose `case` feature maps a mark (( ) [ ] { } - – — « » ‹ › ¡ ¿ @ · •),
   7 case forms in 10 have exactly the base mark's sidebearings, and most of
   the rest are a few units looser (median +2 on the left, +4 on the right).
   The median difference is 0.

With the switch off, punctuation and these symbols are spaced and kerned
from their shapes alone, like the letters, and the designer harness (learned
on top of these conventions) leaves them alone too.

A category's Looseness in the Categories window comes on top of a mark's
convention (see [Tightness by category](spacing-groups.md#tightness-by-category)).

### Which marks

- **The GF Latin Kernel's 36** (`. , : ; ! ? - ' " ( ) / & ’ % * @ [ \ ]`
  and `` ` { | } © ® ° · – — ‘ “ ” • … ™ ``), learned against the letters.
- **36 more** that Latin text uses: ¡ ¿ « » ‹ › ‚ „ ‛ ‟ § ¶ † ‡ ‰ ‱ ′ ″ ‴ ¦,
  the other hyphens and dashes (‐ ‑ ‒ ―), the leaders ․ and ‥, the
  hyphenation point ‧, ‣ ‼ ‽ ‾ ※ ⁂, the fraction slash ⁄, the modifier
  apostrophe ʼ of Ukrainian and Belarusian, and №.
- **15 symbols that sit with figures**: `# $ + < = > ^ ~ ¢ £ ¥ × ÷ € −`.
- **Two canonical twins**: the Greek question mark (U+037E) and the ano
  teleia (U+0387) take the semicolon's and the middle dot's conventions.
  Unicode makes them canonically the same characters as ; and ·.

A side that faces figures in text is learned against the figures: both
sides of the 15 symbols, of the primes ′ ″ ‴ (5′ 10″) and of the fraction
slash ⁄; the left side of ‰ and ‱ (after 5); the right side of № (before it).
Every other side is learned against the letters.

Each mark and symbol beyond the kernel gets its own conventions, those of
its twin (the mark with the same role and nearly the same shape: the hyphen
for ‑, the question mark for ‽), or none (the model's reading, kerned at
0.3), whichever leaves its pairs closest to the designers held out. Eight take
their twin's: ‐ (U+2010) the hyphen's (-), ‒ the en dash's, ‧ the middle
dot's, ‣ the bullet's, ‼ the exclamation mark's, ‽ the question mark's, ‱ the
per mille sign's and ⁂ the asterisk's. The non-breaking hyphen ‑ keeps its
own. The primes ′ ″ ‴, = ¥ − and the one-dot leader ․ take none: learning
did not bring them closer.

### Held out, mark by mark

The mean difference from the designers over each mark's pairs with the
letters or figures it faces, held out, with the switch off / with no
convention (kerned at 0.3) / with its own:

| Mark | Families | Off / none / its own | Mark | Families | Off / none / its own |
|---|---|---|---|---|---|
| ¿ | 1,153 | 40.9 / 36.5 / 23.3 | + | 1,189 | 59.3 / 48.1 / 26.1 |
| ¡ | 1,152 | 21.7 / 20.7 / 19.9 | < > | 1,189 | 50.8, 55.0 / 44.8, 46.0 / 27.7, 27.8 |
| « » | 1,154 | 24.7, 24.2 / 20.5, 20.6 / 19.1, 19.1 | × ÷ | 1,172 | 49.9, 44.8 / 45.6, 34.2 / 29.6, 26.2 |
| ‚ „ | 1,137 | 26.3, 24.9 / 26.4, 25.2 / 23.8, 22.0 | # | 1,188 | 34.9 / 31.0 / 24.3 |
| § ¶ | 1,142 | 25.2, 28.1 / 24.3, 25.7 / 22.8, 23.6 | $ | 1,187 | 31.8 / 30.6 / 23.0 |
| † ‡ | 820 | 43.4, 37.0 / 35.7, 34.0 / 29.1, 29.5 | ¢ £ € | 1,148–1,165 | 29.6–38.3 / 27.0–35.7 / 24.7–26.1 |
| ‰ | 818 | 24.9 / 21.3 / 19.3 | ⁄ | 851 | 87.3 / 92.2 / 84.8 |
| ― | 283 | 47.7 / 51.8 / 35.1 | ʼ | 427 | 44.2 / 42.6 / 40.5 |

### How the table is learned

The conventions live in `source/common/kk3_punctuation.json` (id
`2026-10-12-3d6a0b43`). `build.sh` copies it into every plugin, and Spacing
QA uses the same table. `tools/kk3_punctuation_learn.py` learns it from the
measurements of [Spacing QA](https://bghryct.github.io/KKQA/), a project of
its own. Its `punctuation-data` tool runs the bare model at each family's
best-fit Looseness and records every pair of the GF Latin Kernel's 88 scored
glyphs. Its options measure the rest, and the learner adds each to the
table:

- `punctuation-data --all-punctuation` reads every font with the marks
  beyond the kernel too (the learner's `--more-data`);
- `--small-forms` reads the superscripts, subscripts and ordinals (the
  learner's `--small-data`);
- `--feature-forms` reads what OpenType features reach (the learner's
  `--feature-data`).

`--small-data` and `--feature-data` add to a finished table, given with
`--base`, and leave every other entry as it was. What Spacing QA applies
keeps the id `2026-10-11-f9fe7de3` (the table's `qa_id`).

The learner uses the 1,191 families that Google Fonts' reviewers rate well
spaced (`/Quality/Spacing` ≥ 70). It fits the side shifts and the shares in
turn, in three rounds. Both are held out by family (five folds) and checked
on 30 macOS system fonts that it never saw. The kernel's 36 marks are
learned first and kept as they were (`kernel_id` `2026-10-11-9f6bcf92`).
The usage is at the top of the script; see also
[tools/README.md](../tools/README.md).

### How close it comes

Shape error for all pairs / pairs with punctuation / letter pairs / a period
or comma under T, V, W, Y, P, F, r, v, w or y, on the kernel's glyphs:

| Fonts | v1 | Pass 2's pair classes (text faces') | + Punctuation (held out) |
|---|---|---|---|
| Sans serif (693) | 22.95 / 28.23 / 14.52 / 30.8 | 22.96 / 28.23 / 14.56 / 30.8 | 18.15 / 20.13 / 14.20 / 30.5 |
| Serif (348) | 26.66 / 31.53 / 19.04 / 37.9 | 26.68 / 31.53 / 19.01 / 37.8 | 21.27 / 23.24 / 17.14 / 38.5 |
| Display (405) | 24.13 / 26.85 / 19.61 / 32.1 | 24.13 / 26.85 / 19.46 / 32.1 | 19.77 / 20.93 / 16.83 / 32.3 |
| Handwriting (148) | 33.91 / 36.68 / 29.94 / 43.6 | 33.79 / 36.68 / 28.56 / 43.5 | 29.93 / 31.58 / 25.49 / 43.1 |
| macOS system fonts (30, never used) | 32.21 / 35.76 / 23.53 / 54.0 | 32.27 / 35.76 / 23.48 / 54.0 | 24.80 / 28.36 / 20.68 / 53.1 |

The first version kerned every pair with punctuation at one share, 0.3. It
gave nearly the same totals. But it put a period or comma under an overhang
further from the designers than the switch off did: 39.1, 43.9 and 79.0
against 30.8, 37.8 and 54.0 for sans serifs, serifs and the system fonts. A
total over all pairs weighs `T.` as much as `]@`; the shares per mark fix
the pairs readers see. On Arial in the self-test, `T.` goes from −72 to −58
and `V.` from −77 to −63 (Arial's own: −111 and −92), while `n.`, `o,` and
`n)` stay unkerned; + gains 34 and 36 units on its sides, ¿ 7 and 47.

The study behind it, partner by partner and mark by mark, is in
[notes/punctuation-by-convention.md](notes/punctuation-by-convention.md).

## Figures by convention

From their shapes alone the model sets figures tighter than designers do.
Across the 1,151 Google Fonts families with proportional figures, the
designers' figures sit a median 6–26 units per side looser than the model's,
the right sides more than the left, the 1 most:

| Figure | Left, right | Figure | Left, right |
|---|---|---|---|
| 0 | +7.0, +12.0 | 5 | +11.7, +15.4 |
| 1 | +16.5, +25.5 | 6 | +8.2, +14.9 |
| 2 | +11.9, +18.0 | 7 | +15.6, +11.5 |
| 3 | +13.6, +14.9 | 8 | +8.6, +14.1 |
| 4 | +6.5, +15.1 | 9 | +9.2, +13.5 |

**Figures** (on by default) moves each side of each proportional figure the
same way as punctuation (`c + m·s/50 + r·ρ/50`). That means the default
figures, and the proportional lining forms under a suffix (`one.lf`,
`one.pnum`, `one.plf`) that a font has when its default figures are tabular
or old-style. The conventions are learned against the figures, in the
families with proportional figures (their reports say whether a family's
figures share one width). Figures keep no kerning share: they are kerned as
the model kerns them. Held out, over each figure's pairs with figures: the 1
from 37.5 to 26.8, the 2 from 29.1 to 22.0, the 3 from 28.1 to 21.5, the 7
from 29.5 to 24.4, the 0 from 24.5 to 21.1. On Tangerine in the self-test
the 1 gains 16 and 21 units, the 3 25 and 11.

Tabular figures are left as they are either way: the default figures when
they all share one width (at least five of them), and `.tf`, `.tosf` and
`.tnum` forms (also before another suffix, as in `one.tosf.ss01`). Their
sidebearings, advance and kerning groups stay, and they are never kerned
(see [Tabular glyphs](spacing-groups.md#tabular-glyphs)). A `.lf`, `.pnum`
or `.plf` set whose figures (at least five) share one width takes no
conventions, whatever its name, and is spaced and kerned as the model spaces
it: it is not a tabular glyph.

The **Figures** switch also covers what goes with figures, below. It is
saved as `figures` in the window's settings. Small caps have a switch of
their own, **Small caps**, saved as `smallCaps`.

### Superscripts, subscripts and ordinals

Superscripts, subscripts and ordinals go with the figures, so the
**Figures** switch covers them too. They were measured the same way, over
the same 1,625 families (`punctuation-data --small-forms`). That means the
superscript figures ⁰–⁹, the subscripts ₀–₉ and the ordinals ª º, and each
glyph's advance, so that a set sharing one width can be told apart.
Designers keep superscripts about 0.8 times their figure's sidebearings at
0.59 times its size, more openly than the model reads the small shapes. They
set the ordinals closer to the figure before them (1º, 2ª). Held out, over
each form's pairs:

| Form | Families | Model / with its conventions |
|---|---:|---|
| ¹ | 899 | 28.4 / 25.1 |
| ² ³ | 901 | 22.2, 22.7 / 21.6, 21.9 |
| ⁷ | 377 | 34.3 / 23.7 |
| the other superscripts | 376–624 | 18.4–23.5 / 18.2–23.1 |
| ₁ ₄ | 379, 385 | 31.4, 27.5 / 25.1, 24.4 |
| the other subscripts | 352–384 | 20.2–23.3 / 20.0–21.2 |
| ª º | 1,130, 1,127 | 25.1, 25.0 / 22.3, 22.1 |

₂ and ₉ take their superscripts' conventions, which leave them closer held
out. On the 30 macOS fonts never used for fitting, ¹ goes from 42.0 to 32.1
and ª º from 32.6 and 31.8 to 27.0 and 24.3. ² and ³ come out about a unit
further (25.3 to 26.5, 26.2 to 27.1). They keep the model's full kerning, as
figures do.

A figure's superscript or subscript form under a suffix (`one.sups` or
`one.superior`; `one.sinf`, `one.subs` or `one.inferior`) takes its encoded
form's conventions. A set of at least three superscripts or subscripts that
shares one width (Arial's ¹ ² ³: 682 font units each) is a tabular design:
it takes no conventions and is left as the model spaces it. The encoded
forms count as one set, and the forms under each suffix as another. The
table records these forms under `small_forms`. Spacing QA does not measure
them, so its reports keep their stamp (`qa_id`).

### Old-style figures, fractions and small caps

Old-style figures, fractions and small caps were measured the same way, over
the same families. Most fonts reach these glyphs only through OpenType
features, so `punctuation-data --feature-forms` shapes text with HarfBuzz the
way a reader gets it:

- `0123456789` with `onum` gives the old-style figures, paired with each
  other and with letters (in 1987, 10am);
- `a–z` with `smcp` gives the small caps, paired with each other and with
  capitals (Caps and Small Caps);
- `1⁄2` gives the numerator, slash and denominator, which HarfBuzz sets by
  itself around U+2044;
- ½ ¼ ¾ ⅓ ⅔ ⅛ ⅜ ⅝ ⅞ come by character, after a figure (1½).

Each pair is kerned as shaping kerns it. What came of it:

- **Old-style figures** (151 reference families with a separate set) take
  conventions of their own under the **Figures** switch. Designers space
  them more openly than the model, as they do lining figures. Held out, over
  their pairs with letters, the 1 comes from 26.7 to 23.2 units off, the 3
  from 22.6 to 20.1, the 5 from 21.9 to 19.3; the others gain up to a unit
  and a half. A `.osf`, `.onum` or `.oldstyle` form takes them. A set of at
  least five that shares one width takes no conventions and is left as the
  model spaces it; `.tosf` forms are tabular glyphs, left as they are.
- **Precomposed fractions** (905 families with ½) take conventions of their
  own under the **Figures** switch: ½ 29.6 → 24.9, ¼ 28.2 → 24.1,
  ⅓ 24.2 → 20.6, ⅛ 23.2 → 20.3. ¾ ⅔ ⅜ ⅝ ⅞ take their twins' (¼, ⅓ and ⅛).
- **The slash in a fraction.** Designers tuck the numerator and the
  denominator well under the slash: in 318 reference families the model's
  pairs there are 108.7 units off the designers on average. The slash's
  conventions learned beside full-size figures already bring that to 66.2.
  Its own conventions in a fraction (the table's `fraction.frac`: about −130
  to −140 units a side, with kerning shares of 0.45 and 0.5) bring it to
  52.8; on the macOS fonts 124.3 → 24.9. A master with numerators and
  denominators (at least five of each: `.numr` or `.numerator`, `.dnom` or
  `.denominator`) gives its U+2044 these, under the **Punctuation** switch.
  None of 120 fonts checked substitutes the slash itself in a fraction.
- **Numerators and denominators** take conventions of their own under the
  **Figures** switch. They are learned on the slash's: each side keeps what
  is left once the slash has its conventions. Over every pair of a fraction
  (numerator–numerator, numerator–slash, slash–denominator,
  denominator–denominator), held out, the model is 36.3 units off the
  designers, the slash's conventions bring that to 31.2, and the
  numerators' and denominators' to 25.0 (318 reference families; macOS
  fonts 42.1 → 21.2). `.numr` / `.numerator` and `.dnom` / `.denominator`
  forms take them. A set of at least five that shares one width takes no
  conventions and is left as the model spaces it.
- **Small caps** (128–131 reference families) take conventions of their own,
  under a switch of their own, **Small caps** (on by default). They were
  learned against the capitals they follow (Caps and Small Caps). The model
  is already about as close to their designers as it is to the lowercase
  (17–21 units held out), so the gain is small: about half a unit for most
  letters, and a 23.4 → 21.3 and x 20.4 → 18.7. j, s and u keep the model's
  spacing, because their own conventions did not bring them closer. `.sc`,
  `.smcp` and `.c2sc` forms take them, and accented small caps take their
  letter's (`aacute.sc` takes a's). Some designers put a capital and its
  small cap in one kerning class (Barlow's T and t.sc). That class's value
  then follows the small caps' conventions, which differ by style.

The table records these under `feature_forms` (id `2026-10-12-3d6a0b43`, its
`qa_id` unchanged).

To see these glyphs in the preview, switch their feature on in **OpenType
Features…** (see [OpenType features](guide.md#opentype-features)): the
preview spaces them by their conventions and kerns them with their
neighbours.

## The word space

The word space has no outline for Kinetikern3 to read, but it belongs to the
spacing: when the n's advance changes and the space stays, the words drift
apart or together. The **Word space** menu in the Categories window
(**Categories…**; see [Tightness by category](spacing-groups.md#tightness-by-category))
decides what happens to it:

- **As it is:** left alone, as Kinetikern2 left it.
- **In step with the n** (the default): the space keeps the share of the
  n's advance it has now. Arial's is 0.50; at Looseness 0 Kinetikern3 widens
  the n from 1139 to 1146 (Arial's own units, 2048 to the em), and Apply
  widens the space from 569 to 572.
- **As designers set it:** the share of the n's advance that designers of
  well-rated fonts of its kind give it (the conventions menu picks the
  kind): 0.42 for text faces, 0.41 for display faces, 0.54 for handwriting.
- **Set to a width:** the width you type in the field beside the menu (press
  Return), in **units** or in **% of the n**. In units the space gets
  exactly that width, in whole font units. In % of the n it gets that share
  of the n's advance as Kinetikern3 spaces the n (on Arial, 30 % of the n
  gives 344 units). Chosen before any width is set, it starts from the
  width the space has in the font. Switching the unit converts the width,
  so the space does not jump. The width goes up to 4 em in units, or 400 %
  of the n. The field and the unit menu show only with this choice.

**The no-break space too** (on by default): a blank no-break space as wide
as the word space gets its new width with it. Off, the space character alone
changes and the no-break space keeps its width. The checkbox is disabled
with **As it is**.

What follows from the setting:

- Kinetikern3's pane shows the new word space at once, without solving
  again.
- Apply sets it in whole units, from the n's advance as Apply leaves it, and
  the confirmation dialog names it; on Arial, *The word space keeps its
  share of the n's advance (0.50): 569 → about 572.* A blank no-break space
  as wide as the word space goes with it, unless **The no-break space too**
  is off: it is as wide in 96 % of 1,517 Google Fonts families, and in
  Arial they are one glyph. **Revert Last Apply** puts both back.
- The Categories window, and the status line after a whole-font run, say
  where the word space sits against what designers of its kind set for an n
  as wide as Kinetikern3 makes it, in the font's own units. On Arial: *word
  space 569 → 572 in step with the n: text faces' designers set about 482
  for an n this wide (most 447–518)*. Within the middle half of well-rated
  fonts the note says *as text faces' designers set it*; past the widest
  tenth it says *wider than 9 in 10 well-rated text faces*.
- Only a blank word space changes: no outline, or a one-point dummy
  contour. Every choice but **Set to a width** in **units** also needs an n
  to measure by. When the font has no blank word space, or no n where one is
  needed, the Categories window says *The font has no blank word space or no
  n to measure it by: the word space stays as it is.*
- A word space, or a no-break space, in a **Freeze** or **Leave alone**
  spacing group keeps its width.
- **As designers set it** and **Set to a width** count among the Categories
  window's adjustments, so the button reads, for example, **Categories (1)…**.

In the window's settings the word space is `wordSpace` (`keep`, `step`,
`convention` or `custom`), `wordSpaceValue`, `wordSpaceUnit` (`units` or
`n`) and `wordSpaceNbsp`.

### What the setting rests on

Google Fonts' human `/Quality/Wordspace` ratings (google/fonts
`tags/all/families.csv`, October 2026) against the word space as a share of
the n's advance, one upright style of each of 1,561 rated Latin families:

| Kind | Rated 80 or more: median (middle half) | Wider than 9 in 10 of those | Rated under 70: within / beyond |
|---|---|---|---|
| Text faces (729: sans serif and serif) | 0.421 (0.390–0.452) | above 0.513 | 5 % / 28 % |
| Display (277) | 0.409 (0.330–0.485) | above 0.569 | 12 % / 44 % |
| Handwriting (139) | 0.544 (0.483–0.609) | above 0.745 | 13 % / 56 % |

A word space that is too wide is what people mark down: past the widest
tenth of the well-rated ones, roughly four to six times as many families are
rated under 70. A narrower one is not rated lower. The font's own tightness
(its lowercase sidebearings against the n) adds little to the n's advance,
and the n's advance is as good a measure as the o's and a better one than
the em's or the H's.

### Kerning against the space

Kinetikern3 does not kern against the space. Of 1,643 Latin families, 19 %
do: open shapes on both sides of it (T, Y, V, W, A, L, P, F, v, w, y,
quotes; medians mostly −20 to −27, F −14). Display faces do it most (26 %),
then handwriting (22 %) and serifs (21 %), sans serifs least (13 %). In
display and handwriting faces the families that do are rated 8 points
higher for their word space, in text faces no higher; they are rated higher
for their spacing overall too.

### The punctuation and figure spaces

The punctuation space follows the period, the figure space the zero. Unicode
defines them as the width of a period and the width of a digit, and
designers keep them that way. Across 1,852 Google Fonts, the punctuation
space equals the period in 70 % of the 299 fonts that have one. The figure
space equals a tabular figure in 67 % of 208. In fonts whose figures are all
proportional it equals the zero in 42 %. (The no-break space equals the word
space in 96 %.) Kinetikern3 moves the period's sides and the proportional
figures' sides, but a space has no outline for it to read. So Apply keeps
the master's spaces in step:

- **The punctuation space** gets the period's new advance whenever it is
  blank and exactly as wide as the period.
- **The figure space** gets the zero's new advance whenever it is blank and
  exactly as wide as the zero, and no figure keeps its advance. With tabular
  figures (default figures that share one width, or `.tf`, `.tosf` or
  `.tnum` forms) it stands for them: they are left as they are, and it keeps
  its own width.

Blank means no outline at all, or only a one-point dummy contour, which
older TrueType fonts give their spaces; Arial's punctuation space has one.
Apply sets the spaces after the sidebearings and reads them back, and
**Revert Last Apply** puts them back. The confirmation dialog names each
space it sets. A space of another width is left as it is. No other space
changes; the word space and the no-break space follow the **Word space**
setting above.

## Conventions and Pass 2's pair classes

The conventions menu (**Automatic**, **Text faces**, **Display**,
**Handwriting**) sets these together:

- the conventions of punctuation, of figures and what goes with them, and of
  small caps: each side's c is learned for each kind of face;
- the designer harness's punctuation;
- how far Pass 2 lets a capital reach over its neighbour;
- the share **As designers set it** gives the word space, and what the word
  space's note compares it with.

**Automatic** (the default) follows handwriting for a connected script (its
letters join; a line drawn through every glyph does not count, see
[Connected scripts](connected-scripts.md#designs-whose-glyphs-touch-by-construction))
or a master whose stems lean without an italic angle (see
[Italics](guide.md#italics)), and text faces otherwise. The note under the
harness's strength names the conventions in use, for example *harness off ·
text faces' conventions*. When a switch is off it adds what the shapes set
alone, for example *text faces' conventions, figures as the shapes say*.
The Designer Harness window has the same menu, labelled **Conventions**. The
menu is saved as `conventions` (`auto`, `text`, `display` or `handwriting`)
in the window's settings.

Designers kern each kind of pair differently, and Pass 2 does too
(`pair_class` and `style_response` in
[`engine/src/engine.rs`](../engine/src/engine.rs)):

- **Lowercase pairs and a capital before a lowercase letter** go without
  v1's crevice floor, which kept a letter out of its neighbour's hollows.
  Across the library the floor put these pairs further from their
  designers. Pairs with punctuation, which it brings closer, keep it, and so
  do pairs of capitals and a lowercase letter before a capital. In
  Tangerine, v1 kerned fo +72, which pushed the o out from under the f's
  hook. Now it is −8: the gap is −156 against the designer's −196 (v1: −75).
- **A lowercase letter before a capital** keeps growing past 20 units at half
  the rate, instead of saturating.
- **Display** lets a capital reach further over the next lowercase letter
  (past 20 units at 0.85 of the drive) and over the next capital (fully);
  **Handwriting** fully for both. In Tangerine, Ha goes from −59 to −87 with
  handwriting's conventions (gap −67 against the designer's −125; the rest
  is Pass 1, which reads the H's right side within its cap-height zone).

Every other kind of pair keeps v1's response. Spacing QA uses the same
classes, with each family's Google Fonts category choosing its conventions.
**Capitals to lowercase** and **Lowercase to capitals** in the Categories
window act on the same two classes of capital–lowercase pairs (see
[Tightness by category](spacing-groups.md#tightness-by-category)).

The self-test checks this inside the apps: with **Handwriting**, pairs with
a capital first may only kern deeper, and some capital–lowercase pairs must,
while pairs with a lowercase letter first and every letter's sidebearings
stay exactly as they were; **Automatic** must follow handwriting for a font
that joins or leans without an italic angle, and text faces otherwise (see
[Inside the apps](verification.md#inside-the-apps)).

## Designer harness

Kinetikern3 spaces from the outlines alone. Measured against the text fonts
on Google Fonts that people rate well spaced, it does some things
consistently differently from their designers. **Designer harness** corrects
those, after the solve and by as much as the data say (strength 100 %) or
less. Without it the model is untouched.

Turn on **Designer harness** in the main window; it is off by default. The
slider and the field under it set the strength, 0–100 % (100 % by default).
The note under them says what it corrects for this master: the strength;
*Display punctuation* or *Handwriting punctuation* with those conventions,
or *letters only (Punctuation off)*; the stem it measured; the Looseness it
applies at; and how many glyph sides and pairs it corrects. The conventions
in use follow. In the window's settings it is `harness` and
`harnessStrength`.

### What the data say

Spacing QA has a report for every Google Fonts family: for every pair of the
88 scored glyphs of the GF Latin Kernel (letters, punctuation and the
symbols spaced by their shape), the designer's gap minus the bare model's at
the font's best-fit Looseness. The bare model has punctuation by convention
on, so the harness learns what is left on top of it. The reference fonts
are the sans serifs and serifs rated 70 or more on google/fonts' human
`/Quality/Spacing` scale (472 families), checked at Regular and the variable
ones also at 100–900 (1,685 observations). The median over them keeps the
model's habits and averages out any one designer's taste. In the table, +
means designers are looser; the values are at Regular and standard
Looseness (fourth table, `2026-10-11-48ce3c68`):

| Where | Correction | Notes |
|---|---|---|
| open sides of E, F, L, T | +15, +9, +5, +5 | E +31 at light weights, +22 when tight |
| diagonals of A, V, W, Y, K | −7 to −11 | more when loose |
| hyphen, dashes, quotes | +5 to +9 | what the conventions leave |
| the bar | −22 to −26 | |
| 473 pairs, beyond their two sides | | mostly quotes with a period, comma or A (−29 to −36), `//` −40 |

On the families it was not learned from (half held out at a time) it brings
the model 8 % closer to the designers (mean gap difference 20.3 → 18.6), and
leaves no punctuation pair 10 units or more tighter than its designers
(548 → 0; looser 527 → 17). The bare model it starts from is already closer
than the third table's (`2026-10-08-1b31cb2d`, 24.9 → 20.3 without the
conventions): the conventions now do most of what that table did for
punctuation.

### How it is applied

The harness is worked out in `source/common/kk3_harness.py` and applied by
the engine:

- Each side of the 88 scored glyphs (A–Z, a–z and the kernel's 36
  punctuation marks) gets `a + b·L + c·w + d·L·w`. L is the Looseness: the
  slider plus any fitted Looseness (frozen glyphs, kept joins, or the
  lowercase's fit under **Keep the font's fit**). w is the weight:
  `ln(stem / 85)`, where the stem is the ink width of `I` (else `l`) at half
  its height, per 1000 em. Both are clamped to the range the data cover
  (L from −0.61 to +1.22, the stem from 22 to about 222).
- A side that follows another glyph (a metrics key, an auto-aligned
  composite) gets that glyph's shift. Accented letters take their base
  letter's; `.case` punctuation takes its base mark's.
- Pair corrections go to the exact glyphs, as glyph–glyph kerning over
  whatever class kerning the pair has. They are fitted after the side
  corrections, on what those leave of each pair, where the median is 8 units
  or more and 60 % of the observations agree on its sign. (The first table
  fitted them before the sides with 70 % agreement. A pair the sides move a
  lot then kept no correction when designers disagree on kerning it: a
  period before v or w, which the sides tighten, came out 20–27 units
  tight.)
- Frozen glyphs keep their sidebearings, and two frozen glyphs their
  kerning; so do the sides and pairs that Keep joins keeps (see
  [Keep joins](connected-scripts.md#keep-joins)), and the sides of a glyph
  that keeps its advance. A glyph in a **Space symmetrically** group gets
  the mean of its two side corrections on both sides, and a glyph in a
  **Follow** group takes its glyph's sides and kerning again after the
  harness (see [Spacing groups](spacing-groups.md#spacing-groups)).
- Other scripts, figures and the symbols outside the 88 scored glyphs are
  left as the model spaces them (figures and symbols have conventions of
  their own). With **Punctuation** off the harness leaves the punctuation
  alone, sides and pairs: it is learned on top of the conventions.
- The engine applies all of it after the budget (`run::Harness`, passed with
  `kk3_solve_start3` and `kk3_solve_start4`), so the preview, the
  whole-font run, Apply and the Pairs window see the same thing. Its entries
  come on top of **Max pairs** (see
  [Threshold and budget](architecture.md#threshold-and-budget)).

### Display and handwriting conventions

Display and handwriting faces space their punctuation more openly than text
faces. The conventions menu (in the main window and the Designer Harness
window) picks whose punctuation to follow. **Display** and **Handwriting**
add, on top of the text faces' corrections, what the designers of that
category do with punctuation alone, learned from the display and
handwriting families rated 70 or more (227 and 172). Their letters keep the
text faces' corrections.

### Does it help?

The table was learned on half of the families and checked on the other half
(mean distance between Kinetikern3 and the designers):

| Pairs | Without → with the harness | Closer |
|---|---|---|
| All | 20.3 → 18.6 | 8 % |
| With punctuation | 22.4 → 21.0 | 6 % |
| Letters | 16.4 → 14.0 | 14 % |
| Tight fonts (Looseness below −0.2) | 22.7 → 20.4 | 10 % |
| Light weights (stem under 50) | 24.1 → 21.6 | 11 % |
| Light weights, E and F before a letter | 37.7 → 22.2 | 41 % |
| Punctuation pairs ≥ 10 units tighter / looser than the designers | 548 / 527 → 0 / 17 | |
| Display: punctuation pairs ≥ 10 tighter / looser (on top of the text table) | 328 / 238 → 11 / 4 | |
| Handwriting: the same | 1,255 / 1,460 → 126 / 343 | |

What is left is mostly each designer's own taste, which no correction common
to all fonts can know.

### The Designer Harness window

**Harness…** opens the Designer Harness window. It lists the 80 pairs the
harness changes most at the current settings and conventions, among the
glyphs it corrects that Kinetikern3 kerns. Pick which pairs:

- **In running text** (the default): no lowercase letter before a capital,
  no two punctuation marks;
- **Letters**: two letters;
- **Punctuation**: a letter and a punctuation mark;
- **All pairs**.

For each pair the list shows the change (**Change**: how much wider, +, or
tighter, −, the harness makes it) and its parts: the first glyph's right
side (**1st, right**), the second glyph's left side (**2nd, left**) and a
pair correction (**Pair**). The selected pair is drawn three ways: *In the
font*, as *Kinetikern3* sets it, and *With the harness*, with both gaps
under the drawing. Double-click a pair, or click **Open in Edit Tab**, to see
it alone, between H's and between o's (RoboFont: **Open in Space Center**).

**Use the designer harness**, **Strength** and **Conventions** in this
window are the main window's. While the harness is off, the list shows what
it would do. The window follows the sliders live, and while it is open the
preview also kerns its pairs. It follows the font when the master is read
again, keeps the selected pair, and shows a message instead of a blank pane
if a drawing fails.

### Learning the harness again

The table ships in each plugin: `build.sh` copies it from
`source/common/kk3_harness.json`, so the plugins need nothing else. Learning
it again takes the reports of a Spacing QA library scan (Spacing QA is a
project of its own; the script expects it built next to this repository, in
`../SpacingQA`). Run `tools/kk3_harness_data.sh`, which checks the reference
variable families at their other weights (about 1,200 checks; 10 minutes on
6 M1 cores), and then `tools/kk3_harness_learn.py`, which writes the table.
The commands are at the top of `tools/kk3_harness_data.sh`. Then run
`./build.sh --no-engine` to put the new table into the plugins (see
[tools/README.md](../tools/README.md)).
