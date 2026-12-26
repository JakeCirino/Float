#!/usr/bin/env bash
# Build one gun or extra: ./build.sh <Gun> [render-dir] [closeups]
# Checks it against .kiro/specs/gun-models/design.md, then writes ../<Gun>.blend,
# ../<Gun>_<Piece>.glb and ../<Gun>.json (extras: ../<Mesh>.blend and ../<Mesh>.glb).
# With a render-dir it also writes <Gun>.png (at rest), <Gun>-moved.png (every piece at
# full travel, then each piece alone) and, if closeups are given, <Gun>-close.png.
# Closeups are "direction@target@size" in Blender axes, separated by ";". Size is how
# many studs tall the view is. Add "@moved" to see full travel:
#   ./build.sh AK47 /tmp/x "1,0,0.3@0,0.2,0.1@0.8;0,0,-1@0,0.4,0@1@moved"
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
[ $# -ge 1 ] || { echo "usage: $0 <Gun> [render-dir] [closeups]" >&2; exit 2; }
[ -f "$here/$1.py" ] || { echo "no such gun script: $here/$1.py" >&2; exit 2; }
export PYTHONPATH="$here:$here/../../props/scripts" PYTHONDONTWRITEBYTECODE=1
export PROP_RENDERS="${2:-}" GUN_CLOSEUPS="${3:-}"
# At most 4 at once, however many guns are being worked on.
exec 9>"${TMPDIR:-/tmp}/gunkit-$((RANDOM % 4)).lock"
flock 9
log="$(blender -b --factory-startup --python-use-system-env --python-exit-code 1 -P "$here/$1.py" 2>&1)"
status=$?
grep -E '^(NOTE|FAIL|PASSED|FAILED|RENDER|Traceback|  File|    |[A-Za-z]*Error)' <<<"$log"
exit $status
