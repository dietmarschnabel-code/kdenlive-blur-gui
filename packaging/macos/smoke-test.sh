#!/bin/sh
# Checks a built app bundle:  ./packaging/macos/smoke-test.sh "<path to the .app>" <arm64|x86_64>
# Runs the packaged Python, imports Tk/venv/ssl, builds a virtual environment (what the first start does)
# and compiles the script. The Intel build is run through Rosetta on Apple silicon (skipped if Rosetta is missing).
set -eu
APP="$1"
ARCH="$2"
PY="$APP/Contents/Resources/python/bin/python3"

echo "Architecture of the packaged Python: $(lipo -archs "$PY")"
[ "$(lipo -archs "$PY")" = "$ARCH" ] || { echo "The packaged Python is not a $ARCH build" >&2; exit 1; }

RUN=""
if [ "$ARCH" = "x86_64" ] && [ "$(uname -m)" = "arm64" ]; then
    if arch -x86_64 /usr/bin/true 2>/dev/null; then
        RUN="arch -x86_64"
    else
        echo "Rosetta is not available here - the Intel build was checked statically only."
        exit 0
    fi
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
export PYTHONPYCACHEPREFIX="$TMP/pyc"        # never write into the (signed) app bundle
export PYTHONNOUSERSITE=1

$RUN "$PY" -c "import sys, platform, tkinter, venv, ensurepip, ssl, sqlite3; print(sys.version); print('machine', platform.machine(), '- Tk', tkinter.TkVersion)"
$RUN "$PY" -m py_compile "$APP/Contents/Resources/kdenlive_blur_gui.py"
$RUN "$PY" -m venv "$TMP/venv"
$RUN "$TMP/venv/bin/python" -c "import tkinter, ssl; print('virtual environment works')"
echo "Smoke test passed."
