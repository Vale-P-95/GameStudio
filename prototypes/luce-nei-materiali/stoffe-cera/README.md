# Stoffe, carta e cera

PROTOTYPE - NOT FOR PRODUCTION. Spento nel gioco. Stato: secondo giro concluso, in attesa di giudizio. Il primo giro resta sotto per confronto.

Ipotesi da provare: strati, pieghe e bagliori nascono da soli se si calcola quanta materia attraversa la luce. Luce che attraversa davvero panni, vele, tende, lanterne e candele.

## Secondo giro: modelli veri del gioco

Immagini: `shots/giro2_confronto.jpg` e `shots/giro2_dettaglio.jpg` (sinistra oggi, destra nuovo). Codice: `demo2.gd`, `shaders/giro2/`, `tools/bake_sheets.py`.

**Cosa cambia rispetto al primo giro**

- **Energia.** Luce riflessa più luce che passa non supera mai quella che arriva; un solo fattore per i tre canali, quindi la tinta resta. Niente più valori negativi e niente luce avvolgente sui fogli.
- **Tinta meno accesa.** Una piccola quota di luce tocca il colorante una volta sola (`loose_light`): il rosso schiarisce invece di saturarsi.
- **Macchia calda.** Un foglio sottile devia poco parte della luce (`forward_share`): si vede un alone morbido dove sta la fiamma, e si sposta con chi guarda. L'energia è la stessa.
- **Lanterna.** Luce della fiamma con angolo e distanza veri (`cos / d^2`), più i rimbalzi fra le pareti, `cR / (1 - cR)`. Le canne sono ombre di canne tonde: larghe `r * sqrt(1 + t^2)` e spostate di `r * t`, con `t` pendenza della luce, quindi crescono lontano dalla fiamma. Due coni portano fuori la luce da sopra e da sotto.
- **Tenda.** La lampada interna fa ombra; una seconda luce senza ombra porta attorno solo la quota che passa dal telo, `T / (1 - cR)`.
- **Pieghe vere.** `bake_sheets.py` infittisce il telo e lo lascia pendere (gravità, vento, fermo dove tocca il legno): borse e grinze sono geometria.
- **Terra illuminata.** Il suolo al sole rimanda luce sui teli (`ground_colour`).
- **Cera.** Bagliore dalla diffusione in una colonna, corretto su un cammino di fotoni; il piede riceve la luce del tavolo.
- **Copie.** La posizione della lampada è nello spazio del modello e passa da `vertex()`: provata su tre copie di un `MultiMesh`, inclinate e di misure diverse (scena 43). Posti fissi per istanza: 10 la lampada, 11 la candela.

**Avvio**

```sh
tools/bake_all.sh <repository con i file LFS>       # copia e prepara i modelli in tmp_assets/
SCENE=demo2 tools/run.sh /tmp/prova [20,41] [prima|dopo]
python3 -I tools/test_math2.py                      # esito nel codice di uscita
```

**Numeri** (luminanza lineare dei pixel cambiati, nuovo / oggi)

| Scena | Rapporto |
|---|---|
| Bucato: mezzogiorno, radente, ombra piena | 1,04 / 0,96 / 1,01 |
| Tenda della pianura: mezzogiorno, radente, controluce | 0,99 / 1,00 / 2,88 |
| Tenda di Floe: mezzogiorno | 0,95 |
| Vela: mezzogiorno, controluce | 1,01 / 1,88 |
| Stendardi: mezzogiorno, controluce | 1,01 / 3,92 |
| Candela spenta al buio | 1,00 |

Prove: energia massima 1,0000 su 404 colori (0 e 1 compresi); rimbalzi contro fotoni 0,468 e 0,469; ombra della canna contro raggi, errore 0,04 mm; cera contro fotoni, errore tipico 21% (due costanti tarate su quella prova).

**Costo.** Per pixel 2 letture di texture (3 con il rilievo) contro le 5 da vicino di `kit_surface`. Per vertice 8 byte (UV2 in metri); strati e orlo stanno nell'alfa di `COLOR`. Ogni telo diventa una superficie in più, quindi una chiamata di disegno in più. I triangoli crescono: vedi tabella. Una lanterna vicina chiede 3 luci in più, una tenda 1 e l'ombra della lampada.

| Modello | Triangoli oggi | Nuovo |
|---|---|---|
| `floe_small_tent` | 19771 | 29851 |
| `cloth_tent` | 8568 | 23568 |
| `field_wind_wagon_part_sail` | 1448 | 13448 |
| `mountain_banners` | 4658 | 26498 |
| `mountain_lantern_pole` | 6241 | 6241 |

**Modelli da toccare**

| Modello | Cosa serve |
|---|---|
| `cloth_tent`, `floe_small_tent`, `mountain_banners`, `coast_awning` (telo), `cloth_pergola`, `flag_post`, `hold_awning_blue`, `hold_muri_banner`, `marsh_boat_awning`, `floe_banner_post` | superficie propria e UV2 in metri: oggi il telo sta nell'atlante con il legno |
| `mountain_lantern_pole`, `mountain_lantern_garland` | superficie propria per carta e disegni, UV2 lungo il meridiano, centro della lampada |
| `candle_15`, `candle_10` | superficie propria per la cera |
| `field_wind_wagon_part_sail` | ha già `m_canvas`; serve UV2, strati e una maglia più fitta |
| `clothesline_6`, `clothesline_10`, `marsh_laundry`, `coast_alley_laundry`, `coast_far_laundry`, `mountain_blue_awning`, `mountain_flag_pole` | hanno già `M_HP_HouseCloth`; basta l'alfa di `bake_layers.py` |

Provati qui: `cloth_tent`, `floe_small_tent`, `field_wind_wagon_part_sail`, `mountain_banners`, `mountain_lantern_pole`, `clothesline_6`, `candle_15`. Gli altri sono stati visti in anteprima o elencati per materiale, non provati.

**Limiti**

- Le pieghe cambiano la geometria: il confronto su tende e vela unisce luce nuova e modello nuovo.
- La parete e il terreno attorno alla lanterna sono più scuri di oggi (la scena intera scende a 0,55): la carta trattiene luce. Se la strada deve restare chiara va alzata la lampada.
- La toppa della vela è una texture fitta: in controluce il motivo resta vistoso.
- Il verde petrolio degli stendardi vira all'oliva con il sole arancio.
- Con il sole dietro, il punto in cui si leggono le ombre si sposta di 4-6 cm (18 cm su tele e capi doppi) e sbaglia le altre lampade: a 1 m fino al 6% (22%). Senza sole dietro l'errore è zero.
- Una lampada fuori dalla posizione dichiarata non viene riconosciuta e il telo resta spento: posizione e lampada vanno scritte dallo stesso dato.
- `small_folds` sul bucato è una scelta di resa: serve a restare entro il 5% di oggi con luce radente.
- La candela al sole è più chiara di oggi (1,28). "Oggi" usa `kit_surface`, non il materiale degli interni che il gioco applica alle candele.
- Lanterna spenta di giorno: come oggi, il sole non attraversa le due pareti.
- Nessuna misura in millisecondi: qui non c'è una GPU.

# Primo giro

## Problema

Oggi la stoffa contro sole riceve una quota fissa del proprio colore (`BACKLIGHT`): orlo, manica doppia e telo semplice lasciano passare la stessa luce. Tende e lanterne (`kit_surface`) sono muri opachi con un'emissione piatta. La candela non riceve nulla dalla sua fiamma.

## Come funziona

- **Stoffa e carta.** Dal colore dipinto si calcola quanta luce esce dall'altra parte (Kubelka-Munk). Due strati sono un foglio spesso il doppio: orli, cuciture, toppe e capi doppi diventano da soli più scuri **e** più saturi. Nessun colore di alone.
- **Pieghe.** Un raggio obliquo si disperde vicino al lato illuminato e passa di meno: la piega si disegna da sé.
- **Buchi della trama.** `g0^(strati/cos)`: luce diritta, non colorata, visibile solo guardando quasi verso il sole.
- **Ombre di chi sta dietro.** L'ombra si legge qualche centimetro oltre il telo, verso la luce. Così il capo non fa ombra a sé stesso (gli altri suoi strati contano come spessore), mentre palo e persona si vedono.
- **Lampada dentro.** La luce diretta passa dalla parete; in più si somma quella che le pareti si rimandano, che schiarisce anche le sagome in ombra.
- **Candela.** La fiamma illumina la pozza, la luce entra ed esce dal fianco secondo la profondità sotto la pozza (lastra di Burley). Il blu si perde prima, quindi il bagliore scende sempre più caldo. Spenta resta cera che ammorbidisce il sole.
- **Trama.** Una mappa di spessore da 512 px: le mipmap la spengono con la distanza.

## Avvio

```sh
python3 -I tools/bake_layers.py <clothesline_6.glb del gioco> tmp_assets/clothesline_6_layers.glb
tools/run.sh /tmp/prova [01,06] [prima|dopo]
python3 -I tools/confronto.py /tmp/prova shots/confronto.jpg 2
python3 -I tools/misura.py /tmp/prova
python3 -I tools/test_math.py    # esito nel codice di uscita
```

`bake_layers.py` scrive strati e distanza dall'orlo nell'alfa di `COLOR_0`, oggi inutilizzato: zero byte in più.

## Numeri (rendering software 960x540, luminanza lineare dei soli pixel cambiati)

| Scena | Nuovo / oggi |
|---|---|
| Vela a 15 gradi contro sole | x1,72 |
| Bucato contro sole | x1,12 |
| Bucato, luce radente | x0,74 |
| Bucato a mezzogiorno | x0,90 (circa -5% sui valori dello schermo) |
| Tenda a mezzogiorno | x0,92 (circa -3 o -4% sui valori dello schermo) |
| Bucato in ombra piena, candela spenta al buio | x1,01 e nessuna differenza |

Prove: due strati uguali a `T1T2/(1-R1R2)` entro 1e-15; foglio contro 4000 fettine, errore 1,4e-4; candela contro un cammino di fotoni, errore tipico 32% con la fiamma e 0,021 (scarto quadratico) al sole.

## Limiti

- A mezzogiorno il bianco steso perde un po' di luce: per restituire quanto oggi dovrebbe dare più di quanto riceve. In luce lineare la regola del 5% non è rispettata.
- La luce radente è più scura di un quarto: più volume, meno chiarore.
- La sfumatura delle ombre dietro il telo è quella delle impostazioni del gioco (fissa). Quella che cresce con la distanza chiede `light_angular_distance` 0,5 sul sole (scena 15), che costa su tutta l'immagine.
- Una tenda blocca la luce verso il prato: attorno resta buio. Una lanterna piccola non fa ombra alla propria lampada (`shadow_caster_mask`).
- `lamp_share` e `flame_share` riducono la luce ricevuta da carta e cera: le lampade del gioco sono più forti di una fiamma vera. È una scelta di esposizione, non fisica.
- Attraverso il telo non si vede il fondo, solo le ombre; l'ombra del telo a terra resta piena.
- Vela, tenda, lanterne e candela, qui, sono modelli di prova; il bucato è quello del gioco.
- Sfarfallio a 16 m, spostando la camera di mezzo pixel (differenza media su 255): oggi 2,14, nuovo 2,69, nuovo senza trama 2,33. La trama non è del tutto a zero.
