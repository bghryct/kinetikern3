# encoding: utf-8
"""
kk3_features — the sample text set with OpenType features.

The panes set the sample text glyph by glyph: each character by the font's
cmap, each /name escape as that glyph (kk3_snapshot.tokenize). With features
switched on (the Features window), each paragraph is then set again the way
Glyphs sets an Edit tab with those features selected: Glyphs' own feature
composer (GSFeatureComposer, which the Edit view uses) runs the font's
compiled features over it. The panes then show the glyphs a reader gets
(small caps, old-style figures, case forms, fractions, stylistic sets,
ligatures), the font as it is on the left and Kinetikern3 on the right, and
the preview spaces and kerns those glyphs as it does the rest of the sample.

How a paragraph goes through the composer:

* each glyph token becomes the character Glyphs gives that glyph in an Edit
  view (font.characterForGlyph_: its Unicode, else a private-use character
  of Glyphs' own), each space a space;
* the composer returns the text it sets, one character per glyph;
* each character becomes its glyph again (font.glyphForCharacter_), the
  font's space glyph a space.

A UFO (RoboFont: a fontParts or defcon font) has no composer. Its feature
code (font.features.text, with the files it includes) is compiled by
fontTools' feaLib into a stand-in font: TrueType, the UFO's glyphs in its
glyph order with empty outlines, the GSUB of the feature code, and its GDEF
with the glyph classes public.openTypeCategories gives (as ufo2ft builds the
font: lookups that skip marks skip the unencoded ones too) (UfoShaper).
Code that does not compile as it is but does without the features no
sample is set with (positioning ones, aalt) is compiled without them: a
.ttf or .otf RoboFont opened has its GSUB and GPOS as feature code
(fontFeatures writes it), whose mark feature can name lookups it could not
write. HarfBuzz (uharfbuzz, which RoboFont has) sets each run with it:

* each glyph token becomes a character of the stand-in's cmap: its Unicode,
  else a private-use character of its own (plane 15), each space a space;
  a precomposed letter (é, Hebrew's presentation forms) has one of its own
  too, outside the scripts HarfBuzz composes and decomposes to set them
  (joining and syllabic ones), so that HarfBuzz's normalization neither
  composes e and a combining acute into é nor decomposes é; it still puts
  marks in their canonical order;
* HarfBuzz sets the run under its script, in the script's direction, with
  the features switched on and none of those it applies by itself (ccmp,
  liga, calt, init, medi, fina…): as with Glyphs' composer, only the
  features switched on substitute; init, medi, fina and isol switched on
  are applied by joining position in a script that joins;
* each glyph HarfBuzz gives becomes its name again (the glyph order), the
  font's space glyph a space; a right-to-left run comes back in the order
  it was typed.

A paragraph is cut at characters the font does not have (they stay missing)
and at line breaks; the pieces are set one by one. Features only substitute
here: positioning features (kern, mark, cpsp…) are left out, since the panes
show the font's own kerning on the left and Kinetikern3's on the right.

Everything here runs on the main thread (GSFont is not thread-safe). A
paragraph takes about a millisecond; results are kept per paragraph and
features, so typing only sets the paragraph that changed. With no feature on,
the tokens are passed through untouched: the panes are exactly as before.
"""

from __future__ import division, print_function, unicode_literals

import io
import os
import re
import traceback
import unicodedata

try:
    from GlyphsApp import GSLTR, GSRTL
except ImportError:
    try:  # Glyphs 3 before 3.2
        from GlyphsApp import LTR as GSLTR, RTL as GSRTL
    except ImportError:  # outside Glyphs (tests, RoboFont)
        GSLTR, GSRTL = 0, 2

COMPOSER_CLASS = "GSFeatureComposer"
COMPOSE = "composeString_forFont_featureTags_script_language_writingDirection_characterIndexesByLayerIndex_error_"

# positioning features: the panes kern with the font's kerning or Kinetikern3's
POSITIONING = frozenset((
    "kern", "dist", "mark", "mkmk", "abvm", "blwm", "curs", "cpsp", "size", "opbd", "lfbd", "rtbd", "palt",
    "halt", "vkrn", "vpal", "vhal", "valt"))
# substitution features no reader applies to running text
HIDDEN = frozenset(("aalt",))

# the registered names of the features fonts usually have
NAMES = {
    "afrc": "Alternative fractions", "c2pc": "Petite capitals from capitals",
    "c2sc": "Small capitals from capitals", "calt": "Contextual alternates", "case": "Case-sensitive forms",
    "ccmp": "Glyph composition", "clig": "Contextual ligatures", "cswh": "Contextual swash",
    "dlig": "Discretionary ligatures", "dnom": "Denominators", "expt": "Expert forms", "falt": "Final glyph on line",
    "fina": "Terminal forms", "frac": "Fractions", "fwid": "Full widths", "half": "Half forms",
    "hist": "Historical forms", "hlig": "Historical ligatures", "hwid": "Half widths", "init": "Initial forms",
    "isol": "Isolated forms", "ital": "Italics", "jalt": "Justification alternates", "lnum": "Lining figures",
    "locl": "Localized forms", "medi": "Medial forms", "mgrk": "Mathematical Greek", "nalt": "Alternate annotation",
    "numr": "Numerators", "onum": "Oldstyle figures", "ordn": "Ordinals", "ornm": "Ornaments",
    "pcap": "Petite capitals", "pnum": "Proportional figures", "rand": "Randomize", "rclt": "Required contextual",
    "rlig": "Required ligatures", "rvrn": "Required variation alternates", "salt": "Stylistic alternates",
    "sinf": "Scientific inferiors", "smcp": "Small capitals", "subs": "Subscript", "sups": "Superscript",
    "swsh": "Swash", "titl": "Titling", "tnum": "Tabular figures", "unic": "Unicase", "zero": "Slashed zero",
    "liga": "Standard ligatures",
}
# what a browser or a layout application applies by default: the Features
# window's "Text defaults" switches these on (those the font has)
TEXT_DEFAULTS = ("ccmp", "locl", "rlig", "rclt", "calt", "clig", "liga", "rvrn")


# Glyphs' script names (GSGlyph.script) → OpenType script tags: the composer looks a run's features up
# under its script (an Arabic run set without "arab" keeps its isolated forms)
SCRIPT_TAGS = {
    "latin": "latn", "cyrillic": "cyrl", "greek": "grek", "coptic": "copt", "armenian": "armn", "georgian": "geor",
    "hebrew": "hebr", "arabic": "arab", "syriac": "syrc", "thaana": "thaa", "nko": "nko ", "devanagari": "dev2",
    "bengali": "bng2", "gurmukhi": "gur2", "gujarati": "gjr2", "oriya": "ory2", "tamil": "tml2", "telugu": "tel2",
    "kannada": "knd2", "malayalam": "mlm2", "sinhala": "sinh", "thai": "thai", "lao": "lao ", "tibetan": "tibt",
    "myanmar": "mym2", "khmer": "khmr", "ethiopic": "ethi", "cherokee": "cher", "tifinagh": "tfng",
    "mongolian": "mong", "han": "hani", "hangul": "hang", "kana": "kana", "hiragana": "kana", "katakana": "kana",
    "bopomofo": "bopo", "yi": "yi  ", "vai": "vai ", "adlam": "adlm", "canadian": "cans", "runic": "runr",
    "ogham": "ogam", "gothic": "goth", "javanese": "java", "balinese": "bali", "sundanese": "sund",
}

# ISO 15924 codes (kk3_snapshot.script_iso) whose OpenType script tag is not the code in lower case: the Indic
# scripts' and Myanmar's new tags (as SCRIPT_TAGS gives them), Hiragana's, and the tags padded with spaces
ISO_SCRIPT_TAGS = {
    "Deva": "dev2", "Beng": "bng2", "Guru": "gur2", "Gujr": "gjr2", "Orya": "ory2", "Taml": "tml2", "Telu": "tel2",
    "Knda": "knd2", "Mlym": "mlm2", "Mymr": "mym2", "Hira": "kana", "Laoo": "lao ", "Nkoo": "nko ", "Yiii": "yi  ",
    "Vaii": "vai ",
}
_ISO_CODE = re.compile(r"^[A-Za-z]{4}$")


def script_tag(script):
    """The OpenType script tag of a Glyphs script name, or None (no script, or one not listed: the font's
    default script)."""
    if not script:
        return None
    return SCRIPT_TAGS.get(str(script).strip().lower())


def ot_script_tag(iso):
    """The OpenType script tag of an ISO 15924 script code, as HarfBuzz tags a run ("Latn" → "latn", "Arab" →
    "arab", "Deva" → "dev2", "Hira" → "kana"): what RoboFont's window gives for a glyph's script (the snapshot's
    GlyphInfo.script, as kk3_snapshot.script_iso gives it; the packed code is read too). None for no script,
    Common, Inherited or Unknown (Z…) and private-use codes (Q…): the font's default script."""
    if isinstance(iso, int) and not isinstance(iso, bool):
        iso = "".join(chr((iso >> shift) & 0xFF) for shift in (24, 16, 8, 0)) if iso > 0 else ""
    code = str(iso or "").strip()
    if not _ISO_CODE.match(code):
        return None
    code = code[0].upper() + code[1:].lower()
    if code[0] in "ZQ":
        return None
    return ISO_SCRIPT_TAGS.get(code, code.lower())


def feature_name(tag, label=None):
    """A line for the window: "smcp — Small capitals", a stylistic set by its name in the font."""
    if label:
        return "%s — %s" % (tag, label)
    if len(tag) == 4 and tag[:2] == "ss" and tag[2:].isdigit():
        return "%s — Stylistic set %d" % (tag, int(tag[2:]))
    if len(tag) == 4 and tag[:2] == "cv" and tag[2:].isdigit():
        return "%s — Character variant %d" % (tag, int(tag[2:]))
    name = NAMES.get(tag)
    return "%s — %s" % (tag, name) if name else tag


def _label(feature):
    """A stylistic set's name in the font (its first label), or None."""
    try:
        labels = feature.labels
        if not labels:
            return None
        for label in labels:
            value = getattr(label, "value", None)
            if value:
                return str(value)
    except Exception:
        pass
    return None


def is_ufo(font):
    """True for a UFO font (RoboFont: a fontParts or defcon font), whose feature code is font.features.text; False
    for a GSFont (Glyphs), told apart by the Objective-C methods only it has. Neither app's API is imported."""
    if font is None or hasattr(font, "glyphForCharacter_") or hasattr(font, "characterForGlyph_"):
        return False
    try:
        return hasattr(font.features, "text")
    except Exception:
        return False


def font_features(font, errors=None):
    """[(tag, label or None)] of the font's substitution features that text can switch on, in the font's
    order: no positioning feature, no aalt, no inactive feature, each tag once. A UFO's are those of its
    feature code (_ufo_features); `errors`, a list, then gets why its code could not be read, if it could
    not."""
    if is_ufo(font):
        return _ufo_features(font, errors)
    out, seen = [], set()
    try:
        features = list(font.features)
    except Exception:
        return out
    for feature in features:
        try:
            tag = str(feature.name or "").strip()
            active = getattr(feature, "active", True)
            if callable(active):
                active = active()
        except Exception:
            continue
        if len(tag) != 4 or tag in POSITIONING or tag in HIDDEN or tag in seen or active is False:
            continue
        seen.add(tag)
        out.append((tag, _label(feature)))
    return out


def _code_points(text):
    """The code points of a string PyObjC hands over in UTF-16 halves (a
    character above U+FFFF comes as a surrogate pair)."""
    out = []
    i, n = 0, len(text)
    while i < n:
        c = ord(text[i])
        if 0xD800 <= c < 0xDC00 and i + 1 < n and 0xDC00 <= ord(text[i + 1]) < 0xE000:
            c = 0x10000 + ((c - 0xD800) << 10) + (ord(text[i + 1]) - 0xDC00)
            i += 1
        out.append(c)
        i += 1
    return out


class Shaper(object):
    """Sets the sample's tokens with features, through Glyphs' composer. A
    UFO font (is_ufo) gets a UfoShaper instead: the same, through HarfBuzz.

    `space`, `newline`, `missing`: the tokens kk3_snapshot.tokenize makes
    besides glyph names."""

    CACHE_LIMIT = 512  # paragraphs kept per Shaper
    left_out = ()  # features the font's code compiled without (a UFO's: UfoShaper)
    note = None  # then why

    def __new__(cls, font=None, *args, **kwargs):
        if cls is Shaper and is_ufo(font):
            cls = UfoShaper
        return super(Shaper, cls).__new__(cls)

    def __init__(self, font, space=" ", newline="\n", missing=None):
        self.font = font
        self.space, self.newline, self.missing = space, newline, missing
        self.compiled = False
        self.error = None  # why the last set could not be made (shown in the window)
        self._composer = None
        self._chars = {}  # glyph name → its character in an Edit view (None: none)
        self._names = {}  # code point → glyph name (None: no glyph)
        self._cache = {}  # (run, tags, rtl, script) → tokens
        try:
            from Foundation import NSClassFromString
            self._composer = NSClassFromString(COMPOSER_CLASS)
        except Exception:
            self._composer = None

    @property
    def available(self):
        """Glyphs has a feature composer this can call."""
        return self._composer is not None and hasattr(self._composer, COMPOSE)

    def forget(self):
        """The font's glyphs or features changed (read again): everything is looked up and compiled anew."""
        self.compiled = False
        self._chars = {}
        self._names = {}
        self._cache = {}

    def compile(self):
        """Compiles the font's features as Glyphs does for an Edit view (Font Info ▸ Features ▸ Compile): the
        composer sets text with what was compiled last. True when it compiled."""
        self.compiled = True
        try:
            result = self.font.compileFeatures()
        except Exception as e:
            # the reason on the line the window shows, the traceback in the Macro panel
            self.error = "the font's features could not be compiled: %s: %s" % (type(e).__name__, e)
            traceback.print_exc()
            return False
        ok = result[0] if isinstance(result, tuple) else result
        if ok is False:
            err = result[1] if isinstance(result, tuple) and len(result) > 1 else None
            self.error = "the font's features do not compile%s" % (": %s" % err if err is not None else "")
            return False
        self.error = None
        return True

    def _char(self, name):
        ch = self._chars.get(name, False)
        if ch is False:
            ch = None
            try:
                glyph = self.font.glyphs[name]
                if glyph is not None:
                    ch = self.font.characterForGlyph_(glyph)
                    if isinstance(ch, int):  # Glyphs 4 gives the code point
                        ch = chr(ch) if 0 < ch <= 0x10FFFF else None
                    else:
                        ch = str(ch) if ch else None
            except Exception:
                ch = None
            self._chars[name] = ch
        return ch

    def _name(self, code):
        name = self._names.get(code, False)
        if name is False:
            name = None
            try:
                glyph = self.font.glyphForCharacter_(code)
                if glyph is not None:
                    name = str(glyph.name)
            except Exception:
                name = None
            self._names[code] = name
        return name

    def shape(self, tokens, tags, space_glyph=None, is_rtl=None, script_of=None):
        """`tokens` set with the features `tags` (a list of tags, in any order).

        `space_glyph`: the font's word space (a glyph the composer gives
        back for a space becomes a space token again); `is_rtl(name)`: whether
        a glyph is set right to left (a run that starts with one is set right
        to left); `script_of(name)`: a glyph's OpenType script tag or None. A
        piece is set in runs of one script each; glyphs without a script
        (figures, punctuation) and spaces go with the run they are in. With
        no tags, or without a composer, the tokens come back as they are."""
        tokens = list(tokens)
        tags = tuple(sorted(set(str(t) for t in tags or ())))
        if not tags or not self.available:
            return tokens
        if not self.compiled:
            self.compile()
        out = []
        segment = []
        for tok in tokens:
            if tok == self.newline or tok is self.missing:
                out.extend(self._runs(segment, tags, space_glyph, is_rtl, script_of))
                segment = []
                out.append(tok)
            else:
                segment.append(tok)
        out.extend(self._runs(segment, tags, space_glyph, is_rtl, script_of))
        return out

    def _runs(self, segment, tags, space_glyph, is_rtl, script_of):
        """A piece of a paragraph set run by run, one script per run."""
        if script_of is None:
            return self._segment(segment, tags, space_glyph, is_rtl, None)
        runs = []  # [(script, tokens)]
        pending = []  # spaces and glyphs without a script before the first glyph with one
        for tok in segment:
            script = None if tok == self.space else script_of(tok)
            if script is None:
                (runs[-1][1] if runs else pending).append(tok)
            elif runs and runs[-1][0] == script:
                runs[-1][1].append(tok)
            else:
                runs.append((script, pending + [tok]))
                pending = []
        if not runs:
            return self._segment(pending, tags, space_glyph, is_rtl, None)
        out = []
        for script, run in runs:
            out.extend(self._segment(run, tags, space_glyph, is_rtl, script))
        return out

    def _segment(self, segment, tags, space_glyph, is_rtl, script):
        """One run of a paragraph (glyphs and spaces) set with `tags` in `script` (an OpenType tag or None)."""
        if not any(tok != self.space for tok in segment):
            return segment
        first = next(tok for tok in segment if tok != self.space)
        rtl = bool(is_rtl(first)) if is_rtl is not None else False
        key = (tuple(segment), tags, rtl, script)
        cached = self._cache.get(key)
        if cached is not None:
            return list(cached)
        shaped = self._compose(segment, tags, space_glyph, rtl, script)
        if shaped is None:
            return segment  # not set (self.error says why, if something failed): the piece stays as typed
        self.error = None
        if len(self._cache) >= self.CACHE_LIMIT:
            self._cache.clear()
        self._cache[key] = tuple(shaped)
        return shaped

    def _compose(self, segment, tags, space_glyph, rtl, script):
        """The run set by Glyphs' composer: its tokens, or None when it cannot be set."""
        chars = []
        for tok in segment:
            ch = " " if tok == self.space else self._char(tok)
            if ch is None:
                return None  # a glyph the composer cannot be given: the piece stays as typed
            chars.append(ch)
        try:
            from Foundation import NSAttributedString, NSMutableArray
            text = NSAttributedString.alloc().initWithString_("".join(chars))
            indexes = NSMutableArray.array()
            composed = getattr(self._composer, COMPOSE)(text, self.font, list(tags), script, None,
                                                        GSRTL if rtl else GSLTR, indexes, None)
            if isinstance(composed, tuple):
                composed = composed[0]
            if composed is None:
                self.error = "Glyphs' feature composer set nothing"
                return None
            result = str(composed.string())
        except Exception as e:
            self.error = "Glyphs' feature composer failed: %s: %s" % (type(e).__name__, e)
            traceback.print_exc()
            return None
        shaped = []
        for code in _code_points(result):
            if code == 0x20:
                shaped.append(self.space)
                continue
            name = self._name(code)
            if name is None:
                shaped.append(self.missing)
            elif name == space_glyph:
                shaped.append(self.space)
            else:
                shaped.append(name)
        return shaped


# ------------------------------------------------------------------ UFO fonts (RoboFont): HarfBuzz

# what HarfBuzz applies to a run by itself: switched off unless switched on, as Glyphs' composer applies only
# the features it is given. Every run's (rvrn, the direction's, fractions around a U+2044 fraction slash, rand,
# ccmp, locl, rlig, calt, clig, liga, rclt and the positioning ones), then those of its shapers for Arabic and
# Syriac, for Indic, Khmer, Myanmar and the Universal Shaping Engine, and for Hangul
HB_OWN = (
    "rvrn", "ltra", "ltrm", "rtla", "rtlm", "frac", "numr", "dnom", "rand", "abvm", "blwm", "ccmp", "locl", "mark",
    "mkmk", "rlig", "calt", "clig", "curs", "dist", "kern", "liga", "rclt", "vert",
    "stch", "isol", "fina", "fin2", "fin3", "medi", "med2", "init", "mset",
    "nukt", "akhn", "rphf", "rkrf", "pref", "blwf", "abvf", "half", "pstf", "vatu", "cjct", "cfar", "pres", "abvs",
    "blws", "psts", "haln",
    "ljmo", "vjmo", "tjmo")

# scripts (ISO 15924) HarfBuzz shapes by joining position (Arabic, Syriac, and the Universal Shaping Engine's
# joining scripts), by syllable (Indic, Khmer, Myanmar, the Universal Shaping Engine) or by jamo (Hangul)
_JOINING = frozenset(("Arab", "Syrc", "Mong", "Nkoo", "Phag", "Mand", "Mani", "Phlp", "Adlm", "Rohg", "Sogd",
                      "Chrs", "Ougr"))
_INDIC = frozenset(("Deva", "Beng", "Guru", "Gujr", "Orya", "Taml", "Telu", "Knda", "Mlym"))
_SYLLABIC = _INDIC | frozenset((
    "Khmr", "Mymr", "Sinh", "Tibt", "Bali", "Java", "Sund", "Bugi", "Tglg", "Hano", "Buhd", "Tagb", "Limb", "Tale",
    "Sylo", "Khar", "Cham", "Kali", "Lepc", "Lana", "Mtei", "Rjng", "Saur", "Bhks", "Gran", "Khoj", "Sind", "Mahj",
    "Modi", "Shrd", "Sidd", "Takr", "Tirh", "Ahom", "Newa", "Gonm", "Gong", "Dogr", "Nand", "Soyo", "Zanb", "Diak",
    "Kthi", "Brah", "Cakm", "Batk", "Tavt", "Kawi"))
# the features those shapers apply to some glyphs of a run only, and the scripts they do it in: switched on, such a
# feature is left to HarfBuzz in a run of those scripts (applied where it belongs, as a reader gets it: an Arabic
# letter's initial form at the start of a word only), and applied to every glyph of other runs
_POSITIONAL = {
    "isol": _JOINING, "init": _JOINING | _INDIC, "medi": _JOINING, "fina": _JOINING,
    "fin2": frozenset(("Syrc",)), "fin3": frozenset(("Syrc",)), "med2": frozenset(("Syrc",)),
    "rphf": _SYLLABIC, "pref": _SYLLABIC, "blwf": _SYLLABIC, "abvf": _SYLLABIC, "half": _SYLLABIC,
    "pstf": _SYLLABIC, "cfar": frozenset(("Khmr",)),
    "ljmo": frozenset(("Hang",)), "vjmo": frozenset(("Hang",)), "tjmo": frozenset(("Hang",)),
}
# characters HarfBuzz rewrites by itself whatever the features (Thai's and Lao's AM, split into two): their
# glyphs are given to it by a private-use character, as are those of the characters it mirrors in a
# right-to-left run (brackets…) and of precomposed letters (_composite: its normalization would compose a letter
# and a combining mark into one, or take one apart), so that only the features switched on change a glyph.
# HarfBuzz still puts marks in their canonical order, and still composes and decomposes where a script's
# shaping needs it (Arabic's alef with hamza, Indic split vowels): there a reader gets the same from the font
_REWRITTEN = frozenset((0x0E33, 0x0EB3))
_PRIVATE_USE = ((0xF0000, 0xFFFFE), (0x100000, 0x10FFFE))  # planes 15 and 16

_NEEDED = ("uharfbuzz", "fontTools.feaLib.builder", "fontTools.feaLib.parser", "fontTools.fontBuilder")
_HB = None  # uharfbuzz once imported with what compiles a UFO's features (False: they cannot be)
_HB_SCRIPTS = {}  # OpenType script tag → HarfBuzz's script (ISO 15924), or None
_HB_DIRECTIONS = {}  # ISO 15924 → the direction HarfBuzz sets the script in


def _harfbuzz():
    """uharfbuzz, or None when it (or fontTools' feaLib and fontBuilder) cannot be imported."""
    global _HB
    if _HB is None:
        try:
            import importlib
            _HB = [importlib.import_module(name) for name in _NEEDED][0]
        except Exception:
            _HB = False
    return _HB or None


def _naked(font):
    """The defcon font of a fontParts font (a defcon font stays as it is)."""
    naked = getattr(font, "naked", None)
    return naked() if callable(naked) else font


def _feature_text(ufo):
    try:
        text = ufo.features.text
    except Exception:
        return ""
    return str(text) if text else ""


def _ufo_path(font):
    """The .ufo's path (None: not saved)."""
    for f in (font, _naked(font)):
        try:
            path = getattr(f, "path", None)
        except Exception:
            path = None
        if path:
            return str(path)
    return None


def _glyph_names(ufo):
    try:
        return [str(name) for name in ufo.keys()]
    except Exception:
        return []


def _ufo_features(font, errors=None):
    """font_features of a UFO: the feature blocks of its feature code and of the files it includes, as feaLib
    parses them. Code it cannot parse is parsed without the features no sample is set with, as _StandIn compiles
    it then; code that does not parse that way either is scanned for its feature blocks (its includes left out),
    and `errors` (a list, or None) gets why, on one line (_code_message)."""
    ufo = _naked(font)
    text = _feature_text(ufo)
    if not text.strip():
        return []
    names = set(_glyph_names(ufo))
    names.add(".notdef")
    path = _ufo_path(font)
    try:
        blocks = _ast_features(_parse_fea(text, names, path))
    except Exception as error:
        try:
            cut, left_out, _first = _without_features(text, POSITIONING | HIDDEN)
            if not left_out:
                raise error
            try:
                blocks = _ast_features(_parse_fea(cut, names, path))
            except Exception as cut_error:
                error.without = (tuple(left_out), cut_error)
                raise error
        except Exception:
            blocks = _scan_features(text)
            if errors is not None:
                errors.append(_code_message(error, path))
    order, labels = [], {}
    for tag, label in blocks:
        tag = str(tag).strip()
        if len(tag) != 4 or tag in POSITIONING or tag in HIDDEN:
            continue
        if tag not in labels:
            order.append(tag)
            labels[tag] = label
        elif labels[tag] is None and label:
            labels[tag] = label
    return [(tag, labels[tag]) for tag in order]


def _fea_name(path):
    """The name feaLib's errors give a UFO's feature code (its own, not an included file's): features.fea in
    the .ufo at `path` (an unsaved font's: features.fea)."""
    return os.path.join(os.path.normpath(path), "features.fea") if path else "features.fea"


def _parse_fea(text, glyph_names, path):
    """The feaLib syntax tree of a UFO's feature code. Its include()s are read from the folder the UFO is in (the
    UFO specification's rule, as ufo2ft reads them), else from inside the UFO."""
    from fontTools.feaLib.error import IncludedFeaNotFound
    from fontTools.feaLib.parser import Parser
    name, folders = _fea_name(path), [None]
    if path:
        path = os.path.normpath(path)
        folders = [os.path.dirname(path), path]
    for k, folder in enumerate(folders):
        stream = io.StringIO(text)
        stream.name = name
        try:
            return Parser(stream, glyph_names, includeDir=folder).parse()
        except IncludedFeaNotFound:
            if k == len(folders) - 1:
                raise
    return None


def _ast_features(doc):
    """[(tag, label or None)] of the feature blocks of a feaLib syntax tree, in their order."""
    from fontTools.feaLib import ast
    return [(str(statement.name), _ast_label(statement, ast)) for statement in doc.statements
            if isinstance(statement, ast.FeatureBlock)]


def _ast_label(block, ast):
    """A stylistic set's name (featureNames) or a character variant's (cvParameters' FeatUILabelNameID) in a
    feature block, or None."""
    records = []

    def walk(statements):
        for s in statements:
            if isinstance(s, ast.FeatureNameStatement) or (
                    isinstance(s, ast.CVParametersNameStatement) and s.block_name == "FeatUILabelNameID"):
                records.append((s.platformID, s.langID, s.string))
            elif isinstance(s, ast.NestedBlock):
                walk(s.statements)

    walk(block.statements)
    return _best_name(records)


def _best_name(records):
    """The name a window shows of [(platform, language, string)]: the Windows English one, else a Windows one,
    else the first."""
    for platform, language in ((3, 0x409), (3, None), (None, None)):
        for p, lang, string in records:
            if string and (platform is None or p == platform) and (language is None or lang == language):
                return str(string)
    return None


_FEA_TOKEN = re.compile(r'"[^"]*"?|#[^\r\n]*|[{};]|[^\s{};"#]+')
_ESCAPE = {1: re.compile(r"\\([0-9A-Fa-f]{2})"), 3: re.compile(r"\\([0-9A-Fa-f]{4})")}


def _scan_features(text):
    """[(tag, label or None)] of the top-level "feature xxxx {" blocks of feature code feaLib cannot parse
    (comments and strings skipped), the label from a featureNames or FeatUILabelNameID block's name "…"."""
    tokens = [t for t in _FEA_TOKEN.findall(text or "") if t[:1] != "#"]
    found = []  # [tag, [(platform, language, string)]]
    depth = 0
    naming = 0  # the depth inside a featureNames or FeatUILabelNameID block (0: none)
    block = None
    i, n = 0, len(tokens)
    while i < n:
        tok = tokens[i]
        if tok == "{":
            depth += 1
        elif tok == "}":
            if naming and depth == naming:
                naming = 0
            depth = max(0, depth - 1)
            if depth == 0:
                block = None
        elif depth == 0 and tok == "feature" and i + 2 < n:
            j = i + 2 + (tokens[i + 2] == "useExtension")
            if j < n and tokens[j] == "{":
                block = [tokens[i + 1], []]
                found.append(block)
                depth, i = 1, j + 1
                continue
        elif block is not None and tok in ("featureNames", "FeatUILabelNameID") and i + 1 < n \
                and tokens[i + 1] == "{":
            naming = depth + 1
        elif naming and tok == "name":
            j, numbers = i + 1, []
            while j < n and tokens[j][:1] != '"' and tokens[j] not in ("{", "}", ";"):
                numbers.append(tokens[j])
                j += 1
            if j < n and tokens[j][:1] == '"':
                try:
                    platform = int(numbers[0], 0) if numbers else 3
                    language = int(numbers[2], 0) if len(numbers) > 2 else (0 if platform == 1 else 0x409)
                except ValueError:
                    platform, language = 3, None
                escape = _ESCAPE.get(platform, _ESCAPE[3])
                string = escape.sub(lambda m: chr(int(m.group(1), 16)), tokens[j][1:].rstrip('"'))
                block[1].append((platform, language, string))
                i = j
        i += 1
    return [(tag, _best_name(records)) for tag, records in found]


_LINE_BREAK = re.compile(r"\r\n|\r|\n")  # a line of feaLib's (its lexer counts \r\n as one break)


def _without_features(text, tags):
    """(feature code, the tags left out, the line the first block left out starts on): `text` with its
    top-level "feature xxxx { … } xxxx;" blocks of the features `tags` left out, in the order they come,
    comments and strings skipped as _scan_features skips them. A block left out leaves its line breaks, so that
    the lines after it keep their numbers (feaLib's errors name them). The code is returned as it is, with no tag
    and no line, when there is no such block, or when a block of them is not closed."""
    tokens = [(m.start(), m.end(), m.group()) for m in _FEA_TOKEN.finditer(text or "") if m.group()[:1] != "#"]
    pieces, left_out = [], []
    first = None
    pos = depth = i = 0
    n = len(tokens)
    while i < n:
        tok = tokens[i][2]
        if tok == "{":
            depth += 1
        elif tok == "}":
            depth = max(0, depth - 1)
        elif depth == 0 and tok == "feature" and i + 2 < n and tokens[i + 1][2] in tags:
            tag = tokens[i + 1][2]
            j = i + 2 + (tokens[i + 2][2] == "useExtension")
            if j < n and tokens[j][2] == "{":
                k, inner = j + 1, 1
                while k < n and inner:
                    inner += {"{": 1, "}": -1}.get(tokens[k][2], 0)
                    k += 1
                if inner:
                    return text, [], None  # not closed: where it ends is anybody's guess
                if k < n and tokens[k][2] == tag:  # "} xxxx;"
                    k += 1
                    if k < n and tokens[k][2] == ";":
                        k += 1
                start, end = tokens[i][0], tokens[k - 1][1]
                if first is None:
                    first = 1 + len(_LINE_BREAK.findall(text, 0, start))
                pieces.append(text[pos:start])
                pieces.append("\n" * len(_LINE_BREAK.findall(text, start, end)))
                pos = end
                if tag not in left_out:
                    left_out.append(tag)
                i = k
                continue
        i += 1
    if not left_out:
        return text, [], None
    pieces.append(text[pos:])
    return "".join(pieces), left_out, first


def _hb_script(tag):
    """HarfBuzz's script (ISO 15924) of an OpenType script tag, or None (DFLT, or none: the font's default
    script)."""
    iso = _HB_SCRIPTS.get(tag, False)
    if iso is False:
        try:
            iso = str(_harfbuzz().ot_tag_to_script(str(tag))) or None
        except Exception:
            iso = None
        _HB_SCRIPTS[tag] = iso
    return iso


def _hb_direction(iso):
    """The direction HarfBuzz sets a script in: "rtl" for Arabic, Hebrew…, else "ltr". A run is given in the
    order it was typed, so in its script's direction: given the other one, HarfBuzz would read it as laid out
    the other way round (an Arabic word's letters joined from its end)."""
    direction = _HB_DIRECTIONS.get(iso)
    if direction is None:
        direction = "ltr"
        try:
            probe = _harfbuzz().Buffer()
            probe.script = iso
            probe.guess_segment_properties()
            direction = "rtl" if str(probe.direction) == "rtl" else "ltr"
        except Exception:
            pass
        _HB_DIRECTIONS[iso] = direction
    return direction


def _hb_features(tags, iso):
    """HarfBuzz's features for a run of the script `iso` with `tags` switched on: those on, and every one it
    applies by itself (HB_OWN) off, unless on. One a shaper of the script applies to some glyphs only
    (_POSITIONAL: init in an Arabic run) is left to it, else applied to every glyph."""
    features = dict.fromkeys(HB_OWN, False)
    for tag in tags:
        if iso in _POSITIONAL.get(tag, ()):
            features.pop(tag, None)
        else:
            features[tag] = True
    return features


def _composite(code, hb):
    """True for a character with a canonical decomposition (é, Å, Hebrew's presentation forms, a singleton such
    as the ohm sign) of a script HarfBuzz neither composes nor decomposes to shape it: not a joining or syllabic
    one (Arabic's alef with hamza, Indic split vowels and nukta letters stay HarfBuzz's to compose and take
    apart)."""
    try:
        decomposition = unicodedata.decomposition(chr(code))
    except (ValueError, OverflowError):
        return False
    if not decomposition or decomposition.startswith("<"):
        return False
    try:
        probe = hb.Buffer()
        probe.add_str(chr(code))
        probe.guess_segment_properties()
        iso = str(probe.script or "")
    except Exception:
        return False
    return iso not in _JOINING and iso not in _SYLLABIC


def _private_use(taken):
    """Private-use code points not in `taken`, plane 15 first."""
    for start, stop in _PRIVATE_USE:
        for code in range(start, stop):
            if code not in taken:
                yield code


def _glyph_order(ufo, names):
    """The UFO's glyph order (public.glyphOrder), the glyphs it leaves out after it in name order, .notdef
    first (one stands in when the UFO has none: the glyph HarfBuzz gives a character the cmap lacks)."""
    present = set(names)
    try:
        listed = [str(name) for name in (getattr(ufo, "glyphOrder", None) or ())]
    except Exception:
        listed = []
    order, seen = [], set()
    for name in listed + sorted(present):
        if name in present and name not in seen:
            seen.add(name)
            order.append(name)
    if ".notdef" in seen:
        order.remove(".notdef")
    order.insert(0, ".notdef")
    return order


def _unicodes(ufo, names):
    """glyph name → its code points: from the font's Unicode data (defcon's, read without loading every glyph),
    else from each glyph."""
    out = {}
    data = getattr(ufo, "unicodeData", None)
    if data is not None:
        try:
            for code, glyphs in data.items():
                for name in glyphs:
                    out.setdefault(str(name), []).append(int(code))
            for codes in out.values():
                codes.sort()
            return out
        except Exception:
            out = {}
    for name in names:
        try:
            codes = ufo[name].unicodes
        except Exception:
            continue
        if codes:
            out[name] = sorted(int(c) for c in codes)
    return out


def _fea_message(error, path):
    """A feaLib error on one line, its file named without the UFO's folder."""
    message = " ".join(str(error).split())
    if path:
        folder = os.path.normpath(path) + os.sep
        message = message.replace(folder, "").replace(os.path.dirname(folder.rstrip(os.sep)) + os.sep, "")
    return message


def _code_message(error, path):
    """Why a UFO's feature code does not compile, on one line: feaLib's error, or, when the code does not compile
    without the features no sample is set with either (error.without: those tags and that error), that error
    first, as it is the one that keeps the sample as typed, then the code's own."""
    without = getattr(error, "without", None)
    if without:
        tags, cut_error = without
        return "%s (without %s; as it is: %s)" % (_fea_message(cut_error, path), ", ".join(tags),
                                                  _fea_message(error, path))
    return _fea_message(error, path)


def _before(error, name, line):
    """True when feaLib's `error` lies in the code `name` (not in a file it includes) before line `line`: the
    code without the blocks from that line on fails there the same way."""
    location = getattr(error, "location", None)
    try:
        where, at = location[0], int(location[1])
    except (TypeError, IndexError, ValueError):
        return False
    return line is not None and where == name and at < line


def _gdef_classes(ufo, doc):
    """Adds to a feaLib syntax tree the GDEF glyph classes the UFO's public.openTypeCategories gives, where its
    code has none, as ufo2ft does when it builds the font (its GdefFeatureWriter): HarfBuzz would take an
    unencoded mark, given by a private-use character, for a base, and a lookup that skips marks would not skip
    it. False when the writer failed (`doc` may then be half written); True otherwise, also without ufo2ft."""
    try:
        from ufo2ft.featureWriters import GdefFeatureWriter
    except Exception:
        return True
    try:
        GdefFeatureWriter().write(ufo, doc)
    except Exception:
        return False
    return True


class _StandIn(object):
    """A UFO's feature code compiled for HarfBuzz: a TrueType font with the UFO's glyphs in its glyph order
    (.notdef first) and empty outlines, a cmap that gives every glyph a character (its Unicode, else a
    private-use code point of its own: a precomposed letter's too, _composite), and the GSUB (with the GDEF it
    needs, its glyph classes from public.openTypeCategories where the code has none) feaLib builds from the
    code.

    `order`: glyph names by glyph id; `chars`: glyph name → the character it is given by; `space_id`: the
    glyph a space is set with (the UFO's U+0020, else one standing in); `blank`: the glyph ids no UFO glyph
    has (a missing token).

    Feature code that does not compile as it is may compile without the features no sample is set with (the
    positioning ones and aalt): RoboFont writes a .ttf's or .otf's GSUB and GPOS as feature code when it opens
    one (fontFeatures), and a mark feature can name lookups it could not write, an aalt carry script
    statements. The stand-in is then compiled without those: `left_out` lists them, `code_error` is the error
    of the code as it is (else () and None). Code that does not compile without them either raises its own
    error, as it is, with error.without: (the tags left out, the error without them). An error in the code
    before the first block left out is raised as it is, with no second try: the code is the same up to there,
    and feaLib reads and builds it statement by statement."""

    def __init__(self, font, hb):
        from fontTools.feaLib.error import FeatureLibError

        ufo = _naked(font)
        names = _glyph_names(ufo)
        present = set(names)
        order = _glyph_order(ufo, names)
        unicodes = _unicodes(ufo, names)
        cmap = {}
        for name in order:
            for code in unicodes.get(name, ()):
                if 0 < code <= 0x10FFFF and not 0xD800 <= code < 0xE000 and not _composite(code, hb):
                    cmap.setdefault(code, name)
        if 0x20 not in cmap:  # a space is given as U+0020: a glyph of the stand-in's own sets it
            name, k = ".kk3space", 1
            while name in present:
                name, k = ".kk3space%d" % k, k + 1
            order.append(name)
            cmap[0x20] = name
        chars = {}
        free = _private_use(set(cmap))
        for name in order:
            if name not in present:
                continue
            char = None
            for code in unicodes.get(name, ()):
                if cmap.get(code) == name and code not in _REWRITTEN and not unicodedata.mirrored(chr(code)):
                    char = chr(code)
                    break
            if char is None:
                code = next(free)
                cmap[code] = name
                char = chr(code)
            chars[name] = char
        self.order = order
        self.chars = chars
        self.space_id = order.index(cmap[0x20])
        self.blank = frozenset(gid for gid, name in enumerate(order) if name not in present and gid != self.space_id)
        text, path = _feature_text(ufo), _ufo_path(font)
        self.left_out, self.code_error = (), None
        try:
            self.data = self._compile(order, cmap, text, path, ufo)
        except FeatureLibError as error:
            cut, left_out, first = _without_features(text, POSITIONING | HIDDEN)
            if not left_out or _before(error, _fea_name(path), first):
                raise
            try:
                self.data = self._compile(order, cmap, cut, path, ufo)
            except Exception as cut_error:
                error.without = (tuple(left_out), cut_error)
                raise error  # the code's own error, as it is, with the one without them
            self.left_out, self.code_error = tuple(left_out), error
        self.face = hb.Face(self.data)
        self.hb_font = hb.Font(self.face)

    @classmethod
    def _compile(cls, order, cmap, text, path, ufo=None):
        """The stand-in font's data with the GSUB of the feature code `text`, and the GDEF it builds when it can
        (glyph classes, from the UFO's public.openTypeCategories where the code has none, and mark sets for
        lookup flags, as the font compiled has them)."""
        from fontTools.feaLib.error import FeatureLibError
        try:
            return cls._build(order, cmap, text, path, ("GSUB", "GDEF"), ufo)
        except FeatureLibError:
            raise  # the feature code's own error
        except Exception:
            return cls._build(order, cmap, text, path, ("GSUB",))

    @staticmethod
    def _build(order, cmap, text, path, tables, ufo=None):
        """The stand-in font's data, with `tables` compiled from the feature code `text` (with the UFO's glyph
        classes, `ufo` given and GDEF among them: _gdef_classes)."""
        from fontTools.feaLib.builder import Builder
        from fontTools.fontBuilder import FontBuilder
        from fontTools.ttLib.tables._g_l_y_f import Glyph

        builder = FontBuilder(unitsPerEm=1000, isTTF=True)
        builder.setupGlyphOrder(order)
        builder.setupCharacterMap(cmap, allowFallback=True)
        builder.setupGlyf(dict((name, Glyph()) for name in order))
        builder.setupHorizontalMetrics(dict((name, (0, 0)) for name in order))
        builder.setupHorizontalHeader()
        if text.strip():
            doc = _parse_fea(text, set(order), path)
            if ufo is not None and "GDEF" in tables and not _gdef_classes(ufo, doc):
                doc = _parse_fea(text, set(order), path)  # the classes could not be written: the code as it is
            Builder(builder.font, doc).build(tables=list(tables))
        stream = io.BytesIO()
        builder.font.save(stream)
        return stream.getvalue()


class UfoShaper(Shaper):
    """The Shaper of a UFO font (RoboFont: fontParts or defcon; Shaper() makes
    one for it): the runs of Shaper, each set by HarfBuzz with the stand-in
    font feaLib compiles from the UFO's feature code (_StandIn)."""

    def __init__(self, font, space=" ", newline="\n", missing=None):
        self.font = font
        self.space, self.newline, self.missing = space, newline, missing
        self.compiled = False
        self.error = None  # why the last set could not be made (shown in the window)
        self.left_out = ()  # the features the code compiled without (_StandIn.left_out)
        self.note = None  # then why (shown in the window)
        self._cache = {}  # (run, tags, rtl, script) → tokens
        self._setups = {}  # (tags, script, rtl) → (ISO script, direction, HarfBuzz features)
        self._standin = None  # the compiled features (None: not compiled, or they do not compile)

    @property
    def available(self):
        """fontTools' feaLib and uharfbuzz can be imported (RoboFont has both)."""
        return _harfbuzz() is not None

    def forget(self):
        """The font's glyphs or features changed (read again): everything is looked up and compiled anew."""
        self.compiled = False
        self._cache = {}
        self._standin = None
        self.left_out, self.note = (), None

    def compile(self):
        """Compiles the UFO's feature code (font.features.text, with the files it includes) into the stand-in
        font HarfBuzz sets the sample with. True when it compiled; else self.error says why. Code that compiles
        only without the features no sample is set with (_StandIn) compiles so: self.note says so."""
        self.compiled = True
        self._standin = None
        self._cache = {}
        self.left_out, self.note = (), None
        hb = _harfbuzz()
        if hb is None:
            self.error = "uharfbuzz and fontTools' feaLib are needed to set the sample with the font's features"
            return False
        try:
            self._standin = _StandIn(self.font, hb)
        except Exception as e:
            from fontTools.feaLib.error import FeatureLibError
            if isinstance(e, FeatureLibError):
                self.error = "the font's features do not compile: %s" % _code_message(e, _ufo_path(self.font))
            else:
                self.error = "the font's features could not be compiled: %s: %s\n%s" % (
                    type(e).__name__, e, traceback.format_exc())
            return False
        self.error = None
        standin = self._standin
        if standin.left_out:
            self.left_out = standin.left_out
            self.note = ("the font's feature code compiles only without %s, which no sample is set with (%s)"
                         % (", ".join(standin.left_out), _fea_message(standin.code_error, _ufo_path(self.font))))
        return True

    def _setup(self, tags, script, rtl):
        """(HarfBuzz's script or None, direction, features) for a run: in its script's direction (a run without
        a script in the direction of its first glyph)."""
        key = (tags, script, rtl)
        setup = self._setups.get(key)
        if setup is None:
            iso = _hb_script(script) if script else None
            direction = _hb_direction(iso) if iso else ("rtl" if rtl else "ltr")
            setup = (iso, direction, _hb_features(tags, iso))
            self._setups[key] = setup
        return setup

    def _compose(self, segment, tags, space_glyph, rtl, script):
        """The run set by HarfBuzz with the stand-in font: its tokens, or None when it cannot be set."""
        standin = self._standin
        if standin is None:
            return None  # the features did not compile (self.error says why)
        chars = []
        for tok in segment:
            ch = " " if tok == self.space else standin.chars.get(tok)
            if ch is None:
                return None  # a glyph the compiled font does not have (since removed): the piece stays as typed
            chars.append(ch)
        iso, direction, features = self._setup(tags, script, rtl)
        hb = _harfbuzz()
        try:
            buf = hb.Buffer()
            buf.add_str("".join(chars))
            buf.direction = direction
            if iso:
                buf.script = iso
            flags = getattr(hb, "BufferFlags", None)
            if flags is not None:  # default ignorables (ZWJ, soft hyphen…) stay themselves; no dotted circle added
                buf.flags = (getattr(flags, "PRESERVE_DEFAULT_IGNORABLES", 0)
                             | getattr(flags, "DO_NOT_INSERT_DOTTED_CIRCLE", 0))
            hb.shape(standin.hb_font, buf, features)
            ids = [info.codepoint for info in buf.glyph_infos]
        except Exception as e:
            # the reason on the line the window shows, the traceback in the Output window
            self.error = "HarfBuzz could not set the sample: %s: %s" % (type(e).__name__, e)
            traceback.print_exc()
            return None
        if direction == "rtl":
            ids.reverse()  # HarfBuzz gives a right-to-left run in visual order: back to the order it was typed in
        order = standin.order
        shaped = []
        for gid in ids:
            if gid == standin.space_id:
                shaped.append(self.space)
            elif gid in standin.blank or not 0 <= gid < len(order):
                shaped.append(self.missing)
            else:
                name = order[gid]
                shaped.append(self.space if name == space_glyph else name)
        return shaped
