#!/usr/bin/env bash
# Builds Kinetikern3 for Glyphs 3, Glyphs 4 and RoboFont from one source.
#
#   ./build.sh                      the engine (universal: arm64 + x86_64) and the three plugins:
#                                   glyphs3/Kinetikern3.glyphsPlugin, glyphs4/Kinetikern3.glyphsPlugin
#                                   and robofont/Kinetikern3.roboFontExt
#   ./build.sh --native             the engine for this Mac's architecture only (quicker; on Apple
#                                   silicon arm64 only, which RoboFont 4.4, an Intel app under
#                                   Rosetta, and Intel Macs cannot load: never commit it)
#   ./build.sh --no-engine          keep the engine library the plugins have; assemble the rest
#   ./build.sh --check              fail unless glyphs3/, glyphs4/ and robofont/ hold what source/
#                                   builds (the committed plugins are up to date): their modules
#                                   parse as Python 3.9 (RoboFont 4.4's), and the engine library is
#                                   one and the same in all three, universal, and the one built from
#                                   engine/ as it is (engine/build-stamp.txt)
#   ./build.sh --test               the engine's tests first; after the build, the RoboFont
#                                   headless and window tests and the Glyphs window test (each
#                                   skipped, with a message, without the Python it needs)
#   ./build.sh --install APP        link APP's plugin into APP's plugins folder: glyphs3, glyphs4,
#                                   robofont, or all (every one of them installed on this Mac)
#   ./build.sh --verify APP [font]  then run the in-app self-test in a temporary second instance
#                                   of APP (default font: /System/Library/Fonts/Supplemental/Arial.ttf;
#                                   any .ttf, .otf, .glyphs or, in RoboFont, .ufo)
#     --groups                      the self-test also runs its spacing-groups stage
#     --features                    its OpenType stage must find features that change its sample
#                                   (a font with smcp, onum, case or frac: Trattatello, in macOS)
#     --connected                   and its connected-script stage (FONT must be a connected script)
#     --slant DEG --lean YES|NO     a design that leans without declaring an italic angle: the slant
#                                   its stems show must be DEG, measured along it (YES) or not (NO)
#     --profile                     (RoboFont) profile the main thread from Apply to the end of Revert
#   KK3_SETTINGS="connected NO intensity 200 …" ./build.sh --verify APP …   the window's settings for
#                                   the test, as the window stores them
#   GLYPHS3_APP, GLYPHS4_APP, ROBOFONT_APP   where each app is, when not in /Applications
#
# source/common holds what every plugin has (one copy), source/glyphs and source/robofont what
# each app has of its own; the plugins in glyphs3/, glyphs4/ and robofont/ are assembled from
# them and committed, so that people can install them without building. After editing
# source/, run ./build.sh --no-engine (a second) and commit the plugins with it.
#
# The engine library is replaced atomically in each plugin (copied to a staging file of its own,
# then renamed over the old one), so an app or a tool that has the old one loaded keeps it.
# --verify never touches an app you have open: it starts its own instance (open -n) with the
# test's parameters in the argument domain, waits up to 10 minutes for selftest.json, prints a
# summary and exits non-zero unless the test passed.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
SRC="$ROOT/source"
ENGINE="$ROOT/engine"
DYLIB="libkinetikern3.dylib"
KEY="com.mirkovelimirovic.Kinetikern3"
VERSION="3.0.0"
REPO_URL="https://github.com/bghryct/kinetikern2"
VERIFY_TIMEOUT=600   # seconds for selftest.json to appear
QUIT_TIMEOUT=60      # seconds for the temporary app to quit afterwards
APPS="glyphs3 glyphs4 robofont"

NATIVE=0
BUILD_ENGINE=1
CHECK=0
TEST=0
INSTALL=""
VERIFY=""
SPACING_GROUPS=0
FEATURES=0
CONNECTED=0
SLANT=""
LEAN=""
PROFILE=0
FONT="/System/Library/Fonts/Supplemental/Arial.ttf"

usage() { sed -n '2,/^[^#]/{/^#/p;}' "$0"; }
app_arg() {  # the APP after --install / --verify
  case "${1:-}" in
    glyphs3|glyphs4|robofont) return 0 ;;
    all) [ "$2" = install ] && return 0 ;;
  esac
  echo "--$2 takes $( [ "$2" = install ] && echo "glyphs3, glyphs4, robofont or all" || echo "glyphs3, glyphs4 or robofont"), not '${1:-}'" >&2
  exit 2
}
while [ $# -gt 0 ]; do
  case "$1" in
    --native) NATIVE=1 ;;
    --no-engine) BUILD_ENGINE=0 ;;
    --check) CHECK=1 ;;
    --test) TEST=1 ;;
    --install) app_arg "${2:-}" install; INSTALL="$2"; shift ;;
    --verify)
      app_arg "${2:-}" verify; VERIFY="$2"; shift
      # an optional font path follows (anything not starting with "-")
      if [ $# -gt 1 ] && [ "${2#-}" = "$2" ]; then FONT="$2"; shift; fi ;;
    --groups) SPACING_GROUPS=1 ;;
    --features) FEATURES=1 ;;
    --connected) CONNECTED=1 ;;
    --slant) SLANT="$2"; shift ;;
    --lean) LEAN="$2"; shift ;;
    --profile) PROFILE=1 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "unknown option: $1 (see --help)" >&2; exit 2 ;;
  esac
  shift
done

# ------------------------------------------------------------------ the apps
# app_info APP: the app's name, its bundle, its plugins folder, the plugin's name and where the
# plugin is built in this repository
app_info() {
  case "$1" in
    glyphs3) APP_NAME="Glyphs 3"; APP_PATH="${GLYPHS3_APP:-/Applications/Glyphs 3.app}"; APP_VAR=GLYPHS3_APP
             PLUGINS="$HOME/Library/Application Support/Glyphs 3/Plugins"; PLUGIN="Kinetikern3.glyphsPlugin"
             BUNDLE="$ROOT/glyphs3/$PLUGIN"; MODULES="$BUNDLE/Contents/Resources" ;;
    glyphs4) APP_NAME="Glyphs 4"; APP_PATH="${GLYPHS4_APP:-/Applications/Glyphs 4.app}"; APP_VAR=GLYPHS4_APP
             PLUGINS="$HOME/Library/Application Support/Glyphs 4/Plugins"; PLUGIN="Kinetikern3.glyphsPlugin"
             BUNDLE="$ROOT/glyphs4/$PLUGIN"; MODULES="$BUNDLE/Contents/Resources" ;;
    robofont) APP_NAME="RoboFont"; APP_PATH="${ROBOFONT_APP:-/Applications/RoboFont.app}"; APP_VAR=ROBOFONT_APP
             PLUGINS="$HOME/Library/Application Support/RoboFont/plugins"; PLUGIN="Kinetikern3.roboFontExt"
             BUNDLE="$ROOT/robofont/$PLUGIN"; MODULES="$BUNDLE/lib" ;;
  esac
  LINK="$PLUGINS/$PLUGIN"
}

# Any python3 reads the results and writes the RoboFont extension's info.plist.
PY="$(command -v python3 || true)"
[ -n "$PY" ] || { echo "build.sh needs python3" >&2; exit 2; }
if [ -n "$VERIFY" ]; then
  # Fail before the build, not ten minutes into the test.
  app_info "$VERIFY"
  [ -e "$FONT" ] || { echo "font not found: $FONT" >&2; exit 2; }
  # The apps resolve nothing relative, and Glyphs hangs opening a file whose path runs
  # through a relative symlink (/tmp -> private/tmp): pass the physical path
  FONT="$(cd "$(dirname "$FONT")" && pwd -P)/$(basename "$FONT")"
  [ -d "$APP_PATH" ] || { echo "$APP_NAME not found at $APP_PATH (set $APP_VAR)" >&2; exit 2; }
fi

STAGE="$(mktemp -d "${TMPDIR:-/tmp}/kk3-build.XXXXXX")"
NEW_LIB=""  # a library being put into a plugin (put_lib): removed if the build stops half way
trap 'rm -rf "$STAGE"; [ -z "${NEW_LIB:-}" ] || rm -f "$NEW_LIB"' EXIT

# The engine library committed with the plugins is the one built from engine/ as it is: each build of
# the engine writes engine/build-stamp.txt (a hash of its sources, and one of the library), --check reads it
STAMP="$ENGINE/build-stamp.txt"
engine_hash() {  # one sha256 over the engine's sources: Cargo.toml, Cargo.lock and src/, by path
  "$PY" - "$ENGINE" <<'EOF'
import hashlib, os, sys
root = sys.argv[1]
files = ["Cargo.toml", "Cargo.lock"]
for folder, _dirs, names in os.walk(os.path.join(root, "src")):
    files += [os.path.relpath(os.path.join(folder, name), root) for name in names if name != ".DS_Store"]
digest = hashlib.sha256()
for path in sorted(f.replace(os.sep, "/") for f in files):
    full = os.path.join(root, path)
    if os.path.isfile(full):
        with open(full, "rb") as f:
            digest.update(path.encode("utf-8") + b"\0" + f.read() + b"\0")
print(digest.hexdigest())
EOF
}
lib_hash() { shasum -a 256 "$1" | cut -d' ' -f1; }

# ------------------------------------------------------------------ the engine
# The engine is tested and built with rustup's toolchain when there is one: another cargo first on
# PATH (Homebrew's) has only its own platform's standard library and fails on what rustup's built in
# engine/target.
CARGO="cargo"
if command -v rustup >/dev/null 2>&1 && rustup which cargo >/dev/null 2>&1; then
  CARGO="$(rustup which cargo)"
  RUSTC="$(rustup which rustc)"
  RUSTDOC="$(rustup which rustdoc)"
  export RUSTC RUSTDOC
fi
if [ "$TEST" = 1 ]; then
  (cd "$ENGINE" && "$CARGO" test --release)
fi
ENGINE_LIB=""
if [ "$BUILD_ENGINE" = 1 ] && [ "$CHECK" = 0 ]; then
  [ -f "$ENGINE/Cargo.toml" ] || { echo "no engine at $ENGINE" >&2; exit 2; }
  ENGINE_LIB="$STAGE/$DYLIB"
  (
    cd "$ENGINE"
    if [ "$NATIVE" = 1 ]; then
      MACOSX_DEPLOYMENT_TARGET=11.0 "$CARGO" build --release
      cp "target/release/$DYLIB" "$ENGINE_LIB"
    else
      # Cross-compiling needs rustup's toolchain with both standard libraries.
      command -v rustup >/dev/null 2>&1 || { echo "a universal build needs rustup (https://rustup.rs)" >&2; exit 1; }
      for t in aarch64-apple-darwin x86_64-apple-darwin; do
        if ! rustup target list --installed | grep -qx "$t"; then
          echo "missing Rust target $t — run: rustup target add $t" >&2; exit 1
        fi
      done
      # rustup's own compiler: another rustc first on PATH (Homebrew's) has only its own
      # platform's standard library
      RUSTC_RUSTUP="$(rustup which rustc)"
      CARGO_RUSTUP="$(rustup which cargo)"
      MACOSX_DEPLOYMENT_TARGET=11.0 RUSTC="$RUSTC_RUSTUP" "$CARGO_RUSTUP" build --release --target aarch64-apple-darwin
      MACOSX_DEPLOYMENT_TARGET=10.13 RUSTC="$RUSTC_RUSTUP" "$CARGO_RUSTUP" build --release --target x86_64-apple-darwin
      lipo -create "target/aarch64-apple-darwin/release/$DYLIB" "target/x86_64-apple-darwin/release/$DYLIB" \
        -output "$ENGINE_LIB"
    fi
  )
  # ctypes loads the library by path; a neutral install name keeps build paths out of the
  # binary. Changing it invalidates the linker signature, so sign again (ad hoc is enough:
  # Glyphs and RoboFont disable library validation for plugins).
  chmod 755 "$ENGINE_LIB"
  install_name_tool -id "@rpath/$DYLIB" "$ENGINE_LIB"
  if ! SIGNED="$(codesign --force --sign - "$ENGINE_LIB" 2>&1)"; then
    echo "$SIGNED" >&2; exit 1
  fi
  printf 'source %s\nlibrary %s\n' "$(engine_hash)" "$(lib_hash "$ENGINE_LIB")" > "$STAMP"
elif [ "$CHECK" = 0 ]; then
  # the library the plugins have: one and the same in all three (--check says which differ)
  for a in $APPS; do
    app_info "$a"
    [ -f "$MODULES/$DYLIB" ] || continue
    if [ -z "$ENGINE_LIB" ]; then
      ENGINE_LIB="$MODULES/$DYLIB"
    elif ! cmp -s "$ENGINE_LIB" "$MODULES/$DYLIB"; then
      echo "the plugins' engine libraries differ: run ./build.sh" >&2; exit 2
    fi
  done
  [ -n "$ENGINE_LIB" ] || { echo "no engine library in the plugins yet: build without --no-engine" >&2; exit 2; }
fi

# ----------------------------------------------------------------- the plugins
# put_lib LIB DIR: the engine library into DIR, atomically (staging file, then a rename)
put_lib() {
  local lib="$1" dir="$2" out="$2/$DYLIB"
  if [ -f "$out" ] && cmp -s "$lib" "$out"; then
    echo "  engine unchanged ($(lipo -archs "$out"))"
    return
  fi
  NEW_LIB="$(mktemp "$dir/.$DYLIB.XXXXXX")"
  cp "$lib" "$NEW_LIB"
  chmod 755 "$NEW_LIB"
  mv -f "$NEW_LIB" "$out"
  NEW_LIB=""
  echo "  engine $(lipo -archs "$out")"
}

# modules SIDE DIR: what a plugin's modules are, into DIR (its .py and .json files replaced)
modules() {
  local side="$1" dir="$2"
  mkdir -p "$dir"
  find "$dir" -maxdepth 1 \( -name '*.py' -o -name '*.json' \) -delete
  rm -rf "$dir/__pycache__"
  # only the modules and their data: a Python run leaves __pycache__ folders in source/
  cp "$SRC"/common/*.py "$SRC"/common/*.json "$dir/"
  cp "$SRC/$side"/*.py "$dir/"
}

# assemble DEST: the three plugins into DEST (the repository, or a staging folder for --check)
assemble() {
  local dest="$1" g contents ext
  for g in glyphs3 glyphs4; do
    contents="$dest/$g/Kinetikern3.glyphsPlugin/Contents"
    mkdir -p "$contents/MacOS" "$contents/Resources"
    cp "$SRC/glyphs/bundle/Info.plist" "$contents/Info.plist"
    cp "$SRC/glyphs/bundle/MacOS/plugin" "$contents/MacOS/plugin"
    chmod 755 "$contents/MacOS/plugin"
    modules glyphs "$contents/Resources"
  done
  ext="$dest/robofont/Kinetikern3.roboFontExt"
  mkdir -p "$ext/lib"
  modules robofont "$ext/lib"
  cp "$ROOT/LICENSE" "$ext/license"
  # the extension's info: its time stamp is the last commit's (one build of a commit is the same
  # as another)
  local stamp
  stamp="$(git -C "$ROOT" log -1 --format=%ct 2>/dev/null || date +%s)"
  "$PY" - "$ext/info.plist" "$VERSION" "$REPO_URL" "$stamp" <<'EOF'
import plistlib, sys
path, version, url, stamp = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
info = {
    "name": "Kinetikern3",
    "developer": "Mirko Velimirovic",
    "developerURL": url,
    "version": version,
    "html": False,
    "launchAtStartUp": True,
    "mainScript": "kk3_startup.py",
    "uninstallScript": "",
    "addToMenu": [{"path": "kk3_menu.py", "preferredName": "Kinetikern3…", "shortKey": ""}],
    "requiresVersionMajor": "4",
    "requiresVersionMinor": "0",
    "timeStamp": stamp,
}
try:
    with open(path, "rb") as f:
        old = plistlib.load(f)
except Exception:
    old = None
if old is not None:
    old.pop("timeStamp", None)
    if old == dict((k, v) for k, v in info.items() if k != "timeStamp"):
        sys.exit(0)  # the same apart from the time stamp: left as it is (a rebuild after a commit changes nothing)
with open(path, "wb") as f:
    plistlib.dump(info, f)
EOF
}

if [ "$CHECK" = 1 ]; then
  assemble "$STAGE/check"
  STALE=0
  for a in $APPS; do
    app_info "$a"
    if ! diff -r -q -x "$DYLIB" -x __pycache__ -x .DS_Store -x info.plist "$STAGE/check/$a/$PLUGIN" "$BUNDLE"; then
      STALE=1
    fi
  done
  # the RoboFont info apart from its time stamp
  "$PY" - "$STAGE/check/robofont/Kinetikern3.roboFontExt/info.plist" "$ROOT/robofont/Kinetikern3.roboFontExt/info.plist" <<'EOF' || STALE=1
import plistlib, sys
a, b = (plistlib.load(open(p, "rb")) for p in sys.argv[1:3])
a.pop("timeStamp", None); b.pop("timeStamp", None)
if a != b:
    print("robofont/Kinetikern3.roboFontExt/info.plist differs from what source builds", file=sys.stderr)
    sys.exit(1)
EOF
  # the modules parse as RoboFont 4.4's Python (3.9) parses them: the extension declares RoboFont 4.0+
  "$PY" - "$STAGE/check" <<'EOF' || STALE=1
import ast, os, sys
root, bad = sys.argv[1], 0
for folder, _dirs, names in os.walk(root):
    for name in sorted(names):
        if name.endswith(".py"):
            path = os.path.join(folder, name)
            try:
                with open(path, encoding="utf-8") as f:
                    ast.parse(f.read(), path, feature_version=(3, 9))
            except SyntaxError as e:
                print("not Python 3.9: %s:%s: %s" % (os.path.relpath(path, root), e.lineno, e.msg), file=sys.stderr)
                bad += 1
sys.exit(1 if bad else 0)
EOF
  # one engine library in all three, universal, and the one built from engine/ as it is
  FIRST=""
  WANT_LIB=""
  if [ -f "$STAMP" ]; then
    WANT_LIB="$(sed -n 's/^library //p' "$STAMP")"
    if [ "$(engine_hash)" != "$(sed -n 's/^source //p' "$STAMP")" ]; then
      echo "engine/ changed since the engine library was built (engine/build-stamp.txt): run ./build.sh" >&2
      STALE=1
    fi
  else
    echo "no engine/build-stamp.txt: run ./build.sh" >&2; STALE=1
  fi
  for a in $APPS; do
    app_info "$a"
    [ -f "$MODULES/$DYLIB" ] || { echo "$a has no engine library" >&2; STALE=1; continue; }
    if [ -z "$FIRST" ]; then FIRST="$MODULES/$DYLIB"; elif ! cmp -s "$FIRST" "$MODULES/$DYLIB"; then
      echo "$a's engine library differs from the others'" >&2; STALE=1
    fi
    archs="$(lipo -archs "$MODULES/$DYLIB" 2>/dev/null || true)"
    if [[ " $archs " != *" arm64 "* || " $archs " != *" x86_64 "* ]]; then
      echo "$a's engine library is ${archs:-unreadable}, not universal: build without --native (RoboFont 4.4" \
           "under Rosetta and Intel Macs need x86_64)" >&2; STALE=1
    fi
    if [ -n "$WANT_LIB" ] && [ "$(lib_hash "$MODULES/$DYLIB")" != "$WANT_LIB" ]; then
      echo "$a's engine library is not the one built last from engine/ (engine/build-stamp.txt)" >&2; STALE=1
    fi
  done
  if [ "$STALE" = 1 ]; then
    echo "the plugins are not what source/ builds: run ./build.sh (or ./build.sh --no-engine) and commit them" >&2
    exit 1
  fi
  echo "glyphs3/, glyphs4/ and robofont/ are what source/ builds"
  exit 0
fi

echo "assembling glyphs3/, glyphs4/ and robofont/ from source/"
assemble "$ROOT"
for a in $APPS; do
  app_info "$a"
  echo "$APP_NAME → ${BUNDLE#$ROOT/}"
  put_lib "$ENGINE_LIB" "$MODULES"
done

# ------------------------------------------------------------------- the tests
if [ "$TEST" = 1 ]; then
  TESTS_FAILED=0
  # the RoboFont tests with RoboFont's own Python (fontParts, defcon, fontTools, vanilla…), else a
  # python3 that has what they need
  RF_APP="${ROBOFONT_APP:-/Applications/RoboFont.app}"
  RF_PY=""
  if [ -x "$RF_APP/Contents/MacOS/python" ]; then
    RF_PY="$RF_APP/Contents/MacOS/python"
  elif "$PY" -c 'import fontParts, defcon' >/dev/null 2>&1; then
    RF_PY="$PY"
  fi
  rf_python() {  # RoboFont's Python finds its own library where RoboFont keeps it
    if [ "$RF_PY" = "$PY" ]; then "$PY" "$@"; else PYTHONHOME="$RF_APP/Contents/Resources" "$RF_PY" "$@"; fi
  }
  if [ -z "$RF_PY" ]; then
    echo "the RoboFont tests need RoboFont's Python (set ROBOFONT_APP) or a python3 with fontParts and" \
         "defcon; skipped" >&2
  else
    rf_python "$ROOT/tests/robofont_headless_test.py" || TESTS_FAILED=1
    if rf_python -c 'import vanilla, AppKit' >/dev/null 2>&1; then
      rf_python "$ROOT/tests/robofont_window_test.py" || TESTS_FAILED=1
    else
      echo "the RoboFont window test needs vanilla and PyObjC (RoboFont's Python has them); skipped" >&2
    fi
  fi
  # the Glyphs window outside Glyphs, with Glyphs' own Python (PyObjC, vanilla, fontTools)
  GPY=""
  for p in "$HOME/Library/Application Support/Glyphs 3/Repositories/GlyphsPythonPlugin/Python.framework/Versions/Current/bin/python3" \
           "$(defaults read com.GeorgSeifert.Glyphs4 GSPythonFrameworkPath 2>/dev/null || true)/bin/python3"; do
    if [ -x "$p" ]; then GPY="$p"; break; fi
  done
  if [ -n "$GPY" ]; then
    "$GPY" "$ROOT/tests/glyphs_window_test.py" || TESTS_FAILED=1
  else
    echo "the Glyphs window test needs Glyphs' Python (Glyphs ▸ Settings ▸ Addons ▸ Modules ▸ Python); skipped" >&2
  fi
  [ "$TESTS_FAILED" = 0 ] || { echo "the tests failed (above)" >&2; exit 1; }
fi

# ----------------------------------------------------------------- installing
install_app() {
  app_info "$1"
  if [ -e "$LINK" ] && [ ! -L "$LINK" ]; then
    echo "$LINK exists and is not a link (an installed copy?); leaving it alone." >&2
    echo "Move it to the Trash and run --install $1 again." >&2
    return 1
  fi
  mkdir -p "$PLUGINS"
  ln -sfn "$BUNDLE" "$LINK"
  echo "linked into $PLUGINS — restart $APP_NAME to load it"
}
if [ -n "$INSTALL" ]; then
  if [ "$INSTALL" = all ]; then
    FAILED=0
    for a in $APPS; do
      app_info "$a"
      if [ -d "$APP_PATH" ]; then install_app "$a" || FAILED=1
      else echo "$APP_NAME is not installed at $APP_PATH (set $APP_VAR); skipped"; fi
    done
    [ "$FAILED" = 0 ] || exit 1
  else
    install_app "$INSTALL"
  fi
fi

[ -n "$VERIFY" ] || exit 0

# ---------------------------------------------------------------- --verify
app_info "$VERIFY"
# The temporary instance loads its plugins from its plugins folder: it must load this plugin,
# not an older copy.
if [ ! -L "$LINK" ] || [ "$(cd "$LINK" && pwd -P)" != "$(cd "$BUNDLE" && pwd -P)" ]; then
  echo "$APP_NAME does not load this plugin: $LINK is not a link to $BUNDLE." >&2
  echo "Run with --install $VERIFY (an installed copy has to go to the Trash first)." >&2
  exit 1
fi

# A syntax error would only show as ten minutes without selftest.json.
"$PY" - "$MODULES" <<'EOF'
import ast, os, sys
lib, bad = sys.argv[1], 0
for name in sorted(os.listdir(lib)):
    if name.endswith(".py"):
        path = os.path.join(lib, name)
        try:
            with open(path, encoding="utf-8") as f:
                ast.parse(f.read(), path, feature_version=(3, 9))  # RoboFont 4.4's Python
        except SyntaxError as e:
            print("syntax error: %s:%s: %s" % (path, e.lineno, e.msg), file=sys.stderr)
            bad += 1
sys.exit(1 if bad else 0)
EOF

# One temporary instance at a time: a test (or tool) instance carries one of these keys on its
# command line; the user's own app never does.
BUSY="$(pgrep -f "$KEY\.(selfTestFont|devScript)" || true)"
if [ -n "$BUSY" ]; then
  echo "a temporary app with a Kinetikern3 test is still running (pid $(echo $BUSY)); try again when it quit" >&2
  exit 1
fi

RESULTS="$(mktemp -d "${TMPDIR:-/tmp}/kk3-verify.XXXXXX")"
REPORT="$RESULTS/selftest.json"
# the crash reports there before the run (a crash of this run's instance is reported after it)
CRASH_TOOL="$ROOT/tools/kk3_crash_report.py"
ls "$HOME/Library/Logs/DiagnosticReports" 2>/dev/null | grep "^$APP_NAME-.*\.ips\$" > "$RESULTS/crashes-before.txt" || true
CLOSE_CRASH=0
# the results folder is unique, so it identifies this run's instance
PATTERN="$KEY\.selfTestOut $(printf '%s' "$RESULTS" | sed 's/[][\.*^$?+(){}|]/\\&/g')"
EXTRA=()
[ "$SPACING_GROUPS" = 1 ] && EXTRA+=("-$KEY.selfTestGroups" YES)
[ "$FEATURES" = 1 ] && EXTRA+=("-$KEY.selfTestFeatures" YES)
[ "$CONNECTED" = 1 ] && EXTRA+=("-$KEY.selfTestConnected" YES)
[ -n "$SLANT" ] && EXTRA+=("-$KEY.selfTestSlant" "$SLANT")
[ -n "$LEAN" ] && EXTRA+=("-$KEY.selfTestLean" "$LEAN")
[ "$PROFILE" = 1 ] && EXTRA+=("-$KEY.selfTestProfile" YES)
# window settings for the test, as the window stores them (KK3_SETTINGS="connected NO intensity 200 …")
if [ -n "${KK3_SETTINGS:-}" ]; then
  read -r -a PAIRS <<< "$KK3_SETTINGS"
  for ((i = 0; i + 1 < ${#PAIRS[@]}; i += 2)); do EXTRA+=("-$KEY.${PAIRS[i]}" "${PAIRS[i+1]}"); done
fi
echo "self-test: $(basename "$FONT") in a temporary $APP_NAME (results in $RESULTS)"
open -n -a "$APP_PATH" --args -ApplePersistenceIgnoreState YES \
  "-$KEY.selfTestFont" "$FONT" \
  "-$KEY.selfTestOut" "$RESULTS" \
  "-$KEY.selfTestQuit" YES \
  "-$KEY.selfTestWhole" YES \
  "-$KEY.selfTestCancel" YES \
  ${EXTRA[@]+"${EXTRA[@]}"}

START=$(date +%s)
PID=""
while [ ! -f "$REPORT" ]; do
  ELAPSED=$(( $(date +%s) - START ))
  [ -n "$PID" ] || PID="$(pgrep -f "$PATTERN" | head -n 1 || true)"
  if [ -n "$PID" ] && ! kill -0 "$PID" 2>/dev/null; then
    # the test writes its verdict before it closes the font: closing a document can crash the
    # app for a cause outside Kinetikern3
    if [ -f "$RESULTS/selftest-before-close.json" ]; then
      echo "the temporary $APP_NAME quit while closing the font, after the test wrote its verdict" >&2
      REPORT="$RESULTS/selftest-before-close.json"
      CLOSE_CRASH=1
      break
    fi
    echo "the temporary $APP_NAME quit without writing selftest.json" >&2
    "$PY" "$CRASH_TOOL" "$RESULTS/crashes-before.txt" "$APP_NAME" --wait 20 >&2 || true
    exit 1
  fi
  if [ "$ELAPSED" -ge "$VERIFY_TIMEOUT" ]; then
    echo "no selftest.json after $VERIFY_TIMEOUT s" >&2
    if [ -n "$PID" ]; then
      echo "terminating the temporary $APP_NAME (pid $PID)" >&2
      kill -TERM "$PID" 2>/dev/null || true
    fi
    exit 1
  fi
  if [ -z "$PID" ] && [ "$ELAPSED" -ge 60 ]; then
    echo "the temporary $APP_NAME did not start" >&2
    exit 1
  fi
  sleep 2
done

# the test quits its instance (selfTestQuit) right after writing the report
if [ -n "$PID" ]; then
  for _ in $(seq 1 "$QUIT_TIMEOUT"); do
    kill -0 "$PID" 2>/dev/null || break
    sleep 1
  done
  if kill -0 "$PID" 2>/dev/null; then
    echo "the temporary $APP_NAME (pid $PID) did not quit; terminating it" >&2
    kill -TERM "$PID" 2>/dev/null || true
  fi
fi

for image in window harness harness-letters groups pairs connected features; do
  [ -f "$RESULTS/$image.png" ] && echo "$image image: $RESULTS/$image.png"
done
echo "report: $REPORT"
STATUS=0
"$PY" - "$REPORT" "$APP_NAME" <<'EOF' || STATUS=$?
import json, sys
with open(sys.argv[1]) as f:
    r = json.load(f)
engine = r.get("engine") or {}
version = r.get("glyphs_version") or r.get("robofont_version") or "?"
print("Kinetikern3 self-test %s — %s, %s %s, engine %s"
      % ("PASSED" if r.get("ok") else "FAILED", r.get("font"), "RoboFont" if sys.argv[2] == "RoboFont" else "Glyphs",
         version, engine.get("version", "?")))
for line in r.get("summary", []):
    print("  " + line)
for w in r.get("warnings", []):
    print("warning: " + w)
for e in r.get("errors", []):
    print("error: " + e.rstrip())
sys.exit(0 if r.get("ok") else 1)
EOF
# a crash of the temporary instance: what crashed. The known PyObjC crash at a font close is
# outside Kinetikern3 (tools/kk3_crash_report.py); any other crash fails the run.
CRASH=0
"$PY" "$CRASH_TOOL" "$RESULTS/crashes-before.txt" "$APP_NAME" --wait "$([ "$CLOSE_CRASH" = 1 ] && echo 20 || echo 0)" || CRASH=$?
if [ "$CRASH" = 4 ]; then
  echo "error: the temporary $APP_NAME crashed (above), and not with the known PyObjC crash at a font close" >&2
  STATUS=1
elif [ "$CRASH" = 3 ]; then
  echo "warning: the temporary $APP_NAME crashed closing the font: the known PyObjC crash, outside Kinetikern3; the verdict above was written before the close"
elif [ "$CLOSE_CRASH" = 1 ]; then
  echo "warning: the temporary $APP_NAME quit while closing the font, and macOS wrote no crash report"
fi
exit "$STATUS"
