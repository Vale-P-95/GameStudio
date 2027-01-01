# Braccio nudo di Wren

Costruisce un braccio anatomico intero, dalla spalla al polso, sulle ossa di Wren. **Forma respinta da Valerio l'1/1/2027:** non usarla come base. Il modello del gioco non è cambiato.

| Script | Che cosa fa |
|---|---|
| `misura.py` | misura sezioni e circonferenze del braccio |
| `scolpisci.py` | muscoli, tendini e circonferenze volute |
| `monta.py` | porta il braccio sulle ossa, assegna i pesi, lo mette in posa |
| `piega.py` | corregge la pelle a gomito piegato |
| `costruisci.py USCITA.glb CARTELLA_TEXTURE` | scrive un Wren di prova col braccio nuovo |
| `pose_foto.py` | mette il braccio nella posa di una foto vera |
| `asse.py`, `guarda_creta.py` | controllano il piano di piega nelle clip e la forma in creta |
| `rend.py` | riprese in creta |

I percorsi puntano al banco di prova (`/tmp/w`, `/tmp/gp`), con copia in `/mnt/project-files/wren/braccia/strumenti/braccio-nudo/`. Servono `bpy` 5.3.1, numpy, scipy, opencv e pillow.
