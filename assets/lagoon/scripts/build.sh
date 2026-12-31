#!/usr/bin/env bash
# Build one mesh: ./build.sh <Mesh> [render-dir] [closeups]
# Checks it against .kiro/specs/drained-lagoon-map/blender-meshes.md, then writes
# ../<Mesh>.blend, ../<Mesh>.glb and ../<Mesh>.json. With a render-dir it also writes a contact
# sheet, <Mesh>.png, and, if closeups are given, <Mesh>-close.png. Closeups are
# "direction@target@size" in Blender axes, separated by ";". Size is how many studs tall the
# view is: ./build.sh Bush /tmp/x "1,0,0.3@0,0,2@4;0,0,1@0,0,0@10"
#
# See built meshes together: ./build.sh --scene <out.png> <closeups or ""> <item>...
# An item is Mesh[:#tint][@x,y,z[,turn[,scale]]], in Studio axes, turned about the vertical:
#   ./build.sh --scene /tmp/x/bar.png "" BarCounter@0,0,0 BarStoolSeat:#FF6F5E@2.35,0,4
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
[ $# -ge 1 ] || { echo "usage: $0 <Mesh> [render-dir] [closeups]" >&2; exit 2; }
export PYTHONPATH="$here:$here/../../props/scripts" PYTHONDONTWRITEBYTECODE=1
if [ "$1" = --scene ]; then
  export MAP_CLOSEUPS="${3:-}"
  set -- "$here/scene.py" -- "$2" "${@:4}"
else
  [ -f "$here/$1.py" ] || { echo "no such mesh script: $here/$1.py" >&2; exit 2; }
  export PROP_RENDERS="${2:-}" MAP_CLOSEUPS="${3:-}"
  set -- "$here/$1.py"
fi
# At most 4 at once, however many meshes are being worked on.
exec 9>"${TMPDIR:-/tmp}/mapkit-$((RANDOM % 4)).lock"
flock 9
log="$(blender -b --factory-startup --python-use-system-env --python-exit-code 1 -P "$@" 2>&1)"
status=$?
grep -E '^(NOTE|FAIL|PASSED|FAILED|RENDER|Traceback|  File|    |[A-Za-z]*Error)' <<<"$log"
exit $status
