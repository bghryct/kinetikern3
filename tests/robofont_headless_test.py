# encoding: utf-8
"""
Headless tests of the Kinetikern3 extension: everything but the windows
(the Joins window's rows are checked with vanilla stubbed), outside
RoboFont, on in-memory UFO fonts (fontParts' fontshell over defcon, what
RoboFont edits) with the real engine.

    python3 tests/robofont_headless_test.py [font.ufo | font.ttf ...]

Needs python3 with fontParts, defcon and fontTools, and the engine library in
the built extension (./build.sh). The library must have this Python's
architecture (the universal build has both). glyphsLib is optional: without
it the categories are not compared with Glyphs' glyph database. uharfbuzz
(RoboFont has it) is needed to shape the sample with OpenType features:
without it the features test only reads the font's features.

main() runs, in this order:

1. test_snapshot: a synthetic font with what Glyphs knows and a UFO does
   not: unencoded glyphs (a.sc, f_i, zero.tf), an accented letter built
   from components, a ligature built from components, a metrics key from
   Glyphs (glyphsLib's lib keys), kerning groups and kerning. The snapshot
   must read categories, groups, aligned composites and rules as the Glyphs
   plugin would.
2. test_glyphs_categories: the snapshot's categories against Glyphs' own
   glyph database (glyphsLib), on the encoded Latin, Greek, Cyrillic,
   punctuation and symbol glyphs: at least 99.5 % the same.
3. test_ink_x: ink_x (the ink measure Apply and Revert use) against the
   pen, on odd shapes (transformed and nested components, a contour of
   off-curve points only, curves past their points, open and one-point
   contours) and on every glyph of the fonts given.
4. test_slant: italics measured along their italic angle: the frame,
   results back in the font's frame, then apply_and_revert on a slanted
   synthetic font.
5. apply_and_revert on the synthetic font, without and with the designer
   harness: solve the whole font, plan, Apply, read back (kerning, groups,
   sidebearings on the ink, composites rigid, followers moved with their
   bases), Revert and compare every glyph (outlines, components, anchors,
   widths), the kerning and the groups with the font before: they must be
   identical, every coordinate to the last bit.
6. test_figure_space: proportional figures and a blank figure space as wide
   as the zero: Apply gives it the zero's new advance, Revert puts it back.
7. test_word_spaces: which spaces the word space setting sets, and to what.
8. test_follow: spacing groups that follow a glyph: spaced and kerned as
   their glyphs, through Apply (sidebearings, kerning groups) and Revert.
9. test_groups: spacing groups: frozen glyphs keep everything; the font's
   lib keeps the groups as they are, an id of digits alone and names that
   read as numbers too, and a new group's id never reads as a number.
10. test_by_category: groups by category (figures, punctuation, symbols and
    each script but Latin, at the main settings; a second run adds
    nothing), and a Looseness on Punctuation that opens the punctuation
    only.
11. test_conflict: a Revert that keeps a glyph changed after Apply.
12. test_keep_joins: a synthetic connected script: Keep joins keeps every
    join through Apply (read back from the font by ink contact) and the
    font's kerning of a join pair, a period keeps clear of the exit stroke,
    Revert is exact; Space joined letters is counted.
13. test_joins_window: the Joins window's rows: the broken join with the
    kerning that mends it, nothing broken by Keep joins, drawing advice,
    Open Proof in context; Spacing QA's rule on crafted findings (a
    consistent joiner, a hairline gap that nearly touches, a partly
    connected hand, a design whose glyphs touch by construction).
14. test_decorated: an underline drawn exactly from edge to edge: the
    detector finds no overlap, the decoration test finds it, every glyph
    keeps both sides and Keep joins keeps the line whole.
15. test_flush_joins: a script whose strokes meet exactly flush: the
    detector finds no overlap, the touching rule finds it connected, and
    Keep joins keeps every join.
16. test_partly_joins: a hand that joins in part: found connected, Keep
    joins keeps every join; letters that touch only at the top do not join.
17. test_tabular: tabular glyphs (zero.tf, and default figures of one
    width) are left as they are: both sides ruled fixed, never kerned; a
    whole-font Apply leaves their sides, advances, groups and kerning, also
    through a kerning group zero.tf shares with a proportional zero.
18. test_monospace: a font read as monospaced: every glyph keeps its
    advance and is balanced in it, nothing is kerned, through Apply and
    Revert.
19. test_non_exporting: glyphs in public.skipExportGlyphs: out of the
    spacing set, or with Non-exporting glyphs in it, named by /name only;
    through Apply and Revert, both ways.
20. test_spacing_modes: Space symmetrically (equal sides, the advance kept;
    with the designer harness too; through Apply), Leave alone (frozen and
    never kerned, through Apply), Symmetric glyphs, the modes in the lib.
21. test_italic_frames: Follow and Space symmetrically on an italic read
    along its slant: equal in the engine's frame, in the font's frame after
    Apply as the preview shows them there.
22. test_glyph_kinds: the florin, ª and º, commasuperior, and unencoded
    right-to-left forms, as Glyphs' glyph database has them.
23. test_width_key: a glyph keyed to another's sides and width moves with
    it through Apply, its advance kept.
24. test_word_space_width: the word space set to a width, in units and in %
    of the n, through Apply and Revert, the no-break space with it or not.
25. test_opentype_features: a UFO's feature code: its substitution
    features, and the sample set with smcp, onum and liga, each alone and
    together; nothing substitutes with no feature on.
26. test_opentype_fallback: feature code compiled without its positioning
    features and aalt, errors (the one that stops the sample first),
    include() files, the GDEF classes of public.openTypeCategories, an
    Arabic run, /name escapes, a font without a space, and HarfBuzz's own
    normalization kept out of the sample.
27. apply_and_revert on each font given (a real font's GPOS pair kerning
    turned into UFO groups and pairs), without and with the designer
    harness.
"""

from __future__ import division, print_function, unicode_literals

import copy
import math
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# the extension as ./build.sh assembles it (source/common and source/robofont, and the engine)
LIB = os.path.join(ROOT, "robofont", "Kinetikern3.roboFontExt", "lib")
sys.path.insert(0, LIB)

import fontParts.fontshell as fontshell  # noqa: E402

import kk3_apply as ka  # noqa: E402
import kk3_bridge as kb  # noqa: E402
import kk3_groups as kg  # noqa: E402
import kk3_harness as kh  # noqa: E402
import kk3_punctuation as kpu  # noqa: E402
import kk3_snapshot as ks  # noqa: E402

FAILURES = []


def check(ok, what):
    print(("ok    " if ok else "FAIL  ") + what)
    if not ok:
        FAILURES.append(what)
    return ok


# ------------------------------------------------------------------ fonts
def _box(pen, x0, y0, x1, y1):
    pen.moveTo((x0, y0))
    pen.lineTo((x0, y1))
    pen.lineTo((x1, y1))
    pen.lineTo((x1, y0))
    pen.closePath()


def _bowl(pen, cx, cy, rx, ry):
    k = 0.5523
    pen.moveTo((cx, cy - ry))
    pen.curveTo((cx + k * rx, cy - ry), (cx + rx, cy - k * ry), (cx + rx, cy))
    pen.curveTo((cx + rx, cy + k * ry), (cx + k * rx, cy + ry), (cx, cy + ry))
    pen.curveTo((cx - k * rx, cy + ry), (cx - rx, cy + k * ry), (cx - rx, cy))
    pen.curveTo((cx - rx, cy - k * ry), (cx - k * rx, cy - ry), (cx, cy - ry))
    pen.closePath()


def synthetic_font():
    """A small font with what the snapshot has to work out by itself."""
    f = fontshell.RFont()
    f.info.familyName, f.info.styleName = "Kinetikern Test", "Regular"
    f.info.unitsPerEm, f.info.ascender, f.info.descender = 1000, 750, -250
    f.info.capHeight, f.info.xHeight = 700, 500

    def glyph(name, unicode, width, draw):
        g = f.newGlyph(name)
        g.width = width
        if unicode is not None:
            g.unicodes = [unicode]
        if draw is not None:
            draw(g.getPen())
        return g

    glyph("space", 0x20, 250, None)
    # the punctuation space as older TrueType fonts draw it (Arial's): one dummy point, the period's advance;
    # the figure space blank, with the advance of the figures (tabular here: they keep it)
    glyph("punctuationspace", 0x2008, 260, lambda p: (p.moveTo((0, 0)), p.closePath()))
    glyph("figurespace", 0x2007, 560, None)
    glyph("H", ord("H"), 700, lambda p: (_box(p, 80, 0, 170, 700), _box(p, 530, 0, 620, 700), _box(p, 170, 320, 530, 400)))
    glyph("O", ord("O"), 760, lambda p: _bowl(p, 380, 350, 320, 360))
    glyph("A", ord("A"), 680, lambda p: (p.moveTo((20, 0)), p.lineTo((300, 700)), p.lineTo((380, 700)),
                                         p.lineTo((660, 0)), p.lineTo((570, 0)), p.lineTo((340, 600)),
                                         p.lineTo((110, 0)), p.closePath()))
    glyph("V", ord("V"), 680, lambda p: (p.moveTo((20, 700)), p.lineTo((300, 0)), p.lineTo((380, 0)),
                                         p.lineTo((660, 700)), p.lineTo((570, 700)), p.lineTo((340, 100)),
                                         p.lineTo((110, 700)), p.closePath()))
    glyph("T", ord("T"), 640, lambda p: (_box(p, 20, 620, 620, 700), _box(p, 280, 0, 360, 620)))
    glyph("n", ord("n"), 560, lambda p: (_box(p, 70, 0, 150, 500), _box(p, 400, 0, 480, 420), _box(p, 150, 420, 480, 500)))
    glyph("o", ord("o"), 560, lambda p: _bowl(p, 280, 250, 230, 260))
    glyph("a", ord("a"), 540, lambda p: (_bowl(p, 250, 220, 190, 220), _box(p, 400, 0, 470, 500)))
    glyph("f", ord("f"), 320, lambda p: (_box(p, 60, 0, 140, 720), _box(p, 20, 420, 300, 490)))
    glyph("i", ord("i"), 240, lambda p: (_box(p, 80, 0, 160, 500), _box(p, 80, 600, 160, 690)))
    glyph("x", ord("x"), 520, lambda p: (_box(p, 40, 0, 480, 500),))
    glyph("period", ord("."), 260, lambda p: _box(p, 80, 0, 180, 100))
    glyph("comma", ord(","), 260, lambda p: _box(p, 80, -120, 180, 100))
    acute = glyph("acutecomb", 0x0301, 0, lambda p: _box(p, -60, 560, 40, 680))
    acute.appendAnchor("_top", (0, 520))
    a = f["a"]
    a.appendAnchor("top", (260, 520))
    # an accented letter as Glyphs aligns it: a at the origin, the mark on it
    aacute = glyph("aacute", 0x00E1, 540, None)
    aacute.appendComponent("a", (0, 0))
    aacute.appendComponent("acutecomb", (260, 0))
    # a ligature built from components, laid out one after the other
    fi = glyph("f_i", None, 560, None)
    fi.appendComponent("f", (0, 0))
    fi.appendComponent("i", (320, 0))
    # unencoded: small cap, tabular figure; figures
    glyph("a.sc", None, 480, lambda p: _box(p, 40, 0, 440, 480))
    for k, name in enumerate(("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")):
        glyph(name, 0x30 + k, 560, lambda p, k=k: _box(p, 60 + 4 * k, 0, 500 - 3 * k, 700))
    glyph("zero.tf", None, 600, lambda p: _box(p, 60, 0, 540, 700))
    # a metrics key from Glyphs (glyphsLib keeps it in the lib): Ograve follows O
    og = glyph("Ograve", 0x00D2, 760, lambda p: _bowl(p, 380, 350, 320, 360))
    og.lib["com.schriftgestaltung.Glyphs.glyph.leftMetricsKey"] = "=O"
    og.lib["com.schriftgestaltung.Glyphs.glyph.rightMetricsKey"] = "=O"
    # kerning groups and kerning, the UFO's way
    f.groups["public.kern1.O"] = ["O", "Ograve"]
    f.groups["public.kern2.O"] = ["O", "Ograve"]
    f.groups["public.kern1.T"] = ["T"]
    f.kerning[("public.kern1.T", "o")] = -80
    f.kerning[("A", "V")] = -60
    f.kerning[("public.kern1.O", "A")] = -20
    f.lib["public.glyphOrder"] = list(f.keys())
    return f


def ttf_font(path):
    """A real font as an in-memory UFO: outlines, widths, code points, and its
    GPOS pair kerning (classes become public.kern1 / public.kern2 groups)."""
    from fontTools.ttLib import TTFont
    tt = TTFont(path)
    gs = tt.getGlyphSet()
    f = fontshell.RFont()
    f.info.familyName = tt["name"].getDebugName(1)
    f.info.styleName = tt["name"].getDebugName(2)
    f.info.unitsPerEm = tt["head"].unitsPerEm
    os2 = tt["OS/2"]
    f.info.ascender, f.info.descender = os2.sTypoAscender, os2.sTypoDescender
    f.info.capHeight = getattr(os2, "sCapHeight", 0) or int(0.7 * f.info.unitsPerEm)
    f.info.xHeight = getattr(os2, "sxHeight", 0) or int(0.5 * f.info.unitsPerEm)
    f.info.italicAngle = tt["post"].italicAngle  # as a UFO has it: negative for a font that leans right
    cmap = {}
    for cp, name in tt.getBestCmap().items():
        cmap.setdefault(name, []).append(cp)
    order = tt.getGlyphOrder()
    for name in order:
        g = f.newGlyph(name)
        g.width = tt["hmtx"][name][0]
        if name in cmap:
            g.unicodes = sorted(cmap[name])
        gs[name].draw(g.getPen())
    f.lib["public.glyphOrder"] = order
    # GPOS pair positioning (kern feature lookups of type 2)
    if "GPOS" in tt:
        gpos = tt["GPOS"].table
        kern_lookups = set()
        for fr in gpos.FeatureList.FeatureRecord:
            if fr.FeatureTag == "kern":
                kern_lookups.update(fr.Feature.LookupListIndex)
        left_of, right_of = {}, {}
        pairs = {}
        for li in sorted(kern_lookups):
            lookup = gpos.LookupList.Lookup[li]
            subtables = lookup.SubTable
            if lookup.LookupType == 9:
                subtables = [st.ExtSubTable for st in subtables]
            for st in subtables:
                if getattr(st, "LookupType", 2) != 2 and lookup.LookupType != 9:
                    continue
                if st.Format == 1:
                    for first, ps in zip(st.Coverage.glyphs, st.PairSet):
                        for rec in ps.PairValueRecord:
                            v = getattr(rec.Value1, "XAdvance", 0) if rec.Value1 else 0
                            if v:
                                pairs.setdefault((first, rec.SecondGlyph), v)
                elif st.Format == 2:
                    cov = st.Coverage.glyphs
                    c1 = st.ClassDef1.classDefs
                    c2 = st.ClassDef2.classDefs
                    groups1, groups2 = {}, {}
                    for g in cov:
                        groups1.setdefault(c1.get(g, 0), []).append(g)
                    for g, c in c2.items():
                        groups2.setdefault(c, []).append(g)
                    names1, names2 = {}, {}
                    for c, members in groups1.items():
                        members = [m for m in members if m not in right_of]
                        if not members:
                            continue
                        name = "public.kern1." + members[0]
                        names1[c] = name
                        for m in members:
                            right_of[m] = name
                        f.groups[name] = list(f.groups.get(name, ())) + members
                    for c, members in groups2.items():
                        if c == 0:
                            continue
                        members = [m for m in members if m not in left_of]
                        if not members:
                            continue
                        name = "public.kern2." + members[0]
                        names2[c] = name
                        for m in members:
                            left_of[m] = name
                        f.groups[name] = list(f.groups.get(name, ())) + members
                    for c1i, row in enumerate(st.Class1Record):
                        for c2i, rec in enumerate(row.Class2Record):
                            v = getattr(rec.Value1, "XAdvance", 0) if rec.Value1 else 0
                            if v and c1i in names1 and c2i in names2:
                                pairs.setdefault((names1[c1i], names2[c2i]), v)
        for pair, v in pairs.items():
            f.kerning[pair] = v
    return f


def load_font(path):
    """A .ufo opened in memory (never saved), or a .ttf / .otf turned into one."""
    if path.rstrip("/").lower().endswith(".ufo"):
        return fontshell.RFont(path)
    return ttf_font(path)


# ------------------------------------------------------------------ state
def outline(layer, name):
    """A glyph's decomposed outline: [(operator, points)]."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    pen = DecomposingRecordingPen(layer)
    layer[name].draw(pen)
    return pen.value


def shifted_only(a, b):
    """The x shift that turns outline a into b, or None if b is not a
    translation of a along x."""
    if len(a) != len(b):
        return None
    dx = None
    for (op_a, pts_a), (op_b, pts_b) in zip(a, b):
        if op_a != op_b or len(pts_a) != len(pts_b):
            return None
        for pa, pb in zip(pts_a, pts_b):
            if abs(pb[1] - pa[1]) > 1e-6:
                return None
            d = pb[0] - pa[0]
            if dx is None:
                dx = d
            elif abs(d - dx) > 1e-6:
                return None
    return dx or 0.0


def glyph_state(g):
    """Everything Apply may change in a glyph, exactly (a Revert puts back
    every coordinate to the last bit)."""
    # repr: a .glif writes 600 and 600.0 differently (and fontParts' own
    # transformation is all floats: the defcon one is the font's)
    contours = [[(repr(p.x), repr(p.y), p.type) for p in c.points] for c in g.contours]
    comps = [(c.baseGlyph, tuple(repr(v) for v in c.naked().transformation)) for c in g.components]
    anchors = [(a.name, repr(a.x), repr(a.y)) for a in g.anchors]
    return (repr(g.width), contours, comps, anchors)


def font_state(f):
    return {
        "glyphs": dict((name, glyph_state(f[name])) for name in f.keys()),
        "kerning": dict(f.kerning.items()),
        "groups": dict((k, list(v)) for k, v in f.groups.items()),
    }


def diff_state(a, b):
    out = []
    for key in ("kerning", "groups"):
        if a[key] != b[key]:
            ka_, kb_ = a[key], b[key]
            for k in sorted(set(ka_) | set(kb_), key=str):
                if ka_.get(k) != kb_.get(k):
                    out.append((key, k, ka_.get(k), kb_.get(k)))
    for name in sorted(set(a["glyphs"]) | set(b["glyphs"])):
        if a["glyphs"].get(name) != b["glyphs"].get(name):
            out.append(("glyph", name))
    return out


# ------------------------------------------------------------------ engine
def load_engine():
    for folder in (LIB,):
        path = os.path.join(folder, kb.DYLIB_NAME)
        if os.path.exists(path):
            return kb.Engine(path)
    raise SystemExit("no engine library: build the extension first (./build.sh)")


def solve_whole(engine, snap, harness=None, glyph_opts=None, kern_mask=None):
    """Prepares and solves the whole snapshot: (context, result). `kern_mask`: the glyphs kerned (bytes, one
    per glyph; None: every glyph), as the window gives it (kk3_window._kern_mask)."""
    job = engine.prepare(snap.packer, snap.upm)
    job.wait(120.0)
    context = job.take()
    job.free()
    spring, repulsion = 1.0, 3.86
    params = kb.make_params(spring=spring, repulsion=repulsion, coupling=1.0, threshold=5.0 * snap.upm / 1000.0,
                            budget=30000, fit_frozen=bool(glyph_opts))
    job = engine.solve(context, params, kern_mask, glyph_opts=glyph_opts,
                       harness=harness.engine_arg() if harness is not None else None)
    job.wait(300.0)
    result = job.take()
    job.free()
    return context, result


def read(font):
    t = time.perf_counter()
    snap = ks.SnapshotReader(font).read_all()
    return snap, (time.perf_counter() - t) * 1000.0


# ------------------------------------------------------------------ tests
def test_snapshot(engine):
    print("\n== the synthetic font: what the snapshot works out")
    f = synthetic_font()
    snap, _ms = read(f)
    infos = snap.infos
    check(set(["A", "H", "O", "n", "o", "a", "aacute", "f_i", "a.sc", "zero.tf", "period"]) <= set(snap.names),
          "letters, figures, punctuation and unencoded glyphs are in the spacing set")
    check("acutecomb" not in snap.names and "space" not in snap.names, "marks and the space are not spaced")
    check(infos["a.sc"].category == "Letter" and infos["a.sc"].case == ks.GSSmallcaps, "a.sc is a small-cap letter")
    check(infos["f_i"].category == "Letter" and infos["f_i"].case == ks.GSLowercase, "f_i is a lowercase letter")
    check(infos["zero.tf"].category == "Number", "zero.tf is a figure")
    tabular = set(getattr(snap, "tabular", ()))
    check("zero.tf" in tabular and set(ks.DEFAULT_FIGURES) <= tabular,
          "zero.tf and the figures of one width are tabular: left as they are (%s)" % sorted(tabular))
    check("aacute" in snap.aligned, "aacute is spaced as an aligned composite")
    spec = snap.specs[snap.index["aacute"]]
    check(spec.lsb_rule == kb.RULE_FOLLOW_SAME and spec.lsb_glyph == snap.index["a"] and
          spec.rsb_rule == kb.RULE_FOLLOW_SAME and spec.rsb_glyph == snap.index["a"], "aacute's sides follow a")
    spec = snap.specs[snap.index["f_i"]]
    check("f_i" not in snap.aligned and spec.lsb_rule == kb.RULE_FREE and spec.rsb_rule == kb.RULE_FREE,
          "f_i (a ligature of components) is spaced as one shape")
    spec = snap.specs[snap.index["Ograve"]]
    check(spec.lsb_rule == kb.RULE_FOLLOW_SAME and spec.lsb_glyph == snap.index["O"] and abs(spec.lsb_value) < 1e-9,
          "Ograve's metrics key (=O) follows O")
    check(infos["O"].right_group == "O" and infos["O"].left_group == "O" and infos["T"].right_group == "T",
          "kerning groups read from public.kern1 / public.kern2")
    check(snap.composites_of(["a"]) >= {"aacute"}, "aacute is known to draw a")
    check(abs(infos["O"].lsb - 60.0) < 1e-6 and abs(infos["O"].rsb - 60.0) < 1e-6, "ink sidebearings of a curve (O: 60/60)")
    from fontTools.pens.boundsPen import BoundsPen
    pen = BoundsPen(f.naked().layers.defaultLayer)
    f.naked()["aacute"].draw(pen)
    check(abs(infos["aacute"].bounds[0] - pen.bounds[0]) < 1e-6, "decomposed composite measured like fontTools' BoundsPen")
    toks = ks.tokenize("Ha /aacute/f_i .", snap)  # "/f_i " — the space ends the name and is consumed
    check(toks == ["H", "a", ks.SPACE, "aacute", "f_i", "period"], "sample text with /name escapes")
    return f, snap


def _pen_x(glyph, layer):
    b = ks.contour_bounds(ks.draw_contours(glyph, layer))
    return (b[0], b[2]) if b is not None else None


def odd_shapes_font():
    """Glyphs that take ink_x off its fast path: mirrored, rotated, scaled
    and nested components, a TrueType contour of off-curve points only,
    quadratic and cubic curves reaching past their on-curve points, an open
    contour, a closed contour of one point."""
    f = fontshell.RFont()
    f.info.unitsPerEm = 1000
    g = f.newGlyph("bowl")
    g.width = 600
    _bowl(g.getPen(), 300, 300, 250, 300)
    g = f.newGlyph("quad")  # control points past the on-curve ones
    g.width = 600
    pen = g.getPen()
    pen.moveTo((100, 0))
    pen.qCurveTo((-40, 150), (60, 420), (300, 500))
    pen.lineTo((520, 0))
    pen.closePath()
    g = f.newGlyph("offcurves")  # a TrueType circle without on-curve points
    g.width = 600
    pen = g.getPen()
    pen.qCurveTo((50, 50), (550, 50), (550, 550), (50, 550), None)
    pen.closePath()
    g = f.newGlyph("cubic")  # a cubic whose extreme lies between its points
    g.width = 600
    pen = g.getPen()
    pen.moveTo((200, 0))
    pen.curveTo((-80, 100), (-80, 500), (200, 600))
    pen.lineTo((450, 300))
    pen.closePath()
    g = f.newGlyph("open")
    g.width = 300
    pen = g.getPen()
    pen.moveTo((10, 10))
    pen.lineTo((200, 300))
    pen.endPath()
    g.appendContour(f["bowl"].contours[0])  # and one closed contour
    g = f.newGlyph("single")
    g.width = 300
    pen = g.getPen()
    pen.moveTo((40, 40))
    pen.closePath()
    for name, t in (("mirrored", (-1, 0, 0, 1, 700.5, 0)), ("rotated", (0.866, 0.5, -0.5, 0.866, 120, -30)),
                    ("scaled", (0.7, 0, 0, 1.3, 33.25, 0)), ("moved", (1, 0, 0, 1, 37.125, -12.5))):
        g = f.newGlyph(name)
        g.width = 800
        g.appendComponent("quad").transformation = t
        g.appendComponent("cubic", offset=(300.1, 0))
    g = f.newGlyph("nested")
    g.width = 900
    g.appendComponent("moved", offset=(11.3, 0))
    g.appendComponent("rotated", offset=(-7, 5))
    g = f.newGlyph("missing")
    g.width = 500
    g.appendComponent("notInFont")
    g.appendComponent("offcurves", offset=(1.5, 0))
    return f


def test_ink_x(fonts):
    """ink_x, the fast ink measure Apply and Revert use, gives the pen's
    numbers (the snapshot measures the same way): to the last bit, but
    where the pen's curve solving leaves a last-bit error on an extreme that
    is an on-curve point (ink_x reads that point: 45, not 44.99999999999999)."""
    print("\n== ink_x against the pen")
    for label, f in [("odd shapes", odd_shapes_font())] + fonts:
        layer = f.naked().layers.defaultLayer
        exact = near = 0
        far = []
        for name in layer.keys():
            a, b = _pen_x(layer[name], layer), ks.ink_x(layer[name], layer)
            if a == b:
                exact += 1
            elif a is not None and b is not None and max(abs(a[0] - b[0]), abs(a[1] - b[1])) <= 1e-9:
                near += 1
            else:
                far.append((name, a, b))
        check(not far, "%s: ink_x gives the pen's ink for all %d glyphs (%d to the last bit, %d within 1e-9; "
                       "off: %s)" % (label, exact + near + len(far), exact, near, far[:3]))


def italic_font(degrees=12.0):
    """The synthetic font slanted: every outline sheared about the baseline,
    the italic angle in its info (a UFO's is counter-clockwise: negative for
    a font that leans right)."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.pens.transformPen import TransformPen
    f = synthetic_font()
    t = math.tan(math.radians(degrees))
    layer = f.naked().layers.defaultLayer
    for name in list(f.keys()):
        g = f[name]
        if not g.contours:
            continue  # composites lean with their components
        rec = DecomposingRecordingPen(layer)
        g.draw(rec)
        g.clearContours()
        rec.replay(TransformPen(g.getPen(), (1, 0, t, 1, 0, 0)))
    f.info.italicAngle = -degrees
    return f


def test_slant(engine):
    """An italic is measured along its italic angle: the engine sees its
    outlines sheared upright about half the x-height, and every result comes
    back in the font's frame (a whole-font Apply then puts every glyph where
    the result says, on the slanted ink). An upright font is measured as it
    is: no frame at all."""
    print("\n== measuring along the italic angle")
    up = read(synthetic_font())[0]
    check(up.slant == 0.0 and up.packer.frame is None, "an upright font is measured as it is (no frame)")
    f = italic_font(12.0)
    snap = read(f)[0]
    check(abs(snap.slant - math.tan(math.radians(12.0))) < 1e-12 and snap.slant_pivot == 250.0,
          "a 12° italic is measured along its angle, about half the x-height (slant %.4f, pivot %g)"
          % (snap.slant, snap.slant_pivot))
    o = snap.index["o"]
    sl, sr = snap.frame[o]
    check(abs(sl) > 1.0 or abs(sr) > 1.0, "the frame moves o's sides (%+.1f, %+.1f)" % (sl, sr))
    upright = ks.SnapshotReader(f, along_slant=False).read_all()
    check(upright.slant == 0.0 and upright.packer.frame is None, "Along the italic angle off: measured upright")
    _context, result = solve_whole(engine, snap)
    bad = [snap.names[i] for i, (a, b) in enumerate(zip(result.metrics, result.engine_metrics))
           if a.valid and (abs(a.lsb - (b.lsb - snap.frame[i][0])) > 1e-9 or abs(a.rsb - (b.rsb - snap.frame[i][1])) > 1e-9
                           or a.advance != b.advance)]
    check(not bad, "every result side comes back in the font's frame, the advance unchanged (%s)" % bad[:4])
    result.close()
    _context.close()
    apply_and_revert(engine, italic_font(12.0), "the synthetic font at 12°")


def blank_info(info):
    """As the window's _blank_info: no outline, or one of no size."""
    b = info.bounds
    return info.empty or (b is not None and b[2] == 0 and b[3] == 0)


def word_space_arg(snap, mode="step", value=None, unit="units", nbsp_too=True):
    """The word space setting for Apply as the window builds it (kk3_window._word_space_apply_arg): the blank
    word space, a blank no-break space as wide (None with The no-break space too off), the n; for mode "custom"
    the width set (`value`, in font units or % of the n by `unit`). None without them (set to a width in font
    units, the word space needs no n)."""
    space, n = snap.char_map.get(" "), snap.char_map.get("n")
    si, ni = (snap.glyph_info(space) if space else None), (snap.glyph_info(n) if n else None)
    if si is None or not blank_info(si) or not si.width > 0:
        return None
    if ni is None or not ni.width > 0:
        if not (mode == "custom" and unit == "units"):
            return None
        n, ni = None, None
    nbsp = snap.char_map.get("\u00a0")
    bi = snap.glyph_info(nbsp) if nbsp and nbsp != space else None
    if bi is None or not blank_info(bi) or abs(bi.width - si.width) >= 0.5:
        nbsp = None
    return {"space": space, "nbsp": nbsp if nbsp_too else None, "n": n, "mode": mode, "style": "text",
            "before": float(si.width), "n_before": float(ni.width) if ni is not None else None, "value": value,
            "unit": unit}


def test_word_spaces():
    """kk3_apply._word_spaces: which spaces the word space setting sets, and to what."""
    print("\n== the word space")
    f = fontshell.RFont()
    f.info.unitsPerEm = 1000
    for name, cp, width in (("space", 0x20, 250), ("nbspace", 0xA0, 250), ("n", 0x6E, 500), ("thin", 0x2009, 250)):
        g = f.newGlyph(name)
        g.unicodes = [cp]
        g.width = width
    pen = f["n"].getPen()
    _box(pen, 50, 0, 450, 500)
    layer = f.naked().layers.defaultLayer
    arg = {"space": "space", "nbsp": "nbspace", "n": "n", "mode": "step", "style": "text", "before": 250.0,
           "n_before": 500.0}
    out, notes = ka._word_spaces(layer, arg, 520.0)
    check(out == {"space": ("n", 0.5), "nbspace": ("n", 0.5)} and "260" in notes["space"][0],
          "in step with the n: the word space keeps half the n's advance, the no-break space with it (%s; %s)"
          % (out, notes.get("space", ("",))[0]))
    out, _notes = ka._word_spaces(layer, arg, 500.0)
    check(out == {}, "in step with an n that keeps its advance: nothing to set (%s)" % out)
    out, notes = ka._word_spaces(layer, dict(arg, mode="convention"), 500.0)
    share = kpu.WORD_SPACE["text"][0]
    check(out.get("space") == ("n", share) and "%d" % math.floor(share * 500 + 0.5) in notes["space"][0],
          "as designers set it: %.3f of the n's advance (%s; %s)" % (share, out, notes.get("space", ("",))[0]))
    check(ka._word_spaces(layer, dict(arg, mode="keep"), 520.0) == ({}, {}), "as it is: nothing to set")
    check(ka._word_spaces(layer, arg, 520.0, frozen=set(["space"])) == ({}, {}),
          "a frozen word space keeps its advance")
    f["nbspace"].width = 300
    out, _notes = ka._word_spaces(layer, arg, 520.0)
    check(out == {"space": ("n", 0.5)}, "a no-break space of another width keeps it (%s)" % out)
    f["nbspace"].width = 250
    _box(f["space"].getPen(), 0, 0, 10, 10)
    check(ka._word_spaces(layer, arg, 520.0) == ({}, {}), "a word space with an outline is left alone")
    check(ka._space_width_for(520, 0.5) == 260 and ka._space_width_for(521, 0.5) == 261
          and ka._space_width_for(300, None) == 300 and isinstance(ka._space_width_for(521.0, 0.5), int),
          "a share of an advance is set in whole units")


def ufo_kern(f, a, b):
    """The kerning of glyph pair (a, b) in a UFO, with the usual precedence."""
    kern1 = next((g for g, m in f.groups.items() if g.startswith("public.kern1.") and a in m), None)
    kern2 = next((g for g, m in f.groups.items() if g.startswith("public.kern2.") and b in m), None)
    for pair in ((a, b), (a, kern2), (kern1, b), (kern1, kern2)):
        if None not in pair and pair in f.kerning:
            return f.kerning[pair]
    return 0


def test_follow(engine):
    """Spacing groups that follow a glyph (kinetikern2#16): the comma like the
    period, x's right side like n's, Ograve's right side like o's (out of the
    O group it shares). The solve spaces and kerns them as their glyphs
    (Ograve's metrics keys, =O, keep its sides O's; it kerns as o); Apply
    writes their glyphs' sidebearings and kerning groups, so that every pair
    of theirs kerns as their glyph's; Revert is exact."""
    print("\n== spacing groups that follow a glyph")
    f = synthetic_font()
    before = copy.deepcopy(font_state(f))
    snap, _ms = read(f)
    groups = kg.GroupSet()
    # (glyph, left side like, right side like, the glyph whose sides it takes: a metrics key keeps its own)
    follows = (("comma", "period", "period", "period"), ("x", "", "n", "n"), ("Ograve", "", "o", "O"))
    for name, like_l, like_r, _spaced in follows:
        g = groups.add_group(name, kg.MODE_FOLLOW)
        groups.update(g.gid, like_left=like_l, like_right=like_r)
        groups.assign([name], g.gid)
    context, result = solve_whole(engine, snap, None, groups.opts_for(snap.names))
    at = snap.index
    m = result.metrics
    names = [n for n in snap.names if m[at[n]].valid]
    for name, like_l, like_r, spaced in follows:
        i = at[name]
        for like, side in ((like_l, "left"), (like_r, "right")):
            if not like:
                continue
            k = at[like]
            spacer = at[spaced]
            mine, theirs = (m[i].lsb, m[spacer].lsb) if side == "left" else (m[i].rsb, m[spacer].rsb)
            cls = result.glyph_left_class if side == "left" else result.glyph_right_class
            pairs = [(x, result.value(i, at[x]), result.value(k, at[x])) if side == "right" else
                     (x, result.value(at[x], i), result.value(at[x], k)) for x in names if x not in (name, like)]
            apart = [x for x, a, b in pairs if not ((a != a and b != b) or a == b)]
            check(mine == theirs and cls[i] == cls[k] and not apart,
                  "the solve: %s's %s side spaced as %s's, kerned as %s's (%d pairs apart, e.g. %s)"
                  % (name, side, spaced, like, len(apart), apart[:3]))
    following = dict((n, (l, r)) for n, (l, r, _s, k) in groups.followers().items() if k)
    p = ka.plan(snap, result, True, following=following)
    summary, point = ka.apply(f, snap, p)
    check(summary["ok"] and p.counts.get("follow_moves") == 1,
          "Apply reads back as planned; Ograve moves out of the O group (%d moves)" % p.counts.get("follow_moves", 0))
    layer = f.naked().layers.defaultLayer
    left_of, right_of, _d = ks.kerning_group_maps(f.naked().groups)
    for name, like_l, like_r, spaced in follows:
        mine, theirs = ks.ink_metrics(layer[name], layer), ks.ink_metrics(layer[spaced], layer)
        others = [x for x in f.keys() if x not in (name, like_r)]
        apart = [x for x in others if ufo_kern(f, name, x) != ufo_kern(f, like_r, x)]
        ok = right_of.get(name) == right_of.get(like_r) and abs(mine[1] - theirs[1]) <= 0.5 and not apart
        if like_l:
            apart_l = [x for x in others if ufo_kern(f, x, name) != ufo_kern(f, x, like_l)]
            ok = ok and left_of.get(name) == left_of.get(like_l) and abs(mine[0] - theirs[0]) <= 0.5 and not apart_l
            apart += apart_l
        check(ok, "the font: %s spaced as %s, kerned as %s (group %s, %s's %s; %d pairs apart, e.g. %s)"
              % (name, spaced, like_r, right_of.get(name), like_r, right_of.get(like_r), len(apart), apart[:3]))
    check(left_of.get("Ograve") == "O", "Ograve's left side stays in the O group (%s)" % left_of.get("Ograve"))
    point.restore(overwrite=False)
    diff = diff_state(before, font_state(f))
    check(not diff, "Revert puts every glyph, the kerning and the groups back exactly (%d differences, e.g. %s)"
          % (len(diff), diff[:4]))
    result.close()
    context.close()


def apply_and_revert(engine, f, label, harness=False, groups=None):
    print("\n== %s: whole font, Apply, read back, Revert" % label)
    before = copy.deepcopy(font_state(f))
    snap, read_ms = read(f)
    plan_h = None
    if harness:
        plan_h = kh.Plan(snap, 0.0, 1.0)
    opts = groups.opts_for(snap.names) if groups is not None else None
    t = time.perf_counter()
    context, result = solve_whole(engine, snap, plan_h, opts)
    solve_ms = (time.perf_counter() - t) * 1000.0
    frozen = groups.frozen_names() if groups is not None else None
    layer = f.naked().layers.defaultLayer
    composites = [n for n in layer.keys() if len(layer[n].components)]
    shapes = dict((n, outline(layer, n)) for n in composites)
    t = time.perf_counter()
    word_space = word_space_arg(snap)
    p = ka.plan(snap, result, True, frozen=frozen, word_space=word_space)
    plan_ms = (time.perf_counter() - t) * 1000.0
    word_was = None
    if word_space is not None:
        nb = word_space["nbsp"]
        word_was = (f[word_space["space"]].width, f[word_space["n"]].width, f[nb].width if nb else None)
    space, period = snap.char_map.get("\u2008"), snap.char_map.get(".")
    space_was = (f[space].width, f[period].width) if space is not None and period is not None else None
    fspace, zero = snap.char_map.get("\u2007"), snap.char_map.get("0")
    figure_was = (f[fspace].width, f[zero].width) if fspace is not None and zero is not None else None
    t = time.perf_counter()
    summary, point = ka.apply(f, snap, p)
    apply_ms = (time.perf_counter() - t) * 1000.0
    print("      %d glyphs read in %.0f ms, solved in %.0f ms (%d entries), planned in %.0f ms, applied in %.0f ms"
          % (len(snap.names), read_ms, solve_ms, result.entry_count, plan_ms, apply_ms))
    # a blank punctuation space that had the period's advance keeps it
    if space_was is not None and period in p.metrics and period not in p.keep_width:
        matched = abs(space_was[0] - space_was[1]) < 0.5 and ka._blank(f.naked().layers.defaultLayer[space])
        check(p.spaces.get(space) == (period if matched else None) and
              (not matched or abs(f[space].width - f[period].width) < 1e-6),
              "%s: the punctuation space keeps the period's advance (before %s and %s, after %s and %s)"
              % (label, space_was[0], space_was[1], f[space].width, f[period].width))
    # the figure space: with tabular figures (left as they are) it keeps its advance; with proportional ones,
    # blank and as wide as the zero, it keeps the zero's
    if figure_was is not None:
        if zero in snap.fixed or zero in getattr(snap, "tabular", ()):
            check(fspace not in p.spaces and f[fspace].width == figure_was[0],
                  "%s: the figure space keeps its advance with the tabular figures (%s)" % (label, f[fspace].width))
        elif zero in p.metrics and abs(figure_was[0] - figure_was[1]) < 0.5 and \
                ka._blank(f.naked().layers.defaultLayer[fspace]):
            check(p.spaces.get(fspace) == zero and abs(f[fspace].width - f[zero].width) < 1e-6,
                  "%s: the figure space keeps the zero's advance (before %s and %s, after %s and %s)"
                  % (label, figure_was[0], figure_was[1], f[fspace].width, f[zero].width))
    # the word space keeps its share of the n's advance (the window's default), a no-break space as wide with it
    if word_was is not None:
        ws, wn, nb = word_space["space"], word_space["n"], word_space["nbsp"]
        share = word_was[0] / word_was[1]
        want = int(math.floor(share * f[wn].width + 0.5))
        moved = abs(want - word_was[0]) >= 0.5
        target = p.spaces.get(ws)
        check((target is not None and target[0] == wn and abs(f[ws].width - want) < 1e-9) if moved
              else (target is None and f[ws].width == word_was[0]),
              "%s: the word space keeps its share of the n's advance (space %s → %s, n %s → %s)"
              % (label, word_was[0], f[ws].width, word_was[1], f[wn].width))
        if nb:
            check(f[nb].width == f[ws].width and type(f[nb].width) is type(f[ws].width),
                  "%s: the no-break space goes with it (%s → %s)" % (label, word_was[2], f[nb].width))
    check(summary["ok"] and not summary.get("error"),
          "%s: Apply reads back as planned (%d kerning pairs, %d removed, %d group sides, %d glyphs re-spaced; "
          "examples %s)" % (label, summary["kerning_entries"], summary["entries_removed"], summary["group_sides_set"],
                            summary["glyphs_respaced"], summary["examples"][:3]))
    # every spacing glyph (rules, followers and frozen glyphs included) now
    # sits where the result puts it, on the ink, within a unit
    layer = f.naked().layers.defaultLayer
    off = []
    frozen = frozen or set()
    for i, name in enumerate(snap.names):
        m = result.metrics[i]
        if not m.valid:
            continue
        lsb, rsb, _w = ks.ink_metrics(layer[name], layer)
        if lsb is None:
            continue
        if name in frozen:
            want_l, want_r = snap.infos[name].lsb, snap.infos[name].rsb
        else:
            want_l, want_r = m.lsb, m.rsb
        spec = snap.specs[i]
        if spec.flags & kb.GLYPH_FIXED_ADVANCE:
            if abs(lsb - want_l) > 1.01:
                off.append((name, "LSB", round(lsb, 1), round(want_l, 1)))
            continue
        if abs(lsb - want_l) > 1.01 or abs(rsb - want_r) > 1.01:
            off.append((name, round(lsb, 1), round(want_l, 1), round(rsb, 1), round(want_r, 1)))
    check(not off, "%s: every glyph is where the result puts it (%d off, e.g. %s)" % (label, len(off), off[:4]))
    # composites stay rigid: every composite's outline only moves as a whole
    # (a mark keeps its place on its base)
    bent = [n for n in composites if shifted_only(shapes[n], outline(layer, n)) is None]
    check(not bent, "%s: %d composites keep their shape (%d bent, e.g. %s)" % (label, len(composites), len(bent),
                                                                              bent[:5]))
    if "aacute" in snap.aligned:
        a, aac = f["a"], f["aacute"]
        check(abs(f["aacute"].width - a.width) < 1e-6 and abs(aac.components[0].transformation[4]) < 1e-6,
              "%s: aacute moved with a (same advance, a at the origin)" % label)
        acute_x = aac.components[1].transformation[4]
        a_moved = a.contours[0].points[0].x - float(before["glyphs"]["a"][1][0][0][0])
        acute_was = float(before["glyphs"]["aacute"][2][1][1][4])
        check(abs(acute_x - (acute_was + a_moved)) < 1e-6,
              "%s: the accent moved with a's outline (%+g)" % (label, a_moved))

    if point is None:
        check(False, "%s: Apply kept no revert point" % label)
        return
    counts = point.restore(overwrite=False)
    after = font_state(f)
    diff = diff_state(before, after)
    check(not diff, "%s: Revert puts every glyph, the kerning and the groups back exactly (%d differences, e.g. %s)"
          % (label, len(diff), diff[:4]))
    check(point.differences()[0] == 0, "%s: the revert point finds nothing left to restore" % label)
    result.close()
    context.close()
    return counts


def script_font(broken=False):
    """A connected script: a–z, each a body with an entry stroke before its
    origin and an exit stroke past its advance, which overlap the next
    letter's (40 units); a period and two capitals that do not join; the
    designer kerned one join pair (c d −6) and a letter before the period."""
    f = fontshell.RFont()
    f.info.familyName, f.info.styleName = "Kinetikern Script Test", "Regular"
    f.info.unitsPerEm, f.info.ascender, f.info.descender = 1000, 750, -250
    f.info.capHeight, f.info.xHeight = 700, 500
    for k, ch in enumerate("abcdefghijklmnopqrstuvwxyz"):
        w = 240 + 7 * ((k * 5) % 11)  # bodies of different widths
        g = f.newGlyph(ch)
        g.unicodes = [ord(ch)]
        g.width = 200 + w
        p = g.getPen()
        _box(p, -20, 0, 100, 40)  # entry stroke
        _box(p, 100, 0, 170, 500)
        _box(p, 170, 430, 30 + w, 500)
        _box(p, 30 + w, 0, 100 + w, 500)
        _box(p, 100 + w, 0, 220 + w, 40)  # exit stroke
    for name, uni, width, boxes in (("period", ".", 260, [(80, 0, 180, 100)]),
                                    ("H", "H", 700, [(80, 0, 170, 700), (530, 0, 620, 700), (170, 320, 530, 400)]),
                                    ("O", "O", 760, [(80, 0, 680, 80), (80, 620, 680, 700), (80, 0, 160, 700),
                                                     (600, 0, 680, 700)])):
        g = f.newGlyph(name)
        g.unicodes = [ord(uni)]
        g.width = width
        p = g.getPen()
        for b in boxes:
            _box(p, *b)
    f.kerning[("c", "d")] = -6
    f.kerning[("e", "period")] = -12
    if broken:
        f.kerning[("o", "r")] = 60  # r 20 units clear of o's exit stroke: a broken join
    f.lib["public.glyphOrder"] = list(f.keys())
    return f


def test_keep_joins(engine):
    """Keep joins: every join of the script holds through Apply, read back
    from the font by ink contact; join pairs keep the font's kerning; Revert
    is exact. Space joined letters breaks some (counted)."""
    print("\n== a connected script: Keep joins")
    if not engine.features & kb.FEATURE_JOIN_CHECK:
        check(False, "this engine build has no join checker")
        return
    f = script_font()
    before = copy.deepcopy(font_state(f))
    snap, _ms = read(f)
    n = len(snap.names)
    kinds = bytearray(n)
    for i, name in enumerate(snap.names):
        if snap.specs[i].group in (kb.GROUP_LOWERCASE, kb.GROUP_UPPERCASE):
            cp = snap.infos[name].unicode
            kinds[i] = kb.JOINKIND_LOWER if cp is not None and 0x61 <= cp <= 0x7A else kb.JOINKIND_UPPER
    current = [(kb.ENTRY_GLYPH_GLYPH, snap.index[a], snap.index[b], float(v)) for (a, b), v in f.kerning.items()]
    bands = engine.detect_joins(snap.packer, snap.upm, 500.0, kinds, current)
    check(sum(1 for l, r in bands if l or r) >= 26, "the detector finds the joins (%d glyphs)" % sum(1 for l, r in bands if l or r))

    def solve(keep):
        job = engine.prepare(snap.packer, snap.upm, joins=bands, join_kinds=kinds, current=current, keep_joins=keep)
        job.wait(120.0)
        ctx = job.take()
        job.free()
        params = kb.make_params(threshold=5.0, budget=30000, fit_frozen=keep)
        job = engine.solve(ctx, params, None)
        job.wait(300.0)
        res = job.take()
        job.free()
        return ctx, res

    ctx, res = solve(True)
    if engine.features & kb.FEATURE_JOIN_DECORATED:
        check(not engine.join_decorated(ctx), "a script's figures stand apart: not a decoration")
    st, sides = engine.join_check(ctx, res)
    check(st["joins"] >= 26 * 26 and st["broken"] == 0,
          "Keep joins keeps every join (%d of %d, %d kept sides, Looseness matched %+.2f)"
          % (st["kept"], st["joins"], st["kept_sides"], res.fitted_looseness or 0.0))
    cd = res.value(snap.index["c"], snap.index["d"])
    check(abs(cd + 6.0) < 1e-6, "the join pair c d keeps the font's kerning (%g)" % cd)
    az = [snap.index[ch] for ch in "abcdefghijklmnopqrstuvwxyz"]
    joined = [(snap.names[d["left"]], snap.names[d["right"]]) for d in engine.join_pairs(ctx, [(a, b) for a in az for b in az]) if d["joins"]]
    check(len(joined) == 26 * 26, "as drawn every a–z pair joins (%d)" % len(joined))
    period, e = snap.index["period"], snap.index["e"]
    m = res.metrics
    gap = m[e].rsb + m[period].lsb + res.value(e, period)
    check(gap >= 0.0, "a period after a letter keeps clear of its exit stroke (%+.1f)" % gap)
    p = ka.plan(snap, res, True)
    summary, point = ka.apply(f, snap, p)
    check(summary["ok"] and not summary.get("error"), "Apply reads back as planned")
    # the font read again: every join still touches (ink contact)
    snap2, _ms = read(f)
    job = engine.prepare(snap2.packer, snap2.upm, joins=bands, join_kinds=kinds, current=[
        (kb.ENTRY_GLYPH_GLYPH, snap2.index[a], snap2.index[b], float(v)) for (a, b), v in f.kerning.items()
        if a in snap2.index and b in snap2.index], keep_joins=True)
    job.wait(120.0)
    ctx2 = job.take()
    job.free()
    idx = snap2.index
    after = engine.join_pairs(ctx2, [(idx[a], idx[b]) for a, b in joined])
    lost = [(snap2.names[d["left"]], snap2.names[d["right"]]) for d in after if not d["joins"]]
    check(not lost, "after Apply every join still touches, read back from the font (%d of %d lost, e.g. %s)"
          % (len(lost), len(joined), lost[:5]))
    check(f.kerning.get(("c", "d")) == -6, "after Apply the font still kerns c d by -6 (%s)" % f.kerning.get(("c", "d")))
    point.restore(overwrite=False)
    diff = diff_state(before, font_state(f))
    check(not diff, "Revert puts the script back exactly (%d differences, e.g. %s)" % (len(diff), diff[:4]))
    for x in (res, ctx, ctx2):
        x.close()
    # Space joined letters: the bodies spaced, the joins counted
    ctx, res = solve(False)
    st, _sides = engine.join_check(ctx, res)
    print("      Space joined letters: %d of %d joins kept, %d broken" % (st["kept"], st["joins"], st["broken"]))
    check(st["kept"] + st["broken"] == st["joins"], "Space joined letters: the checker counts every join")
    res.close()
    ctx.close()


def _stub_vanilla():
    """A stand-in for vanilla (no AppKit here): the Joins window's controls
    keep what is set on them."""
    import types
    stub = types.ModuleType("vanilla")

    class Control(object):
        def __init__(self, *args, **kwargs):
            self.value, self.selection = None, []

        def set(self, value):
            self.value = value

        def get(self):
            return self.value if self.value is not None else 0

        def getSelection(self):
            return self.selection

        def bind(self, *args):
            pass

        def open(self):
            pass

        def close(self):
            pass

        def makeKey(self):
            pass

    for name in ("Window", "FloatingWindow", "TextBox", "SegmentedButton", "Button", "List"):
        setattr(stub, name, type(name, (Control,), {}))
    sys.modules["vanilla"] = stub


def test_joins_window(engine):
    """The Joins window's rows on a script with a broken join (its UI stubbed):
    the broken pair with the kerning that mends it, nothing broken by Keep
    joins, drawing advice, and a proof in context."""
    print("\n== the Joins window")
    if not engine.features & kb.FEATURE_JOIN_CHECK:
        check(False, "this engine build has no join checker")
        return
    _stub_vanilla()
    import kk3_joins_window as kj
    f = script_font(broken=True)
    snap, _ms = read(f)
    n = len(snap.names)
    kinds = bytearray(n)
    for i, name in enumerate(snap.names):
        if snap.specs[i].group in (kb.GROUP_LOWERCASE, kb.GROUP_UPPERCASE):
            cp = snap.infos[name].unicode
            kinds[i] = kb.JOINKIND_LOWER if cp is not None and 0x61 <= cp <= 0x7A else kb.JOINKIND_UPPER
    current = [(kb.ENTRY_GLYPH_GLYPH, snap.index[a], snap.index[b], float(v)) for (a, b), v in f.kerning.items()]
    bands = engine.detect_joins(snap.packer, snap.upm, 500.0, kinds, current)
    job = engine.prepare(snap.packer, snap.upm, joins=bands, join_kinds=kinds, current=current, keep_joins=True)
    job.wait(120.0)
    ctx = job.take()
    job.free()
    job = engine.solve(ctx, kb.make_params(threshold=5.0, fit_frozen=True), None)
    job.wait(300.0)
    res = job.take()
    job.free()

    class Window(object):
        pass

    kw = Window()
    kw.snapshot, kw.context, kw.result, kw.engine = snap, ctx, res, engine
    kw.joins, kw.join_kinds, kw.join_note = bands, kinds, "26 of 29 letters join"
    kw.join_check = engine.join_check(ctx, res)
    kw._result_kind = "whole"
    kw._keeps_joins = lambda: True
    kw.joins_window_closed = lambda: None

    class Host(object):
        lines = None

        def open_proof(self, lines):
            Host.lines = lines

    win = kj.JoinsWindow(kw, host=Host())
    broken = [r for r in win.findings if r["finding"].startswith("broken")]
    check(len(broken) == 1 and broken[0]["what"] == "o r",
          "Findings: the one broken join, o r (%s)" % [(r["what"], r["value"], r["note"]) for r in win.findings][:4])
    check(broken and broken[0]["value"] == "20.0 apart" and "kern -25 joins it" in broken[0]["note"],
          "…20 units apart, and the kerning that joins it (%s; %s)" % (broken[0]["value"] if broken else "–",
                                                                     broken[0]["note"] if broken else "–"))
    check(not win.under, "Under the preview: Keep joins breaks nothing (%d rows)" % len(win.under))
    check("Keep joins" in win.text and "kept" in win.text, "the summary says what the preview keeps (%r)" % win.text.split("\n")[-1][:90])
    win.w.list.selection = [0]
    win.view = kj.FINDINGS
    win._show()
    win.openProof()
    check(Host.lines == [[("n", "o", "r", "n")]], "Open Proof sets the pair in context (%s)" % Host.lines)
    win.view = kj.ADVICE
    win._show()
    check(all(r["what"].split()[-1] in ("left", "right") for r in win.advice),
          "Drawing advice: %d kept sides off the font's rhythm by 5 units or more, e.g. %s"
          % (len(win.advice), [(r["what"], r["value"]) for r in win.advice[:3]]))

    # Spacing QA's rule on crafted findings: a consistent joiner's exceptions
    # are broken (a hairline gap nearly touches); a partly connected hand's
    # non-joins are style, except between two strongly joining sides
    az = win._letters()
    nan = float("nan")
    per = snap.upm / 1000.0

    def row(a, b, joins, gap=nan):
        return {"left": a, "right": b, "joins": joins, "joins_after": joins, "crossing": False,
                "crossing_after": False, "fragile": False, "fix_crosses": False, "close": 50.0 if joins else nan,
                "open": 20.0 if joins else nan, "gap": nan if joins else gap, "fix": nan if joins else -gap - 5.0,
                "height": 100.0 if joins else nan, "delta": 0.0}

    class Crafted(object):
        detail = []

        def __getattr__(self, name):
            return getattr(engine, name)

        def join_pairs(self, context, pairs, result=None, scope=None):
            return Crafted.detail

    def consistent(a, b):
        if (a, b) == (az[0], az[1]):
            return row(a, b, False, 20.0 * per)
        if (a, b) == (az[2], az[3]):
            return row(a, b, False, 2.0 * per)
        return row(a, b, True)

    name = lambda a, b: "%s %s" % (snap.names[a], snap.names[b])
    found = lambda what: [r["what"] for r in win.findings if r["finding"].startswith(what)]
    kw.engine = Crafted()
    Crafted.detail = [consistent(a, b) for a in az for b in az]
    win.refresh()
    check(found("broken") == [name(az[0], az[1])] and found("nearly touch") == [name(az[2], az[3])]
          and not found("not joined"),
          "a consistent joiner: its exception is broken, a 2-unit gap nearly touches (%s; %s)"
          % (found("broken"), found("nearly touch")))
    apart = set((a, b) for a in az[13:] for b in az[:10]) | {(az[10], az[11])}
    Crafted.detail = [row(a, b, (a, b) not in apart, 30.0 * per) for a in az for b in az]
    win.refresh()
    check(found("broken") == [name(az[10], az[11])] and len(found("not joined")) == 130
          and "partly connected hand" in win.text,
          "a partly connected hand (19 %% of its joining pairs apart): the non-join between strong sides broken, "
          "130 listed as style (%d broken, %d listed)" % (len(found("broken")), len(found("not joined"))))
    kw.join_decorated = True
    Crafted.detail = [row(a, b, (a, b) != (az[0], az[1]), 20.0 * per) for a in az for b in az]
    win.refresh()
    check(found("the line does not meet") == [name(az[0], az[1])],
          "a design whose glyphs touch by construction: where the line does not meet (%s)"
          % found("the line does not meet"))
    kw.engine, kw.join_decorated = engine, False
    res.close()
    ctx.close()


def test_glyphs_categories():
    """The snapshot's categories against Glyphs' own glyph database (when
    glyphsLib is here): the encoded glyphs of the scripts and the
    punctuation and symbols Kinetikern3 spaces."""
    try:
        import glyphsLib.glyphdata as gd
        gd.get_glyph("a")
    except Exception:
        # not installed, or without its data (RoboFont's own copy of glyphsLib has none)
        print("\n== (glyphsLib or its glyph data is not here: categories not compared with Glyphs' glyph database)")
        return
    import unicodedata
    print("\n== categories against Glyphs' glyph database")
    data = gd.GLYPHDATA
    agree = total = 0
    off = []
    for name, attrs in data.names.items():
        uni = attrs.get("unicode")
        if not uni:
            continue
        cp = int(uni, 16)
        western = cp <= 0x058F or 0x1C80 <= cp <= 0x1CBF or 0x1D00 <= cp <= 0x2BFF or 0xA720 <= cp <= 0xA7FF or \
            0xAB30 <= cp <= 0xAB6F or 0xFB00 <= cp <= 0xFB06
        if not western or unicodedata.category(chr(cp)) == "Cn":
            continue
        g = gd.get_glyph(name)
        if g.category is None:
            continue
        total += 1
        mine = ks.glyph_category(name, cp)[0]
        if mine == g.category:
            agree += 1
        elif len(off) < 8:
            off.append((name, g.category, mine))
    check(agree >= 0.995 * total, "the categories of %d of %d encoded Latin, Greek, Cyrillic, punctuation and "
          "symbol glyphs are Glyphs' (e.g. %s)" % (agree, total, off[:5]))


def test_groups(engine):
    print("\n== spacing groups: frozen capitals keep everything")
    f = synthetic_font()
    before = font_state(f)
    snap, _ms = read(f)
    groups = kg.GroupSet()
    caps = groups.add_group("Capitals", kg.MODE_FREEZE)
    capitals = [n for n in snap.names if snap.infos[n].case == ks.GSUppercase]
    groups.assign(capitals, caps.gid)
    opts = groups.opts_for(snap.names)
    context, result = solve_whole(engine, snap, None, opts)
    p = ka.plan(snap, result, True, frozen=groups.frozen_names())
    summary, point = ka.apply(f, snap, p)
    after = font_state(f)
    moved = [n for n in capitals if before["glyphs"][n] != after["glyphs"][n]]
    check(not moved, "frozen glyphs keep their outlines and advances (%d changed: %s)" % (len(moved), moved[:5]))
    keys = set(capitals) | set(k for k in before["groups"] if any(c in before["groups"][k] for c in capitals))
    changed = [k for k in set(before["kerning"]) | set(after["kerning"])
               if k[0] in keys and k[1] in keys and before["kerning"].get(k) != after["kerning"].get(k)]
    check(not changed, "the kerning between frozen glyphs stays (%d changed)" % len(changed))
    point.restore(overwrite=True)
    check(not diff_state(before, font_state(f)), "Revert after a frozen Apply puts everything back")
    result.close()
    context.close()
    # the font's lib keeps the groups as they are, whatever their text looks like: an id of digits alone (older
    # versions made one for about one group in a hundred), a name and glyph names that read as numbers; numbers
    # and flags come back as numbers also when a property list gives them as text
    kept = kg.GroupSet()
    kept.groups.append(kg.SpacingGroup("2025", kg.PALETTE[0], kg.MODE_SYMMETRIC, 0.25, 80.0, gid="0123456789"))
    kept.assign(["O", "1", "2.5"], "0123456789")
    kept.match_frozen = False
    kept.save(f)
    loaded = kg.GroupSet.load(f)
    fields = lambda s: [(g.gid, g.name, g.mode, g.looseness, g.force) for g in s.groups]
    check(fields(loaded) == fields(kept) and loaded.members == kept.members and not loaded.match_frozen,
          "the font's lib keeps the groups as they are, an id of digits alone and names that read as numbers too "
          "(%s; %s)" % (fields(loaded), sorted(loaded.members.items())))
    as_text = {"matchFrozen": "0", "groups": [{"id": "0123456789", "name": "G", "mode": "follow", "looseness": "0.5",
                                               "force": "90", "likeLeft": "n", "followSpacing": "0",
                                               "followKerning": "1"}],
               "members": {"0123456789": ["m"]}}
    s = kg.GroupSet.from_data(kg._plain(as_text))
    g = s.groups[0]
    check((s.match_frozen, g.gid, g.looseness, g.force, g.follow_spacing, g.follow_kerning, s.members)
          == (False, "0123456789", 0.5, 90.0, False, True, {"m": "0123456789"}),
          "numbers and flags given as text are read as such, the id kept as text")

    def number(text):
        try:
            float(text)
            return True
        except ValueError:
            return False

    ids = [kg.SpacingGroup("G", kg.PALETTE[0]).gid for _k in range(2000)]
    check(not any(number(x) for x in ids) and set(map(len, ids)) == {10},
          "a new group's id never reads as a number (2000 ids)")


def test_by_category(engine):
    """Groups by category: figures, punctuation, symbols and each script's
    letters but Latin get groups of their own, at the main settings; a second
    run adds nothing; a Looseness set on Punctuation opens the punctuation
    and leaves the letters' spacing nearly as it was."""
    print("\n== spacing groups by category")
    f = synthetic_font()
    f.newGlyph("percent").unicodes = [ord("%")]
    _box(f["percent"].getPen(), 60, 0, 600, 700)
    f["percent"].width = 660
    for name, cp in (("zhe-cy", 0x0436), ("de-cy", 0x0434), ("ef-cy", 0x0444), ("alpha", 0x03B1), ("beta", 0x03B2),
                     ("gamma", 0x03B3)):
        g = f.newGlyph(name)
        g.unicodes = [cp]
        g.width = 560
        _box(g.getPen(), 60, 0, 500, 500)
    snap, _ms = read(f)
    groups = kg.GroupSet()
    painted = groups.add_group("My figures")
    groups.assign(["zero", "one"], painted.gid)
    added = kg.by_category(groups, kg.snapshot_entries(snap))
    names = [n for n, _k in added]
    member = lambda n: groups.group_of(n).name if groups.group_of(n) is not None else None
    check(names[:3] == ["Figures", "Punctuation", "Symbols"] and "Cyrillic" in names and "Greek" in names,
          "groups by category: Figures, Punctuation, Symbols, then each script (%s)" % names)
    check(member("zero") == "My figures" and member("two") == "Figures" and member("period") == "Punctuation"
          and member("percent") == "Symbols" and member("zhe-cy") == "Cyrillic" and member("beta") == "Greek",
          "each glyph in the group of its kind, the painted ones where they were")
    check(all(member(n) is None for n in ("H", "a", "o", "aacute", "a.sc")), "Latin letters keep the main settings")
    check(all(abs(g.looseness) < 1e-9 and abs(g.force - 100.0) < 1e-9 for g in groups.groups),
          "new groups start at the main settings")
    check(sum(k for _n, k in kg.by_category(groups, kg.snapshot_entries(snap))) == 0, "a second run adds nothing")
    _c0, plain = solve_whole(engine, snap, None, groups.opts_for(snap.names))
    punct = next(g for g in groups.groups if g.name == "Punctuation")
    groups.update(punct.gid, looseness=0.6)
    _c1, opened = solve_whole(engine, snap, None, groups.opts_for(snap.names))
    i = snap.index
    grew = [n for n in ("period", "comma") if opened.metrics[i[n]].advance > plain.metrics[i[n]].advance + 1.0]
    letters = max(abs(opened.metrics[i[n]].advance - plain.metrics[i[n]].advance) for n in ("H", "O", "n", "o", "a"))
    check(grew == ["period", "comma"] and letters < 2.0,
          "Looseness +0.6 on Punctuation opens the period and comma (letters move %.1f units at most)" % letters)
    for r in (plain, opened, _c0, _c1):
        r.close()


def test_conflict(engine):
    print("\n== Revert keeps what was changed after Apply")
    f = synthetic_font()
    snap, _ms = read(f)
    context, result = solve_whole(engine, snap)
    p = ka.plan(snap, result, True)
    summary, point = ka.apply(f, snap, p)
    # the user moves H by hand after Apply
    h = f["H"]
    h.moveBy((7, 0))
    restorer = point.restorer(overwrite=False)
    while not restorer.step(1.0):
        if restorer.waiting:
            check(restorer.conflicts["glyphs"] >= 1, "Revert notices the glyph changed after Apply")
            restorer.resolve(overwrite=False)
    check(restorer.counts["kept_glyphs"] >= 1, "…and keeps that change when asked to")
    result.close()
    context.close()


def underline_font():
    """a–z, 0–9 and a period, each a body over an underline drawn exactly from
    its origin to its advance: every glyph touches its neighbours and none
    overlaps them; the figures share one advance."""
    f = fontshell.RFont()
    f.info.familyName, f.info.styleName = "Kinetikern Underline Test", "Regular"
    f.info.unitsPerEm, f.info.ascender, f.info.descender = 1000, 750, -250
    f.info.capHeight, f.info.xHeight = 700, 500
    glyphs = [(ch, ord(ch), 300 + 10 * (k % 7), (50, 0, 250 + 10 * (k % 7), 500))
              for k, ch in enumerate("abcdefghijklmnopqrstuvwxyz")]
    figures = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")
    glyphs += [(name, 0x30 + k, 560, (60, 0, 500, 700)) for k, name in enumerate(figures)]
    glyphs.append(("period", ord("."), 240, (70, 0, 170, 100)))
    for name, uni, width, body in glyphs:
        g = f.newGlyph(name)
        g.unicodes = [uni]
        g.width = width
        p = g.getPen()
        _box(p, *body)
        _box(p, 0, -120, width, -80)  # the underline, edge to edge
    f.lib["public.glyphOrder"] = list(f.keys())
    return f


def test_decorated(engine):
    """An underline drawn exactly from edge to edge: the detector finds no
    overlap, the decoration test finds the glyphs touch by construction, and
    Keep joins keeps every side that touches — figures and the period too —
    so no part of the line breaks."""
    print("\n== a design whose glyphs touch by construction")
    if not engine.features & kb.FEATURE_JOIN_DECORATED:
        check(False, "this engine build has no decoration test")
        return
    snap, _ms = read(underline_font())
    n = len(snap.names)
    kinds = bytearray(n)
    for i, name in enumerate(snap.names):
        if snap.specs[i].group in (kb.GROUP_LOWERCASE, kb.GROUP_UPPERCASE):
            cp = snap.infos[name].unicode
            kinds[i] = kb.JOINKIND_LOWER if cp is not None and 0x61 <= cp <= 0x7A else kb.JOINKIND_UPPER
    bands = engine.detect_joins(snap.packer, snap.upm, 500.0, kinds, [])
    check(not any(left or right for left, right in bands), "the detector finds no joins: nothing overlaps")
    check(engine.detect_decorated(snap.packer, snap.upm, kinds, []),
          "the decoration test finds the glyphs touch by construction")
    job = engine.prepare(snap.packer, snap.upm, joins=bands, join_kinds=kinds, current=[], keep_joins=True)
    job.wait(120.0)
    ctx = job.take()
    job.free()
    check(engine.join_decorated(ctx), "the join checker agrees")
    bits = engine.join_sides(ctx)
    both = kb.JOINSIDE_LEFT_KEPT | kb.JOINSIDE_RIGHT_KEPT
    kept = sum(1 for i in range(n) if bits[i] & both == both)
    check(kept == n, "every glyph keeps both sides, the figures and the period too (%d of %d)" % (kept, n))
    job = engine.solve(ctx, kb.make_params(threshold=5.0, fit_frozen=True), None)
    job.wait(300.0)
    res = job.take()
    job.free()
    st, _sides = engine.join_check(ctx, res)
    check(st["joins"] > 0 and st["broken"] == 0,
          "Keep joins keeps the line whole (%d of %d touching pairs kept)" % (st["kept"], st["joins"]))
    res.close()
    ctx.close()


def flush_font():
    """A script whose strokes meet exactly flush: each letter's exit stroke
    ends at its advance and the next letter's entry stroke starts at its
    origin, so the letters touch without overlapping."""
    f = fontshell.RFont()
    f.info.familyName, f.info.styleName = "Kinetikern Flush Test", "Regular"
    f.info.unitsPerEm, f.info.ascender, f.info.descender = 1000, 750, -250
    f.info.capHeight, f.info.xHeight = 700, 500
    for k, ch in enumerate("abcdefghijklmnopqrstuvwxyz"):
        w = 240 + 7 * ((k * 5) % 11)
        g = f.newGlyph(ch)
        g.unicodes = [ord(ch)]
        g.width = 200 + w
        p = g.getPen()
        _box(p, 0, 0, 100, 40)  # entry stroke, from the origin
        _box(p, 100, 0, 170, 500)
        _box(p, 170, 430, 30 + w, 500)
        _box(p, 30 + w, 0, 100 + w, 500)
        _box(p, 100 + w, 0, 200 + w, 40)  # exit stroke, to the advance
    g = f.newGlyph("period")
    g.unicodes = [ord(".")]
    g.width = 260
    _box(g.getPen(), 80, 0, 180, 100)
    f.lib["public.glyphOrder"] = list(f.keys())
    return f


def test_flush_joins(engine):
    """Letters that join by touching, without overlapping: the detector finds
    no joins, the touching rule finds the font connected, and Keep joins
    keeps every join."""
    print("\n== a script whose strokes meet flush")
    if not engine.features & kb.FEATURE_JOIN_CONTACT:
        check(False, "this engine build has no touching rule")
        return
    snap, _ms = read(flush_font())
    n = len(snap.names)
    kinds = bytearray(n)
    for i, name in enumerate(snap.names):
        if snap.specs[i].group in (kb.GROUP_LOWERCASE, kb.GROUP_UPPERCASE):
            cp = snap.infos[name].unicode
            kinds[i] = kb.JOINKIND_LOWER if cp is not None and 0x61 <= cp <= 0x7A else kb.JOINKIND_UPPER
    bands = engine.detect_joins(snap.packer, snap.upm, 500.0, kinds, [])
    check(not any(left or right for left, right in bands), "the detector finds no joins: nothing overlaps")
    joining, measured = engine.detect_contact(snap.packer, snap.upm, kinds, [])
    check(measured == 26 and joining == 26, "the touching rule: %d of %d letters join" % (joining, measured))
    check(not engine.detect_decorated(snap.packer, snap.upm, kinds, []), "not a decoration: there are no figures")
    job = engine.prepare(snap.packer, snap.upm, joins=bands, join_kinds=kinds, current=[], keep_joins=True)
    job.wait(120.0)
    ctx = job.take()
    job.free()
    job = engine.solve(ctx, kb.make_params(threshold=5.0, fit_frozen=True), None)
    job.wait(300.0)
    res = job.take()
    job.free()
    st, _sides = engine.join_check(ctx, res)
    check(st["joins"] >= 26 * 26 and st["broken"] == 0,
          "Keep joins keeps every flush join (%d of %d)" % (st["kept"], st["joins"]))
    res.close()
    ctx.close()


def partly_font(exits, y0, y1):
    """An alphabet of bodies 380 wide on 500 advances, 120 apart; the letters
    of `exits` carry a stroke from the body to the right between heights y0
    and y1, 20 units into the next letter."""
    f = fontshell.RFont()
    f.info.familyName, f.info.styleName = "Kinetikern Partly Test", "Regular"
    f.info.unitsPerEm, f.info.ascender, f.info.descender = 1000, 750, -250
    f.info.capHeight, f.info.xHeight = 700, 500
    for ch in "abcdefghijklmnopqrstuvwxyz":
        g = f.newGlyph(ch)
        g.unicodes = [ord(ch)]
        g.width = 500
        p = g.getPen()
        _box(p, 60, 0, 440, 500)
        if ch in exits:
            _box(p, 440, y0, 580, y1)
    g = f.newGlyph("period")
    g.unicodes = [ord(".")]
    g.width = 260
    _box(g.getPen(), 80, 0, 180, 100)
    f.lib["public.glyphOrder"] = list(f.keys())
    return f


def test_partly_joins(engine):
    """A hand that joins only in part: eleven letters, the stem letters among
    them, carry exit strokes. Too few for the detector and the touching rule;
    the test for hands that join in part finds it connected, and Keep joins
    keeps every join. Letters that touch only at the top do not join."""
    print("\n== a hand that joins in part")
    if not engine.features & kb.FEATURE_JOIN_PARTLY:
        check(False, "this engine build has no test for hands that join in part")
        return

    def arrays(snap):
        n = len(snap.names)
        kinds, letters = bytearray(n), bytearray(n)
        for i, name in enumerate(snap.names):
            if snap.specs[i].group in (kb.GROUP_LOWERCASE, kb.GROUP_UPPERCASE):
                cp = snap.infos[name].unicode
                lower = cp is not None and 0x61 <= cp <= 0x7A
                kinds[i] = kb.JOINKIND_LOWER if lower else kb.JOINKIND_UPPER
                letters[i] = cp if lower else 0
        return kinds, letters

    snap, _ms = read(partly_font("acdehilmntu", 150, 190))
    kinds, letters = arrays(snap)
    bands = engine.detect_joins(snap.packer, snap.upm, 500.0, kinds, [])
    check(not any(left or right for left, right in bands), "the detector finds no joins: 11 of 26 letters overlap")
    joining, measured = engine.detect_contact(snap.packer, snap.upm, kinds, [])
    check((joining, measured) == (11, 26), "the touching rule: %d of %d letters join, fewer than half" % (joining, measured))
    partly, counts = engine.detect_partly(snap.packer, snap.upm, 500.0, letters, [])
    check(partly and counts == (676, 286, 88, 88),
          "joins in part: %s (a–z pairs measured, joined; stem pairs measured, joined)" % (counts,))
    job = engine.prepare(snap.packer, snap.upm, joins=bands, join_kinds=kinds, current=[], keep_joins=True)
    job.wait(120.0)
    ctx = job.take()
    job.free()
    job = engine.solve(ctx, kb.make_params(threshold=5.0, fit_frozen=True), None)
    job.wait(300.0)
    res = job.take()
    job.free()
    st, _sides = engine.join_check(ctx, res)
    check(st["joins"] == 286 and st["broken"] == 0, "Keep joins keeps every join (%d of %d)" % (st["kept"], st["joins"]))
    res.close()
    ctx.close()
    snap, _ms = read(partly_font("fkvwxy", 460, 500))
    kinds, letters = arrays(snap)
    partly, counts = engine.detect_partly(snap.packer, snap.upm, 500.0, letters, [])
    check(not partly and counts[3] == 0,
          "letters that touch only at the top do not join: %s" % (counts,))


def test_figure_space(engine):
    """Proportional figures, no tabular forms, and a blank figure space as
    wide as the zero: Apply gives it the zero's new advance; Revert puts it
    back (apply_and_revert checks both)."""
    f = synthetic_font()
    for name in [n for n in f.keys() if n.split(".")[0] == "zero" and "." in n]:
        f.removeGlyph(name)  # no tabular forms
    for k, name in enumerate(("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")):
        f[name].width = 520 + 9 * k  # proportional
    f["figurespace"].width = f["zero"].width
    snap, _ms = read(f)
    check("zero" not in snap.fixed and "zero" not in getattr(snap, "tabular", ()),
          "proportional figures are not tabular and do not keep their advance (%s; %s)"
          % (sorted(snap.fixed)[:5], sorted(getattr(snap, "tabular", ()))[:5]))
    apply_and_revert(engine, f, "proportional figures")


def tabular_font():
    """The synthetic font with what a designer may have given its tabular glyphs: zero.tf in kerning groups of
    its own, kerned before the period and after T; the default figures (tabular: one width) kerned one to
    one."""
    f = synthetic_font()
    f.groups["public.kern1.tf"] = ["zero.tf"]
    f.groups["public.kern2.tf"] = ["zero.tf"]
    f.kerning[("public.kern1.tf", "period")] = -15
    f.kerning[("public.kern1.T", "public.kern2.tf")] = -12
    f.kerning[("one", "one")] = -24
    return f


def shared_tabular_font():
    """The synthetic font with proportional figures (each of its own width, kerned) and zero.tf in zero's kerning
    groups, as glyphsLib gives a suffixed glyph its base's groups; the groups kerned before the period and after
    T."""
    f = synthetic_font()
    for k, name in enumerate(("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")):
        f[name].width = 540 + 6 * k
    # round zeros, which kern
    for name, width in (("zero", 540), ("zero.tf", 600)):
        g = f[name]
        g.clear()
        _bowl(g.getPen(), width / 2.0, 350, width / 2.0 - 60, 350)
        g.width = width
    f.groups["public.kern1.zero"] = ["zero", "zero.tf"]
    f.groups["public.kern2.zero"] = ["zero", "zero.tf"]
    f.kerning[("public.kern1.zero", "period")] = -15
    f.kerning[("public.kern1.T", "public.kern2.zero")] = -12
    return f


def _kerned(result, i, n):
    """True if the solve kerned glyph i: in its kern mask, or with a value against any glyph."""
    every = list(range(n))
    return bool(bytes(result.kern_mask)[i]) or any(
        v == v for v in result.values([i] * n, every) + result.values(every, [i] * n))


def test_tabular(engine):
    """Tabular glyphs are left as they are: tabular figures by their suffix (zero.tf), and the default figures
    when they share one width, are read with both sides ruled fixed at their current values and out of the
    kerning (no longer as glyphs that keep their advance), so the solve keeps their sides and kerns none of
    them, and a whole-font Apply leaves their sidebearings, advances, kerning groups and kerning as they were.
    Revert is exact. Then zero.tf in kerning groups it shares with the proportional zero: the groups stay its own,
    zero leaves them, and no pair zero.tf makes changes its value (Replace and Add)."""
    print("\n== tabular glyphs left alone")
    f = tabular_font()
    before = copy.deepcopy(font_state(f))
    snap, _ms = read(f)
    tabular = set(ks.DEFAULT_FIGURES) | set(["zero.tf"])
    got, untouched = set(getattr(snap, "tabular", ())), set(getattr(snap, "untouched", ()))
    check(tabular <= got and tabular <= untouched and not tabular & snap.fixed,
          "zero.tf and the figures of one width are tabular and left as they are, not kept advances (tabular %s; "
          "untouched %s; kept advances %s)" % (sorted(got), sorted(untouched), sorted(snap.fixed)))
    off = []
    for name in sorted(tabular):
        spec = snap.specs[snap.index[name]]
        lsb, rsb = snap.engine_sides(name)
        if (spec.lsb_rule, spec.rsb_rule) != (kb.RULE_FIXED, kb.RULE_FIXED) or abs(spec.lsb_value - lsb) > 1e-9 \
                or abs(spec.rsb_value - rsb) > 1e-9 or spec.flags & (kb.GLYPH_KERN | kb.GLYPH_FIXED_ADVANCE):
            off.append((name, spec.lsb_rule, spec.rsb_rule, spec.lsb_value, spec.rsb_value, spec.flags))
    check(not off, "both sides ruled fixed at their current values, out of the kerning (GLYPH_KERN off) (%d "
                   "otherwise, e.g. %s)" % (len(off), off[:3]))
    context, result = solve_whole(engine, snap)
    n = len(snap.names)
    moved, kerned = [], []
    for name in sorted(tabular):
        i = snap.index[name]
        m, spec = result.metrics[i], snap.specs[i]
        if not m.valid or abs(m.lsb - spec.lsb_value) > 1e-9 or abs(m.rsb - spec.rsb_value) > 1e-9 or \
                abs(m.advance - spec.advance) > 1e-9:
            moved.append((name, m.lsb, m.rsb, m.advance))
        if _kerned(result, i, n):
            kerned.append(name)
    check(not moved and not kerned, "the solve keeps their sides and advances and kerns none of them (%d moved, "
                                    "e.g. %s; kerned %s)" % (len(moved), moved[:3], kerned[:5]))
    p = ka.plan(snap, result, True)
    keys = tabular | set(["public.kern1.tf", "public.kern2.tf"])
    planned = [name for name in sorted(tabular)
               if name in p.metrics or name in p.groups_to_set or name in p.groups_to_move]
    entries = [(a, b) for a, b, _v in p.kerning if a in keys or b in keys]
    removed = [(a, b) for a, b in p.removals if a in keys or b in keys]
    check(not planned and not entries and not removed,
          "the plan has nothing for them: no sides, no group, no kerning, none of theirs removed (%s; %s; %s)"
          % (planned[:3], entries[:3], removed[:3]))
    summary, point = ka.apply(f, snap, p)
    check(summary["ok"] and not summary.get("error"),
          "Apply reads back as planned (examples %s)" % (summary["examples"][:3],))
    after = font_state(f)
    changed = [name for name in sorted(tabular) if after["glyphs"][name] != before["glyphs"][name]]
    left_was, right_was, _d = ks.kerning_group_maps(before["groups"])
    left_now, right_now, _d = ks.kerning_group_maps(after["groups"])
    regrouped = [(name, left_was.get(name), right_was.get(name), left_now.get(name), right_now.get(name))
                 for name in sorted(tabular)
                 if (left_was.get(name), right_was.get(name)) != (left_now.get(name), right_now.get(name))]
    rekerned = [(k, before["kerning"].get(k), after["kerning"].get(k))
                for k in sorted(set(before["kerning"]) | set(after["kerning"]))
                if (k[0] in keys or k[1] in keys) and before["kerning"].get(k) != after["kerning"].get(k)]
    check(not changed and not regrouped and not rekerned,
          "after a whole-font Apply their outlines, sidebearings and advances, kerning groups (zero.tf's own, none "
          "for the figures) and kerning are as they were (%d changed, e.g. %s; groups %s; kerning %s)"
          % (len(changed), changed[:3], regrouped[:3], rekerned[:3]))
    point.restore(overwrite=False)
    diff = diff_state(before, font_state(f))
    check(not diff, "Revert puts every glyph, the kerning and the groups back exactly (%d differences, e.g. %s)"
          % (len(diff), diff[:4]))
    result.close()
    context.close()

    # a kerning group zero.tf shares with the proportional zero: it stays zero.tf's (the engine keeps it its own,
    # kk3_bridge.keeps_kerning, as for a Leave alone group's glyphs), zero leaves it for a class of its own, and
    # every pair zero.tf makes with any glyph, by the UFO's precedence, keeps its value, with Replace and without
    for replace in (True, False):
        how = "Replace" if replace else "Add"
        f = shared_tabular_font()
        before = copy.deepcopy(font_state(f))
        snap, _ms = read(f)
        n = len(snap.names)
        t, z = snap.index["zero.tf"], snap.index["zero"]
        keeping = kb.keeps_kerning(snap.names, snap.specs, snap.untouched)
        check("zero" not in snap.untouched and keeping == frozenset([t]),
              "%s: zero is kerned, and zero.tf, which shares its kerning groups, keeps its kerning (%s)"
              % (how, sorted(snap.names[i] for i in keeping)))
        opts = [(False, 0.0, 1.0, 0, kb.NONE, kb.NONE, 0, False, i in keeping) for i in range(n)]
        context, result = solve_whole(engine, snap, glyph_opts=opts)
        rc, lc = result.glyph_right_class, result.glyph_left_class
        check(rc[z] != rc[t] and lc[z] != lc[t] and _kerned(result, z, n) and not _kerned(result, t, n),
              "%s: the engine gives zero classes of its own and kerns it, zero.tf none (right classes %s %s, left "
              "%s %s)" % (how, rc[z], rc[t], lc[z], lc[t]))
        p = ka.plan(snap, result, replace)
        keys = set(["zero.tf", "public.kern1.zero", "public.kern2.zero"])
        entries = [(a, b) for a, b, _v in p.kerning if a in keys or b in keys]
        removed = [(a, b) for a, b in p.removals if a in keys or b in keys]
        moved = p.groups_to_move.get("zero")
        check(not entries and not removed and moved is not None and None not in moved
              and "zero.tf" not in p.groups_to_set and "zero.tf" not in p.groups_to_move,
              "%s: the plan writes and removes no pair of zero.tf's groups, and moves zero out of both (entries %s; "
              "removals %s; zero to %s)" % (how, entries[:3], removed[:3], moved))
        names = sorted(f.keys())
        was = dict(((a, b), ufo_kern(f, a, b)) for a in names for b in names if "zero.tf" in (a, b))
        summary, point = ka.apply(f, snap, p)
        check(summary["ok"] and not summary.get("error"),
              "%s: Apply reads back as planned (examples %s)" % (how, summary["examples"][:3]))
        now = dict(((a, b), ufo_kern(f, a, b)) for a in names for b in names if "zero.tf" in (a, b))
        changed = [(k, was[k], now[k]) for k in sorted(was) if was[k] != now[k]]
        groups = font_state(f)["groups"]
        check(not changed and groups.get("public.kern1.zero") == ["zero.tf"]
              and groups.get("public.kern2.zero") == ["zero.tf"] and f["zero.tf"].width == 600,
              "%s: after Apply zero.tf's %d pairs with every glyph keep their values (T zero.tf %s, zero.tf period "
              "%s), its groups hold it alone (%d changed, e.g. %s; groups %s, %s)"
              % (how, len(was), now[("T", "zero.tf")], now[("zero.tf", "period")], len(changed), changed[:3],
                 groups.get("public.kern1.zero"), groups.get("public.kern2.zero")))
        point.restore(overwrite=False)
        diff = diff_state(before, font_state(f))
        check(not diff, "%s: Revert is exact (%d differences, e.g. %s)" % (how, len(diff), diff[:4]))
        result.close()
        context.close()


def mono_font():
    """A monospaced design: every glyph 600 units wide, the i, the l and the U drawn off the middle of their
    advance, five figures (tabular by their one width), and a kerning pair the designer left; Uacute built as
    Glyphs aligns it (U at the origin, the acute over it) and Ugrave drawn, its metrics keys following U."""
    f = fontshell.RFont()
    f.info.familyName, f.info.styleName = "Kinetikern Mono Test", "Regular"
    f.info.unitsPerEm, f.info.ascender, f.info.descender = 1000, 750, -250
    f.info.capHeight, f.info.xHeight = 700, 500
    shapes = [("space", " ", ()), ("i", "i", ((100, 0, 180, 500), (100, 600, 180, 690))),
              ("l", "l", ((380, 0, 460, 720),)),
              ("n", "n", ((70, 0, 150, 500), (400, 0, 480, 420), (150, 420, 480, 500))),
              ("m", "m", ((20, 0, 90, 500), (265, 0, 335, 450), (510, 0, 580, 450), (90, 430, 580, 500))),
              ("H", "H", ((60, 0, 140, 700), (460, 0, 540, 700), (140, 320, 460, 400))),
              ("period", ".", ((250, 0, 350, 100),))]
    shapes += [(name, chr(0x30 + k), ((90 + 5 * k, 0, 510 - 5 * k, 700),))
               for k, name in enumerate(ks.DEFAULT_FIGURES[:5])]
    for name, ch, boxes in shapes:
        g = f.newGlyph(name)
        g.unicodes = [ord(ch)]
        g.width = 600
        pen = g.getPen()
        for b in boxes:
            _box(pen, *b)
    g = f.newGlyph("o")
    g.unicodes = [ord("o")]
    g.width = 600
    _bowl(g.getPen(), 300, 250, 230, 260)
    u_boxes = ((30, 0, 110, 700), (370, 0, 450, 700), (110, 0, 370, 80))
    for name, cp, boxes, width in (("U", ord("U"), u_boxes, 600), ("acutecomb", 0x301, ((-60, 760, 40, 860),), 0),
                                   ("Ugrave", 0xD9, u_boxes + ((180, 760, 280, 860),), 600)):
        g = f.newGlyph(name)
        g.unicodes = [cp]
        g.width = width
        pen = g.getPen()
        for b in boxes:
            _box(pen, *b)
    f["Ugrave"].lib["com.schriftgestaltung.Glyphs.glyph.leftMetricsKey"] = "=U"
    f["Ugrave"].lib["com.schriftgestaltung.Glyphs.glyph.rightMetricsKey"] = "=U"
    g = f.newGlyph("Uacute")
    g.unicodes = [0xDA]
    g.width = 600
    g.appendComponent("U", (0, 0))
    g.appendComponent("acutecomb", (240, 0))
    f.kerning[("i", "l")] = -10
    f.lib["public.glyphOrder"] = list(f.keys())
    return f


def test_monospace(engine):
    """Monospaced (the font read as a monospaced design, SnapshotReader's monospace): every spacing glyph keeps
    its advance and is out of the kerning, the tabular figures too (balanced like the rest, not left as they
    are); the solve balances each glyph in its advance (the i and the l drawn off the middle come out centred),
    keeps every advance and kerns nothing; Apply moves the glyphs within their advances and writes no kerning,
    moves an aligned composite (Uacute) and a glyph whose metrics keys follow U (Ugrave) with U, by U's whole
    units, their advances kept (the composite's U back at the origin, still aligned when read again), and
    leaves the word space as it is whatever the word space setting; Revert is exact."""
    print("\n== a monospaced design")
    f = mono_font()
    before = copy.deepcopy(font_state(f))
    plain = read(f)[0]
    proportional = read(synthetic_font())[0]
    share, common = getattr(plain, "monospace_share", 0.0), getattr(plain, "common_advance", None)
    other = getattr(proportional, "monospace_share", 0.0)
    check(not getattr(plain, "monospace", True) and share == 1.0 and common == 600 and 0.0 < other < 0.8,
          "read as it is: all its glyphs share the commonest advance (%.0f %% at %s), against %.0f %% of the "
          "synthetic font's" % (100.0 * share, common, 100.0 * other))
    snap = ks.SnapshotReader(f, monospace=True).read_all()
    off = [name for i, name in enumerate(snap.names) if name not in snap.pinned and
           (not snap.specs[i].flags & kb.GLYPH_FIXED_ADVANCE or snap.specs[i].flags & kb.GLYPH_KERN)]
    figures = [name for name in ks.DEFAULT_FIGURES if name in snap.index]
    check(getattr(snap, "monospace", False) and set(snap.names) <= snap.fixed and not off and len(figures) == 5
          and not getattr(snap, "untouched", ()),
          "read monospaced: every spacing glyph keeps its advance (GLYPH_FIXED_ADVANCE) and is out of the kerning, "
          "the tabular figures too (%d glyphs, %d otherwise, e.g. %s; left as they are: %s)"
          % (len(snap.names), len(off), off[:3], sorted(getattr(snap, "untouched", ()))))
    context, result = solve_whole(engine, snap)
    changed = [(spec.name, spec.advance, result.metrics[i].advance) for i, spec in enumerate(snap.specs)
               if result.metrics[i].valid and abs(result.metrics[i].advance - spec.advance) > 1e-6]
    kerned = sum(1 for b in bytes(result.kern_mask) if b)
    check(not changed and result.entry_count == 0 and not kerned,
          "the solve keeps every advance and kerns nothing (%d advances changed, e.g. %s; %d entries, %d glyphs "
          "kerned)" % (len(changed), changed[:3], result.entry_count, kerned))
    sides = []
    for name in ("i", "l"):
        info, m = snap.infos[name], result.metrics[snap.index[name]]
        sides.append((name, info.lsb, info.rsb, m.lsb, m.rsb))
    check(all(abs(s[3] - s[4]) <= 1.0 for s in sides),
          "each glyph balanced in its advance: %s" % ", ".join("the %s %g/%g → %.1f/%.1f" % s for s in sides))
    widths = dict((name, f[name].width) for name in f.keys())
    layer = f.naked().layers.defaultLayer
    lsb_was = dict((name, ks.ink_metrics(layer[name], layer)[0]) for name in ("U", "Uacute", "Ugrave"))
    rules = [(snap.specs[snap.index[name]].lsb_rule, snap.specs[snap.index[name]].rsb_rule)
             for name in ("Uacute", "Ugrave")]
    check("Uacute" in snap.aligned and rules == [(kb.RULE_FOLLOW_SAME, kb.RULE_FOLLOW_SAME)] * 2,
          "Uacute is an aligned composite and Ugrave's keys follow U: both sides follow U (%s)" % (rules,))
    arg = word_space_arg(snap, mode="convention")
    p = ka.plan(snap, result, True, word_space=arg)
    planned = dict((name, p.metrics.get(name)) for name in ("U", "Uacute", "Ugrave"))
    check(arg is not None and "space" not in p.spaces and all(planned.values())
          and set(["Uacute", "Ugrave"]) <= p.keep_width,
          "the plan moves Uacute and Ugrave with U, their advances kept, and leaves the word space ('as designers "
          "set it') (%s; spaces %s)" % (planned, sorted(p.spaces)))
    summary, point = ka.apply(f, snap, p)
    after = font_state(f)
    widened = [(name, widths[name], f[name].width) for name in f.keys() if f[name].width != widths[name]]
    check(summary["ok"] and not summary.get("error") and not widened and after["kerning"] == before["kerning"]
          and after["groups"] == before["groups"],
          "Apply: every advance as it was, no kerning written or removed, no groups (%d advances changed, e.g. %s; "
          "kerning %s)" % (len(widened), widened[:3], sorted(after["kerning"].items())[:3]))
    layer = f.naked().layers.defaultLayer
    off = []
    for name in ("i", "l"):
        m = result.metrics[snap.index[name]]
        lsb, rsb, _w = ks.ink_metrics(layer[name], layer)
        if lsb is None or abs(lsb - m.lsb) > 1.01 or abs(rsb - m.rsb) > 1.01:
            off.append((name, lsb, rsb, round(m.lsb, 1), round(m.rsb, 1)))
    check(not off, "…the i and the l centred in their advances in the font, where the result puts them (%s)" % off)
    moved = dict((name, ks.ink_metrics(layer[name], layer)[0] - lsb_was[name]) for name in lsb_was)
    base = [tuple(c.offset) for c in f["Uacute"].components if c.baseGlyph == "U"]
    again = ks.SnapshotReader(f, monospace=True).read_all()
    check(moved["U"] and moved["Uacute"] == moved["U"] and moved["Ugrave"] == moved["U"] and base == [(0, 0)]
          and "Uacute" in again.aligned and f["Uacute"].width == 600 and f["Ugrave"].width == 600,
          "…Uacute and Ugrave moved with U (%s), their advances kept, the composite's U at %s and Uacute aligned "
          "when read again (%s)" % (moved, base, "Uacute" in again.aligned))
    point.restore(overwrite=False)
    diff = diff_state(before, font_state(f))
    check(not diff, "Revert puts every glyph, the kerning and the groups back exactly (%d differences, e.g. %s)"
          % (len(diff), diff[:4]))
    result.close()
    context.close()


def test_non_exporting(engine):
    """Non-exporting glyphs (the font's public.skipExportGlyphs): out of the spacing set by default, and the
    sample text cannot name them; read with Non-exporting glyphs on (SnapshotReader's non_exporting) they are
    spaced and kerned with the rest and named by /name only: never by a character (the character map stays the
    exporting glyphs'). A whole-font Apply leaves them as they are without the option, writes them with it (a
    composite built on one held as drawn), and Revert is exact."""
    print("\n== non-exporting glyphs")
    f = synthetic_font()
    g = f.newGlyph("Q")
    g.unicodes = [ord("Q")]
    g.width = 760
    pen = g.getPen()
    _bowl(pen, 380, 350, 320, 360)
    _box(pen, 420, -120, 520, 80)
    g = f.newGlyph("H.alt")  # unencoded
    g.width = 720
    pen = g.getPen()
    for b in ((80, 0, 180, 700), (540, 0, 640, 700), (180, 330, 540, 410)):
        _box(pen, *b)
    skipped = set(["Q", "H.alt"])
    f.lib["public.skipExportGlyphs"] = sorted(skipped)
    f.lib["public.glyphOrder"] = list(f.keys())
    snap = read(f)[0]
    check(not skipped & set(snap.names) and not skipped & snap.export_names and "Q" not in snap.char_map
          and not getattr(snap, "non_exporting", None),
          "by default they are not spaced and the sample text cannot name them (spaced %s; nameable %s)"
          % (sorted(skipped & set(snap.names)), sorted(skipped & snap.export_names)))
    every = ks.SnapshotReader(f, non_exporting=True).read_all()
    check(set(every.names) - set(snap.names) == skipped and skipped <= every.export_names
          and set(getattr(every, "non_exporting", ())) == skipped,
          "with Non-exporting glyphs they are in the spacing set too, listed as non-exporting (%s; %s)"
          % (sorted(set(every.names) - set(snap.names)), sorted(getattr(every, "non_exporting", ()))))
    toks = ks.tokenize("/Q Q/H.alt", every)
    check(every.char_map == snap.char_map and toks == ["Q", ks.MISSING, "H.alt"],
          "…named by /name only, never by a character (Q is not in the character map; /Q Q/H.alt gives %s)"
          % (toks,))
    context, result = solve_whole(engine, every)
    spaced = [name for name in sorted(skipped)
              if result.metrics[every.index[name]].valid and bytes(result.kern_mask)[every.index[name]]]
    check(spaced == sorted(skipped), "…and spaced and kerned like the rest (%s)" % spaced)
    result.close()
    context.close()
    # through Apply: left as they are when read without them; written when read with them (sides, and kerning
    # through classes or pairs), a composite built on one held as drawn; Revert exact either way
    g = f.newGlyph("Qcomp")  # built on Q, wider than Q: spaced as a glyph of its own, not aligned with Q
    g.width = 800
    g.appendComponent("Q", (20, 0))
    f.lib["public.glyphOrder"] = list(f.keys())
    layer = f.naked().layers.defaultLayer
    for on in (False, True):
        how = "with Non-exporting glyphs" if on else "without them"
        before = copy.deepcopy(font_state(f))
        drawn = outline(layer, "Qcomp")
        snap = ks.SnapshotReader(f, non_exporting=on).read_all()
        context, result = solve_whole(engine, snap)
        p = ka.plan(snap, result, True)
        planned = sorted(name for name in skipped if name in p.metrics)
        kerning = [(a, b) for a, b, _v in p.kerning if a in skipped or b in skipped] + \
            sorted(name for name in skipped if name in p.groups_to_set)
        summary, point = ka.apply(f, snap, p)
        changed = sorted(name for name in skipped if glyph_state(f[name]) != before["glyphs"][name])
        rigid = shifted_only(drawn, outline(layer, "Qcomp")) is not None
        if on:
            check(summary["ok"] and planned == sorted(skipped) and kerning and changed == sorted(skipped) and rigid,
                  "%s, Apply writes them (sides %s; kerning: %s) and keeps Qcomp, built on Q, as drawn"
                  % (how, planned, kerning[:3]))
        else:
            check(summary["ok"] and not planned and not kerning and not changed and rigid,
                  "%s, Apply leaves them as they are, Qcomp, built on Q, as drawn (sides %s, kerning %s, changed %s)"
                  % (how, planned, kerning[:3], changed))
        point.restore(overwrite=False)
        diff = diff_state(before, font_state(f))
        check(not diff, "%s, Revert is exact (%d differences, e.g. %s)" % (how, len(diff), diff[:4]))
        result.close()
        context.close()


def modes_font():
    """The synthetic font with an L, a glyph whose two sides differ."""
    f = synthetic_font()
    g = f.newGlyph("L")
    g.unicodes = [ord("L")]
    g.width = 580
    pen = g.getPen()
    _box(pen, 80, 0, 170, 700)
    _box(pen, 170, 0, 540, 90)
    f.lib["public.glyphOrder"] = list(f.keys())
    return f


def test_spacing_modes(engine):
    """Spacing groups that space symmetrically or leave their glyphs alone (the Mode pop-up's Space
    symmetrically and Leave alone). Space symmetrically: spaced as Space, then each glyph's two sides take
    their mean (GroupSet.opts_for's 8th element, kk3_bridge's GLYPHOPT_SYMMETRIC), so its advance stays and its
    sides are equal, with the designer harness too (its two corrections averaged), and in the font after Apply
    to the unit. Leave alone: frozen, and left out of the kern mask (as the window builds it from
    unkerned_names): its glyphs keep their sides, kerning groups and kerning through Apply. Symmetric glyphs
    finds the O and not the L. The font's lib keeps the modes. Revert is exact."""
    print("\n== spacing groups: Space symmetrically, Leave alone")
    menu = dict(kg.MODE_MENU)
    check(menu.get(kg.MODE_SYMMETRIC) == "Space symmetrically" and menu.get(kg.MODE_LEAVE) == "Leave alone",
          "the Mode pop-up offers Space symmetrically and Leave alone (%s)" % ", ".join(w for _m, w in kg.MODE_MENU))
    if not engine.features & kb.FEATURE_SYMMETRIC:
        check(False, "this engine build cannot space glyphs symmetrically")
        return
    f = modes_font()
    before = copy.deepcopy(font_state(f))
    snap, _ms = read(f)
    found = kg.symmetric_glyphs(snap)
    check("O" in found and "H" in found and "L" not in found and "a" not in found,
          "Symmetric glyphs finds the O and the H, not the L or the a (%s)" % found)
    check(kg.symmetric_glyphs(snap, ["O", "L", "a"]) == ["O"], "…and within a selection of O, L and a, the O")
    groups = kg.GroupSet()
    symmetric = groups.add_group("Symmetric", kg.MODE_SYMMETRIC)
    members = ["O", "o", "a", "f"]  # two drawn symmetric, and two a designer may put in by hand
    groups.assign(members, symmetric.gid)
    alone = groups.add_group("Left alone", kg.MODE_LEAVE)
    left = ["T", "V"]
    groups.assign(left, alone.gid)
    check(symmetric.symmetric and not symmetric.frozen and symmetric.kerned and alone.frozen and not alone.kerned
          and groups.frozen_names() == set(left) and groups.unkerned_names() == set(left),
          "Leave alone: frozen and never kerned (frozen %s, unkerned %s); Space symmetrically: spaced and kerned"
          % (sorted(groups.frozen_names()), sorted(groups.unkerned_names())))
    at = snap.index
    opts = groups.opts_for(snap.names)
    packed = kb.pack_glyph_opts(opts)
    check(all(len(opts[at[n]]) == 8 and opts[at[n]][7] and packed[at[n]].flags == kb.GLYPHOPT_SYMMETRIC
              for n in members)
          and all(opts[at[n]][0] and packed[at[n]].flags == kb.GLYPHOPT_FROZEN for n in left)
          and not any(o[7] for k, o in enumerate(opts) if snap.names[k] not in members),
          "GroupSet.opts_for: the symmetric flag (its 8th element) on the symmetric glyphs alone, packed as "
          "GLYPHOPT_SYMMETRIC; the glyphs left alone frozen")
    # the window's kern mask: every glyph but those left alone (kk3_window._kern_mask)
    mask = snap.kern_mask([name for name in snap.names if name not in groups.unkerned_names()])
    as_space = [tuple(o[:7]) + (False,) for o in opts]  # the same groups, the symmetric one spaced as Space
    c0, spaced = solve_whole(engine, snap, None, as_space, mask)
    c1, res = solve_whole(engine, snap, None, opts, mask)
    rows, uneven, wider = [], [], []
    for name in members:
        i = at[name]
        a, b = spaced.metrics[i], res.metrics[i]
        rows.append("%s %.1f/%.1f → %.1f/%.1f" % (name, a.lsb, a.rsb, b.lsb, b.rsb))
        if not b.valid or abs(b.lsb - b.rsb) > 1e-6:
            uneven.append(name)
        if abs(b.advance - a.advance) > 1e-6:
            wider.append((name, a.advance, b.advance))
    unequal = [name for name in members if abs(spaced.metrics[at[name]].lsb - spaced.metrics[at[name]].rsb) > 1.0]
    check(not uneven and not wider and unequal,
          "Space symmetrically: both sides equal, each advance as Space gives it (%s; uneven %s; advances changed "
          "%s; spaced as Space, %s would have two sides)" % ("; ".join(rows), uneven, wider[:2], unequal))
    n = len(snap.names)
    moved, kerned = [], []
    for name in left:
        i = at[name]
        m, spec = res.metrics[i], snap.specs[i]
        if not m.valid or abs(m.lsb - spec.cur_lsb) > 1e-6 or abs(m.rsb - spec.cur_rsb) > 1e-6:
            moved.append((name, m.lsb, spec.cur_lsb, m.rsb, spec.cur_rsb))
        if _kerned(res, i, n):
            kerned.append(name)
    check(not moved and not kerned, "Leave alone: T and V keep their sides (frozen) and, out of the kern mask, are "
                                    "kerned with no glyph (moved %s; kerned %s)" % (moved[:2], kerned))
    # the designer harness as the window gives it: its two side corrections averaged for the symmetric glyphs
    frozen = frozenset(i for i, o in enumerate(opts) if o[0])
    harness = kh.Plan(snap, 0.0, 1.0, frozen=frozen)
    sym = [i for i, o in enumerate(opts) if o[7] and not o[0]]
    harness.symmetrize(sym)
    c2, with_harness = solve_whole(engine, snap, harness, opts, mask)
    uneven = [(snap.names[i], round(with_harness.metrics[i].lsb, 3), round(with_harness.metrics[i].rsb, 3))
              for i in sym if abs(with_harness.metrics[i].lsb - with_harness.metrics[i].rsb) > 1e-6]
    check(all(harness.sides[i][0] == harness.sides[i][1] for i in sym) and not uneven,
          "with the designer harness, its two side corrections averaged (kk3_harness.Plan.symmetrize): equal sides "
          "still (%s)" % uneven[:3])
    for x in (spaced, with_harness, c0, c2):
        x.close()
    p = ka.plan(snap, res, True, frozen=groups.frozen_names())
    summary, point = ka.apply(f, snap, p)
    check(summary["ok"] and not summary.get("error"),
          "Apply reads back as planned (examples %s)" % (summary["examples"][:3],))
    layer = f.naked().layers.defaultLayer
    sides = dict((name, ks.ink_metrics(layer[name], layer)[:2]) for name in members)
    check(all(abs(sides[name][0] - sides[name][1]) <= 1.0 + 1e-9 for name in members),
          "after Apply the symmetric glyphs' sidebearings are equal, to the unit (%s)"
          % ", ".join("%s %g/%g" % (name, sides[name][0], sides[name][1]) for name in members))
    after = font_state(f)
    was = modes_font()
    left_was, right_was, _d = ks.kerning_group_maps(before["groups"])
    left_now, right_now, _d = ks.kerning_group_maps(after["groups"])
    changed = [name for name in left if after["glyphs"][name] != before["glyphs"][name]]
    regrouped = [name for name in left
                 if (left_was.get(name), right_was.get(name)) != (left_now.get(name), right_now.get(name))]
    rekerned = [(a, b) for name in left for x in f.keys() for a, b in ((name, x), (x, name))
                if ufo_kern(f, a, b) != ufo_kern(was, a, b)]
    check(not changed and not regrouped and not rekerned,
          "Leave alone after Apply: T and V as they were, in the groups they were in (T in its own), every pair "
          "of theirs kerned as before (changed %s; regrouped %s; %d pairs otherwise, e.g. %s)"
          % (changed, regrouped, len(rekerned), rekerned[:3]))
    point.restore(overwrite=False)
    diff = diff_state(before, font_state(f))
    check(not diff, "Revert puts every glyph, the kerning and the groups back exactly (%d differences, e.g. %s)"
          % (len(diff), diff[:4]))
    res.close()
    c1.close()
    groups.save(f)
    loaded = kg.GroupSet.load(f)
    modes = lambda s: sorted((g.name, g.mode) for g in s.groups)
    check(modes(loaded) == modes(groups) and loaded.members == groups.members,
          "the font's lib keeps the groups, their modes and their glyphs (%s)" % modes(loaded))


def test_italic_frames(engine):
    """Follow and Space symmetrically on an italic measured along its slant (italic_font, 12°): the engine makes
    a follower's sides its glyph's, and a symmetric glyph's two sides equal, in its own frame (the outlines
    sheared upright: Result.engine_metrics); in the font's frame (Result.metrics) they differ by each glyph's
    frame offset, and after Apply the ink sides differ as the preview shows them there, within a unit (each side
    moves by whole units). What the self-tests' Follow and modes stages hold an italic to."""
    print("\n== an italic measured along its slant: Follow and Space symmetrically")
    if not engine.features & kb.FEATURE_SYMMETRIC:
        check(False, "this engine build cannot space glyphs symmetrically")
        return
    f = italic_font(12.0)
    before = copy.deepcopy(font_state(f))
    snap, _ms = read(f)
    check(snap.slant_source == "declared", "read along its slant (%r)" % snap.slant_source)
    groups = kg.GroupSet()
    follows = (("comma", "period", "period"), ("x", "", "n"))
    for name, like_l, like_r in follows:
        g = groups.add_group(name, kg.MODE_FOLLOW)
        groups.update(g.gid, like_left=like_l, like_right=like_r)
        groups.assign([name], g.gid)
    members = ["O", "o"]
    symmetric = groups.add_group("Symmetric", kg.MODE_SYMMETRIC)
    groups.assign(members, symmetric.gid)
    context, result = solve_whole(engine, snap, None, groups.opts_for(snap.names))
    at, em, fm = snap.index, result.engine_metrics, result.metrics
    want, off = {}, []
    for name, like_l, like_r in follows:
        i = at[name]
        for like, side in ((like_l, 0), (like_r, 1)):
            if like:
                k = at[like]
                mine, theirs = (em[i].lsb, em[k].lsb) if side == 0 else (em[i].rsb, em[k].rsb)
                if mine != theirs:
                    off.append((name, side, mine, theirs))
                want[(name, like, side)] = (fm[i].lsb - fm[k].lsb) if side == 0 else (fm[i].rsb - fm[k].rsb)
    for name in members:
        i = at[name]
        if abs(em[i].lsb - em[i].rsb) > 1e-6:
            off.append((name, "symmetric", em[i].lsb, em[i].rsb))
        want[(name, name, 2)] = fm[i].lsb - fm[i].rsb
    framed = [key for key, d in want.items() if abs(d) > 0.5]
    check(not off and framed,
          "in the engine's frame the followers' sides are their glyphs' and the symmetric glyphs' two sides equal; "
          "in the font's frame %d of %d differ (%s)" % (len(framed), len(want), off[:3]))
    p = ka.plan(snap, result, True, following=dict((n, (l, r)) for n, (l, r, _s, k) in groups.followers().items()
                                                    if k))
    summary, point = ka.apply(f, snap, p)
    layer = f.naked().layers.defaultLayer
    apart = []
    for (name, like, side), d in sorted(want.items()):
        mine = ks.ink_metrics(layer[name], layer)
        if side == 2:
            got = mine[0] - mine[1]
        else:
            theirs = ks.ink_metrics(layer[like], layer)
            got = mine[side] - theirs[side]
        if abs(got - d) > 1.0 + 1e-6:
            apart.append((name, like, side, round(got, 2), round(d, 2)))
    check(summary["ok"] and not apart,
          "after Apply the ink sides differ as the preview shows them in the font's frame, within a unit (%s)"
          % (apart[:3],))
    point.restore(overwrite=False)
    diff = diff_state(before, font_state(f))
    check(not diff, "Revert is exact (%d differences, e.g. %s)" % (len(diff), diff[:4]))
    result.close()
    context.close()


def test_glyph_kinds():
    """Glyphs the snapshot reads as Glyphs' glyph database has them: the florin a currency sign, the ordinal
    indicators letters of the minor case (spaced in the lowercase rhythm), an old private-use name of a form of
    another glyph (commasuperior, by the AGL U+F6E2) as that glyph is, and an unencoded right-to-left form
    (beh-ar.init, alef-hb.ss01) right to left as the glyph its name extends, its sidebearings kept, a ligature
    (lam_alef-ar) as its first part's script."""
    print("\n== kinds of glyphs: currency, minor case, old private-use forms, right-to-left forms")
    florin = ks.glyph_category("florin", 0x192)
    ordinal = ks.glyph_category("ordfeminine", 0xAA)
    check(florin == ("Symbol", "Currency", 0) and ordinal[0] == "Letter" and ordinal[2] == ks.GSMinor,
          "the florin is a currency sign %s, ª a letter of the minor case %s" % (florin, ordinal))
    f = synthetic_font()
    for name, cp, boxes in (("ordfeminine", 0xAA, ((60, 400, 300, 700),)),
                            ("commasuperior", None, ((80, 500, 180, 700),)),
                            ("beh-ar", 0x628, ((40, 0, 560, 80),)), ("beh-ar.init", None, ((0, 0, 360, 80),)),
                            ("lam-ar", 0x644, ((100, 0, 180, 700),)), ("lam_alef-ar", None, ((60, 0, 500, 700),)),
                            ("alef-hb", 0x5D0, ((60, 0, 540, 560),)), ("alef-hb.ss01", None, ((60, 0, 540, 560),))):
        g = f.newGlyph(name)
        g.width = 600
        if cp is not None:
            g.unicodes = [cp]
        for b in boxes:
            _box(g.getPen(), *b)
    f.lib["public.glyphOrder"] = list(f.keys())
    snap = read(f)[0]
    ordinal = snap.glyph_info("ordfeminine")
    superior = snap.glyph_info("commasuperior")
    check(ordinal is not None and ks.rhythm_group(ordinal) == kb.GROUP_LOWERCASE
          and superior is not None and superior.category == "Punctuation",
          "in a font: ª spaced in the lowercase rhythm, commasuperior punctuation (%s; %s)"
          % (ordinal and ordinal.category, superior and superior.category))
    forms = dict((name, snap.flags_codepoint(name)) for name in ("beh-ar.init", "alef-hb.ss01", "lam_alef-ar"))
    rtl = dict((name, bool(getattr(snap.glyph_info(name), "rtl", False))) for name in forms)
    check(forms == {"beh-ar.init": 0x628, "alef-hb.ss01": 0x5D0, "lam_alef-ar": 0x644} and all(rtl.values())
          and set(["beh-ar.init", "alef-hb.ss01"]) <= snap.pinned,
          "unencoded forms go by the glyph their name extends: right to left, their sidebearings kept (%s; %s; "
          "pinned %s)" % (forms, rtl, sorted(set(forms) & snap.pinned)))


def test_width_key(engine):
    """A glyph whose sides and width follow another's by metrics keys (Dcroat: =D, =D, width =D; glyphsLib
    keeps them in its lib) keeps its advance, and the engine balances it on its own ink; Apply moves it with D,
    by D's whole units, as Glyphs' metrics keys do; Revert is exact."""
    print("\n== a glyph keyed to another's sides and width")
    f = synthetic_font()
    for name, cp, boxes in (("D", ord("D"), ((20, 0, 100, 700), (100, 0, 560, 80), (480, 80, 560, 700))),
                            ("Dcroat", 0x110, ((20, 0, 100, 700), (100, 0, 560, 80), (480, 80, 560, 700),
                                               (0, 320, 240, 380)))):
        g = f.newGlyph(name)
        g.unicodes = [cp]
        g.width = 660
        for b in boxes:
            _box(g.getPen(), *b)
    for side in ("left", "right", "width"):
        f["Dcroat"].lib["com.schriftgestaltung.Glyphs.glyph.%sMetricsKey" % side] = "=D"
    f.lib["public.glyphOrder"] = list(f.keys())
    before = copy.deepcopy(font_state(f))
    snap = read(f)[0]
    check(set(["D", "Dcroat"]) <= snap.fixed, "D and Dcroat keep their advances (fixed %s)" % sorted(snap.fixed))
    context, result = solve_whole(engine, snap)
    p = ka.plan(snap, result, True)
    layer = f.naked().layers.defaultLayer
    was = dict((name, ks.ink_metrics(layer[name], layer)[0]) for name in ("D", "Dcroat"))
    summary, point = ka.apply(f, snap, p)
    moved = dict((name, ks.ink_metrics(layer[name], layer)[0] - was[name]) for name in was)
    check(summary["ok"] and moved["D"] and moved["Dcroat"] == moved["D"] and f["Dcroat"].width == 660
          and "Dcroat" in p.keep_width,
          "Apply moves Dcroat with D (%s), its advance kept" % moved)
    point.restore(overwrite=False)
    diff = diff_state(before, font_state(f))
    check(not diff, "Revert is exact (%d differences, e.g. %s)" % (len(diff), diff[:4]))
    result.close()
    context.close()


def test_word_space_width(engine):
    """The word space set to a width (the Categories window's Set to a width): kk3_punctuation's
    word_space_target in font units (no n needed) and in % of the n's advance as the result spaces it;
    kk3_apply's _word_spaces and _space_goal for it, with The no-break space too on and off; a whole-font Apply
    that sets the word space, and the no-break space as wide, to the width in units (a number in plan.spaces),
    and one at 30 % of the n with the no-break space left as it is. Revert puts them back."""
    print("\n== the word space set to a width")
    units = kpu.word_space_target("custom", 250.0, 500.0, 520.0, "text", 200.0, "units")
    whole = kpu.word_space_target("custom", 250.0, None, None, "text", 199.6, "units")
    check(units == (None, 200.0) and whole == (None, 200.0),
          "in font units: that width in whole units, no share of the n, no n needed (%s, %s)" % (units, whole))
    share = kpu.word_space_target("custom", 250.0, 500.0, 530.0, "text", 30.0, "n")
    check(share is not None and abs(share[0] - 0.3) < 1e-12 and share[1] == 159.0,
          "in %% of the n: 30 %% of the n's advance as the result spaces it, 530 → 159 (%s)" % (share,))
    check(kpu.word_space_target("custom", 250.0, 500.0, None, "text", 30.0, "n") is None and
          kpu.word_space_target("custom", 250.0, 500.0, 520.0, "text", -5.0, "units") is None,
          "no width without an n to take a share of, nor below zero")
    f = fontshell.RFont()
    f.info.unitsPerEm = 1000
    for name, cp, width in (("space", 0x20, 250), ("nbspace", 0xA0, 250), ("n", 0x6E, 500)):
        g = f.newGlyph(name)
        g.unicodes = [cp]
        g.width = width
    _box(f["n"].getPen(), 50, 0, 450, 500)
    layer = f.naked().layers.defaultLayer
    arg = {"space": "space", "nbsp": "nbspace", "n": "n", "mode": "custom", "style": "text", "before": 250.0,
           "n_before": 500.0, "value": 200.0, "unit": "units"}
    out, notes = ka._word_spaces(layer, arg, 520.0)
    check(out == {"space": 200.0, "nbspace": 200.0} and "200" in notes.get("space", ("",))[0],
          "_word_spaces: the word space and the no-break space as wide set to 200 units (%s; %s)"
          % (out, notes.get("space", ("",))[0]))
    out, _notes = ka._word_spaces(layer, dict(arg, n=None, n_before=None), None)
    check(out == {"space": 200.0, "nbspace": 200.0}, "…without an n too (%s)" % out)
    out, _notes = ka._word_spaces(layer, dict(arg, nbsp=None), 520.0)
    check(out == {"space": 200.0}, "…the word space alone with The no-break space too off (%s)" % out)
    out, _notes = ka._word_spaces(layer, dict(arg, value=30.0, unit="n"), 520.0)
    check(out == {"space": ("n", 0.3), "nbspace": ("n", 0.3)},
          "…in %% of the n: that share of the n's advance as Apply leaves it (%s)" % out)
    goals = (ka._space_goal(layer, 200.0), ka._space_goal(layer, ("n", 0.3)), ka._space_goal(layer, "n"))
    check(goals == (200, 150, 500),
          "_space_goal: a width of its own, a share of the n's advance (0.3 of 500), the n's advance (%s)" % (goals,))

    f = synthetic_font()
    g = f.newGlyph("nbspace")
    g.unicodes = [0xA0]
    g.width = 250
    before = copy.deepcopy(font_state(f))
    snap, _ms = read(f)
    context, result = solve_whole(engine, snap)
    layer = f.naked().layers.defaultLayer
    arg = word_space_arg(snap, "custom", 200.0, "units")
    p = ka.plan(snap, result, True, word_space=arg)
    target = p.spaces.get("space")
    number = isinstance(target, (int, float)) and not isinstance(target, bool)
    goal = ka._space_goal(layer, target) if number else None
    check(arg is not None and arg["nbsp"] == "nbspace" and number and target == 200 and goal == 200
          and p.spaces.get("nbspace") == target,
          "the plan sets the word space and the no-break space to a width of their own: %s, %s (_space_goal %s)"
          % (target, p.spaces.get("nbspace"), goal))
    summary, point = ka.apply(f, snap, p)
    check(summary["ok"] and not summary.get("error") and f["space"].width == 200 and f["nbspace"].width == 200,
          "Apply sets them to 200 units and reads back as planned (space %s, no-break space %s; examples %s)"
          % (f["space"].width, f["nbspace"].width, summary["examples"][:3]))
    point.restore(overwrite=False)
    diff = diff_state(before, font_state(f))
    check(not diff, "Revert puts them back exactly (%d differences, e.g. %s)" % (len(diff), diff[:4]))
    arg = word_space_arg(snap, "custom", 30.0, "n", nbsp_too=False)
    p = ka.plan(snap, result, True, word_space=arg)
    check(p.spaces.get("space") == ("n", 0.3) and "nbspace" not in p.spaces,
          "30 %% of the n, The no-break space too off: the plan gives the word space alone a share of the n's "
          "advance (%s)" % dict((k, v) for k, v in p.spaces.items() if k in ("space", "nbspace")))
    summary, point = ka.apply(f, snap, p)
    want = int(math.floor(0.3 * f["n"].width + 0.5))
    check(summary["ok"] and not summary.get("error") and f["space"].width == want and f["nbspace"].width == 250,
          "Apply: the word space 30 %% of the n as Apply leaves it (n %s: space %s, %s wanted), the no-break space "
          "as it was (%s)" % (f["n"].width, f["space"].width, want, f["nbspace"].width))
    point.restore(overwrite=False)
    diff = diff_state(before, font_state(f))
    check(not diff, "Revert puts it back exactly (%d differences, e.g. %s)" % (len(diff), diff[:4]))
    result.close()
    context.close()


# a UFO's feature code (features.fea): three substitution features, and what the window leaves out (aalt, which
# no reader switches on, and the kern feature: the panes kern with the font's kerning or Kinetikern3's)
FEATURE_CODE = """\
languagesystem DFLT dflt;
languagesystem latn dflt;

feature aalt {
    feature smcp;
    feature onum;
} aalt;

feature liga {
    sub f i by f_i;
} liga;

feature smcp {
    sub [a b] by [a.sc b.sc];
} smcp;

feature onum {
    sub [one two] by [one.osf two.osf];
} onum;

feature kern {
    pos a b -20;
} kern;
"""


def features_font():
    """Small caps, old-style figures and an f_i ligature with the feature code that substitutes them
    (FEATURE_CODE)."""
    f = fontshell.RFont()
    f.info.familyName, f.info.styleName = "Kinetikern Features Test", "Regular"
    f.info.unitsPerEm, f.info.ascender, f.info.descender = 1000, 750, -250
    f.info.capHeight, f.info.xHeight = 700, 500
    for name, cp, width, boxes in (
            ("space", 0x20, 250, ()), ("period", ord("."), 260, ((80, 0, 180, 100),)),
            ("a", ord("a"), 540, ((60, 0, 470, 500),)), ("b", ord("b"), 560, ((70, 0, 150, 720), (150, 0, 490, 500))),
            ("f", ord("f"), 320, ((60, 0, 140, 720), (20, 420, 300, 490))),
            ("i", ord("i"), 240, ((80, 0, 160, 500), (80, 600, 160, 690))),
            ("one", ord("1"), 560, ((230, 0, 330, 700),)), ("two", ord("2"), 560, ((80, 0, 480, 700),)),
            ("a.sc", None, 500, ((50, 0, 450, 560),)), ("b.sc", None, 520, ((60, 0, 460, 560),)),
            ("one.osf", None, 480, ((190, 0, 290, 500),)), ("two.osf", None, 500, ((70, 0, 430, 500),)),
            ("f_i", None, 540, ((60, 0, 140, 720), (20, 420, 460, 490), (380, 0, 460, 500)))):
        g = f.newGlyph(name)
        g.width = width
        if cp is not None:
            g.unicodes = [cp]
        pen = g.getPen()
        for b in boxes:
            _box(pen, *b)
    f.features.text = FEATURE_CODE
    f.lib["public.glyphOrder"] = list(f.keys())
    return f


def test_opentype_features(engine):
    """OpenType features in the sample text on a UFO (kk3_features, as the window calls it): font_features
    lists the substitution features of the font's feature code (no kern, no aalt), and the Shaper sets the
    sample's tokens with the features switched on, run by run under the scripts the window gives: smcp, onum
    and liga each alone and together, spaces, line breaks and missing characters where they were, nothing
    else; with no feature on nothing substitutes. Feature code edited is compiled anew (forget); code that does
    not compile is said so, and the sample is set as typed."""
    print("\n== OpenType features on a UFO")
    import kk3_features as kf
    f = features_font()
    feats = kf.font_features(f)
    tags = [tag for tag, _label in feats]
    check(sorted(tags) == ["liga", "onum", "smcp"] and len(tags) == len(set(tags)),
          "font_features: smcp, onum and liga, each once; not kern (positioning), not aalt (%s)" % (feats,))
    snap, _ms = read(f)
    shaper = kf.Shaper(f, space=ks.SPACE, newline=ks.NEWLINE, missing=ks.MISSING)
    if not shaper.available:
        try:
            __import__("uharfbuzz")
        except ImportError:
            print("      (uharfbuzz is not here: the sample is not set with features)")
            return
        check(False, "the shaper can set the sample here (uharfbuzz is here; %s)" % shaper.error)
        return
    compiled = shaper.compile()
    check(compiled and not shaper.error, "the font's feature code compiles (%s)" % shaper.error)
    S, N, M = ks.SPACE, ks.NEWLINE, ks.MISSING
    typed = ks.tokenize("ab 12 fi.\nb%a", snap)
    check(typed == ["a", "b", S, "one", "two", S, "f", "i", "period", N, "b", M, "a"],
          "the sample as typed: a b, 1 2, f i, a period, a line break, b, a character the font lacks, a (%r)"
          % (typed,))

    def is_rtl(name):
        info = snap.glyph_info(name)
        return bool(getattr(info, "rtl", False)) if info is not None else False

    def script_of(name):
        # as the window gives it: the script the snapshot read for the glyph, as an OpenType tag (None: Common)
        try:
            info = snap.glyph_info(name)
            iso = ks.script_iso(info.script) if info is not None else ""
            return kf.ot_script_tag(iso) if iso else None
        except Exception:
            return None

    def shape(tags):
        return shaper.shape(typed, tags, space_glyph=snap.char_map.get(" "), is_rtl=is_rtl, script_of=script_of)

    cases = (
        ([], typed, "no feature on: nothing substitutes"),
        (["smcp"], ["a.sc", "b.sc", S, "one", "two", S, "f", "i", "period", N, "b.sc", M, "a.sc"],
         "smcp alone: the small caps, nothing else (liga is off: f i stays)"),
        (["onum"], ["a", "b", S, "one.osf", "two.osf", S, "f", "i", "period", N, "b", M, "a"],
         "onum alone: the old-style figures"),
        (["liga"], ["a", "b", S, "one", "two", S, "f_i", "period", N, "b", M, "a"], "liga alone: f i becomes f_i"),
        (["smcp", "onum", "liga"], ["a.sc", "b.sc", S, "one.osf", "two.osf", S, "f_i", "period", N, "b.sc", M, "a.sc"],
         "smcp, onum and liga together; the spaces, the line break and the missing character where they were"),
    )
    for on, want, what in cases:
        got = shape(on)
        check(got == want and not shaper.error, "%s (%r%s)" % (what, got, "; " + shaper.error if shaper.error else ""))
    new = sorted(set(t for t in shape(["smcp", "onum", "liga"]) if t not in typed))
    check(new == ["a.sc", "b.sc", "f_i", "one.osf", "two.osf"] and all(t in snap.index for t in new),
          "the glyphs the features substitute are in the spacing set: the preview spaces and kerns them (%s)" % new)
    # the feature code edited (the window's Compile: forget, then compiled again when a feature is next used)
    f.features.text = "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n\nfeature smcp {\n    sub a by a.sc;\n" \
                      "} smcp;\n"
    shaper.forget()
    tags = [tag for tag, _label in kf.font_features(f)]
    smcp, onum = shape(["smcp"]), shape(["onum"])
    check(tags == ["smcp"] and smcp == ["a.sc", "b", S, "one", "two", S, "f", "i", "period", N, "b", M, "a.sc"]
          and onum == typed,
          "the feature code edited (smcp for the a alone, no onum) and compiled anew: %s; smcp %r; onum %r"
          % (tags, smcp, onum))
    f.features.text = "feature smcp {\n    sub a by a.sc\n} smcp;\n"  # no semicolon: it does not compile
    shaper.forget()
    compiled = shaper.compile()
    error = shaper.error
    got = shape(["smcp"])
    check(not compiled and error and got == typed,
          "feature code that does not compile: compile() says so (%s), and the sample is set as typed (%r)"
          % ((error or "no error").splitlines()[0], got))


def fallback_font(code):
    """features_font with the feature code `code` and what the fallback test sets: e, its accented form and
    combining marks (one unencoded, a mark by public.openTypeCategories), Arabic beh with its joining forms,
    Hebrew alef, patah and their presentation form, and brackets."""
    f = features_font()
    for name, cp, width, boxes in (
            ("e", ord("e"), 520, ((60, 0, 460, 500),)),
            ("eacute", 0xE9, 520, ((60, 0, 460, 500), (220, 560, 320, 680))),
            ("acutecomb", 0x301, 0, ((-60, 560, 40, 680),)), ("dotbelowcomb", 0x323, 0, ((-40, -160, 40, -80),)),
            ("dotcomb.alt", None, 0, ((-40, 600, 40, 680),)),
            ("parenleft", 0x28, 300, ((100, -100, 180, 760),)), ("parenright", 0x29, 300, ((120, -100, 200, 760),)),
            ("beh-ar", 0x628, 600, ((40, 0, 560, 80),)), ("beh-ar.init", None, 400, ((0, 0, 360, 80),)),
            ("beh-ar.medi", None, 300, ((0, 0, 300, 80),)), ("beh-ar.fina", None, 560, ((40, 0, 560, 80),)),
            ("alef-hb", 0x5D0, 600, ((60, 0, 540, 560),)), ("patah-hb", 0x5B7, 0, ((-200, -120, 0, -80),)),
            ("alefpatah-hb", 0xFB2E, 600, ((60, 0, 540, 560), (200, -120, 400, -80)))):
        g = f.newGlyph(name)
        g.width = width
        if cp is not None:
            g.unicodes = [cp]
        pen = g.getPen()
        for b in boxes:
            _box(pen, *b)
    f.lib["public.openTypeCategories"] = {"acutecomb": "mark", "dotbelowcomb": "mark", "dotcomb.alt": "mark",
                                          "patah-hb": "mark", "f_i": "ligature"}
    f.lib["public.glyphOrder"] = list(f.keys())
    f.features.text = code
    return f


ARABIC_CODE = """\
languagesystem DFLT dflt;
languagesystem arab dflt;
languagesystem latn dflt;

feature init {
    sub beh-ar by beh-ar.init;
} init;

feature medi {
    sub beh-ar by beh-ar.medi;
} medi;

feature fina {
    sub beh-ar by beh-ar.fina;
} fina;

feature smcp {
    sub [a b] by [a.sc b.sc];
} smcp;
"""


def test_opentype_fallback(engine):
    """kk3_features on feature code less clean than FEATURE_CODE, and on text HarfBuzz could rewrite by itself:
    _without_features (line numbers kept with CRLF, comments and strings untouched, useExtension, a block not
    closed); code that compiles only without its positioning features and aalt (left_out, the note, forget);
    code that fails before the first block left out (no second try) or without them too (the error that keeps
    the sample as typed first, then the code's own); include() files read from the UFO's folder and from inside
    it, and one that cannot be found (font_features says why); the GDEF glyph classes of
    public.openTypeCategories (a lookup that skips marks skips an unencoded one); an Arabic run with init, medi
    and fina and a bracket in it; a /name escape; a font without a space glyph; and HarfBuzz's normalization
    kept out of the sample (e and a combining acute stay two glyphs, a Hebrew letter and its point too; marks
    still go in their canonical order)."""
    print("\n== OpenType features: fallbacks, includes, GDEF classes, right to left, normalization")
    import shutil
    import tempfile
    import kk3_features as kf
    S = ks.SPACE
    tricky = ("languagesystem DFLT dflt;\r\n"
              "# feature kern { a comment, no block\r\n"
              "feature kern {\r\n    pos a b -20; # }\r\n} kern;\r\n"
              "feature ss01 {\r\n    featureNames { name \"a } b\"; };\r\n    sub a by a.sc;\r\n} ss01;\r\n"
              "feature aalt useExtension {\r\n    feature smcp;\r\n} aalt;\r\n"
              "feature mark {\r\n    lookup Missing;\r\n} mark;\r\n")
    cut, left, first = kf._without_features(tricky, kf.POSITIONING | kf.HIDDEN)
    breaks = len(kf._LINE_BREAK.findall(cut)) == len(kf._LINE_BREAK.findall(tricky))
    check(left == ["kern", "aalt", "mark"] and first == 3 and breaks and "pos a b" not in cut
          and "# feature kern { a comment, no block" in cut and 'name "a } b";' in cut and "sub a by a.sc;" in cut
          and "lookup Missing" not in cut and "feature smcp;" not in cut,
          "_without_features: kern, aalt (useExtension) and mark left out from line %s on, every line break kept "
          "(CRLF), the comment and the string with braces untouched, ss01 kept (%s)" % (first, left))
    unclosed = "feature kern {\n    pos a b -20;\n"
    check(kf._without_features(unclosed, kf.POSITIONING) == (unclosed, [], None)
          and kf._without_features("feature smcp {\n    sub a by a.sc;\n} smcp;\n", kf.POSITIONING)[1:] == ([], None),
          "_without_features: a block not closed, or no block to leave out: the code as it is, no tag")
    if kf._harfbuzz() is None:
        print("      (uharfbuzz is not here: the sample is not set with features)")
        return

    def shaper_of(f):
        sh = kf.Shaper(f, space=ks.SPACE, newline=ks.NEWLINE, missing=ks.MISSING)
        snap, _ms = read(f)

        def is_rtl(name):
            info = snap.glyph_info(name)
            return bool(getattr(info, "rtl", False)) if info is not None else False

        def script_of(name):
            info = snap.glyph_info(name)
            iso = ks.script_iso(info.script) if info is not None else ""
            return kf.ot_script_tag(iso) if iso else None

        def shape(tokens, tags):
            return sh.shape(tokens, tags, space_glyph=snap.char_map.get(" "), is_rtl=is_rtl, script_of=script_of)

        return sh, snap, shape

    # positioning features and aalt that do not compile: left out, said so, and forgotten with the code
    code = FEATURE_CODE.replace("feature aalt {\n", "feature aalt {\n    script latn;\n") + \
        "\nfeature mark {\n    lookup Missing;\n} mark;\n"
    sh, _snap, shape = shaper_of(fallback_font(code))
    compiled = sh.compile()
    got = shape(["a", "b", S, "f", "i"], ["smcp"])
    check(compiled and not sh.error and sh.left_out == ("aalt", "kern", "mark") and sh.note
          and "without aalt, kern, mark" in sh.note and got == ["a.sc", "b.sc", S, "f", "i"],
          "code whose aalt has a script and whose mark names a lookup it lacks: compiled without aalt, kern and "
          "mark, the note says so, and smcp sets the small caps (%s; %s; %r)" % (sh.left_out, sh.note, got))
    sh.forget()
    check(sh.left_out == () and sh.note is None, "forget(): no feature left out, no note, until compiled again")
    # an error before the first block left out: raised as it is, the code compiled once
    calls = []
    original = kf._StandIn._compile.__func__

    def counted(cls, *args, **kwargs):
        calls.append(1)
        return original(cls, *args, **kwargs)

    kf._StandIn._compile = classmethod(counted)
    try:
        early = FEATURE_CODE.replace("languagesystem DFLT dflt;\nlanguagesystem latn dflt;",
                                     "languagesystem latn dflt;\nlanguagesystem DFLT dflt;")
        sh, _snap, shape = shaper_of(fallback_font(early))
        compiled = sh.compile()
        check(not compiled and len(calls) == 1 and sh.left_out == () and "do not compile" in (sh.error or "")
              and "DFLT" in (sh.error or "") and "(without" not in (sh.error or ""),
              "an error before the first block left out (languagesystem DFLT after latn, line 2; aalt from line 4): "
              "no second try, the code's own error (%d compiles; %s)" % (len(calls), sh.error))
    finally:
        kf._StandIn._compile = classmethod(original)
    # code that does not compile without them either: that error first, then the code's own
    both = code.replace("    sub f i by f_i;\n", "    sub f i by f_i;\n    sub f i by f;\n")
    sh, _snap, shape = shaper_of(fallback_font(both))
    compiled = sh.compile()
    error = sh.error or ""
    got = shape(["a", "b"], ["smcp"])
    check(not compiled and "do not compile" in error and "Already defined" in error and "Missing" in error
          and error.index("Already defined") < error.index("without aalt, kern, mark") < error.index("Missing")
          and got == ["a", "b"],
          "a duplicate ligature too: the error that keeps the sample as typed comes first, then the code's own, and "
          "the sample is set as typed (%s; %r)" % (error, got))
    # include(): from the UFO's folder, from inside the UFO; one that cannot be found
    folder = tempfile.mkdtemp(prefix="kk3-features-")
    try:
        f = fallback_font("")
        path = os.path.join(folder, "Test.ufo")
        f.save(path)
        with open(os.path.join(folder, "shared.fea"), "w") as stream:
            stream.write("feature smcp {\n    sub [a b] by [a.sc b.sc];\n} smcp;\n")
        with open(os.path.join(path, "inside.fea"), "w") as stream:
            stream.write("feature onum {\n    sub [one two] by [one.osf two.osf];\n} onum;\n")
        for name, tag, tokens, want in (("shared.fea", "smcp", ["a", S, "one"], ["a.sc", S, "one"]),
                                        ("inside.fea", "onum", ["a", S, "one"], ["a", S, "one.osf"])):
            f.features.text = "languagesystem DFLT dflt;\ninclude(%s);\n" % name
            listed = [t for t, _label in kf.font_features(f)]
            sh, _snap, shape = shaper_of(f)
            got = shape(tokens, [tag])
            check(listed == [tag] and got == want and not sh.error,
                  "include(%s), %s: listed and set (%s; %r)"
                  % (name, "from the UFO's folder" if name == "shared.fea" else "from inside the UFO", listed, got))
        f.features.text = "include(shared.fea);\nfeature kern {\n    pos a bdeleted -10;\n} kern;\n"
        errors = []
        listed = [tag for tag, _label in kf.font_features(f, errors)]
        check(listed == ["smcp"] and not errors,
              "an included feature, and a kern that names a glyph the font lacks: smcp listed (the code parsed "
              "without kern, as it is compiled) (%s; %s)" % (listed, errors))
        f.features.text = "include(missing.fea);\nfeature liga {\n    sub f i by f_i;\n} liga;\n"
        errors = []
        listed = [tag for tag, _label in kf.font_features(f, errors)]
        check(listed == ["liga"] and len(errors) == 1 and "missing.fea" in errors[0],
              "an include that cannot be found: the blocks of the code itself are listed, and font_features says "
              "why the rest is not (%s; %s)" % (listed, errors))
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    # the GDEF glyph classes of public.openTypeCategories: a ligature that skips marks skips an unencoded one
    code = ("languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n\nfeature liga {\n    lookupflag IgnoreMarks;\n"
            "    sub f i by f_i;\n} liga;\n")
    sh, _snap, shape = shaper_of(fallback_font(code))
    got = shape(["f", "dotcomb.alt", "i"], ["liga"])
    check(got == ["f_i", "dotcomb.alt"] and not sh.error,
          "a lookup that skips marks skips dotcomb.alt, a mark by public.openTypeCategories (%r; %s)"
          % (got, sh.error))
    # right to left: init, medi and fina where the letters join, a bracket as typed; /name escapes; no space glyph
    f = fallback_font(ARABIC_CODE)
    sh, snap, shape = shaper_of(f)
    typed = ks.tokenize("\u0628\u0628\u0628(", snap)
    got = shape(typed, ["init", "medi", "fina"])
    check(typed == ["beh-ar", "beh-ar", "beh-ar", "parenleft"]
          and got == ["beh-ar.init", "beh-ar.medi", "beh-ar.fina", "parenleft"],
          "an Arabic run with init, medi and fina: each form where it belongs, in the order typed, the bracket "
          "not mirrored (%r → %r)" % (typed, got))
    typed = ks.tokenize("/a.sc a", snap)
    got = shape(typed, ["smcp"])
    check(typed == ["a.sc", "a"] and got == ["a.sc", "a.sc"], "a /name escape: set as that glyph (%r → %r)"
          % (typed, got))
    f.removeGlyph("space")
    sh, snap, shape = shaper_of(f)
    got = shape(["a", S, "b"], ["smcp"])
    check(got == ["a.sc", S, "b.sc"] and not sh.error, "a font without a space glyph: the spaces stay (%r; %s)"
          % (got, sh.error))
    # HarfBuzz's own normalization: no composing or taking apart, marks in their canonical order
    sh, snap, shape = shaper_of(fallback_font(FEATURE_CODE))
    cases = ((["e", "acutecomb"], ["e", "acutecomb"], "e and a combining acute stay two glyphs (no eacute)"),
             (["eacute"], ["eacute"], "eacute stays one glyph"),
             (["alef-hb", "patah-hb"], ["alef-hb", "patah-hb"], "Hebrew alef and patah stay two glyphs"),
             (["a", "acutecomb", "dotbelowcomb"], ["a.sc", "dotbelowcomb", "acutecomb"],
              "marks in their canonical order (dot below before acute), the a a small cap"))
    for tokens, want, what in cases:
        got = shape(tokens, ["smcp"])
        check(got == want and not sh.error, "with smcp on: %s (%r)" % (what, got))


def main():
    engine = load_engine()
    print("engine %s, features %d, %d threads" % (engine.version, engine.features, engine.default_threads))
    try:
        f, _snap = test_snapshot(engine)
        test_glyphs_categories()
        test_ink_x([(os.path.basename(path), load_font(path)) for path in sys.argv[1:]])
        test_slant(engine)
        apply_and_revert(engine, f, "synthetic font")
        apply_and_revert(engine, synthetic_font(), "synthetic font with the designer harness", harness=True)
        test_figure_space(engine)
        test_word_spaces()
        test_follow(engine)
        test_groups(engine)
        test_by_category(engine)
        test_conflict(engine)
        test_keep_joins(engine)
        test_joins_window(engine)
        test_decorated(engine)
        test_flush_joins(engine)
        test_partly_joins(engine)
        test_tabular(engine)
        test_monospace(engine)
        test_non_exporting(engine)
        test_spacing_modes(engine)
        test_italic_frames(engine)
        test_glyph_kinds()
        test_width_key(engine)
        test_word_space_width(engine)
        test_opentype_features(engine)
        test_opentype_fallback(engine)
        for path in sys.argv[1:]:
            apply_and_revert(engine, load_font(path), os.path.basename(path))
            apply_and_revert(engine, load_font(path), os.path.basename(path) + " with the designer harness",
                             harness=True)
    except Exception:
        traceback.print_exc()
        FAILURES.append("an exception")
    print("\n%s: %d failure%s" % ("PASSED" if not FAILURES else "FAILED", len(FAILURES),
                                   "" if len(FAILURES) == 1 else "s"))
    sys.exit(1 if FAILURES else 0)


if __name__ == "__main__":
    main()
