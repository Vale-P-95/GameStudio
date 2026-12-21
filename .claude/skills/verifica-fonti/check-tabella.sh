#!/usr/bin/env bash
# Osservazioni sulla tabella "Verifica delle fonti" di un documento. Uso: check-tabella.sh file.md
f="${1:?uso: check-tabella.sh file.md}"
if ! grep -q "Verifica delle fonti" "$f"; then echo "OSSERVAZIONE: nessuna sezione 'Verifica delle fonti' in $f"; exit 0; fi
sed -n '/Verifica delle fonti/,$p' "$f" | grep '^|' | grep -v -- '---' | tail -n +2 | while IFS= read -r r; do
  esito=$(echo "$r" | awk -F'|' '{print $3}' | tr -d ' ')
  [ -z "$esito" ] && echo "OSSERVAZIONE: esito vuoto in: $r"
done
echo "controllo finito"
