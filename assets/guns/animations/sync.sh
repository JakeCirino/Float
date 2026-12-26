#!/bin/sh
# Puts the animation scripts where a running `rojo serve` sends them to Studio, or takes
# them out again. They must not stay there: they aren't part of the game.
#   sync.sh on | sync.sh off
set -e
cd "$(dirname "$0")/../../.."
target=src/shared/GunAnimations
rm -rf "$target"
if [ "$1" = on ]; then
	mkdir -p "$target/data"
	cp assets/guns/animations/*.luau "$target/"
	cp assets/guns/*.json "$target/data/"
fi
