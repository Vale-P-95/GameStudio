#!/usr/bin/env bash
# Script di installazione per l'ambiente cloud di Codex. È l'unico da usare: non aggiungere altro.
# Blocca i file pesanti (Git LFS) e prepara Godot e i controlli del codice.
#   bash docs/gpt/ambiente.sh              installa
#   bash docs/gpt/ambiente.sh --controlla  dice se il blocco è attivo, senza scaricare né cambiare niente
set -eu
cd "$(dirname "$0")/../.."
nowhere=https://file-pesanti-bloccati.invalid

check() {
  local real=0
  [ -d "$(git rev-parse --git-common-dir)/lfs/objects" ] \
    && real=$(find "$(git rev-parse --git-common-dir)/lfs/objects" -type f | wc -l)
  echo "Indirizzo LFS: $(git config lfs.url || echo normale); esclusi: $(git config lfs.fetchexclude || echo nessuno); file pesanti scaricati: $real"
  if [ "$(git config lfs.url || true)" = "$nowhere" ] \
    && [ "$(git config lfs.fetchexclude || true)" = '*' ] && [ "$real" -eq 0 ]; then
    echo "BLOCCO ATTIVO"
  else
    echo "BLOCCO ASSENTE: fermati e scrivilo a Valerio"
    return 1
  fi
}

if [ "${1:-}" = --controlla ]; then
  check
  exit
fi

# 1. File pesanti. Il blocco si scrive nel clone (vale con qualunque HOME) e, se si può, per tutta la macchina.
# L'indirizzo finto rende impossibile lo scaricamento anche a chi lancia `git lfs pull`.
block() {
  "$@" lfs.url "$nowhere" \
    && "$@" lfs.fetchexclude '*' \
    && "$@" lfs.locksverify false \
    && "$@" filter.lfs.smudge 'git-lfs smudge --skip -- %f' \
    && "$@" filter.lfs.process 'git-lfs filter-process --skip' \
    && "$@" filter.lfs.clean 'git-lfs clean -- %f'
}
block git config --local
block git config --system 2>/dev/null || block sudo -n git config --system 2>/dev/null \
  || block git config --global || echo "Blocco scritto solo nel clone."

# Il ramo del gioco, così c'è anche se nella fase di lavoro la rete è chiusa.
game=claude/project-thread-so3ybj
git fetch -q origin "+refs/heads/$game:refs/remotes/origin/$game" || echo "Ramo del gioco non scaricato."

# 2. Godot 4.7.2, fuori dal repository. Il comando passa da un piccolo script che dà a Fontconfig una cache scrivibile.
bin=/usr/local/bin
[ -w "$bin" ] || bin=$HOME/.local/bin
mkdir -p "$bin"
name=Godot_v4.7.2-stable_linux.x86_64
if [ ! -x "$bin/$name" ]; then
  tmp=$(mktemp -d)
  curl -fsSL -o "$tmp/godot.zip" \
    "https://github.com/godotengine/godot/releases/download/4.7.2-stable/$name.zip"
  python3 -m zipfile -e "$tmp/godot.zip" "$tmp"
  install -m 755 "$tmp/$name" "$bin/$name"
  rm -rf "$tmp"
fi
cat > "$bin/godot" <<EOF
#!/bin/sh
[ -w "\${XDG_CACHE_HOME:-\$HOME/.cache}" ] || { export XDG_CACHE_HOME=/tmp/cache; mkdir -p /tmp/cache; }
exec "$bin/$name" "\$@"
EOF
chmod 755 "$bin/godot"
[ "$bin" = /usr/local/bin ] || grep -qs '.local/bin' ~/.bashrc \
  || echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc

# 3. gdlint e gdformat.
python3 -m pip install -q gdtoolkit==4.8.0 \
  || python3 -m pip install -q --break-system-packages gdtoolkit==4.8.0

check
echo "Pronto: $("$bin/godot" --version)"
