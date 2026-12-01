# encoding: utf-8
"""
Tests of the RoboFont extension's window outside RoboFont: the window and its
Categories, Spacing Groups and OpenType Features windows open invisibly on
in-memory UFO fonts (fontParts' fontshell over defcon), RoboFont's preferences
are a dict, its alerts are answered by the test, and the window is driven
through its controls and callbacks the way a user drives it.

    PYTHONHOME=/Applications/RoboFont.app/Contents/Resources \\
        /Applications/RoboFont.app/Contents/MacOS/python tests/robofont_window_test.py

Needs RoboFont's Python (fontParts, defcon, fontTools, vanilla, PyObjC,
uharfbuzz) and the engine library in the built extension (./build.sh).

main() runs, in this order:

1. test_font_popup: the Font pop-up moves the window to another open font;
   the Categories, Spacing Groups and OpenType Features windows follow it
   (their titles; the Categories window laid out again for a font with
   other categories, its glyph counts the new font's; the features the new
   font has), and the Along the italic angle box says nothing of the font
   before (its tooltip for stems that lean is gone).
2. test_features_click: check boxes clicked in the Features window's list
   (through the list's binding, as a click edits it) switch features on;
   one the font lacks stays on for the fonts that have it.
3. test_non_exporting: the Non-exporting glyphs box on a font that lists
   glyphs in public.skipExportGlyphs: read again with them (spaced, named by
   /name, said so in the status line), off again without them.
4. test_settings_while_busy: the Settings menu (Paste, Load, Reset) is
   disabled while a whole-font run or an Apply is at work, as the controls
   it sets are, and enabled again after.
5. test_word_space_saved: the width the word space is set to is saved as it
   is shown: cleared by Reset Settings and by a unit switch with no width to
   convert (a font without an n), kept in the other unit otherwise; % of the
   n gives no width in a font without an n.
6. test_monospace_word_space: with Monospaced on, the word space keeps its
   advance whatever the word space setting (the preview, Apply's argument,
   the Categories window's note).
7. test_old_settings: settings saved before the newer keys (Monospaced,
   Non-exporting glyphs, the word space's width, the features) apply
   without leftovers.
"""

from __future__ import division, print_function, unicode_literals

import json
import os
import sys
import time
import traceback
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# the extension as ./build.sh assembles it (source/common and source/robofont, and the engine)
LIB = os.path.join(ROOT, "robofont", "Kinetikern3.roboFontExt", "lib")
sys.path.insert(0, LIB)
sys.path.insert(1, HERE)

from AppKit import (NSAlertFirstButtonReturn, NSAlertSecondButtonReturn, NSAppearance,  # noqa: E402
                    NSApplication, NSApplicationActivationPolicyAccessory)
from Foundation import NSDate, NSRunLoop  # noqa: E402

import robofont_headless_test as T  # noqa: E402  (its fonts)

FAILURES = []


def check(ok, what):
    print(("ok    " if ok else "FAIL  ") + what)
    if not ok:
        FAILURES.append(what)
    return ok


# ------------------------------------------------------------------ the app
def spin(seconds):
    NSRunLoop.currentRunLoop().runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(seconds))


def idle(win):
    return (win.w is not None and win.state in ("ready", "error") and win._job is None and not win._preview_pending
            and win._reader is None and win._stepper is None and not win._left_due and not win._right_due)


def wait_idle(win, what, timeout=120.0):
    """Runs the run loop until the window has nothing left to do; False (and a failure) after `timeout`."""
    t0 = time.time()
    while time.time() - t0 < timeout:
        spin(0.02)
        if win.w is None:
            return False
        if idle(win):
            spin(0.02)
            if idle(win):
                return True
    check(False, "the window settles after %s (state %s, job %s, status %r)"
          % (what, win.state, win._job_kind, str(win.w.status.get()) if win.w is not None else None))
    return False


class FakeAlert(object):
    """NSAlert, answered by the test (its first button unless `answer` says otherwise)."""
    answer = NSAlertFirstButtonReturn
    shown = []

    @classmethod
    def alloc(cls):
        return cls()

    def init(self):
        self.message = self.info = ""
        self.titles = []
        return self

    def setMessageText_(self, text):
        self.message = str(text)

    def setInformativeText_(self, text):
        self.info = str(text)

    def addButtonWithTitle_(self, title):
        self.titles.append(str(title))

    def runModal(self):
        FakeAlert.shown.append(self)
        return FakeAlert.answer


def patch_vanilla():
    """vanilla windows open invisible, and without frames saved in the preferences."""
    import vanilla
    window_open = vanilla.Window.open

    def offscreen_open(self):
        nswindow = self.getNSWindow()
        nswindow.setAppearance_(NSAppearance.appearanceNamed_("NSAppearanceNameAqua"))
        nswindow.setAlphaValue_(0.0)
        nswindow.setIgnoresMouseEvents_(True)
        window_open(self)

    def without_autosave(init):
        def __init__(self, *args, **kwargs):
            kwargs.pop("autosaveName", None)
            init(self, *args, **kwargs)
        return __init__

    vanilla.Window.open = offscreen_open
    vanilla.Window.__init__ = without_autosave(vanilla.Window.__init__)
    vanilla.FloatingWindow.__init__ = without_autosave(vanilla.FloatingWindow.__init__)


class Env(object):
    """RoboFont as the extension sees it (kk3_host): the open fonts, the preferences, messages."""

    def __init__(self):
        app = NSApplication.sharedApplication()
        app.setActivationPolicy_(NSApplicationActivationPolicyAccessory)
        patch_vanilla()
        import kk3_host as host
        self.prefs = {}
        self.messages = []
        self.fonts = []
        host.get_default = lambda key, fallback=None: self.prefs.get(key, fallback)
        host.set_default = lambda key, value: self.prefs.__setitem__(key, value)
        host.message = lambda text, title="Kinetikern3": self.messages.append((title, text))
        host.current_font = lambda: self.fonts[0] if self.fonts else None
        host.all_fonts = lambda: list(self.fonts)
        host.show_output = lambda: None
        import kk3_window as kw
        kw.NSAlert = FakeAlert
        self.host, self.kw = host, kw

    def open(self, fonts, what):
        """The window on the first of `fonts` (the open fonts), read and previewed."""
        self.prefs.clear()
        self.fonts[:] = list(fonts)
        win = self.kw.open_window(LIB, fonts[0])
        wait_idle(win, "opening on %s" % what)
        return win

    def choose_font(self, win, k, what):
        """The Font pop-up's item k, as a user picks it."""
        win.w.master.set(k)
        win.masterChanged(win.w.master)
        return wait_idle(win, what)


def close(*windows):
    for w in windows:
        try:
            if w is not None:
                w.close()
        except Exception:
            traceback.print_exc()
    spin(0.05)


def title(sub):
    return str(sub.w.getNSWindow().title())


# ------------------------------------------------------------------ fonts
SECOND_FEATURES = ("languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n"
                   "feature smcp {\n    sub a by a.sc;\n} smcp;\n"
                   "feature tnum {\n    sub zero by zero.tf;\n} tnum;\n")


def second_font():
    """The headless tests' synthetic font (capitals, which features_font lacks) with smcp and tnum."""
    f = T.synthetic_font()
    f.features.text = SECOND_FEATURES
    return f


def skipping_font():
    """The synthetic font with two glyphs it does not export (public.skipExportGlyphs): Q, H.alt."""
    f = T.synthetic_font()
    g = f.newGlyph("Q")
    g.unicodes = [ord("Q")]
    g.width = 760
    pen = g.getPen()
    T._bowl(pen, 380, 350, 320, 360)
    T._box(pen, 420, -120, 520, 80)
    g = f.newGlyph("H.alt")
    g.width = 720
    pen = g.getPen()
    for b in ((80, 0, 180, 700), (540, 0, 640, 700), (180, 330, 540, 410)):
        T._box(pen, *b)
    f.lib["public.skipExportGlyphs"] = ["H.alt", "Q"]
    f.lib["public.glyphOrder"] = list(f.keys())
    return f


# ------------------------------------------------------------------ tests
def test_font_popup(env):
    print("\n== the Font pop-up, with the windows that name the font open")
    import kk3_groups as kg
    kw, host = env.kw, env.host
    fa, fb = T.features_font(), second_font()
    win = env.open([fa, fb], "the features font")
    cw, gw, fw = win.openCategories(None), win.openGroups(None), win.openFeatures(None)
    rows_a = [key for key, _slider, _field in cw._rows]
    # the box as for a font whose stems lean without an italic angle (the probe's measure: tan 13.6°)
    win.snapshot.stem_slant = 0.2419
    win._update_slant_label()
    tip = str(win.w.alongSlant.getNSButton().toolTip() or "")
    check("stems lean by 13.6" in tip, "a font whose stems lean: the box's tooltip says so (%r)" % tip[:60])
    env.choose_font(win, 1, "moving to the synthetic font")
    check(host.same_font(win.font, fb), "the window works on the font picked")
    cw = win.categories_window
    titles = [title(sub) for sub in (cw, gw, fw) if sub is not None]
    check(len(titles) == 3 and all(t.endswith(host.font_title(fb)) for t in titles),
          "the Categories, Spacing Groups and OpenType Features windows name the new font (%s)" % titles)
    counts = win.category_counts()
    rows = [key for key, _slider, _field in cw._rows]
    shown = dict((key, str(getattr(cw.w, "count_" + key).get())) for key in rows)
    want = [key for key in kg.CATEGORY_KEYS if counts.get(key)]
    check(rows == want and "capitals" in rows and "capitals" not in rows_a
          and all(shown[key] == "{:,}".format(counts[key]) for key in rows),
          "the Categories window has the new font's rows (capitals, which the font before lacks) and its counts "
          "(%s; before %s; counts %s)" % (rows, rows_a, shown))
    listed = sorted(str(item["tag"]) for item in fw.w.list.get())
    check(listed == ["smcp", "tnum"], "the Features window lists the new font's features (%s)" % listed)
    tip = str(win.w.alongSlant.getNSButton().toolTip() or "")
    check(tip == kw.ALONG_SLANT_TIP, "the box's tooltip is no longer the font before's (%r)" % tip[:60])
    env.choose_font(win, 0, "moving back")
    cw = win.categories_window
    rows = [key for key, _slider, _field in cw._rows]
    check(rows == rows_a and title(cw).endswith(host.font_title(fa)),
          "back on the first font: its rows and title again (%s; %r)" % (rows, title(cw)))
    close(cw, gw, fw, win)


def click_row(fw, tag):
    """Edits a feature's check box through the list's array controller, as a click on the check box cell does
    (the binding's change reaches the list's edit callback). False when the list does not show the tag."""
    controller = fw.w.list._arrayController
    items = controller.arrangedObjects()
    for i in range(len(items)):
        item = items[i]
        if str(item["tag"]) == tag:
            item.setValue_forKey_(not bool(item["on"]), "on")
            return True
    return False


def test_features_click(env):
    print("\n== clicks in the OpenType Features window's list")
    fa, fb = T.features_font(), second_font()  # liga, smcp, onum; smcp, tnum
    win = env.open([fa, fb], "the features font")
    fw = win.openFeatures(None)
    clicked = click_row(fw, "onum") and click_row(fw, "smcp")
    wait_idle(win, "onum and smcp on")
    check(clicked and sorted(win.features) == ["onum", "smcp"],
          "two clicks switch onum and smcp on (%s; saved %r)" % (win.features, env.prefs.get("features")))
    env.choose_font(win, 1, "moving to a font without onum")
    clicked = click_row(fw, "tnum")
    wait_idle(win, "tnum on")
    check(clicked and sorted(win.features) == ["onum", "smcp", "tnum"]
          and sorted(json.loads(env.prefs.get("features") or "[]")) == ["onum", "smcp", "tnum"],
          "a click in the list of a font without onum keeps onum on for the fonts that have it (%s; saved %r)"
          % (win.features, env.prefs.get("features")))
    env.choose_font(win, 0, "moving back")
    on = sorted(str(item["tag"]) for item in fw.w.list.get() if bool(item["on"]))
    check(on == ["onum", "smcp"] and str(win.w.featuresButton.getTitle()) == "OpenType Features (2)…",
          "back on the first font, onum and smcp are on (%s; %r)" % (on, str(win.w.featuresButton.getTitle())))
    close(fw, win)


def test_non_exporting(env):
    print("\n== Non-exporting glyphs")
    f = skipping_font()
    win = env.open([f], "a font that skips Q and H.alt")
    snap = win.snapshot
    check("Q" not in snap.index and not getattr(snap, "non_exporting", None),
          "read as it is: Q and H.alt are not spaced")
    win.w.nonExporting.set(True)
    win.nonExportingChanged(win.w.nonExporting)
    wait_idle(win, "Non-exporting glyphs on")
    snap = win.snapshot
    win.editor.set("H/H.alt H Q")
    win.textChanged(None)
    wait_idle(win, "a sample with /H.alt")
    status = str(win.w.status.get())
    check(set(getattr(snap, "non_exporting", ())) == set(["Q", "H.alt"]) and "Q" in snap.index
          and "H.alt" in win.tokens and "Q" not in win.tokens and "2 non-exporting glyphs" in status
          and env.prefs.get("nonExporting") is True,
          "on: read again with them, spaced; /H.alt names one, a typed Q does not; the status line says so (%s; "
          "%r)" % (win.tokens, status[-80:]))
    win.w.nonExporting.set(False)
    win.nonExportingChanged(win.w.nonExporting)
    wait_idle(win, "Non-exporting glyphs off")
    snap = win.snapshot
    check("Q" not in snap.index and not getattr(snap, "non_exporting", None) and "H.alt" not in win.tokens,
          "off: read again without them (%s)" % (win.tokens,))
    close(win)


def test_settings_while_busy(env):
    print("\n== the Settings menu while the window is at work")
    kw = env.kw
    f = T.synthetic_font()
    win = env.open([f], "the synthetic font")
    menu = win.w.settingsMenu.getNSPopUpButton()
    check(menu.isEnabled(), "the Settings menu is enabled while the window is idle")
    # a whole-font run started by Apply to Font (the alert at its end answered Cancel: nothing is written)
    FakeAlert.answer = NSAlertSecondButtonReturn
    win.w.scope.set(kw.SCOPE_WHOLE)
    win.scopeChanged(None)
    win.applyToFont(None)
    busy = win._job is not None and win._job_kind == "whole"
    during = menu.isEnabled()
    wait_idle(win, "the whole-font run")
    check(busy and not during and menu.isEnabled(),
          "disabled during the whole-font run (Paste, Load and Reset Settings cannot change Monospaced and the "
          "other controls the run was read with), enabled again after (run %s; enabled %s)" % (busy, during))
    FakeAlert.answer = NSAlertFirstButtonReturn
    win.w.scope.set(kw.SCOPE_SAMPLE)
    win.scopeChanged(None)
    # an Apply of the preview: planned and written in slices
    started = win._apply(win.result, False)
    during = menu.isEnabled()
    wait_idle(win, "the Apply")
    check(started and not during and menu.isEnabled() and win.last_apply is not None,
          "disabled while an Apply is planned and written, enabled again after (enabled %s)" % during)
    win.revert_last_apply()
    wait_idle(win, "the Revert")
    close(win)


def test_word_space_saved(env):
    print("\n== the word space's width, as saved")
    kw = env.kw
    f = T.synthetic_font()
    g = f.newGlyph("nbspace")  # a blank no-break space as wide as the word space
    g.unicodes = [0xA0]
    g.width = 250
    win = env.open([f], "the synthetic font with a no-break space")
    # Apply's argument as the headless tests build it (robofont_headless_test.word_space_arg)
    apart = []
    for nbsp in (True, False):
        for value, unit in ((200, "units"), (30, "n")):
            win.set_word_space("custom", value=value, unit=unit, nbsp=nbsp)
            got = win._word_space_apply_arg()
            want = T.word_space_arg(win.snapshot, mode="custom", value=win.word_space_value, unit=unit,
                                    nbsp_too=nbsp)
            if got != want:
                apart.append((value, unit, nbsp, got, want))
    check(not apart and win._word_space_info()[2] == "nbspace",
          "the word space set to a width: Apply's argument, in units and in %% of the n, with the no-break space or "
          "without, as the headless tests build it (%s)" % (apart[:1],))
    win.set_word_space("custom", value=180, unit="units", nbsp=True)
    check(env.prefs.get("wordSpaceValue") == 180 and win.word_space_unit == "units",
          "set to 180 units: saved (%r %s)" % (env.prefs.get("wordSpaceValue"), win.word_space_unit))
    win.set_word_space("custom", unit="n")
    n = win._n_advance(win.result, *win._word_space_info()[3:5])
    check(win.word_space_unit == "n" and abs(win.word_space_value - round(100.0 * 180 / n, 2)) < 0.01
          and env.prefs.get("wordSpaceValue") == win.word_space_value,
          "in %% of the n: the same width, saved in that unit (%r %% of %r)" % (win.word_space_value, n))
    win.resetSettings(None)
    wait_idle(win, "Reset Settings")
    check(win.word_space_value is None and env.prefs.get("wordSpaceValue") == -1.0,
          "Reset Settings clears the width, and saves it cleared (%r, saved %r)"
          % (win.word_space_value, env.prefs.get("wordSpaceValue")))
    second = kw.KK3Window(LIB, f)
    wait_idle(second, "a second window")
    second_space = win._word_space_info()[1]
    second.set_word_space("custom")
    check(second.word_space_value == round(second_space),
          "the next window has no width left, and Set to a width starts from the space's own (%r for %r)"
          % (second.word_space_value, second_space))
    close(second, win)
    # a font without an n: a unit switch has nothing to convert; % of the n gives no width
    nn = T.synthetic_font()
    nn.removeGlyph("n")
    nn.lib["public.glyphOrder"] = list(nn.keys())
    win = env.open([nn], "a font without an n")
    win.set_word_space("custom", value=200, unit="units")
    win.set_word_space("custom", unit="n")
    cw = win.openCategories(None)
    note = str(cw.w.wordSpaceNote.get())
    check(win.word_space_unit == "n" and win.word_space_value is None and env.prefs.get("wordSpaceValue") == -1.0
          and win._word_space_apply_arg() is None and "% of the n" not in note,
          "no n: switched to %% of the n, no width (none saved), nothing for Apply, and no width in %% of the n "
          "shown (%r, saved %r; note %r)" % (win.word_space_value, env.prefs.get("wordSpaceValue"), note))
    close(cw, win)


def test_monospace_word_space(env):
    print("\n== Monospaced: the word space keeps its advance")
    f = T.mono_font()
    win = env.open([f], "the monospaced font")
    win.set_word_space("convention")
    before = win.word_space_for()
    win.w.monospace.set(True)
    win.monospaceChanged(win.w.monospace)
    wait_idle(win, "Monospaced on")
    cw = win.openCategories(None)
    note = str(cw.w.wordSpaceNote.get())
    check(before is not None and getattr(win.snapshot, "monospace", False) and win.word_space_for() is None
          and win._word_space_apply_arg() is None and "kept while Monospaced is on" in note,
          "as designers set it would change it (%s), but with Monospaced on the preview, Apply and the Categories "
          "window keep it (%r)" % (before and "%g → %g" % (before[2], before[3]), note))
    win.w.monospace.set(False)
    win.monospaceChanged(win.w.monospace)
    wait_idle(win, "Monospaced off")
    check(win.word_space_for() is not None, "off again: the setting applies again")
    close(cw, win)


def test_old_settings(env):
    print("\n== settings from before the newer keys")
    f = T.synthetic_font()
    win = env.open([f], "the synthetic font")
    old = dict(win.settings())
    for key in ("monospace", "nonExporting", "wordSpaceValue", "wordSpaceUnit", "wordSpaceNbsp", "features"):
        old.pop(key, None)
    applied, ignored = win.apply_settings(json.loads(json.dumps(old)))
    wait_idle(win, "the older settings")
    check(not ignored and not win.w.monospace.get() and not win.w.nonExporting.get(),
          "they apply without leftovers (ignored %r)" % (ignored,))
    close(win)


def main():
    warnings.simplefilter("ignore")
    env = Env()
    for test in (test_font_popup, test_features_click, test_non_exporting, test_settings_while_busy,
                 test_word_space_saved, test_monospace_word_space, test_old_settings):
        try:
            test(env)
        except Exception:
            traceback.print_exc()
            FAILURES.append("%s raised" % test.__name__)
        FakeAlert.answer = NSAlertFirstButtonReturn
    if env.messages:
        print("\nmessages: %r" % (env.messages,))
    print("\n%s: %d failure%s" % ("PASSED" if not FAILURES else "FAILED", len(FAILURES),
                                   "" if len(FAILURES) == 1 else "s"))
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(1 if FAILURES else 0)  # the windows' Objective-C objects need not be torn down


if __name__ == "__main__":
    main()
