# Fauna degli ambienti

Piccoli animali di Stillmere e Cedar Deep: uccelli, scoiattoli, lepri, galline, anatre, trote, rane, farfalle, libellule.

- Sistema: `wildlife.gd` (un nodo `Wildlife` nella scena della terra), movimento in `critter_motion.gdshaderinc`.
- Dati: `data/wildlife_kinds.json` (comportamento), `data/<terra>_wildlife.json` (dove vivono). Le altezze si chiedono al terreno.
- Modelli: `assets/art/3d/wildlife/`, rigenerabili con `tools/blender/wildlife.py`.
- Suoni: segnale `startled(kind, at)`, da collegare.

## Stato (23/12/2026)

Non ancora provato in gioco. Fatto: gdlint e gdformat puliti, modelli controllati su una tavola di render.

Prossimi passi:
1. Avere tutti i file LFS (la copia in `lfs-cache` non ha quelli aggiunti dopo il 22/12) e lanciare `test_wildlife.gd`.
2. Guardare gli animali in Stillmere e Cedar Deep, registrare un breve video nel cloud.
3. Misurare il costo per fotogramma sul PC (tetto 0,3 ms), su turno.
4. Collegare i suoni con la sessione audio, poi unire la PR.
