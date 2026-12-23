#!/usr/bin/env bash
# Audit dei livelli: osservazioni, non verdetti. Non fallisce mai la CI.
# Conta, per file di gioco, i punti che pesano sulla memoria video e sul frame:
# distanze di visibilità, multimesh, luci, ombre, texture importate senza compressione.
# Uso: tools/audit/audit_livelli.sh [cartella_repo]
set -u
root="${1:-.}"
cd "$root" || exit 0

echo "== Texture 3D importate senza compressione (compress/mode=0), esclusa l'interfaccia"
grep -l 'compress/mode=0' $(find assets -name '*.import' -not -path 'assets/ui/*' 2>/dev/null) 2>/dev/null | sed 's/\.import$//' | sed 's/^/  /'

echo "== Modelli creati da script senza visibility_range (solo file con MeshInstance3D.new)"
for f in $(grep -rl 'MeshInstance3D\.new' src --include=*.gd 2>/dev/null | grep -v addons); do
  v=$(grep -c 'visibility_range_end' "$f")
  [ "$v" -eq 0 ] && echo "  $f"
done

echo "== Luci per file (OmniLight3D, SpotLight3D, DirectionalLight3D) e ombre accese"
for f in $(grep -rlE 'OmniLight3D|SpotLight3D|DirectionalLight3D' src --include=*.gd 2>/dev/null | grep -v addons); do
  l=$(grep -cE 'OmniLight3D|SpotLight3D|DirectionalLight3D' "$f")
  s=$(grep -cE 'shadow_enabled *= *true' "$f")
  echo "  luci=$l ombre=$s $f"
done

echo "== Multimesh per file (raggruppamento di oggetti ripetuti)"
grep -rc 'MultiMeshInstance3D' src --include=*.gd 2>/dev/null | grep -v ':0$' | sed 's/^/  /'
exit 0
