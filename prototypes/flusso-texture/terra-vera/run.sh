#!/usr/bin/env bash
# PROTOTYPE - NOT FOR PRODUCTION
# Runs the trial inside the real project. The prototype folder is hidden from Godot, so the code is
# copied to a folder that git ignores. Usage: run.sh <arguments of land_trial.gd>
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; root="$(cd "$here/../../.." && pwd)"
trial="$root/prototypes/_flusso_prova"
mkdir -p "$trial"
grep -qx 'prototypes/_flusso_prova/' "$root/.git/info/exclude" || echo 'prototypes/_flusso_prova/' >> "$root/.git/info/exclude"
new=0; [[ -f "$trial/land_trial.gd" ]] || new=1
cp "$here"/land_trial.* "$here"/../livelli/{ctex_chain,streamed_texture_loader,stream_policy,texture_streamer}.gd \
  "$here"/../bisogno/{needed_level,mesh_clusters,scene_need,view_pose}.gd "$trial/"
if [[ $new == 1 ]]; then  # the class names are known only after a scan
  "${GODOT:-/home/user/godot/Godot_v4.7.2-stable_linux.x86_64}" --headless --path "$root" --import
fi
exec bash "$root/tools/godot/model_lab/godot_forward.sh" --path "$root" \
  res://prototypes/_flusso_prova/land_trial.tscn -- "$@"
