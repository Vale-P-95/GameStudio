# Neve e ghiaccio (prototipo)

**PROTOTIPO, non va in produzione.** Stato: concluso, spento nel gioco. Confronto: `shots/confronto.jpg` (sinistra oggi, destra nuovo).

## Problema

Il ghiaccio di oggi (`floe_ice.gdshader`) ha una emissione fissa: brilla anche a luce zero, e una parete sottile è uguale a una spessa. La neve in controluce ha le creste piatte, e una buca è azzurra quanto un'ombra qualsiasi.

Ipotesi: se la luce del sole attraversa davvero la materia, colore e volume vengono da soli, senza aloni scelti a mano.

## Come funziona

- **Un solo dato di partenza**: quanto assorbe il ghiaccio puro nel rosso, verde e blu (0,135 / 0,0636 / 0,0204 al metro) e quanto lo diffondono grani e bolle. Il colore della neve del gioco sta già su quella curva, con uno scarto di 0,009.
- **Luce che passa**: `T = (1-R²)E / (1-R²E²)`, con `E = exp(-K·d)`. `R` è il colore del corpo senza fondo, `K = sqrt(3γ(γ+s))`, `d` i metri attraversati.
- **Metri attraversati**: per i modelli sono cotti sui vertici, 4 byte, `d(sole) = c0 + c·sole` (`path_bake.gd`). Per il terreno si marcia nel campo di altezze, 8 passi verso il sole.
- **Ombra**: si chiede alla mappa delle ombre nel punto dove il raggio esce dalla materia (`LIGHT_VERTEX`). La duna non spegne la propria luce, una parete davanti al sole sì.
- **Buche e impronte**: `F / (1 - a(1-F))`, la somma di tutti i rimbalzi: più è fonda, più è blu.
- **Vene del ghiaccio**: due piani a 5 e 30 cm, con la rifrazione dell'occhio. Prendono la luce che arriva a quella profondità: chiare dal lato del sole, scure in controluce.
- **Sole basso e scintillii**: lobo in avanti a energia conservata; scintillii fissi nel mondo, solo al sole ed entro 14 m, con interruttore `glints`.

**Le distanze sono compresse, non sono reali.** Un metro di ghiaccio vale 18 (`metre_scale`) e la neve diffonde circa 20 volte meno di quella fresca (`turn_back` 12). A scala vera il blu si vedrebbe solo in blocchi di molti metri.

## Provare

```
./prepara.sh [cartella del gioco con i file LFS]
godot --path . --import --headless
godot --path . res://demo.tscn -- shots=parete_mattina,neve_controluce looks=prima,dopo,economico
godot --headless --path . -s res://prove.gd     # esce con 1 se una prova fallisce
```

Le immagini vanno in `tmp_assets/shots/`. La prima volta cuoce i campi (circa 2 minuti); `bake` li rifà. Le prove sui modelli si saltano se la demo non è mai partita.

## Misure

| Prova | Esito |
|---|---|
| Luce attraverso uno strato, formula contro cammino casuale | 0,51/0,52 · 0,41/0,42 · 0,10/0,11 · 0,10/0,11 |
| Energia passata + riflessa dallo strato | mai sopra 1 |
| Errore sulla luce passata, campo contro 1 byte di spessore | parete 0,16 / 0,26 · cristalli 0,18 / 0,31 · arco 0,14 / 0,24 |
| Neve, 8 passi contro 900 | errore 0,029 |
| Arco a luce zero, pixel più chiaro | oggi 150, nuovo 0 |
| Mezzogiorno, luminosità media lineare rispetto a oggi | neve 0,995 · cristalli 0,98 · parete 0,95 · arco 0,93 |

Costo, contato e non misurato su GPU:

| | Letture di texture | Calcoli in più | Memoria |
|---|---|---|---|
| Ghiaccio | come oggi (3 gruppi, da 1 a 3 lati) | circa 120 | 4 byte a vertice |
| Neve a corpo | nessuna per il percorso | circa 90 | 4 byte a vertice |
| Neve a terra | circa 11 in più entro 45 m, 3 oltre | circa 150 | la mappa delle altezze |

## Limiti

- Quattro numeri sono pochi per forme complesse: sull'arco l'errore (0,14) è poco sotto la variazione naturale della luce (0,18). La cottura è giusta nell'insieme, non nel dettaglio.
- Le facce grandi vanno suddivise: i cristalli passano da 273 a circa 4400 triangoli. Va tenuto solo per il livello vicino.
- L'arco a mezzogiorno resta il 7% più scuro di oggi, oltre la regola del 5%.
- Con il sole alto resta una fascia chiara sotto il bordo dell'architrave: lì il ghiaccio è sottile.
- Le ombre del ghiaccio a terra restano piene, senza luce colorata.
- Sulla neve il guadagno è in creste, sporgenze e buche. In piano non cambia quasi nulla, e nel crepuscolo l'ombra violetta del gioco è già così chiara che la buca si legge poco.
- I cappucci di neve sulle rocce migliorano soprattutto perché prendono i toni del terreno, non per la luce che passa. "Prima" lì è un materiale semplificato, senza la grana di `kit_surface`.
- Gli scintillii sono verificati con i numeri (3,4% di variazione massima per fotogramma), non in un video.

## Secondo giro: ghiaccio

Stato: concluso, spento nel gioco. Confronto: `shots/giro2_ghiaccio.jpg` (oggi, primo giro, secondo giro). File: `ghiaccio_2.*`, `demo_2.*`, `cuoci_2.py`, `prove_2.py`, `catalogo_2.json`.

**Ipotesi**: il ghiaccio sembra profondo se dentro ci sono piani veri, ognuno con il suo posto e la sua inclinazione, e non una texture spostata.

- **Piani interni**: il raggio dell'occhio, rifratto, attraversa una griglia di celle da 40 cm (al massimo 3, una oltre 30 m). Ogni cella ha un piano con posto e inclinazione propri. Il piano si accende quando il riflesso del raggio punta al sole, quindi i lampi cambiano mentre ci si muove.
- **Bolle**: una sola maschera, dalla texture, sceglie tra ghiaccio limpido e bianco, e cambia insieme diffusione e assorbimento.
- **Niente lampade dentro la parete**: alla luce che passa si toglie l'85% del raggio che va dritto (`exp(-(a+s)d)`), perché non gira verso l'occhio. Il ghiaccio sottile e limpido non si accende più, quello pieno di bolle sì.
- **Spigoli**: ogni vertice sa quanto è sottile il ghiaccio verso i tre spigoli del suo triangolo; lì passa luce chiara, con una linea larga almeno un pixel.
- **Modelli scalati**: con `v = M⁻¹w`, `d = (s + sqrt(s² + q²|v|²)) / |v|²`.
- **Ombra**: `LIGHT_VERTEX` non serve più. Nella mappa delle ombre del sole il ghiaccio viene spostato sul suo lato lontano; lampade e nebbia non cambiano.

```
./prepara.sh <gioco con i file LFS>
cp <gioco>/assets/art/3d/environments/floe/floe_ice_cave/floe_ice_cave.glb tmp_assets/
godot --path . res://demo_2.tscn -- dump          # scrive le facce
python3 cuoci_2.py demo                          # cuoce i campi (numpy ed embreex, cartella in cima al file)
godot --path . res://demo_2.tscn -- shots=parete_controluce,arco_controluce looks=oggi,giro1,giro2
python3 prove_2.py                               # esce con 1 se una prova fallisce
```

| Misura | Esito |
|---|---|
| Istruzioni vettoriali per pixel, compilato RADV, solo sole | oggi 1866, primo giro 2548, ora 2163 (+297) |
| Istruzioni per vertice | 702 contro 252 |
| Letture | come oggi, nessuna in più |
| Memoria | 8 byte a vertice, 5,1 MB in tutto per 90 pezzi (solo livello vicino) |
| Errore della luce passata | al massimo 0,157 su 90 pezzi, senza suddivisioni extra |
| Mezzogiorno, luminosità rispetto a oggi | arco 0,989 · cristalli 0,973 · ghiaccioli 1,039 · grotta 0,949 · parete 1,050 |
| Buio, pixel più chiaro | 0 |

**Ombra colorata del ghiaccio: no.** La mappa delle ombre sa solo sì o no: bucarla a puntini dà un grigio rumoroso, senza colore. L'unico modo onesto è dividere il sole in due luci, una con il ghiaccio che fa ombra e una tinta senza: costa una seconda mappa intera e un secondo giro di luce. Non provato.

**Limiti**

- **L'arco alle 17,6 perde ancora contro oggi**: ora luccica, ma è più scuro (0,75) e meno turchese. Anche i ghiaccioli in controluce sono più scuri (0,81) e più uniformi. Di notte l'arco vale 0,34 di oggi, sotto una lampada 0,67: oggi quel chiarore è emissione.
- L'errore sotto 0,2 non vuol dire preciso: in 50 pezzi su 90 supera la variazione naturale della luce (grotta 0,086 contro 0,070), cioè lì un valore medio unico sbaglierebbe meno. Il campo dà il volume in generale, non i dettagli, e suddividere di più aiuta poco.
- Il contatore conta il ciclo dei piani una volta sola: da vicino possono girare 3 passi, circa 120-140 istruzioni in più. Nessuna misura su una scheda vera.
- Resta una striscia di luce di pochi centimetri al piede della parete e qualche sfumatura chiara nei punti sottili.
- Scelte di gusto, non misure: assorbimento del verde ridotto di un terzo, `SIDE_LIGHT`, `paint_gain`, la quota di neve che rimanda il sole (0,15).
- I lampi in movimento non sono stati guardati in un video.
