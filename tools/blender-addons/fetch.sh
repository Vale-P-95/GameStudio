#!/usr/bin/env bash
# Scarica i tre addon di Blender a una versione fissata, fuori dal repository.
# Uso: tools/blender-addons/fetch.sh [cartella]   (predefinita: ~/.cache/gamestudio/blender-addons)
set -euo pipefail

DEST="${1:-$HOME/.cache/gamestudio/blender-addons}"
mkdir -p "$DEST"

fetch() { # nome url commit
  local dir="$DEST/$1"
  [ -d "$dir/.git" ] || git clone --quiet "$2" "$dir"
  git -C "$dir" cat-file -e "$3^{commit}" 2>/dev/null || git -C "$dir" fetch --quiet origin
  git -C "$dir" -c advice.detachedHead=false checkout --quiet "$3"
  echo "$1 -> $(git -C "$dir" rev-parse HEAD)"
}

fetch flow      https://github.com/festivities/Flow     ad03a3ead3175ff28aa52016ff5e91b7252fa012
fetch ucupaint  https://github.com/ucupumar/ucupaint    0ef234196a770e39235f8cafc9da54de68f3832d
fetch hairmesh  https://github.com/riel-gab/hairmesh    f7187ded5911e88e58cceef23958bd1a70fa4d74
