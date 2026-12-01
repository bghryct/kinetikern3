# encoding: utf-8
"""
kk3_groups — spacing groups.

Glyphs are painted into colour-coded groups. Each group is spaced with its
own Looseness and kerning force (figures looser, Cyrillic a touch tighter,
fractions with gentler kerning…), or spaced symmetrically: the same, with both
sidebearings of each glyph equal (A, O, o, v…), or frozen: its glyphs keep
their sidebearings and the kerning between them stays as it is, and only the
rest of the font is spaced around them, or left alone: frozen, and never
kerned either (no new kerning with any glyph, no kerning group), or it follows
a glyph: its glyphs are spaced and kerned like that glyph (the double quotes
like the single quote), each side like a glyph of its own if need be (left
like o, right like n). Glyphs in no group follow the main window's settings.

symmetric_glyphs() finds the glyphs whose left and right profiles mirror each
other, for a Symmetric group (or a Leave alone one).

With "Match the frozen spacing" on, the main Looseness is first moved to the
frozen glyphs' own tightness (the engine fits it on their current
sidebearings), so new glyphs come out as tight or loose as the spacing that is
already there; the Looseness slider is then an offset from it.

The groups belong to the font: they are kept in its userData (one key, saved
with the .glyphs file) and only written when the groups change.

No AppKit here except in `load` / `save` (font userData): the model is plain
Python, shared by the window, the selftest and tools.
"""

from __future__ import division, print_function, unicode_literals

import uuid

USERDATA_KEY = "com.mirkovelimirovic.Kinetikern3.spacingGroups"
# Kinetikern2 kept its groups under this key. A font with no Kinetikern3 groups yet starts
# from them; Kinetikern3 only reads it, so Kinetikern2 keeps its own.
LEGACY_USERDATA_KEY = "com.mirkovelimirovic.Kinetikern2.spacingGroups"

MODE_SPACE = "space"
MODE_FREEZE = "freeze"
MODE_FOLLOW = "follow"
MODE_SYMMETRIC = "symmetric"  # spaced as MODE_SPACE, with both sidebearings of each glyph equal
MODE_LEAVE = "leave"  # frozen, and never kerned: no new kerning, no kerning group
MODES = (MODE_SPACE, MODE_FREEZE, MODE_FOLLOW, MODE_SYMMETRIC, MODE_LEAVE)
# the order and words of the Spacing Groups window's Mode menu
MODE_MENU = ((MODE_SPACE, "Space"), (MODE_SYMMETRIC, "Space symmetrically"), (MODE_FREEZE, "Freeze"),
             (MODE_LEAVE, "Leave alone"), (MODE_FOLLOW, "Follow a glyph"))

# kk3_bridge's: no side of its own to follow, and what a side that follows takes from its glyph
NONE = 0xFFFFFFFF
FOLLOW_SPACING = 1
FOLLOW_KERNING = 2

# distinct, readable on white and dark backgrounds (sRGB hex)
PALETTE = ("#2a78d6", "#eb6834", "#1baf7a", "#a35ce0", "#e0b11b", "#d64570", "#2bb5c9", "#8a6d3b",
           "#6e7a8a", "#57a83a")


def new_gid():
    """A new group's id: ten hexadecimal digits that never read as a number (not digits alone, not 1e…), so
    that it stays text wherever the font keeps it."""
    while True:
        gid = uuid.uuid4().hex[:10]
        try:
            float(gid)
        except ValueError:
            return gid


class SpacingGroup(object):
    __slots__ = ("gid", "name", "color", "mode", "looseness", "force", "like_left", "like_right", "follow_spacing",
                 "follow_kerning")

    def __init__(self, name, color, mode=MODE_SPACE, looseness=0.0, force=100.0, gid=None, like_left="",
                 like_right="", follow_spacing=True, follow_kerning=True):
        self.gid = gid or new_gid()
        self.name = name
        self.color = color
        self.mode = mode
        self.looseness = float(looseness)  # offset from the main Looseness, slider units
        self.force = float(force)  # kerning intensity, percent of the main one
        # Follow: the glyph whose left side every member's left side is like, and the one for the right
        # sides ("" = the side is its own); what follows: the sidebearings, the kerning
        self.like_left = like_left or ""
        self.like_right = like_right or ""
        self.follow_spacing = bool(follow_spacing)
        self.follow_kerning = bool(follow_kerning)

    @property
    def frozen(self):
        """Its glyphs keep their sidebearings and groups (Freeze, Leave alone)."""
        return self.mode in (MODE_FREEZE, MODE_LEAVE)

    @property
    def kerned(self):
        """Its glyphs take part in kerning (all but Leave alone)."""
        return self.mode != MODE_LEAVE

    @property
    def symmetric(self):
        return self.mode == MODE_SYMMETRIC

    @property
    def follows(self):
        return self.mode == MODE_FOLLOW

    def describe(self):
        if self.mode == MODE_LEAVE:
            return "left alone: not spaced, not kerned"
        if self.frozen:
            return "frozen"
        if self.follows:
            if not (self.like_left or self.like_right):
                return "follows no glyph yet"
            if self.like_left == self.like_right:
                text = "like %s" % self.like_left
            else:
                text = ", ".join("%s like %s" % (side, name) for side, name in
                                 (("left", self.like_left), ("right", self.like_right)) if name)
            if not self.follow_kerning:
                text += ", spacing only"
            elif not self.follow_spacing:
                text += ", kerning only"
            return text
        parts = ["both sides equal"] if self.symmetric else []
        if abs(self.looseness) > 1e-6:
            parts.append("Looseness %+.2f" % self.looseness)
        if abs(self.force - 100.0) > 1e-6:
            parts.append("force %d%%" % round(self.force))
        return ", ".join(parts) or "main settings"

    def to_data(self):
        d = {"id": self.gid, "name": self.name, "color": self.color, "mode": self.mode,
             "looseness": round(self.looseness, 4), "force": round(self.force, 2)}
        if self.follows or self.like_left or self.like_right:
            d.update({"likeLeft": self.like_left, "likeRight": self.like_right,
                      "followSpacing": self.follow_spacing, "followKerning": self.follow_kerning})
        return d

    @classmethod
    def from_data(cls, d):
        mode = d.get("mode") if d.get("mode") in MODES else MODE_SPACE
        flag = lambda key: bool(d.get(key)) if d.get(key) is not None else True
        return cls(str(d.get("name") or "Group"), str(d.get("color") or PALETTE[0]), mode,
                   float(d.get("looseness") or 0.0), float(d.get("force") if d.get("force") is not None else 100.0),
                   str(d.get("id") or "") or None, str(d.get("likeLeft") or ""), str(d.get("likeRight") or ""),
                   flag("followSpacing"), flag("followKerning"))


class GroupSet(object):
    """The spacing groups of one font and which glyph is in which."""

    def __init__(self):
        self.groups = []
        self.members = {}  # glyph name → group id
        self.match_frozen = True
        self.version = 0  # bumped on every change (solve keys, saving)

    # ---------------------------------------------------------- groups
    def _changed(self):
        self.version += 1

    def group(self, gid):
        for g in self.groups:
            if g.gid == gid:
                return g
        return None

    def add_group(self, name=None, mode=MODE_SPACE):
        used = set(g.color for g in self.groups)
        color = next((c for c in PALETTE if c not in used), PALETTE[len(self.groups) % len(PALETTE)])
        g = SpacingGroup(name or "Group %d" % (len(self.groups) + 1), color, mode)
        self.groups.append(g)
        self._changed()
        return g

    def remove_group(self, gid):
        self.groups = [g for g in self.groups if g.gid != gid]
        self.members = dict((n, k) for n, k in self.members.items() if k != gid)
        self._changed()

    def update(self, gid, **values):
        g = self.group(gid)
        if g is None:
            return
        for k, v in values.items():
            if k in ("name", "color", "mode") and v is not None:
                setattr(g, k, v)
            elif k in ("looseness", "force") and v is not None:
                setattr(g, k, float(v))
            elif k in ("like_left", "like_right") and v is not None:
                setattr(g, k, str(v).strip())
            elif k in ("follow_spacing", "follow_kerning") and v is not None:
                setattr(g, k, bool(v))
        self._changed()

    def assign(self, names, gid):
        """Puts `names` into group `gid` (None: back to the main settings)."""
        if gid is not None and self.group(gid) is None:
            return 0
        n = 0
        for name in names:
            if gid is None:
                if self.members.pop(name, None) is not None:
                    n += 1
            elif self.members.get(name) != gid:
                self.members[name] = gid
                n += 1
        if n:
            self._changed()
        return n

    def group_of(self, name):
        gid = self.members.get(name)
        return self.group(gid) if gid is not None else None

    def counts(self, names=None):
        out = dict((g.gid, 0) for g in self.groups)
        for name, gid in self.members.items():
            if names is None or name in names:
                if gid in out:
                    out[gid] += 1
        return out

    # ---------------------------------------------------------- engine
    def is_empty(self):
        return not self.groups or not self.members

    def frozen_names(self):
        """The glyphs that keep their sidebearings and groups (Freeze and Leave alone groups)."""
        frozen = set(g.gid for g in self.groups if g.frozen)
        return set(n for n, gid in self.members.items() if gid in frozen)

    def unkerned_names(self):
        """The glyphs of Leave alone groups: never kerned (the window leaves them out of every solve's kerning)."""
        left = set(g.gid for g in self.groups if not g.kerned)
        return set(n for n, gid in self.members.items() if gid in left)

    def opts_for(self, names):
        """Per-glyph engine options for the snapshot's glyph order, as
        kk3_bridge.pack_glyph_opts takes them: (frozen, Looseness offset,
        force multiplier, fit group 0, the glyph index its left side is like,
        the one its right side is like (NONE: its own), FOLLOW_SPACING |
        FOLLOW_KERNING, symmetric); None when no group changes anything. A
        Follow group's glyph that is not among `names` (or not spaced) is
        followed by no side, and that glyph itself keeps its own sides. A
        Leave alone group's glyphs are frozen here; the window also leaves
        them out of the kerning (unkerned_names)."""
        if self.is_empty():
            return None
        by_id = dict((g.gid, g) for g in self.groups)
        index = dict((name, i) for i, name in enumerate(names))
        plain = (False, 0.0, 1.0, 0, NONE, NONE, 0, False)
        out = []
        effective = False
        for i, name in enumerate(names):
            g = by_id.get(self.members.get(name))
            if g is None:
                out.append(plain)
                continue
            if g.follows:
                like_l, like_r = index.get(g.like_left, NONE), index.get(g.like_right, NONE)
                like_l, like_r = (NONE if like_l == i else like_l), (NONE if like_r == i else like_r)
                what = (FOLLOW_SPACING if g.follow_spacing else 0) | (FOLLOW_KERNING if g.follow_kerning else 0)
                if not what or (like_l == NONE and like_r == NONE):
                    like_l = like_r = NONE
                    what = 0
                o = (False, 0.0, 1.0, 0, like_l, like_r, what, False)
            else:
                o = (g.frozen, 0.0 if g.frozen else g.looseness, 1.0 if g.frozen else max(0.0, g.force / 100.0),
                     0, NONE, NONE, 0, g.symmetric)
            effective = effective or o != plain
            out.append(o)
        return out if effective else None

    def followers(self):
        """{glyph: (left side like, right side like, spacing, kerning)} of the
        Follow groups' glyphs (names; "" for a side of its own)."""
        out = {}
        for name, gid in self.members.items():
            g = self.group(gid)
            if g is not None and g.follows and (g.like_left or g.like_right):
                out[name] = (g.like_left if g.like_left != name else "", g.like_right if g.like_right != name else "",
                             g.follow_spacing, g.follow_kerning)
        return out

    def kerning_followers(self):
        """(left sides, right sides): the glyphs whose side kerns as another
        glyph's (Apply moves it into that glyph's kerning group)."""
        left, right = set(), set()
        for name, (like_l, like_r, _spacing, kerning) in self.followers().items():
            if kerning:
                if like_l:
                    left.add(name)
                if like_r:
                    right.add(name)
        return left, right

    def key(self):
        """What a solve depends on (for reusing results)."""
        if self.is_empty():
            return ()
        return (self.version, self.match_frozen)

    def summary(self, names=None):
        if not self.groups:
            return "No spacing groups: every glyph follows the main settings."
        counts = self.counts(names)
        parts = []
        for g in self.groups:
            parts.append("%s %d (%s)" % (g.name, counts.get(g.gid, 0), g.describe()))
        return "; ".join(parts)

    # ---------------------------------------------------------- storage
    def to_data(self):
        return {"version": 1, "matchFrozen": bool(self.match_frozen),
                "groups": [g.to_data() for g in self.groups],
                "members": dict((gid, sorted(n for n, k in self.members.items() if k == gid))
                                for gid in [g.gid for g in self.groups])}

    @classmethod
    def from_data(cls, data):
        s = cls()
        if not data:
            return s
        try:
            s.match_frozen = bool(data.get("matchFrozen", True))
            for d in data.get("groups") or []:
                s.groups.append(SpacingGroup.from_data(dict(d)))
            ids = set(g.gid for g in s.groups)
            for gid, names in dict(data.get("members") or {}).items():
                gid = str(gid)
                if gid in ids:
                    for n in names or []:
                        s.members[str(n)] = gid
        except Exception:
            return cls()
        return s

    @classmethod
    def load(cls, font):
        for key in (USERDATA_KEY, LEGACY_USERDATA_KEY):
            try:
                data = font.userData[key]
            except Exception:
                data = None
            if data is not None:
                return cls.from_data(_plain(data))
        return cls()

    def save(self, font):
        """Writes the groups into the font's userData (removes the key when empty, unless the font
        still has Kinetikern2's groups: an empty record then keeps them from coming back)."""
        try:
            if not self.groups and font.userData[LEGACY_USERDATA_KEY] is None:
                if font.userData[USERDATA_KEY] is not None:
                    del font.userData[USERDATA_KEY]
                return True
            font.userData[USERDATA_KEY] = self.to_data()
            return True
        except Exception:
            return False


# the stored fields that hold numbers and flags: a property list may give them back as text ("0.5", "1"),
# read as numbers. Every other field is text, whatever it looks like: an id of digits alone (one an older
# version made), a group's name, the glyph names of its members.
NUMBER_FIELDS = ("version", "matchFrozen", "looseness", "force", "followSpacing", "followKerning")


def _plain(v, number=False):
    """NSDictionary / NSArray / NSString → dict / list / str; text that reads as a number becomes one only
    in a field that holds numbers (NUMBER_FIELDS)."""
    if hasattr(v, "keys") and callable(v.keys):
        return dict((str(k), _plain(v[k], str(k) in NUMBER_FIELDS)) for k in v.keys())
    if isinstance(v, (list, tuple)) or (hasattr(v, "count") and hasattr(v, "objectAtIndex_")):
        return [_plain(x) for x in v]
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return v
    if number:
        try:
            f = float(v)
            if str(v).strip().lstrip("-").replace(".", "", 1).isdigit():
                return f
        except (TypeError, ValueError):
            pass
    return str(v)


# ------------------------------------------------------------ sections

FIGURE_SUFFIXES = (".tf", ".lf", ".osf", ".tosf", ".sups", ".subs", ".sinf", ".numr", ".dnom", ".tnum", ".pnum",
                   ".onum", ".lnum", ".dnom", ".numerator", ".denominator")
FRACTION_NAMES = ("fraction", "onehalf", "onequarter", "threequarters", "onethird", "twothirds", "oneeighth",
                  "threeeighths", "fiveeighths", "seveneighths", "percent", "perthousand")

CASE_NAMES = {1: "Uppercase", 2: "Lowercase", 3: "Small caps", 4: "Minor"}


def script_label(script):
    """A readable script name ("Latin", "Cyrillic") from a Glyphs script name
    ("cyrillic"), an ISO 15924 code ("Cyrl") or kk3_bridge's packed code;
    None for none or Common."""
    if not script:
        return None
    import kk3_bridge as kb
    if isinstance(script, int):
        iso = "".join(chr((script >> s) & 0xFF) for s in (24, 16, 8, 0)).strip()
    else:
        iso = str(script).strip()
    if not iso:
        return None
    names = dict((v.lower(), k) for k, v in kb.SCRIPT_NAMES.items())
    name = names.get(iso.lower(), iso if iso.lower() in kb.SCRIPT_NAMES else None)
    if name is None:
        return iso if len(iso) == 4 else iso.capitalize()
    return name.capitalize()


def section_of(name, category, subcategory, case, script):
    """A readable section for one glyph (script first for letters)."""
    base = name.split(".")[0]
    lower = name.lower()
    if category == "Number":
        if subcategory == "Fraction" or any(f in base for f in FRACTION_NAMES) or ".numr" in lower or ".dnom" in lower:
            return "Figures · Fractions"
        if any(s in lower for s in (".sups", ".subs", ".sinf", "superior", "inferior")):
            return "Figures · Superiors and inferiors"
        if any(s in lower for s in (".tf", ".tnum", ".tosf")):
            return "Figures · Tabular"
        if any(s in lower for s in (".osf", ".onum")):
            return "Figures · Old-style"
        return "Figures"
    if category == "Letter":
        sc = script_label(script) or "Other script"
        c = CASE_NAMES.get(case or 0, "")
        if ".sc" in lower or ".smcp" in lower or ".c2sc" in lower:
            c = "Small caps"
        return "%s · %s" % (sc, c) if c else sc
    if category == "Punctuation":
        if any(q in base for q in ("quote", "guil")):
            return "Punctuation · Quotes"
        if any(d in base for d in ("dash", "hyphen")):
            return "Punctuation · Dashes"
        if any(b in base for b in ("paren", "bracket", "brace")):
            return "Punctuation · Brackets"
        return "Punctuation"
    if category == "Symbol":
        if subcategory == "Currency":
            return "Symbols · Currency"
        if subcategory == "Math":
            return "Symbols · Math"
        return "Symbols"
    if category == "Mark":
        return "Marks"
    return category or "Other"


# Tightness by category (the Categories window): every glyph's category, in
# the order the window lists them
CATEGORIES = (("capitals", "Capitals"), ("lowercase", "Lowercase"), ("smallcaps", "Small caps"),
              ("letters", "Letters without case"), ("figures", "Figures"), ("quotes", "Quotes"),
              ("brackets", "Brackets"), ("dashes", "Dashes"), ("punctuation", "Other punctuation"),
              ("symbols", "Symbols"), ("other", "Marks and other"))
CATEGORY_KEYS = tuple(k for k, _label in CATEGORIES)
# Keep the font's fit: the categories fitted on their own (engine fit groups);
# every other glyph follows the lowercase (kb.FIT_FOLLOW)
FIT_GROUPS = {"capitals": 1, "lowercase": 2, "smallcaps": 3, "letters": 4}
# a category's Looseness offset, slider units
OFFSET_RANGE = (-1.5, 1.5)


def category_of(name, category, subcategory, case, script):
    """The glyph's category for tightness by category (CATEGORY_KEYS)."""
    section = section_of(name, category, subcategory, case, script)
    head, _sep, tail = section.partition(" \u00b7 ")
    if category == "Letter":
        return {"Uppercase": "capitals", "Lowercase": "lowercase", "Small caps": "smallcaps"}.get(tail, "letters")
    if head == "Figures":
        return "figures"
    if head == "Punctuation":
        return {"Quotes": "quotes", "Brackets": "brackets", "Dashes": "dashes"}.get(tail, "punctuation")
    if head == "Symbols":
        return "symbols"
    return "other"


def snapshot_categories(snapshot):
    """category_of every glyph of a snapshot, in its glyph order."""
    return [category_of(*entry) for entry in snapshot_entries(snapshot)]


# The groups by_category makes, in this order, then one per script
CATEGORY_GROUPS = ("Figures", "Punctuation", "Symbols")


def by_category(group_set, entries):
    """Puts the glyphs of `entries` [(name, category, subcategory, case,
    script)] that are in no group yet into groups by kind, so each kind can
    be spaced on its own: Figures, Punctuation, Symbols, and the letters of
    every script but Latin (Cyrillic, Greek…: one group each; Latin letters
    keep the main settings). A group of that name that is there already is
    used, its settings kept; a new one starts at the main settings, so
    nothing changes until its Looseness or kerning force is set. Glyphs
    already in a group stay where they are. Returns [(group name, glyphs
    added)] in the order the groups are listed."""
    targets = {}
    for name, cat, sub, case, script in entries:
        if name in group_set.members:
            continue
        head = section_of(name, cat, sub, case, script).split(" \u00b7 ")[0]
        if head in CATEGORY_GROUPS or (cat == "Letter" and head not in ("Latin", "Other script")):
            targets.setdefault(head, []).append(name)
    order = [k for k in CATEGORY_GROUPS if k in targets] + sorted(k for k in targets if k not in CATEGORY_GROUPS)
    added = []
    for target in order:
        g = next((x for x in group_set.groups if x.name.strip().lower() == target.lower()), None)
        if g is None:
            g = group_set.add_group(target)
        added.append((target, group_set.assign(targets[target], g.gid)))
    return added


def snapshot_entries(snapshot):
    """[(name, category, subcategory, case, script)] of a snapshot's glyphs."""
    out = []
    for name in snapshot.names:
        info = snapshot.infos.get(name)
        out.append((name, getattr(info, "category", None), getattr(info, "subcategory", None),
                    getattr(info, "case", 0) or 0, getattr(info, "script", None)))
    return out


def snapshot_sections(snapshot):
    """sections() of a snapshot's glyphs, from what the snapshot read (no
    Glyphs calls: fast for fonts of thousands of glyphs)."""
    entries = []
    for name in snapshot.names:
        info = snapshot.infos.get(name)
        entries.append((name, getattr(info, "category", None), getattr(info, "subcategory", None),
                        getattr(info, "case", 0) or 0, getattr(info, "script", None)))
    return sections(entries)


def sections(entries):
    """[(name, category, subcategory, case, script)] → [(section, [names])],
    letters first by script and case, then figures, punctuation, symbols."""
    out = {}
    for name, cat, sub, case, script in entries:
        out.setdefault(section_of(name, cat, sub, case, script), []).append(name)

    def order(key):
        rank = 9
        if key.startswith("Latin"):
            rank = 0
        elif "·" in key and not key.startswith(("Figures", "Punctuation", "Symbols")):
            rank = 1
        elif key.startswith("Figures"):
            rank = 3
        elif key.startswith("Punctuation"):
            rank = 4
        elif key.startswith("Symbols"):
            rank = 5
        elif key == "Marks":
            rank = 6
        return (rank, key)

    return [(k, out[k]) for k in sorted(out, key=order)]


# ------------------------------------------------------------ symmetric glyphs
SYMMETRY_ROWS = 48  # heights at which the two profiles are compared
SYMMETRY_MEAN = 0.010  # their mean difference may be up to this share of the em...
SYMMETRY_MAX = 0.025  # ...and none of them more than this


def _flatten(contour, steps=8):
    """A closed contour of (x, y, kind) points (kk3_snapshot.bezier_contours:
    kind 2 off-curve) as a polygon [(x, y)]: line segments as they are,
    quadratic and cubic ones in `steps` pieces."""
    n = len(contour)
    start = next((k for k in range(n) if contour[k][2] != 2), None)
    if start is None:
        return [(p[0], p[1]) for p in contour]
    out = []
    p0 = contour[start]
    out.append((p0[0], p0[1]))
    offs = []
    for j in range(1, n + 1):
        p = contour[(start + j) % n]
        if p[2] == 2:
            offs.append(p)
            continue
        if len(offs) == 1:  # quadratic
            (cx, cy), (x0, y0) = offs[0][:2], out[-1]
            for s in range(1, steps + 1):
                t = s / float(steps)
                u = 1.0 - t
                out.append((u * u * x0 + 2 * u * t * cx + t * t * p[0], u * u * y0 + 2 * u * t * cy + t * t * p[1]))
        elif len(offs) == 2:  # cubic
            (ax, ay), (bx, by), (x0, y0) = offs[0][:2], offs[1][:2], out[-1]
            for s in range(1, steps + 1):
                t = s / float(steps)
                u = 1.0 - t
                out.append((u ** 3 * x0 + 3 * u * u * t * ax + 3 * u * t * t * bx + t ** 3 * p[0],
                            u ** 3 * y0 + 3 * u * u * t * ay + 3 * u * t * t * by + t ** 3 * p[1]))
        else:  # a line, or a run of off-curves taken as a polyline
            out.extend((q[0], q[1]) for q in offs)
            out.append((p[0], p[1]))
        offs = []
    return out


def profiles(contours, rows=SYMMETRY_ROWS):
    """(left, right) profiles of a glyph's outline: at `rows` heights between
    its lowest and highest ink, how far in from the left and from the right
    edge of its ink the outline starts (None at a height with no ink); None
    without ink."""
    polys = [_flatten(c) for c in contours if len(c) >= 2]
    pts = [p for poly in polys for p in poly]
    if not pts:
        return None
    x0 = min(p[0] for p in pts)
    x1 = max(p[0] for p in pts)
    y0 = min(p[1] for p in pts)
    y1 = max(p[1] for p in pts)
    if y1 - y0 <= 0 or x1 - x0 <= 0:
        return None
    dy = (y1 - y0) / float(rows)
    lo = [None] * rows
    hi = [None] * rows
    for poly in polys:
        m = len(poly)
        for k in range(m):
            ax, ay = poly[k]
            bx, by = poly[(k + 1) % m]
            if ay == by:
                continue
            ylo, yhi = (ay, by) if ay < by else (by, ay)
            # the rows whose height y0 + (r + 0.5) * dy this segment crosses
            r0 = max(0, int((ylo - y0) / dy - 0.5) + 1 if (ylo - y0) / dy - 0.5 >= 0 else 0)
            r1 = min(rows - 1, int((yhi - y0) / dy - 0.5))
            for r in range(r0, r1 + 1):
                y = y0 + (r + 0.5) * dy
                if y < ylo or y >= yhi:
                    continue
                x = ax + (bx - ax) * (y - ay) / (by - ay)
                if lo[r] is None or x < lo[r]:
                    lo[r] = x
                if hi[r] is None or x > hi[r]:
                    hi[r] = x
    left = [None if v is None else v - x0 for v in lo]
    right = [None if v is None else x1 - v for v in hi]
    return left, right


def is_symmetric(contours, upm, mean=SYMMETRY_MEAN, most=SYMMETRY_MAX):
    """True when a glyph's left and right profiles mirror each other: what the
    eye sees of it from either side is the same (A, H, O, o, v, x…; a serif
    A with a thin and a thick diagonal too, when its outer edges match)."""
    p = profiles(contours)
    if p is None:
        return False
    diffs = [abs(a - b) for a, b in zip(*p) if a is not None and b is not None]
    if len(diffs) < SYMMETRY_ROWS // 4:
        return False
    upm = float(upm) or 1000.0
    return sum(diffs) / len(diffs) <= mean * upm and max(diffs) <= most * upm


def symmetric_glyphs(snapshot, names=None):
    """The glyphs of the snapshot's spacing set (or of `names`) whose outlines
    are symmetric left to right (is_symmetric), in its order. An italic master
    read along its slant is compared in that upright frame."""
    out = []
    wanted = set(names) if names is not None else None
    for spec in getattr(snapshot, "specs", ()):
        if wanted is not None and spec.name not in wanted:
            continue
        if spec.contours and is_symmetric(spec.contours, snapshot.upm):
            out.append(spec.name)
    return out
