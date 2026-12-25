#!/usr/bin/env bash
# CI: mette nella cache dell'import anche i file .import, che Godot scrive accanto agli asset.
#
# Molti modelli non hanno il .import in git. Se la cache riporta la scena importata ma non quel
# file, Godot reimporta il modello a ogni giro. Lo stesso accade quando Godot aggiorna un .import
# versionato: il checkout riporta il testo vecchio e l'asset sembra cambiato.
#
# Uso: import_sidecars.sh save|restore   (dalla radice del progetto, git già configurato)
set -euo pipefail

store=.godot/ci-sidecars
archive=$store/import.tar
tracked=$store/tracked.txt

# Versione in git di ogni .import: "<percorso> TAB <hash>".
tracked_now() {
  git -c core.quotepath=off ls-files -s -- '*.import' \
    | awk -F'\t' '{ split($1, part, " "); print $2 "\t" part[2] }' | LC_ALL=C sort
}

case "${1:-}" in
  save)
    mkdir -p "$store"
    tracked_now > "$tracked"
    find . \( -path ./.godot -o -path ./.git \) -prune -o -name '*.import' -type f -print0 \
      | tar --null -cf "$archive" -T - || { echo "::error::Archivio dei .import non riuscito"; exit 1; }
    echo "File .import in cache: $(tar -tf "$archive" | wc -l)"
    ;;
  restore)
    if [ ! -f "$archive" ] || [ ! -f "$tracked" ]; then
      echo "Nessun .import in cache: Godot rifà quelli che mancano."
      exit 0
    fi
    now=$(mktemp)
    tracked_now > "$now"
    tar -xf "$archive"
    # Vince git per i .import nuovi o cambiati dopo il salvataggio della cache.
    LC_ALL=C comm -13 "$tracked" "$now" | cut -f1 | tr '\n' '\0' \
      | xargs -0 -r git checkout --
    # Via quelli rimasti senza asset: rinominato, spostato o tolto dal progetto.
    orphans=0
    while IFS= read -r file; do
      if [ ! -e "${file%.import}" ]; then
        rm -f -- "$file"
        orphans=$((orphans + 1))
      fi
    done < <(tar -tf "$archive")
    echo "File .import ripresi dalla cache: $(tar -tf "$archive" | wc -l), senza asset: $orphans," \
      "aggiornati da git: $(LC_ALL=C comm -13 "$tracked" "$now" | wc -l)"
    rm -f "$now"
    ;;
  *)
    echo "Uso: $0 save|restore" >&2
    exit 2
    ;;
esac
