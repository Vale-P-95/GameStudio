<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# oltre-4k: dettaglio calcolato quando la pagina serve

**Ipotesi:** si può vedere da 30 cm un dettaglio 2, 4 o 8 volte più fine di quello su disco, calcolandolo una volta sola sulla scheda per ogni pagina da 128 texel, senza cambiare colore né forma della texture di base.
**Stato:** concluso sul cloud. Funziona su lavapipe (Vulkan sul processore); **i tempi sulla GTX 1660 Super non sono misurati**.

![confronto](confronto.jpg)
Pietra, corteccia, stoffa. Sinistra: base di oggi. Destra: base + pagine calcolate. Stessa camera a 30 cm, sole a 17° sulla superficie; l'inquadratura è il centro 960x540 di uno schermo QHD, pixel per pixel.

## Avvio
```bash
python3 -I -B prep_sources.py /home/user/GameStudio     # campioni ed esempi in /tmp/oltre4k
G=/home/user/GameStudio/tools/godot/model_lab/godot_forward.sh
SCREEN=960x540 bash $G --path . --headless --import      # solo la prima volta
SCREEN=960x540 bash $G --path . res://test.tscn          # prove, circa 1 min, esce con 1 se falliscono
python3 -I -B light.py                                   # dopo test: la luce fra un livello e l'altro
SCREEN=960x540 bash $G --path . res://demo.tscn -- --mat=bark --out=/tmp/x.jpg   # un materiale, circa 1 min
```
Senza argomenti la demo rifà `confronto.jpg` (circa 3 minuti). Altri: `--amount=0.5`, `--free-relief`.

## Uso
`PageSynth.fill_page(source, level, page_x, page_y, target, at, mip)`: `level` -1 = 2x, -2 = 4x, -3 = 8x; scrive i blocchi già compressi nella memoria a pagine, nel punto `at`. Nessuna lettura verso il processore. `PageSynth.new(rd, ex, lut, border)`: `border` aggiunge la cornice per il filtro.
Escono tre mappe: colore (BC7), normale (BC5), rugosità e apertura (BC5; 0,8 = neutro, meno = fondo di una cavità). Una pagina senza cornice pesa 48 KB.

## La matematica, in ordine
1. **Direzione.** Tensore di struttura della base, `J = Σ w ∇L ∇Lᵀ`: l'autovettore debole è la fibra. Si interpola come angolo doppio, così 0° e 180° coincidono. L'energia di `J` dice dove la pittura è calma: lì anche il rilievo cala.
2. **Esempio.** Il dettaglio viene dalle texture del gioco, rimpicciolite: pietra e grana del sughero dal rilievo di un blocco di pietra, con altezza ricavata dalla normal map per minimi quadrati in Fourier (Frankot-Chellappa) e senza direzione preferita.
3. **Fusione che conserva l'istogramma** (Heitz-Neyret). L'esempio diventa gaussiano, tre pezze esagonali spostate e ruotate si sommano dividendo per `|w|`, poi l'istogramma inverso riporta i valori veri. Niente ripetizione e niente grigio medio.
4. **Corteccia.** Tre cose sommate in altezza: poche fessure sparse (al massimo una per cella di 18 mm), ognuna con lunghezza, larghezza e profondità proprie, che si piegano con la fibra e si interrompono; scaglie di sughero a celle allungate, ciascuna con altezza e inclinazione sue; grana fine. Il bordo delle fessure scende dolce e diventa ripido solo in fondo. Il colore quasi non si scurisce nei solchi (0,2 invece di 0,9): la profondità viene dalla luce.
5. **Stoffa.** Tela calcolata filo per filo (passo 1,8 mm): sezione tonda, sopra e sotto, torsione, ogni filo un po' diverso. È una formula, non un esempio.
6. **Altezza in mm → tutto il resto.** Normale = gradiente; apertura = orizzonte in 8 direzioni; rugosità e tono seguono l'apertura.
7. **Vincolo di media.** Per ogni texel di base la media dei texel fini torna alla base: correzione morbida (Jacobi su spline Catmull-Rom), poi residuo esatto. Vale per colore lineare, rugosità, pendenze e apertura.
8. **Ruvidità.** Le pendenze che un livello non può mostrare diventano ruvidità: `alpha² + var x + var y`, `alpha = ruvidità²` (LEAN). Vale per 4x, 2x e per la base coi suoi mip (`wide_roughness`, una volta sola all'importazione).
9. **Compressione.** BC7 modi 6 e 1, BC5, estremi ai minimi quadrati; blocchi in `R32G32B32A32_UINT`, poi `texture_copy`.

Tutto dipende solo dalla posizione nella texture, mai dalla pagina: perciò i bordi coincidono.

## Misure (`test.tscn`, tutte superate)
**Compressione**, decodificata da Godot; PSNR in dB contro `Image.compress`. Nessun blocco in modi non previsti.

| Immagine | BC7 nostro | BC7 Godot | BC5 nostro | BC5 Godot |
|---|---|---|---|---|
| Pagina pietra | 53,4 | 49,0 | 44,9 | 44,2 |
| Pagina corteccia | 55,2 | 50,9 | 43,9 | 43,2 |
| Pagina stoffa | 47,7 | 45,9 | 40,8 | 39,9 |
| Base corteccia | 52,3 | 49,3 | 60,9 | 61,8 |
| Caso difficile (bordi, rumore) | 23,0 | 22,1 | 36,3 | 35,3 |

**Media della pagina fine contro la base** (caso peggiore dei tre materiali, in 255-esimi):

| | Colore max, calcolato | Colore max, dopo BC | Rugosità max, dopo BC | Normale, scarto medio dopo BC |
|---|---|---|---|---|
| 2x | 0,8 | 5,1 (stoffa; rms 0,86) | allargata apposta | 0,40° |
| 4x | 0,5 | 1,4 | allargata apposta | 0,25° |
| 8x | 0,4 | 0,7 | 0,5 | 0,22° |

- **Colore illuminato**, media di tutto il fotogramma prima e dopo, sulla tavola: pietra -2, corteccia -3, stoffa -5 su 255. La prima versione diceva 1/255: rifatta la misura, il numero giusto è questo. Il passaggio in movimento non è stato filmato.
- **Riflessi fra i livelli** (`light.py`: formule di Godot sulle pagine vere, tre direzioni, scarto contro l'8x). Prima = stessa ruvidità a ogni livello; dopo = allargata.

| Base contro 8x | Pietra, prima → dopo | Corteccia | Stoffa |
|---|---|---|---|
| Ruvidità 0,3, a specchio | +17 → -11% | **+152 → -6%** | +102 → +12% |
| 0,3, a 30° dallo specchio | +11 → -16% | -54 → -23% | -57 → -25% |
| 0,3, sole a 17° | -26 → -26% | -74 → -31% | -62 → -21% |
| 0,6, a specchio | +14 → -1% | +28 → +2% | +17 → +4% |
| 0,6, sole a 17° | -1 → -10% | -13 → -18% | -9 → -11% |
| 0,9, tutte e tre | al massimo 2 → 4% | 3 → 5% | 2 → 2% |

  Luce diffusa: al massimo 2% in ogni caso. Fra un livello e il successivo i salti sono più piccoli: 8x→4x al massimo 14% a 0,3, 5% a 0,6. Resta uno scarto col sole radente: lì contano i solchi in ombra, che una ruvidità non può rendere. A 0,6 radente e a 0,9 la correzione peggiora di poco; le tre superfici di prova hanno ruvidità alta.
- **Larghezza del riflesso** nelle pagine calcolate, per texel di base, espressa come ruvidità: scarto medio fino a 0,010 fra i livelli; senza correzione 0,11-0,16 a ruvidità 0,3.
- **Bordi:** 0/255 di differenza sugli 8 texel comuni a due pagine vicine, prima della compressione. **Determinismo:** stessa pagina calcolata due volte, byte identici.
- **Lavoro per pagina:** 15 passaggi; 0,40 milioni di invocazioni a 8x, 1,13 a 2x. La corteccia è la più cara: qui circa 2 volte la pietra, 3 la stoffa. Memoria di lavoro fissa: meno di 16 MB (calcolata).

## Giudizio sulle immagini
- **Stoffa:** la più riuscita. Si leggono fili, incroci e torsione. I puntini chiari della pittura restano e colorano alcuni fili; la cucitura rimane una striscia, non una vera cucitura in rilievo.
- **Pietra:** da macchia sfocata a pietra porosa con grana e crepe. I pori sono un po' troppo simili fra loro nelle zone fitte.
- **Corteccia:** rifatta in 4 giri. Prima erano righe scure fitte e tutte uguali. Ora si leggono placche ruvide con poche fessure irregolari, chiare da un lato e in ombra dall'altro. Restano due difetti: col sole a 17° la parete in ombra delle fessure più ripide è ancora molto scura, e la grana è un po' uniforme, più sughero che cedro. Da far giudicare a Valerio.

## Limiti
- È dettaglio **inventato** in modo coerente, non recuperato. Le forme più larghe di circa 2 texel di base restano quelle su disco: il vincolo di media le toglie dal rilievo. `--free-relief` le lascia, ma allora la luce salta al cambio di livello.
- Il rilievo sta nella normale e nell'apertura: niente ombre proiettate dai solchi, né spostamento o profilo.
- Scala ipotizzata: 1,667 mm per texel. Nel gioco va presa dalla densità UV vera di ogni modello, altrimenti fili e pori cambiano misura.
- La trama segue gli assi delle UV: dove due isole UV ruotate si toccano, i fili non combaciano. Vale anche per pietra e corteccia sulle cuciture.
- La stoffa vuole una maschera; qui viene dal colore blu, nel gioco va preparata.
- Provati tre ritagli da 256x256, non modelli interi, e non ancora collegato a `pagine/`.
- `Texture2DRD` in sRGB va letta con `source_color` nello shader, altrimenti i colori escono slavati.

**Prossimo passo:** misurare sulla 1660 Super i millisecondi per pagina e decidere quante pagine per fotogramma.
