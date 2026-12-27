<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# Il suolo in rilievo sulla terra vera delle Pianure

**Domanda:** l'anello di `../../suolo` regge sul terreno del gioco, con i suoi colori e la sua luce?
**Stato:** sì sul piano (strade, piazze); niente cambia sui pendii. Mancano i millisecondi su GPU vera.
Tavola: `tavole/gioco-suolo.jpg` (oggi, strati nuovi piatti, in rilievo).
## Come funziona
- `terrain_relief.gd`: `apply(terrain, hero, layers)`, `follow(punto)`, `remove()`. Copia il codice **finale** dello shader del
  terreno, gli toglie `vertex()` e ci innesta i pezzi di `relief_ground.gdshaderinc`; copia anche tutti gli uniform (mappe comprese).
  Se una riga cercata non c'è più, avvisa e non fa nulla.
- **Anello**: 6 griglie, passo da 1,56 a 50 cm, raggio 32 m, segue il protagonista. Il terreno liscio sotto l'anello sparisce (vertici NaN);
  nel passaggio delle ombre resta, 40 cm più basso. Rilievo pieno fino a 20 m, zero a 30 m e dove la normale scende sotto 0,85.
- **Altezza** (`material_relief`): legge `_height_maps` e `_control_maps`, autoshader, scala e angolo dipinti, rotazione anti-ripetizione,
  e fonde con la stessa potenza `(peso + quota + altezza)^40` del pixel. Scarta le quote sotto il 6%.
- **Solchi e buche**: le funzioni che `STORYBOOK_PAINT` disegna diventano metri veri (12 cm i solchi, 35% le buche).
- **Marcia** nel pixel solo dove una texture ha oltre il 60-95% della miscela, fino a 9-14 m. Sposta le UV, non i colori della zona.
- **Luce**: ombra d'orizzonte `min(ATTENUATION, V)`, cielo delle cavità dentro ALBEDO, più `relief_shape`: col sole alto i tre toni
  sono piatti, quindi la pendenza del rilievo **rispetto al suolo liscio** schiarisce o scurisce il tono (0,62-1,22). La media resta quella di oggi.
- La texture di dettaglio (scaglie dipinte) scende da 0,55 a 0,2 nell'anello, con la luminosità compensata: copriva le forme vere.
## Materiali (`prepara.py`): la libreria qui non bastava
| strato | che cosa si usa | perché |
|---|---|---|
| dirt | **scolpito qui**: terra, crepe di oggi, sassi a faccette (3,2 m, 8,9 cm) | `dirt_path` ha due solchi su tutta la piastrella: ruotati attraversano la strada; puntini in fila, foglie piatte |
| hp_paving | **colori di oggi, altezza vera ricavata** (giunti per colore, watershed, 2,2 m, 5,7 cm) | `mossy_flagstones`: lastre da 80 cm, troppo grandi e granulose |
| straw | colori di oggi, gobbe morbide (4,5 m, 4 cm) | `straw_grass` dall'alto è a stelle, si vede ai bordi |
| gravel | colori di oggi, altezza dal chiaro/scuro (5 m, 5,2 cm): sassi chiari su vuoti scuri | `gravel_scree`: massi a fiore, scuri |
| furrows | `ploughed_furrows`, l'unico della libreria | coperto da `PloughedField`: **non giudicato** |

`dirt_library`, `hp_paving_library`, `straw_library`, `gravel_library` rifanno le prove scartate. Altezze capovolte: `dirt_path`, `mossy_flagstones`.
Colore medio degli strati uguale a oggi; nei fotogrammi la media del suolo cambia al massimo di 8 punti su 255.
## Uso
    python3 comune/prepara_materiali.py /mnt/project-files/materiali-libreria ploughed_furrows
    python3 gioco/suolo/prepara.py [strato...]        # serve scikit-image
Sul banco: `prova.gd`, `shots(host, viste, ["oggi", "piatto", "rilievo", "creta"], prefisso, {"gain": 1.0, ...})`.
Manopole (`settings`, senza `relief_`): `gain`, `rut`, `swell`, `form`, `floor`, `least`, `steps`, `march`, `fade`.
## Misure (1280x720, Vulkan software)
- Triangoli dell'anello: **155.648**, meno quelli del terreno che toglie (circa 8.000).
- Letture per vertice: 4 altezze, 4 controlli, 1-8 altezze di materiale (di solito 1-2), 1 mappa strade.
- Letture in più per pixel: 8 + 1-8 per la miscela, fino a 14 di marcia (al massimo, entro 14 m), 2 di orizzonte. **Calcolate dal codice.**
- Memoria video aggiunta: 7 MB (altezze, 1024 a 8 bit) + 56 MB (due orizzonti). Con orizzonti a 512: 21 MB in tutto. Calcolata.
  Gli strati colore sono a 2048 invece di 4096: 53 MB invece di 213, ma da 2,2-5 m per piastrella invece di 1,8-7,1.
- Buchi: foglio magenta sotto l'anello, 4 viste (alto, basso, bordo): 0 pixel.
- Anello mosso di 25 cm a camera ferma: cambia lo 0,39% dei pixel, contro lo 0,28% del solo vento.
## Limiti
- **Nessun millisecondo.** Il rischio è il pixel: `material_relief` rifà la miscela che il plugin poi rifà ancora.
- `vicino_corso` è un pendio: resta come oggi. Lì il lavoro è della geometria delle rive.
- Oggetti, erba e fisica stanno sul suolo liscio. Terra: -2/+3 cm tipici, sassi fino a +7, solchi fino a -12.
  Le lastre sparse sulla strada affondano un po' (sembrano incassate); nei solchi i sassolini possono restare sospesi di qualche centimetro.
- I piedi di Wren non sono stati provati: nei solchi galleggerebbero. Serve la stessa altezza su CPU per i piedi.
- Il rilievo non proietta ombra sugli oggetti; un pendio dentro l'anello fa ombra dalla sua copia abbassata.
- Tra due rotazioni della stessa texture i lastroni si compenetrano; l'orizzonte segue solo la texture dominante.
- L'anello deve stare dentro il primo livello del terreno: protagonista a meno di 16 m dalla camera.
- I campi arati hanno già la loro mesh (`PloughedField`): l'incrocio con `furrows` in rilievo non è provato.
## Passi per `src/`
1. Strati nuovi come asset importati (4096, VRAM compressa); altezze e orizzonti come Texture2DArray senza sRGB.
2. `TerrainRelief.apply` dopo `paint_storybook`; `sync()` se cambiano regioni o colori. Spento sotto una soglia di qualità.
3. Un solo passaggio per pixel: far uscire dalla `accumulate_material` la texture dominante invece di ricalcolarla.
4. Funzione CPU per i piedi e per appoggiare gli oggetti sparsi. Misurare in QHD sulla GTX 1660 Super: spento, mesh, mesh + marcia.
