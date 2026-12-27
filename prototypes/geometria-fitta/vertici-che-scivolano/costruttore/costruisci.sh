#!/bin/sh
# PROTOTIPO - NON PER LA PRODUZIONE (PROTOTYPE - NOT FOR PRODUCTION)
# Compila il costruttore e rigenera i dati. Uso: costruisci.sh [cartella meshoptimizer] [cartella dati]
set -e
QUI=$(cd "$(dirname "$0")" && pwd)
MESHOPT=${1:-/home/user/tools/meshoptimizer}
DATI=${2:-/home/user/tools/data/vertici-che-scivolano}
mkdir -p "$DATI"
# Due agganci nel semplificatore: la mappa di ogni passata, e la soglia d'errore seguente quando una si esaurisce.
python3 -I - "$MESHOPT/src/simplifier.cpp" "$DATI/simplifier_agganci.cpp" <<'P'
import sys
s = open(sys.argv[1]).read()
def cambia(s, a, b):
    assert s.count(a) == 1, (s.count(a), a)
    return s.replace(a, b)
s = cambia(s, "\t\tif (collapses == 0)\n\t\t\tbreak;",
 "\t\tif (collapses == 0)\n\t\t{\n\t\t\tfloat e = 0;\n\t\t\tif (aggancio_livello && aggancio_livello(e)) { error_limit = e * e / (error_scale * error_scale); continue; }\n\t\t\tbreak;\n\t\t}")
s = cambia(s, "\t\tresult_count = remapIndexBuffer(result, result_count, collapse_remap, remap);",
 "\t\tif (aggancio_passata) aggancio_passata(collapse_remap, vertex_count);\n\t\tresult_count = remapIndexBuffer(result, result_count, collapse_remap, remap);")
open(sys.argv[2], "w").write(s)
P
g++ -O2 -std=c++17 -I"$MESHOPT/src" -DSIMPLIFIER="\"$DATI/simplifier_agganci.cpp\"" "$QUI/scivola.cpp" \
	"$MESHOPT/src/allocator.cpp" "$MESHOPT/src/vcacheoptimizer.cpp" "$MESHOPT/src/indexanalyzer.cpp" -o "$DATI/scivola"
for F in ${FORME:-roccia trave sasso makara}; do
	case $F in # modelli del gioco: prima leggi_glb.py (vedi README)
		makara) "$DATI/scivola" makara "$DATI" 0 40 0.0030 1.6 1 ;;
		cedro) "$DATI/scivola" cedro "$DATI" 0 40 0.0100 5.0 1 ;;
		*) "$DATI/scivola" $F "$DATI" ;;
	esac
done
