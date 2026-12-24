#!/usr/bin/env bash
# Build one prop: ./build.sh <Mesh> [render-dir]
# Checks it against design.md, writes ../<Mesh>.blend and ../<Mesh>.glb, and, if a
# folder is given, renders a contact sheet to <render-dir>/<Mesh>.png.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
[ $# -ge 1 ] || { echo "usage: $0 <Mesh> [render-dir]" >&2; exit 2; }
[ -f "$here/$1.py" ] || { echo "no such prop script: $here/$1.py" >&2; exit 2; }
export PYTHONPATH="$here" PYTHONDONTWRITEBYTECODE=1 PROP_RENDERS="${2:-}"
log="$(blender -b --factory-startup --python-use-system-env --python-exit-code 1 -P "$here/$1.py" 2>&1)"
status=$?
grep -E '^(NOTE|FAIL|PASSED|FAILED|RENDER|Traceback|  File|    |[A-Za-z]*Error)' <<<"$log"
exit $status
