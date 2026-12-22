# Anguana (Stillmere)

Donna delle acque di montagna, 1,65 m: zoccoli di capra con ciuffo bruno, veste di lino #D8D2BE sopra le caviglie, cintura ocra annodata, capelli castano scuro fino al retro delle ginocchia.

| File | Cosa |
| --- | --- |
| `anguana.glb` | LOD0, 92.074 tris con gli occhi, texture 4K |
| `anguana_LOD1.glb`, `anguana_LOD2.glb` | 47.764 e 21.178 tris, texture 2K e 1K, occhi compresi |
| `scripts/` | zoccoli, occhi, attaccatura dei capelli, tinte |

Sorgenti (`.blend` e texture 4K separate) in `/mnt/project-files/sorgenti-creature/anguana/`, non su GitHub ([REGOLE](../../../../docs/REGOLE.md) §2.6).

## Come è fatta

1. **Tavola** Seedream 4K a quattro viste, **base** Hunyuan 3.1 Pro (job c6801768).
2. **Pipeline** `tools/creature_pipeline/examples/anguana/anguana.toml`. Il volto viene dalla base, senza proiezione delle viste (E-22 in `docs/ERRORI.md`).
3. `01_zoccoli_senza_tacco.py` alza la punta che la base aveva sotto il tallone.
4. **Occhi** separati con `occhi_calotta.py` e palpebre ripulite (22/12/2026).
5. **Attaccatura:** `tools/creature_pipeline/attaccatura.py` separa pelle e capelli seguendo la forma, non il colore: via i resti di pelle sulle ciocche e i bordi frastagliati.
6. **Tinte:** `anguana_tinte.py` avvicina incarnato e capelli alla tavola.
7. **Incarnato:** `tools/creature_pipeline/incarnato.py` toglie ombre dipinte, aloni e chiazze dalla pelle del volto; zone in `scripts/volto.json`.
8. **Controlli:** export PASS sui tre LOD, confronto con la tavola in `production/qa/evidence/creature-pipeline/creature-rifinite-2026-12-22/anguana_confronto.jpg`.

## Scostamenti dal concept

- La gamba sopra lo zoccolo è più dritta e cilindrica che nella tavola.
- Scheletro e clip da fare.
