#!/bin/sh
# PROTOTYPE - NOT FOR PRODUCTION
# Rifa' la prova. Uso: ./esegui.sh test | misure <cavalcata|affanno|limite> | viste <scenario> | tavola
cd "$(dirname "$0")" || exit 1
case "$1" in
test) godot --headless --path . --script res://tests/test_runner.gd ;;
misure)
	mkdir -p misure
	for giro in 1 2 3; do
		for modo in subito fisso regista_senza_worker regista_senza_anticipo regista; do
			godot --headless --path . -- --modo=$modo --giro=$giro --scenario="$2" | grep '^{'
		done
	done ;;
viste)
	. /opt/lavapipe/use-lavapipe.sh
	for modo in fisso regista; do
		xvfb-run -a godot --audio-driver Dummy --path . --rendering-method forward_plus \
			--resolution 640x360 -- --modo=$modo --vista --scenario="$2" | grep '^{'
	done ;;
tavola)
	. /opt/lavapipe/use-lavapipe.sh
	xvfb-run -a godot --audio-driver Dummy --path . --rendering-method forward_plus \
		res://tavola.tscn ;;
*) echo "uso: $0 test|misure|viste|tavola [scenario]"; exit 2 ;;
esac
