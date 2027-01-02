# Porto dei Narrows: pezzi finiti

- `loggia_pesce.glb`: il primo angolo finito (loggia del pesce, lastricato, bordo della banchina, oggetti). Si rifà con
  `python3 tools/blender/narrows_porto/angolo_loggia.py assets/art/environments/narrows_porto/loggia_pesce.glb`:
  le misure vengono da `pianta.py`, i pezzi riutilizzabili da `pezzi_veri.py`.
- `porta_porto.glb`, `scala_porta.glb`, `rimessa_barche.glb`, `case_terrazza.glb`: gli altri edifici, ognuno dallo script con lo
  stesso nome in `tools/blender/narrows_porto/`. Dopo una modifica a `pianta.py`: `esporta.py`, poi i cinque script.
  Anteprima in 30 secondi senza Godot: `anteprima.py`.
- `pontile.glb`, `cancello.glb`, `panca.glb`: pontile della spiaggia, cancello dello scivolo (chiuso e aperto) e panca con vista, da
  `zone/pontile_cancello_panca.py CARTELLA [pontile] [cancello] [panca]`, nelle misure della pianta delle zone. Superfici nuove: le
  anteprime si fanno in Godot, `anteprima.py` non le conosce.
- `lanterne.glb`: le cinque lanterne, da `lanterne.py`, che stampa anche i punti delle fiamme da mettere nella scena.
- `cengia.glb`: da `zone/cengia.py`, che scrive anche le piante `src/levels/narrows_porto/zone/ledge_plants.tres`. `rupe.tres` è la roccia della riva, con le stesse texture.
- `scale_alte.glb` e `protezioni.glb`: da `zone/scale_alte.py` e `zone/protezioni.py`, che scrive anche le piante `src/levels/narrows_porto/zone/fence_plants.tres`.
- `orti.glb` e `orti_terra.glb`: da `python zone/orti.py assets/art/environments/narrows_porto src/levels/narrows_porto/zone`, che scrive anche
  `orti_plants.tres` e `orti_erba.tres` e stampa le distanze di `far_from`. Si rilancia se cambia `zone_grigio.json`, `riva_porto.glb` o `ortaggi.glb`.
- `riempimenti.glb`: malta e sassi che chiudono i vuoti degli altri modelli, da `zone/riempimenti.py CARTELLA` (7 secondi). Legge `orti.glb` e le misure degli
  altri script: si rilancia dopo di loro.
- `corderia.glb`, `corderia_terra.glb`, `vedetta.glb`, `vedetta_terra.glb`: da `zone/corderia.py` e `zone/vedetta.py`, stessi argomenti degli orti; scrivono anche
  `corderia_erba.tres` e `vedetta_erba.tres` e stampano `far_from`. Si rilanciano se cambia `zone_grigio.json` o `riva_porto.glb`.
- `ponte.glb`, `veleria.glb`: da `python3 zone/ponte.py USCITA.glb` e `python3 zone/veleria.py USCITA.glb`, che stampano `far_from`. I materiali si
  cambiano nella prima riga di costanti di ogni script.
- `locanda_fuori.glb`: la locanda da fuori con pergola, tavoli e botti, da `zone/locanda_fuori.py assets/art/environments/narrows_porto`, che stampa anche `far_from`.
  `intonaco_locanda`, `trave_locanda`, `trave_pergola`, `ceppo_vite`, `ardesia_locanda`: varianti di `intonaco_rosa`, `trave_vecchia`, `trave_al_sole`, `corteccia_vite`, `ardesia_licheni`, stesse immagini. `vetro_soffiato`: i vetri, senza immagini.
  `foglia_vite_*.webp`: le foglie della pergola, da `zone/foglia_vite.py`. La scena è `src/levels/narrows_porto/zone/locanda_fuori.tscn`.
- `raccordi.glb`: i pezzi che uniscono prati, rupi e muri. Prima `godot --headless --path . res://tools/godot/harbour_surfaces.tscn -- CARTELLA`, poi
  `python3 tools/blender/narrows_porto/zone/raccordi.py CARTELLA` (20 secondi, senza Blender). Si rilancia se cambia uno dei terreni vicini.
  Dopo di lui, nell'ordine: `zone/fossi.py` (fossi accanto alla strada della cava), di nuovo `harbour_surfaces.tscn`, `zone/passaggi.py` (terra che sfuma sui confini), `zone/cuori.py` (pietra dentro i muretti), `zone/fondazioni.py` (conci e roccia sotto i parapetti) e `zone/ciuffi_bordi.py` (ciuffi e sassi, senza cartella).
  `cantina_rupe.glb`: dopo `cantina_rupe.py` si rilancia `zone/spiana_lama.py`.
- `forca.glb`: la forca piantata nel mucchio d'alghe degli orti, da `zone/forca.py CARTELLA` (1.050 triangoli, 132 da lontano).
- `gru_ruota.glb`, `torre_luce.glb`: da `gru_ruota.py` e `torre.py`, con dentro anche le versioni lontane (`Lontano_*`). I pezzi
  della gru nascono attorno al loro perno; se cambia un perno, `gru_ruota.py --perni` dà i numeri per il nodo `Gru`.
- `riva_scivolo.glb`: scala sull'acqua, scivolo, spalle e parapetti, da `riva.py`, che stampa anche le distanze di `far_from`.
- `ardesia_lontana_*`: le ardesie viste da lontano, cotte da `tetto_lontano.py`; si rifanno se cambia `ardesia`.
- `*.tres`: i materiali. Le superfici del modello portano il loro nome; il colore dei vertici tinge ogni pietra e ogni asse.
- **Superfici nuove (1/1/2027):** 29 materiali con licheni, muschio, vernice che cade, marea e denti di cane decisi dal posto: [indice con immagini e MB](superfici/README.md).
  Si rifanno con gli script in `tools/blender/narrows_porto/superfici/`; un materiale nuovo che riusa le stesse immagini è una voce in `materiali.py`.
- `*_colore`, `*_normali`, `*_orm`: fatte con `tools/blender/narrows_porto/materiali_veri.py`, compresse BC7 con mipmap.

| Materiale | Ripetizione | Scansioni di partenza (Poly Haven, CC0) | Memoria video |
|---|---|---|---|
| pietra | 1,5 m, 4K | [rock_08](https://polyhaven.com/a/rock_08) | 50 MB |
| intonaco (con altezza, 2K) | 4 m, 4K | [red_plaster_weathered](https://polyhaven.com/a/red_plaster_weathered), rock_08 | 55 MB |
| ardesia | 2 m, 4K | rock_08 | 50 MB |
| ardesia_lontana | 4 × 3,48 m, 1K | le ardesie qui sopra | 4 MB |
| legno | 0,7 m, 2K | [rough_wood](https://polyhaven.com/a/rough_wood) | 17 MB |
| lastra (selciato e cordolo) | 2 m, 4K | [rock_face_03](https://polyhaven.com/a/rock_face_03), con `materiali_esterni.py` | 48 MB |
| giunta (fughe del selciato) | 0,8 m, 1K | [gravelly_sand](https://polyhaven.com/a/gravelly_sand), con `materiali_esterni.py` | 3 MB |
| assito (assi del pontile) | 1,6 m, 4K | [wood_planks_grey](https://polyhaven.com/a/wood_planks_grey), con `materiali_esterni.py` | 48 MB |
| pietra_licheni | 1,5 m, 4K (orm 2K) | rock_08, [mossy_rock](https://polyhaven.com/a/mossy_rock), con `zone/materiali_orti.py` | 48 MB |
| terra_orto | 4K (orm 2K) | [farm_soil](https://polyhaven.com/a/farm_soil), [brown_mud_02](https://polyhaven.com/a/brown_mud_02), con `zone/materiali_orti.py` | 48 MB |
| quercia_argento | 4K (orm 2K) | fatta da `zone/materiali_orti.py` | 48 MB |
| stoccafisso (si muove al vento) | un foglio, 1K | nessuna, fatto da `zone/materiali_orti.py` | 4 MB |
| scisto | 1,6 m, 4K (orm 2K) | [tiger_rock](https://polyhaven.com/a/tiger_rock), con `zone/materiali_corderia.py` | 48 MB |
| arenaria | 1,7 m, 4K (orm 2K) | [rock_2](https://polyhaven.com/a/rock_2), con `zone/materiali_corderia.py` | 48 MB |
| legno_barca | 0,8 m, 2K | [wood_peeling_paint_weathered](https://polyhaven.com/a/wood_peeling_paint_weathered), con `zone/materiali_corderia.py` | 16 MB |
| fasciame_*, stiva_legno, trave_relitto, legno_nave, cabina_*, ferro_nave (relitto) | 1 m (ferro 0,5) | nessuna texture sua: vedi [superfici](superfici/README.md) | 0 MB |
| tela_sacco | 0,8 m, 2K | [rough_linen](https://polyhaven.com/a/rough_linen), con `zone/materiali_corderia.py` | 16 MB |
| corno_bue | un corno, 1K | nessuna, fatto da `zone/materiali_corderia.py` | 4 MB |
| corda (cime, rete, vimini) | 0,12 m, 512 | nessuna, fatta dallo script | 0,7 MB |
| vimini (ceste da lontano) | 8 stecche per 8 file, 256 | nessuna, fatta dallo script | 0,2 MB |

Nessun credito e nessuna immagine generata.
