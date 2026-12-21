# Basajaun: dalla base Higgsfield allo stile c

Gigante gentile del margine di Cedar Deep. Tavola comune: `../squonk_basajaun_tavola_stile_c.jpg` (quinta colonna: primo piano del volto).

| | |
|---|---|
| Base | Hunyuan 3D v3 da `basajaun_riferimento_higgsfield.jpg`, circa 200.000 facce, PBR |
| Misure | 3,5 m di altezza |
| LOD0 | 95.703 tris: corpo 95.000 piu' i due occhi (testa e mani protette nella riduzione, densita' 1,8) |
| LOD1 / LOD2 | 48.203 / 19.703 tris (`basajaun_LOD1.glb`, `basajaun_LOD2.glb`, occhi compresi) |
| Texture | 4096 px: colore, normal, roughness e AO cotte dalla base grezza; testa a 3,5 volte i texel del corpo |
| QA / export Godot | PASS / PASS su LOD0, LOD1 e LOD2 |
| IoU sul riferimento | 0,886 dopo il taglio del pelo (base grezza 0,913, che ha il pelo fino ai piedi come il riferimento) |

Fatto con lo standard di dettaglio del 21/12/2026 (`docs/tools/creature-pipeline.md`): `creature_pipeline.py` con
`tools/creature_pipeline/examples/basajaun/basajaun.toml`, poi `face_pass.py` per gli occhi.

**Pelo fino al ginocchio (canone).** La base porta il mantello quasi ai piedi. `assets/art/creatures/basajaun/scripts/01_pelo_al_ginocchio.py`
gira come ritocco della pipeline sulla mesh grezza, prima della riduzione e del bake: sotto il ginocchio (0,98 m) toglie il
mantello lontano dalle gambe con un bordo a frangia, chiude il guscio (40.234 facce tolte, 0 bordi aperti). Gambe e piedi
nudi si vedono; le gambe restano pelose come nella base. **Limite:** sul dorso dei piedi resta qualche sbavatura verde
della texture del mantello.

**Volto e occhi.** Volto tondo, naso largo, occhi scuri e calmi: bulbi separati `basajaun_Occhio_L`/`_R`, iride castano
scuro #5A3520, pupilla, riflesso e palpebra. Primi piani: `basajaun_primo_piano_volto_{fronte,34}_{stile_c,clay}.jpg`.

**Pelo, mani, cintura.** Ciocche e muschio in `basajaun_primo_piano_pelo.jpg`, mani in `basajaun_primo_piano_mani.jpg`,
piedi in `basajaun_primo_piano_piedi_{34,fronte}.jpg`. La texture della base aveva una macchia scura lucida sulla punta dei
pollici: `03_pollici_puliti.py` la ridipinge col colore della pelle (ne resta un'ombra leggera). La cintura di corda ha nodo
e capi leggibili nel 3/4. `02_separa_facce_coplanari.py` toglie 3 coppie di facce sovrapposte.

Render: `basajaun_stile_c_34.jpg` (camera calibrata), `_laterale.jpg`, `_cedardeep.jpg`, `_scala_umana.jpg` (figura di 1,70 m).
Contorno a inchiostro sottile, seppia #4A3021. Nessuna parte rompibile, nessun emissivo.

## Ritocchi verso il riferimento (21/12, `04_volto_barba_pelo.py`)

Ogni texel della base color viene riportato sul corpo in 3D, cosi' i ritocchi seguono la forma e non le isole UV:
- **naso:** l'arancione piatto (10.559 texel) diventa color pelle, con un rosato leggero solo sulla punta e due narici;
- **bocca:** linea del sorriso calmo, staccata dal naso; nel gruppo `Contorno_spessore` naso e bocca vanno a 0, sul volto
  restano solo le linee di silhouette;
- **barba:** castana dagli zigomi al petto sul mento che era quasi glabro, a ciocche verticali morbide (solo texture: la
  mesh della base non ha ciocche sul mento);
- **pelo:** il 60% del muschio torna castano a strisce lunghe (rumore 3D allungato in verticale), il resto resta muschio
  piu' scuro; contrasto locale sulle ciocche;
- **piedi:** le sbavature verdi sul dorso tornano color pelle (1.853 texel); le unghie, verdi scure nel riferimento, restano.

**Limiti:** la barba e' dipinta e non in rilievo; le dita dei piedi della base hanno ancora qualche striatura di texture.
I rametti di cedro del riferimento nella base 3D sono quasi assenti e non sono stati aggiunti.
