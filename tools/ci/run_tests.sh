#!/usr/bin/env bash
# CI: esegue tutti i test GdUnit4 in più processi Godot sulla stessa macchina.
#
# Divide i file in gruppi di durata simile (tempi in tools/ci/test_seconds.txt), li lancia insieme
# e alla fine controlla che ogni file sia stato eseguito una volta sola: un test che non parte fa
# fallire il giro. Log completi in test-<gruppo>.log, qui solo il testo utile.
#
# Uso: run_tests.sh [gruppi] [limite in secondi per gruppo]
set -uo pipefail

groups=${1:-3}
limit=${2:-2400}
times=tools/ci/test_seconds.txt
work=$(mktemp -d)

grep -rlE '^extends[[:space:]]+GdUnitTestSuite' tests --include='*.gd' | LC_ALL=C sort > "$work/all"
total=$(wc -l < "$work/all")
[ "$total" -gt 0 ] || { echo "::error::Nessun file di test trovato"; exit 1; }

# Il porto è il livello che pesa di più in memoria: caricato in più processi insieme esaurisce i
# 16 GB della macchina, che si spegne senza risultati. I file che lo nominano vanno tutti nel
# gruppo 1, così in memoria ce n'è al massimo uno (docs/ERRORI.md).
xargs grep -lE 'narrows_porto|narrows_zone|harbour|Harbour' < "$work/all" > "$work/harbour" || true

# Prima i file del porto, nel gruppo 1. Gli altri, dal più lento al più veloce, ognuno nel gruppo
# più scarico. Chi non è in elenco vale 1 secondo.
awk 'FILENAME == ARGV[1] { if ($0 !~ /^#/ && NF == 2) cost[$1] = $2; next }
     FILENAME == ARGV[2] { harbour[$1] = 1; next }
     { print (($1 in harbour) ? 0 : 1), (($1 in cost) ? cost[$1] : 1), $1 }' \
    "$times" "$work/harbour" "$work/all" \
  | LC_ALL=C sort -k1,1n -k2,2nr -k3,3 \
  | awk -v n="$groups" -v dir="$work" '{
      best = 1
      if ($1 == 1) for (g = 2; g <= n; g++) if (load[g] + 0 < load[best] + 0) best = g
      load[best] += $2
      print $3 > (dir "/group-" best)
    }'

pids=()
for g in $(seq 1 "$groups"); do
  args=()
  while IFS= read -r file; do args+=(-a "res://$file"); done < "$work/group-$g"
  echo "Gruppo $g: $(wc -l < "$work/group-$g") file"
  # Ogni processo ha la sua cartella user://, così i salvataggi di prova non si pestano.
  mkdir -p "$work/home-$g"
  # -c: dopo una prova rossa il file continua, così nessuna prova resta nascosta.
  XDG_DATA_HOME="$work/home-$g" timeout "$limit" \
    godot --headless --path . -s -d --remote-debug tcp://127.0.0.1:0 \
    res://addons/gdUnit4/bin/GdUnitCmdTool.gd "${args[@]}" \
    -c -rd "res://reports/gruppo-$g" --ignoreHeadlessMode > "test-$g.log" 2>&1 &
  pids+=($!)
done

# Memoria mentre i gruppi girano: se la macchina si spegne, il registro di GitHub conserva
# solo ciò che è già stato scritto qui.
watch_memory() {
  local n=0 g pid child rss used line suite low=999999
  declare -A peak peak_suite
  trap 'for g in $(seq 1 "$groups"); do echo "Picco gruppo $g: ${peak[$g]:-0} MB in ${peak_suite[$g]:-?}"; done
        echo "Memoria libera minima: $low MB"; exit 0' TERM
  while true; do
    used=$(awk '/^MemTotal/ { t = $2 } /^MemAvailable/ { a = $2 } END { printf "%d %d", (t - a) / 1024, a / 1024 }' /proc/meminfo)
    line="Memoria: usata ${used% *} MB, libera ${used#* } MB"
    [ "${used#* }" -lt "$low" ] && low=${used#* }
    for g in $(seq 1 "$groups"); do
      pid=${pids[$((g - 1))]}
      child=$(cat "/proc/$pid/task/$pid/children" 2> /dev/null)
      rss=$(awk '/^VmRSS/ { printf "%d", $2 / 1024 }' "/proc/${child%% *}/status" 2> /dev/null)
      [ -n "$rss" ] || continue
      suite=$(grep -a 'Run Test Suite' "test-$g.log" | tail -n 1 | sed 's/\x1b\[[0-9;]*m//g' | grep -o '[a-z0-9_]*\.gd' | tail -n 1)
      line+=" | g$g $rss MB $suite"
      if [ "$rss" -gt "${peak[$g]:-0}" ]; then peak[$g]=$rss; peak_suite[$g]=$suite; fi
    done
    [ $((n % 6)) = 0 ] && echo "$line"
    n=$((n + 1))
    sleep 5 &
    wait $!
  done
}
watch_memory &
monitor=$!

failed=0
for g in $(seq 1 "$groups"); do
  wait "${pids[$((g - 1))]}"
  code=$?
  sed 's/\x1b\[[0-9;]*m//g' "test-$g.log" > "$work/clean"
  grep -oE 'Run Test Suite: res://[^ ]+' "$work/clean" | sed 's|.*res://||' >> "$work/done"
  echo "::group::Gruppo $g, codice $code, $(wc -l < "$work/clean") righe nel log completo"
  # Senza scheda video la copia di un MultiMesh dà sempre questo errore, con il suo elenco di
  # chiamate: qui se ne scrive solo il numero.
  awk '/^ERROR: Cannot set a buffer on a Multimesh that is a different size/ { skip = 1; count++; next }
       skip && /^[[:space:]]+(at: |GDScript backtrace|\[[0-9]+\] )/ { next }
       { skip = 0; print }
       END { if (count) print "Copie di MultiMesh senza scheda video (innocue): " count }' "$work/clean"
  echo "::endgroup::"
  grep -E '^[[:space:]]*(Overall Summary|Executed test suites):?' "$work/clean"
  # GdUnit4: 0 = ok, 100 = test falliti, 101 = ok con warning (es. orfani).
  case "$code" in
    0|101) echo "Gruppo $g terminato con codice $code" ;;
    124) echo "::error::Gruppo $g fermato dopo $limit secondi"; failed=1 ;;
    *) echo "::error::Gruppo $g terminato con codice $code"; failed=1 ;;
  esac
done
kill "$monitor" 2> /dev/null
wait "$monitor"

if [ "$failed" = 0 ]; then
  touch "$work/done"
  if ! LC_ALL=C sort "$work/done" | diff "$work/all" - > "$work/diff"; then
    echo "::error::File di test non eseguiti (<) o eseguiti due volte (>)"
    cat "$work/diff"
    failed=1
  else
    echo "Tutti i $total file di test eseguiti una volta."
  fi
fi
rm -rf "$work"
exit "$failed"
