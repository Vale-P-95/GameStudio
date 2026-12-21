# Cuero (Acque): metodo fedele (D-051)

Pelle viva distesa sull'acqua, circa 3 m di lunghezza e 2,7 m di larghezza, 0,85 m di altezza; mantello bruno con
macchie chiare e lenticchie d'acqua, artigli sul bordo, ventre bianco, quattro occhi rossi con bordo oro.

| File | Cosa |
| --- | --- |
| `cuero.glb` | LOD0: corpo 89.226 tris + 4 occhi = 90.986 tris, 2 materiali, texture 4K |
| `cuero_LOD1.glb`, `cuero_LOD2.glb` | 46.372 e 19.604 tris (con gli occhi, comuni a tutti i LOD) |
| `cuero.blend` | i tre LOD e gli occhi `cuero_Occhio_1..4` |
| `textures/T_Cuero_BC.png` | base color proiettata dalle viste riprese a 25° |
| `textures/T_Cuero_Occhi.png` | iride #B0423A, pupilla verticale scura, bordo oro sottile |
| `scripts/01_occhi_dorso.py` | occhi sui bulbi della base, pulizia del rosso attorno alle orbite |

Evidenze: `production/qa/evidence/creature-pipeline/homo-salvadego-cuero-fedeli/` (confronto con le viste, primi
piani, `cuero_colori.md`).

## Come è fatto

1. Tavola Seedream 4K (job 470224a0), viste da 25° sopra l'orizzonte; base Hunyuan 3.1 Pro (job d5efb662).
2. Pipeline `tools/creature_pipeline/examples/cuero/cuero.toml` (altezza 0,85 m, lobo frontale protetto).
3. `project_reference.py --elev 25 --power 8` (bordi delle macchie netti), `fix_roughness.py --floor 0.6`,
   `guard_projection.py --schiarite 10 --blur 1.5`.
4. Occhi: la base ha due orbite con tre bulbi ciascuna (davanti, in mezzo, dietro). Il canone ne vuole due per lato:
   sopra il bulbo davanti (raggio 6,8 cm) e quello dietro (5,8 cm) va una sfera pulita, sguardo tra la normale del
   dorso e la camera a 25°; il bulbo di mezzo resta un rilievo dipinto di pelle. Le sbavature rosse della proiezione
   attorno alle orbite prendono il colore della pelle (anello di pelle non rossa, con il dettaglio della luminanza).
5. Export Godot e QA PASS sui tre LOD.

## Scostamenti onesti

- **Occhi più vicini** tra loro che nella vista: le orbite della base Hunyuan sono strette; li ho lasciati sulle
  orbite modellate invece di spostarli sulla pelle liscia. Il bulbo di mezzo si vede ancora come rilievo.
- **Fianchi:** nelle viste di profilo l'occhio è sul fianco del lobo; la base non ha lì nessun occhio.
- **Viste non coerenti** in elevazione (fronte ~31°, fianchi ~25°): proiezione a 25° come da prompt.
- **ΔE00:** dorso nel complesso 3,0, occhio 2,4; pelo scuro 5,7 e ventre 5,5 (più scuro / meno caldo); la disposizione
  delle macchie chiare non coincide con la vista, il confronto zona per zona lì non è affidabile.
