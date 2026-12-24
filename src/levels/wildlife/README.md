# Fauna degli ambienti

Piccoli animali di Stillmere e Cedar Deep: uccelli, scoiattoli, lepri, galline, anatre, trote, rane, farfalle, libellule.

- Sistema: `wildlife.gd` (un nodo `Wildlife` nella scena della terra), movimento in `critter_motion.gdshaderinc`.
- Dati: `data/wildlife_kinds.json` (comportamento), `data/<terra>_wildlife.json` (dove vivono). Le altezze si chiedono al terreno.
- Modelli: `assets/art/3d/wildlife/`, rigenerabili con `tools/blender/wildlife.py`.
- Suoni: segnale `startled(kind, at)`, da collegare.

## Stato (23/12/2026)

Provato in gioco nel cloud (disegno software). Si vedono bene: galline (Stillmere e Timber Yard), lepri, rane, anatre. Video in `/mnt/project-files/fauna/`, ripresa con `tools/godot/wildlife_shots.gd`.

Da fare:
1. Uccelli e scoiattoli ora scelgono tetti, pali e ceppi dove ci sono (controllate le altezze, da guardare in gioco). Dove c'è solo prato restano a terra.
2. Guardare trote, libellule e farfalle da vicino.
3. Misurare il costo per fotogramma sul PC (tetto 0,3 ms), su turno. Solo dopo, unire la PR.
4. I versi sono collegati (`wildlife_voices.gd`, file `audio/sfx/sfx_wildlife_*` della PR 643): da ascoltare in gioco.
