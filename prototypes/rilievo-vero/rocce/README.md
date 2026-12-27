# Pietre ritagliate: muri, fontana e massi che esistono già

PROTOTYPE - NOT FOR PRODUCTION. Stato: concluso su Vulkan software. **Nessun millisecondo misurato sulla 1660 Super.** Provato nelle Pianure vere scambiando le mesh in corsa: materiali, atlante e contorno restano quelli di oggi.

**Domanda.** Come dare rilievo vero alle pietre già modellate delle Pianure, senza cambiarne l'ingombro?
**Esito.** Muri e fontana: **sì**, con un ritaglio pietra per pietra, senza texture né shader nuovi. Massi isolati: **non ancora**, manca un materiale. Tavola: `tavola.jpg`.

## Che cosa c'è oggi
| Oggetto | Mesh | Materiale | Difetto |
|---|---|---|---|
| muretto e massi tondi davanti alla fontana | `threshing_floor`, 383 pietre staccate | `kit_surface`, atlante `hollow_plains_kit` | fianchi stirati, massi lisci |
| fontana, muri a secco, mura del borgo | `dry_fountain`, `drystone_*`, `borgo_town_wall` | `kit_surface`, atlante `hollow_plains_house` | cuscini gonfi, righe, disegni spezzati |
| masso isolato (307) | `rock_field_a` | `storybook_stone`, solo rumore, senza texture | macchie sfocate |
| affioramenti e pareti | `boulder_a/b/c`, `cliff_a..d` | `storybook_stone`, `storybook_cliff` | hanno già strati e fratture: non toccati |

## Che cosa fa `spacca.py`
1. Separa le pietre. Ognuna diventa un blocco di 6-12 tagli piani, al livello medio della vecchia faccia: la cupola sparisce. Spigolo rotto di circa 1 cm, 2-4 schegge.
2. Altezza di `hollow_sandstone` letta sui tre assi: 2,4 cm, quasi tutta sul bordo. Il centro resta piatto.
3. Riduce i triangoli. Normali pesate sull'area: facce piatte e contorno a inchiostro chiuso.
4. **Proiezione sui tre assi cotta nelle UV**, dentro la casella dell'atlante che la pietra aveva già. Niente righe, nessun costo nello shader; restano validi tinta, pioggia, brina e atlanti delle altre terre.
5. Colore dei vertici: fughe marroni per occlusione, spigoli più chiari.
6. Se fra le pietre più magre si vede il cielo, aggiunge un foglio di terra al centro del muro. Vasche e colonne tornite restano com'erano.

**Scoperta utile:** a 12 300 triangoli il muretto a secco non è più bello che a 4 400. Contano i tagli e le UV, non la densità: niente suddivisione fitta.

## Uso
```
pip install fast-simplification numba scipy pillow
python3 rocce/spacca.py <pezzo.glb> uscita/rocce/glb --map <hollow_sandstone_albedo_height.webp> [--boulder] [--density 140 45]
python3 rocce/misura.py uscita/rocce/glb /home/user/GameStudio
SCREEN=1280x720 ./esegui.sh res://rocce/prova.tscn -- views=secco_vicino tones=0     # argomenti in testa a prova.gd
python3 rocce/tavola.py
```
Mappa: ramo `claude/project-thread-g6kbkv`, `assets/art/environments/library3d/`. `prova.gd` usa anche `hollow_pale_path` per il suolo, in `/home/user/rocce_lav/lib/`.

## Misure
Triangoli erba compresa. Il terzo livello resta quello di oggi. "Rientro": distanza dalla vecchia pelle alla nuova, 50° / 99° percentile.

| Pezzo (quanti nelle Pianure) | vicino: prima -> dopo | medio: prima -> dopo | rientro mm | cottura |
|---|---|---|---|---|
| `drystone_b` (118) | 3 296 -> 4 014 | 1 186 -> 1 288 | 8 / 38 | 2 s |
| `drystone_a` (108) | 3 746 -> 4 389 | 1 348 -> 1 390 | 8 / 33 | 2 s |
| `wall_low_straight` (100) | 3 892 -> 5 033 | 1 544 -> 1 630 | 8 / 25 | 2 s |
| `field_rocks` (89) | 1 040 -> 686 | 378 -> 177 | 14 / 71 | 1 s |
| `boundary_stone` (52) | 768 -> 432 | 282 -> 112 | 11 / 51 | 1 s |
| `drystone_broken` (41) | 2 446 -> 3 011 | 880 -> 960 | 8 / 40 | 2 s |
| `cistern_wall` (36) | 23 842 -> 8 999 | 6 216 -> 2 916 | 10 / **172** | 10 s |
| `borgo_town_wall` (32) | 13 125 -> 10 277 | 6 708 -> 3 337 | 9 / 78 | 8 s |
| `wall_retain_250_b` (23) | 8 018 -> 11 164 | 1 559 -> **3 347** | 8 / 45 | 3 s |
| `curb_blocks` (15) | 6 168 -> 2 332 | 1 628 -> 1 170 | 7 / 43 | 1 s |
| `threshing_floor` (2) | 17 475 -> 29 061 | 7 838 -> 8 774 | 8 / 36 | 16 s |
| `dry_fountain` (1) | 42 090 -> 19 068 | 12 912 -> 6 264 | 8 / 36 | 14 s |
| masso `rock_field_a` (307) | 5 120 -> 4 528 | non confrontato | 10 / 162 | 2 s |

- **Ingombro:** la scatola del pezzo cresce al massimo di 4 mm. Verso l'interno: punti isolati fino a 11 cm su muretti e fontana, 15 sulle mura, 23 sulla cisterna. File di collisione non toccati.
- **Scena** (questi 12 pezzi, tutto attorno, livelli di distanza di oggi, senza contorno né ombre; è un conto sui dati, non una misura del motore): alla fontana 640 000 -> 662 000 triangoli; posto mediano 474 000 -> 454 000; posto peggiore 1 274 000 -> 656 000.
- **Memoria video** (stima, formato compresso di Godot): livello vicino dei 12 pezzi 4,2 -> 3,2 MB. Texture: 0 MB in più.
- **Cottura:** 13 pezzi in 26 s con 3 processi.

## Nel gioco
Cotti 38 pezzi in 4 minuti. **Sì**: `borgo_town_wall*`, `borgo_wall_pillar`, `drystone_*`, `dry_fountain`, `dry_well`, `waymark_cairn`, massi del ciglio. **No**: `wall_retain_*`, che si appiattiscono. `wall_low_*`: poca differenza e macchie di muschio. [Tavola](../../../production/qa/evidence/rilievo-suolo/muri-prima-e-dopo.jpg).

**Già nel gioco** (25/12/2026): `borgo_town_wall`, `borgo_town_wall_b`, `borgo_wall_pillar`, `drystone_a/b/broken/end`, `dry_fountain`, livelli vicino e medio; il livello lontano e le collisioni sono quelli di prima ([immagini](../../../production/qa/evidence/rilievo-suolo/muri-nel-gioco.jpg)). Memoria video delle mesh da 5,4 a 3,7 MB, texture invariate. Per tornare indietro basta rimettere i GLB dal commit precedente. Lo strumento va sempre lanciato sugli originali: ripassare un pezzo già ritagliato lo consuma.

## Limiti
- A 5 m il guadagno è discreto sui muretti e quasi nullo sulla fontana. Si vede bene sotto i 3 m e sulle mura.
- Con la luce a tre toni le facce al sole si appiattiscono: metà dell'effetto viene dalle UV pulite. Oggi nel gioco `kit_surface` usa la luce del motore, non i tre toni (ultima coppia di muretti nella tavola).
- L'atlante ha pieghe dipinte: su qualche pietra resta una riga chiara o scura. Sui massi grandi circa 300 pixel per metro: muschio sgranato.
- Schegge timide e pochi sottosquadri: ogni pietra è una forma vista dal suo centro.
- Masso: contorno migliore, ma il materiale a macchie lo rovina e di profilo ricorda una noce.
- Cisterna: rientro eccessivo in alcuni punti, da limitare. Cambio di livello in movimento non provato.
- Memoria e triangoli non dicono il tempo: pesano anche contorno e cascate d'ombra.

## Passi per `src/`
1. Riscrivere lo strumento in `tools/`, con la mappa importata e un controllo su scatola, buchi e triangoli.
2. Cuocere sopra i GLB esistenti (`<nome>.glb`, `_LOD1`), partendo sempre dagli originali. Nome del materiale, UV e colori sono gli stessi: `KitLibrary` non dovrebbe richiedere modifiche. **Da provare**: importazione vera, atlante, contorno.
3. Ordine: `borgo_town_wall*`, `drystone_*`, `wall_low_*`, `threshing_floor`; poi `dry_fountain` e muri di sostegno. Cisterna dopo la correzione.
4. Massi: prima un materiale vero di arenaria al posto del rumore, poi il ritaglio.
5. Coppia prima/dopo nella vista `fontana` e tempi sulla 1660 Super in QHD.
