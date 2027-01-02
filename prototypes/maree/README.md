# Maree del porto, prova in grigio

Progetto Godot a parte che mostra il mare salire e scendere nel porto di The Narrows. Legge i dati e i modelli del gioco, non li cambia. Serve al giudizio di Valerio, non entra nel gioco: progetto e misure in [maree.md](../../design/levels/narrows/maree.md).

- **Girare i video:** `prototypes/maree/gira.sh GODOT CARTELLA` (quattro riprese da 12 secondi a 1280 × 720, circa 1 MB l'una). Prima, una volta: `GODOT --path prototypes/maree --import`.
- **Un fotogramma:** `GODOT --path prototypes/maree -- --shot=gru --still=0.5` (0 inizio, 1 fine). Riprese: `porto`, `gru`, `nave`, `guado`. `--day=7` per la marea morta.
- **Modelli:** vanno presi prima dalla cache LFS con `tools/pipelines/lfs_cache.py prendi`: `riva_porto`, `secca_terra`, `secca`, `pontile`, `relitto`, `barche`, `zattera`, `gru_ruota`.
- **`tide.gd`** è la formula della marea. Nel gioco è in `src/levels/narrows_porto/harbour_tide.gd`, con le quote in `data/harbour_tide.json`. Le stesse costanti stanno in `tools/blender/narrows_porto/zone/marea.py`.

In arancione ciò che galleggia; le sagome rosse sono alte 1,7 m. La barca è già nella posizione proposta, 30 cm più bassa di oggi. Il mare è piatto: onde e bagnato vero non si vedono.
