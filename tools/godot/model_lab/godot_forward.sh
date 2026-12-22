#!/usr/bin/env bash
# Runs Godot with the renderer of the game (Forward+), also in a container without a GPU.
# Every preview, check and evidence screenshot goes through here: the Compatibility renderer burns
# the skin and draws hard shadow blobs that the game does not have (README.md in this folder).
# Usage: godot_forward.sh <godot arguments...>   (GODOT=<binary>, SCREEN=1000x1000)
set -euo pipefail
godot="${GODOT:-$(command -v godot || echo /home/user/godot/Godot_v4.7.2-stable_linux.x86_64)}"
screen="${SCREEN:-1000x1000}"
for word in "$@"; do
  if [[ "$word" == "gl_compatibility" || "$word" == "mobile" ]]; then
    echo "godot_forward.sh: '$word' is not the renderer of the game" >&2
    exit 2
  fi
done
run=("$godot" --rendering-method forward_plus --resolution "$screen" "$@")
if [[ -n "${DISPLAY:-}" ]]; then
  exec "${run[@]}"
fi
software=/usr/share/vulkan/icd.d/lvp_icd.json
if [[ -z "${VK_ICD_FILENAMES:-}" && ! -e /dev/dri ]]; then
  if [[ ! -f "$software" ]]; then
    echo "godot_forward.sh: no GPU and no software Vulkan: apt-get install mesa-vulkan-drivers" >&2
    exit 3
  fi
  export VK_ICD_FILENAMES="$software"
fi
exec xvfb-run -a -s "-screen 0 ${screen}x24" "${run[@]}"
