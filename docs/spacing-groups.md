[Kinetikern3](../README.md) ▸ Tightness, spacing groups and special glyphs

# Tightness, spacing groups and special glyphs

Kinetikern3 spaces every glyph with one Looseness unless you say otherwise.
This page covers how to say otherwise: a Looseness for each category of
glyph, and spacing groups that you paint. It also covers the glyphs
Kinetikern3 treats in a way of their own: symmetric glyphs, tabular glyphs,
monospaced designs and non-exporting glyphs.

The windows and controls are the same in Glyphs and RoboFont. A UFO is one
master, so in RoboFont read "font" where this page says "master"; where
RoboFont differs otherwise, this page says so, and
[robofont/README.md](../robofont/README.md) has the details. The main
window's controls are described in [Using Kinetikern3](guide.md#controls).

Lengths on this page are in units per 1000 em unless a font's own units are
named.

On this page:

- [Tightness by category](#tightness-by-category)
- [Spacing groups](#spacing-groups)
- [Symmetric glyphs](#symmetric-glyphs)
- [Tabular glyphs](#tabular-glyphs)
- [Monospaced designs](#monospaced-designs)
- [Non-exporting glyphs](#non-exporting-glyphs)

## Tightness by category

**Categories…** in the main window opens *Tightness by Category*, a window
for the spacing of each kind of glyph. The window keeps no settings of its
own: they are saved with the main window's settings and copied with them
(see [Settings](guide.md#settings)). The main window's button counts the
adjustments in use, for example *Categories (2)…*: each category that is not
at 0, **Keep the font's fit**, **Stay close to the font's spacing** above 0,
a word space **As designers set it** or **Set to a width**, and each of
capitals to lowercase and lowercase to capitals that is not at 0.

- **A Looseness for each category,** on top of the main one: capitals,
  lowercase, small caps, letters without case, figures, quotes, brackets,
  dashes, other punctuation, symbols, and marks and other glyphs. The window
  has a row for each category the font has glyphs in, and each row says how
  many. Each offset runs from −1.5 (tight, to the left) to +1.5 (loose),
  slider or field. Quotes a little looser than the letters, say: Quotes at
  +0.5. A glyph in a spacing group adds its group's offset (frozen glyphs
  keep their spacing), and a glyph spaced by convention (punctuation,
  figures, small caps) gets its offset after its convention. **0** puts a
  category back, **All categories to 0** all of them.

  A glyph's category follows its section in the Spacing Groups window:
  letters by case (capitals, lowercase, small caps, also by a `.sc`, `.smcp`
  or `.c2sc` name, and letters without case for the rest), every kind of
  figure, quotes (names with `quote` or `guil`, so the guillemets too),
  dashes (`dash`, `hyphen`), brackets (`paren`, `bracket`, `brace`), other
  punctuation, and symbols.
- **Capitals to lowercase,** and **Lowercase to capitals:** how tight a
  capital sits to a lowercase letter (Ha, To, Wo), and a lowercase letter to
  a capital (aH, oT), on top of everything above. Each is a Looseness on the
  main slider's scale, −1.5 to +1.5: the gap of every such pair moves by as
  much as that Looseness moves the letters' own gaps. It works through their
  kerning, so a capital's own sidebearings, the capitals among themselves and
  the lowercase among itself stay as they are, and the collision floors still
  hold (T and o get no closer than they may). At −0.6 on Arial, 1,599 of the
  1,600 capital–lowercase pairs of the Glyphs window test's sample come out
  tighter and no other pair moves. With kerning off it shows nothing: it is
  kerning. Each row has its own **0**; **All categories to 0** leaves these
  two as they are.
- **Keep the font's fit.** The engine fits capitals, lowercase, small caps
  and letters without case each to the tightness of the font's own spacing:
  the Looseness at which Kinetikern3's sidebearings for them average the
  font's. Everything else follows the lowercase. The main Looseness and the
  offsets then move from there: at 0, each kind of letter is as tight as the
  font has it, and Kinetikern3 evens out the spacing and kerns within that.
  The note under the check box gives the fitted values; on Arial capitals
  −0.17, lowercase −0.22.
- **Stay close to the font's spacing,** 0–100 %: every free side goes that
  far back to its sidebearing in the font, before Kinetikern3 kerns. At
  100 % the font keeps its spacing and is only kerned.
- **Word space:** the word space has no outline, but it belongs to the
  spacing. The menu sets it **As it is**, **In step with the n** (the
  default), **As designers set it** or **Set to a width** (a width you type,
  in **units** or in **% of the n**), and **The no-break space too** says
  whether a blank no-break space as wide follows it. The note under it says
  where the word space sits. See [The word space](conventions.md#the-word-space).

## Spacing groups

**Spacing Groups…** opens a picker that paints glyphs into colour-coded
groups. Each group has a **Mode** that says what happens to its glyphs.
Glyphs in no group follow the main window's settings. Every change previews
at once.

### Modes

- **Space.** The group's glyphs are spaced with a Looseness offset from the
  main slider (−1 to +1) and kerned with a kerning force (0–300 % of the main
  intensity). Figures can be looser, Cyrillic a touch tighter, fractions
  kerned more gently, all in one run.
- **Space symmetrically.** As **Space**, and each glyph gets two equal
  sidebearings: once the engine has its sides, both take their mean, so its
  advance stays what the spacing gives it and its ink sits centred. Kerning
  is worked out from the equal sides, and the designer harness's two
  corrections of the glyph are averaged too. Use it for A, H, O, o, v, x and
  the other glyphs a designer spaces the same on both sides;
  [Symmetric glyphs](#symmetric-glyphs) finds them. A side driven by a
  metrics key or an aligned component keeps it, and an accented letter that
  follows its base (Aacute and A) is symmetric with it.
- **Freeze.** The group's glyphs keep their sidebearings and groups, and the
  kerning *between* frozen glyphs stays exactly as it is. Only the rest of
  the font is spaced and kerned, including against the frozen glyphs. Use it
  to space only the new characters of a finished font.
- **Leave alone.** Frozen, and never kerned either: its glyphs keep their
  sidebearings and groups, get no kerning with any glyph and no kerning
  group, and the kerning they have stays (**Replace existing kerning** leaves
  it). They count toward **Match the frozen spacing** as frozen glyphs do.
  The status line counts them: *N glyphs left alone (spacing groups)*.
- **Follow a glyph.** The group's glyphs are spaced and kerned like a glyph
  you name, for example the double quotes like the single quote, the curly
  ones like their single quotes, or p, b and þ with their right side like o.
  - **Left side like** and **Right side like:** type a glyph name, or select
    a glyph in the grid and click **Selected**. A side left empty is the
    glyph's own. Naming the left side fills in the right side too, while that
    is empty or names the same glyph.
  - **Spacing** and **Kerning**, two check boxes, both on by default.
    **Spacing**: each side takes that glyph's sidebearing. **Kerning**: each
    side kerns as that glyph's does. The engine puts it into that glyph's
    kerning class, where it gets no exceptions of its own (it has that
    glyph's), and Apply moves it into that glyph's kerning group, out of a
    group of its own if it had one (the dialog counts them). Switch one off
    to follow the other alone; with both off, the group's glyphs are their
    own.

  A side with a metrics key or an aligned component keeps it, and so its
  spacing; its kerning still follows. A chain (a glyph that follows one that
  follows another) ends at the last glyph; glyphs that follow each other
  follow nothing. A note under the fields says what follows, or why nothing
  does (no glyph of that name in the font, say). In the grid, a glyph that
  follows another shows =, and a glyph that others follow a ring.

### The Spacing Groups window

The window, *Spacing Groups* followed by the font's name, has three parts:

- **Sections.** Lists the glyphs Kinetikern3 spaces (the master's letters,
  figures, punctuation and symbols) by script and case (*Latin · Uppercase*,
  *Cyrillic · Lowercase*…), then figures (tabular, old-style, fractions,
  superiors and inferiors), punctuation (quotes, dashes, brackets) and
  symbols (currency, math), with how many glyphs each has and how many are
  grouped. Click a section to select its glyphs, or Command-click to
  combine sections. Under the list: **All**, **None**, **Invert**, **Glyphs in
  no group**, **Symmetric glyphs** (see [Symmetric glyphs](#symmetric-glyphs))
  and a name filter (*Filter by glyph name*).
- **Grid.** Each of those glyphs as a tile, like the app's font view,
  tinted with its group's colour. Frozen glyphs (**Freeze** and **Leave
  alone**) are drawn in their group's colour and carry a snowflake.
  Select with a click, Shift-click for a range, Command-click to toggle, or
  drag a rectangle; Command-A selects every glyph shown. Double-click a glyph
  to choose its group. Press Delete to put the selected glyphs back to the
  main settings. **Tile size** sets the size of the tiles.
- **Groups.** A row for the main settings (*Main settings (no group)*), then
  a row per group with its colour, its number of glyphs and what it does
  (*frozen*, *Looseness +0.40, force 50%*, *like quotesingle*…). Click a row to
  edit that group; double-click it to select its glyphs.
  1. Click **New Group**. The selected glyphs go into it at once.
  2. Name it (**Name**), pick a colour, choose its **Mode** and set its
     sliders: **Looseness (offset from the main slider)** and **Kerning force
     (percent of the main intensity)**, or the **Follow a glyph** fields and
     check boxes.
  3. Select more glyphs and click **Put Selected Glyphs into “…”** (the
     button names the group) to add them. **Take Selected Glyphs out of Their
     Groups** frees the selection; with the main settings row chosen, the
     first button reads **Use the Main Settings for Selected Glyphs**.
     **Delete Group** removes the group and puts its glyphs back to the main
     settings.

  Keep picking until every part of the font has the values you want.

  **By Category** does the picking for the usual cases. The glyphs in no
  group yet go into **Figures**, **Punctuation**, **Symbols** and one group
  for the letters of each script but Latin (**Cyrillic**, **Greek**…), so each
  kind has a Looseness and kerning force of its own. New groups start at the
  main settings (nothing changes until a slider moves); a group of one of
  those names that is there already is used, its settings kept; glyphs
  already in a group stay where they are. Latin letters keep the main
  sliders.

The summary at the bottom lists each group with its glyphs and what it does,
and the Looseness fitted to the frozen glyphs.

### Match the frozen spacing

**Match the frozen spacing** (on by default) first fits the Looseness to the
frozen glyphs' own sidebearings, so new glyphs come out as tight or loose as
the spacing already in the font. The main slider is then an offset from that
fit, and the window shows the fitted value (the main window's Looseness label
too: *0 = the frozen glyphs' Looseness*).

### Where the groups are kept

The groups belong to the font, not to the window's settings: Copy Settings
and Save Settings leave them out. They are saved in the font as they change,
so they come back with it:

- Glyphs: `font.userData["com.mirkovelimirovic.Kinetikern3.spacingGroups"]`,
  saved with the .glyphs file;
- RoboFont: the font's lib, under the same key, saved with the UFO.

A font with Kinetikern2's groups (`com.mirkovelimirovic.Kinetikern2.spacingGroups`)
and none of Kinetikern3's starts from those. Kinetikern3 never changes
Kinetikern2's: when you delete every group of such a font, it keeps an empty
record of its own, so that Kinetikern2's groups do not come back.

### How the engine handles groups

- **Pass 1:** each glyph's rest gap is shifted by its group's Looseness
  offset, half on each side. Frozen glyphs are fixed at their current
  sidebearings. A symmetric group's glyphs take the mean of their two sides
  after the offsets, the conventions and **Stay close to the font's
  spacing**; metrics keys, aligned components and frozen glyphs keep their
  own sides after that.
- **Pass 2:** a pair's force is the coupling times the mean of the two
  glyphs' forces. Classes never mix frozen and free glyphs, and pairs between
  two frozen glyphs or classes are not kerned. Glyphs left alone are kept out
  of every solve's kerning. A side that follows a glyph's kerning joins that
  glyph's class (see [Classes and exceptions](architecture.md#classes-and-exceptions)).
- **Apply:** frozen glyphs keep their sidebearings and groups, and existing
  kerning between frozen keys is kept even with **Replace existing kerning**
  on. A free glyph that shared a kerning group with frozen glyphs leaves it
  for a group of its own. The dialog says how many glyphs that affects (see
  [What Apply writes](guide.md#what-apply-writes)).

## Symmetric glyphs

**Symmetric glyphs**, under the sections list of the Spacing Groups window,
selects the glyphs whose left and right profiles mirror each other: what the
eye sees of the glyph from either side is the same (A, H, O, o, v, x…; a
serif A with a thin and a thick diagonal too, when its outer edges match).
These are the glyphs a designer spaces the same on both sides.

1. Choose where to look. Select glyphs first (a section such as *Latin ·
   Uppercase*, say) to find their symmetric glyphs alone; with nothing
   selected, it looks at every glyph the grid shows.
2. Click **Symmetric glyphs**. The selection becomes the symmetric glyphs,
   and the line under the grid counts them and names a few.
3. Check the selection in the grid: take out what you want spaced freely, add
   what you want symmetric anyway.
4. Put them into a group that spaces them symmetrically (**Space
   symmetrically**: both sidebearings equal) or leaves them alone (**Leave
   alone**).

How it decides. It reads each glyph's outline as the engine has it, curves
flattened into eight pieces each. At 48 heights between the glyph's lowest
and highest ink, it measures how far in from the left edge of its ink the
outline starts, and how far in from the right edge: the glyph's left and
right profiles. The glyph is symmetric when the two profiles differ by at
most 1 % of the em on average and by at most 2.5 % of the em at any height.
Only heights with ink count, and at least 12 of the 48 must have it. The
profiles are measured from the ink's own edges, so the glyph's sidebearings
play no part. An italic master measured along its slant is compared in that
upright frame. (`SYMMETRY_ROWS`, `SYMMETRY_MEAN` and `SYMMETRY_MAX` in
`source/glyphs/kk3_groups.py` and `source/robofont/kk3_groups.py` hold the 48
heights, 1 % and 2.5 %.)

On Arial it finds 465 glyphs in Glyphs and 464 in RoboFont (H, O, o, V, v,
X, x, A…, never L, P, F, b or r). On Trattatello, a calligraphic face, it
finds 4 glyphs and none of the letters A–Z or a–z (in RoboFont: `bar`,
`periodcentered` and the click letters `clickdental` ǀ and `clicklateral`
ǁ).

## Tabular glyphs

Tabular glyphs are drawn to line up in columns, so Kinetikern3 leaves them
as they are: their sidebearings and advance stay, they keep the kerning
groups they have and get no new one, they are not kerned, and the kerning
they have stays (**Replace existing kerning** leaves it). A kerning group
that holds tabular glyphs and glyphs that are kerned (`zero.tf` in the
`zero` group, say) stays the tabular glyphs', with its kerning: the other
glyphs leave it for a group of their own, as a free glyph leaves a group it
shares with frozen glyphs (see [How the engine handles
groups](#how-the-engine-handles-groups)).

These glyphs are tabular:

- `.tf`, `.tosf` and `.tnum` forms, also before a further suffix (`zero.tf`,
  `one.tosf.ss01`);
- the default figures `zero` to `nine`, when at least five of them are in the
  master and all share one width.

The status line counts them and names the first three, for example
*10 tabular glyphs left as they are (eight, five, four …)* on Arial, whose
ten default figures share one width. The **Figures** switch does not change
this: tabular figures are left as they are either way. In a master read as
**Monospaced** they are balanced in their advance like every other glyph.

Other sets of one width are not tabular glyphs here. A `.lf`, `.pnum` or
`.plf` set (at least five figures) whose figures share one width, and
superscripts, subscripts, old-style figures, numerators or denominators of
one width, are spaced and kerned from their shapes, without the conventions
(see [Figures by convention](conventions.md#figures-by-convention)).

Until 30 November 2026, tabular glyphs only kept their advance: they were put
into kerning groups and kerned (see [What's new](changelog.md#30-november-2026)).

## Monospaced designs

**Monospaced**, in the progress row of the main window, reads the master as a
monospaced design: every glyph keeps its advance, and the engine balances
each glyph in it, moving it left or right until its optical margins (its
sidebearing plus the white the disk packing measures on that side) are even,
so the rhythm evens out from glyph to glyph. Nothing is kerned, no kerning
group is made, and the font's kerning stays as it is.

- The Looseness, the categories' offsets and the conventions do nothing
  there, as no advance changes. Neither do a **Space** group's offset and
  force, nor a **Follow a glyph** group.
- Spacing groups that keep or centre their glyphs still apply: a **Freeze**
  or **Leave alone** group keeps its glyphs where they are, a **Space
  symmetrically** group centres them in their advance.
- **Stay close to the font's spacing** still moves each glyph that far back
  toward where the font has it.
- Tabular glyphs are balanced like every other glyph. Glyphs that always keep
  their sidebearings (right-to-left, joining scripts, box drawing; see
  [What Apply writes](guide.md#sidebearings)) keep them here too.
- The designer harness leaves the glyphs' sides alone.

Switching it on or off reads the master again. While it is on, the main
window's kerning switch and intensity are disabled, the label under the
intensity reads *monospaced: every advance kept, nothing kerned*, and the
status line *monospaced: every advance kept, each glyph balanced in it,
nothing kerned*. Apply moves each glyph within its advance and puts the
advance back as it was. A glyph built from components moves with its base
glyph, as it does everywhere (see [What Apply writes](guide.md#what-apply-writes)):
where its marks reach past the base's ink (37 glyphs in Courier New), Apply
places it by its base, while the preview balances it on its own ink.

Off by default: when 80 % or more of the master's glyphs share one advance,
the status line suggests it (*N % of the glyphs share one advance (W):
Monospaced keeps every advance*).

On Arial (2048 units per em), the self-test in Glyphs switches it on: all
2,674 advances are kept and nothing is kerned; the i gets 138 font units on
each side, the W 25 and 23.

## Non-exporting glyphs

A master's non-exporting glyphs (alternates you are testing, say) are left
out until you switch on **Non-exporting glyphs**, in the progress row of the
main window. Then they are read, spaced and kerned like the other glyphs,
shown in the Spacing Groups window, and written by Apply (sidebearings,
kerning groups and kerning).

- In Glyphs, a glyph is non-exporting when its **Export** setting is off.
- In RoboFont, a glyph is non-exporting when the font's
  `public.skipExportGlyphs` list (in the font's lib) names it.

The sample text reaches a non-exporting glyph by `/name` alone: it never
takes a character. The status line counts them: *N non-exporting glyphs
spaced and kerned*. Switching the setting reads the master again.

Off (the default), non-exporting glyphs are left as they are, and a `/name`
escape does not reach them.
