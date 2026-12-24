# Dal video al movimento di Wren

Percorso provato il 23/12/2026 sul salto in corsa. Riferimenti e licenze: `docs/tech/mocap-da-video-2026-12.md`.

1. Video: camera fissa, fondo grigio liscio, atleta in abiti aderenti (il cappotto lungo nasconde le gambe), tutto in quadro.
2. `GEM_DIR=<clone di NVlabs/GEM-X> python run.py video.mp4 presa.pt` (CPU, 10-15 minuti per 4-5 s di video).
   Gli dà i fotogrammi veri del video, senza ripeterne per arrivare a 30 fps (vedi `studio/README.md`).
3. `GEM_DIR=... python extract.py presa.pt presa.npz`
4. `python retarget.py char_wren_v01.glb presa.npz <cartella> wren_runjump` (Python 3.13 con `bpy` 5.3).
5. `python rename.py <cartella>/wren_runjump.glb clip.glb`
6. Controllo: `python render.py <vestito.glb> clip.glb Jump_Run_Full <cartella fotogrammi>`, poi il banco comune
   (`tools/godot/wren_bench.md`).

`run.py` non usa un rilevatore di persone: ricava il riquadro dal fondo grigio (colore o nero). Con video girati col
telefono va sostituito. `retarget.py` legge `MODE`: `jump` (predefinito), `cycle` per camminata e corsa sul posto (`PMIN`, `PMAX` = periodo in fotogrammi),
`roll` per la capriola (`LEN` = fotogrammi della clip, `TAIL` = coda dopo la risalita, `KNOTS` = ritmo a tratti "sorgente:clip"). Le mani usano una posa rilassata fissa.

Ambiente: GEM-X con `pip install -e '.[video]'`; in `weights/` i file `body_s240000.ckpt`, `vitpose.pth`,
`motion_native77_e774_s292175.ckpt`, `motion_stats_raw.npz`, `body_video_native77.yaml` (huggingface.co/nvidia/GEM-X, liberi);
in `assets/soma/` gli asset SOMA-X v0.3.3. I pesi (7 GB) non entrano nel repo.
