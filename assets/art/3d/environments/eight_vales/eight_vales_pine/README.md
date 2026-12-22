# Pino nero giapponese (`eight_vales_pine`): elemento ripetibile delle Eight Vales (22/12/2026)

Dalla tavola a 4 viste dello stesso albero (`/mnt/project-files/environments/concept/eight-vales-pine-4-viste.png`, fatta dal
thread degli ambienti dopo che la prima base, da una vista, aveva la chioma a dischi piatti). Base Higgsfield Hunyuan 3.1 da
4 viste (500k facce, PBR, file `hf_20261222_014018_ba40426f…`); il GLB grezzo non è nel repo.

| | |
|---|---|
| Misure | 9 m; scala reale (1 unità = 1 m), origine a terra (z = 0) |
| LOD0 / LOD1 / LOD2 | 24.000 triangoli a LOD0, LOD1 al 30%, LOD2 al 10%; texture 4K / 2K / 1K dentro i GLB |
| Materiale | uno solo (base color, normal, roughness, AO cotti dalla base) |
| Colore | quello della base, senza correzione (vedi Note) |

## Come è fatto

- Pipeline creature con `pipeline/eight_vales_pine.toml`, bake 4K sulla CPU.
- LOD1 e LOD2 esportati con le texture ridotte a 2K e 1K; niente .blend né PNG separati.
- Render in stile C con il contorno seppia sottile (palette `eightvales`): `render/`.

## Note

- La chioma è fatta di 7-9 volumi a nuvola come nella tavola.
- `colore_dal_concept.py` misurava ΔE00 5,0 → 2,0 ma spegneva il verde-azzurro degli aghi verso l'oliva: la tavola ha lo
  sfondo grigio e la media della sagoma ne risente. Ho tenuto i colori della base, più vicini a occhio.
- Il QA segnala un volume di chioma come parte staccata (1604 vertici a 4,9 m): è un ciuffo che poggia sul ramo, l'ho lasciato.
- Il tronco è più scuro della tavola, che ha riflessi arancio sulla corteccia.
