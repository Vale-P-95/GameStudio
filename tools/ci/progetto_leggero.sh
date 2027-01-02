#!/usr/bin/env bash
# Copia di prova senza i file pesanti (Git LFS): solo script, shader, scene e dati di testo.
# Serve dove i file LFS sono puntatori, per esempio nel cloud di Codex: lì aprire il progetto intero
# non finisce. Non sostituisce la CI: ciò che ha bisogno di modelli, immagini o suoni qui non parte.
#
# Uso, dalla radice del repository:
#   tools/ci/progetto_leggero.sh CARTELLA FILE_DI_TEST...
#   tools/ci/progetto_leggero.sh /tmp/leggero tests/unit/levels/test_floating_hull.gd
# Godot si sceglie con GODOT=/percorso/di/godot (altrimenti `godot`).
set -euo pipefail

[ $# -ge 2 ] || { sed -n '2,11p' "$0"; exit 2; }
dest=$1
shift
godot=${GODOT:-godot}
if [ -e "$dest" ] && [ ! -e "$dest/.progetto_leggero" ]; then
  echo "$dest esiste e non è una copia leggera: scegli un'altra cartella" >&2
  exit 2
fi
mkdir -p "$dest"
touch "$dest/.progetto_leggero"

# Anche i file nuovi non ancora in un commit. L'attributo `filter: lfs` esclude i file pesanti.
git ls-files -co --exclude-standard -- src tests addons assets/art/shaders assets/ui \
  default_bus_layout.tres locale \
  | git check-attr --stdin filter | sed -n 's/: filter: unspecified$//p' \
  | while IFS= read -r file; do [ -f "$file" ] && printf '%s\n' "$file"; done \
  | tar -cf - -T - | tar -xf - -C "$dest"

# Senza plugin dell'editor, scena iniziale e tema: chiedono file che qui non ci sono.
awk '/^\[/ { skip = ($0 == "[editor_plugins]") }
     !skip && !/^run\/main_scene=/ && !/^theme\/custom=/' project.godot > "$dest/project.godot"

(cd "$dest" && "$godot" --headless --path . --import > import.log 2>&1) || true
args=()
for file in "$@"; do args+=(-a "res://$file"); done
cd "$dest"
exec "$godot" --headless --path . -s -d --remote-debug tcp://127.0.0.1:0 \
  res://addons/gdUnit4/bin/GdUnitCmdTool.gd "${args[@]}" --ignoreHeadlessMode
