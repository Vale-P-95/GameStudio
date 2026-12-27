# Vapore: vapore, fumo basso e polvere

> PROTOTIPO, non va nel gioco. Stato: **funziona nelle prove**, da agganciare a un'aria veloce e da misurare sulla GTX 1660 Super.

**Che cosa prova.** Che vapore e polvere possono essere aria vera (prendono sole e ombra, si fanno ombra fra loro) descritta da pochi numeri: al massimo 64 sbuffi da 64 byte, senza texture.

## Come funziona, in parole semplici

- Uno **sbuffo** è una palla schiacciata, densa al centro e nulla al bordo. Tiene sempre la stessa quantità di vapore: crescendo si dirada da solo.
- I **ricci** non sono macchie dipinte sopra. Prima di chiedere "quanto vapore c'è qui?" il punto viene spostato da quattro piegature, da 3 m a 30 cm. Ogni piegatura conserva il volume, quindi il vapore si arriccia e non aumenta né cala. Sono dell'aria, non dello sbuffo: gli sbuffi vicini si piegano insieme.
- La **luce**: quanto sole arriva attraverso gli sbuffi si ricava da una formula esatta, senza passi. Si aggiungono la luce che rimbalza dentro il vapore denso e il cielo, più scarso in basso.
- La **polvere di stanza** è una scatola con veli lenti. I **granelli** sono triangoli che si accendono solo al sole; se sono più piccoli di un punto si disegnano di un punto, ma più deboli.
- Se gli sbuffi sono troppi restano i più visibili (quantità diviso distanza al quadrato). Chi entra e chi esce sfuma in 0,4 s.

## File

| File | Che cosa fa |
|---|---|
| `vapore.glslinc` | `local_air(p)` = tinta e densità; `local_sun(p)`, `local_lit(p)` = luce; `local_cone`, `local_span` = sbuffi del riquadro e tratto occupato; `local_march` = marcia solo lì |
| `griglia.glslinc` | riempie le 16×8×16 celle |
| `local_air.gd` | classe `LocalAir`: sorgenti, atterraggi, stanze, moto, scelta dei 64 |
| `tipi.json` | i tipi: vapore di pozza e di cascata, fumo basso, atterraggio, polvere di stanza |
| `motes.gd`, `granelli.gdshader` | classe `AirMotes`: i granelli |
| `prova.gd`, `prova_granelli.gd`, `resa.gd` | prove e foto |

## Come si prova

```
./scatto.sh vapore/prova.gd                      # esce con errore se fallisce
./scatto.sh vapore/prova_granelli.gd
./scatto.sh vapore/resa.gd -- muro passi=300     # anche: casa, fumo; "vicino" stringe l'inquadratura
```

Le foto vanno in `vapore/out/`. Usano la marcia lenta di `riferimento/`.

## Come si aggancia

1. `var air := LocalAir.new()`, poi `add_source("pool_steam", punto_a_terra)`, `burst("landing_dust", punto)`, `add_room(scatola)`.
2. Ogni fotogramma `air.advance(delta, occhio, vento, verso_il_sole)`. Sul filo del disegno, prima del passaggio dell'aria e fuori da altri lavori aperti, `air.update(rd)`.
3. Nello shader si incolla `LocalAir.code()` e si aggiungono le risorse `air.uniforms()`: set 1, posti 8 e 9, si cambiano con `LOCAL_SET` e `LOCAL_BINDING`.
4. **Con `frazione/`** non basta sommare `local_air` ai suoi 12 passi: salterebbero gli sbuffi piccoli. Va definito `LOCAL_SUN_SEEN(p, t)` con la sua `air_sun_seen`, chiamato `local_cone` una volta per gruppo 8×8 e poi `local_march` con 16 passi. Il risultato (luce, trasmittanza, distanza media) si mette fra l'aria davanti e quella dietro.
5. **Con `volume/`**: `local_air(p)` ha già la forma richiesta; `#define LOCAL_CELL air_cell` toglie i ricci troppo fini per le celle.

Il sole che la polvere riceve è `irradianza × (x × fase + y / 4π)`, il cielo `× z`, con `(x, y, z) = local_sun(p)`.

## Misurato (disegno software, numeri veri dello shader)

| Prova | Esito | Soglia |
|---|---|---|
| Quantità di vapore dopo i ricci, tre età | errore massimo 0,03% | 0,2% |
| Quantità nella stanza | 0,5% (i veli hanno media quasi zero) | 6% |
| Formula lungo il raggio contro 4000 passi | 9 milionesimi, anche da lontano | 10 milionesimi |
| 14 sorgenti, 96 sbuffi vivi (il massimo) | mai più di 64 disegnati, nessun salto | 64 |
| Griglia contro tutti gli sbuffi, 200 000 punti × 2 scene | identica al bit | 0 diversi |
| Riquadri e tratto occupato, 8000 raggi | niente lasciato fuori | 0 |
| Stesso moto con 1, 20 o 240 passi | 0,002 mm | 1 mm |
| Numeri rotti (NaN) in posizioni assurde | nessuno | 0 |
| 16 passi nel tratto, media di 16 fotogrammi | trasmittanza a 0,004 dal vero | 0,01 |
| Granelli sotto un tetto | resta lo 0,07% della luce | 5% |
| Luce dei granelli da 7 a 28 m | si conserva entro il 5% | 15% |
| Fascio della finestra contro aria accanto (foto) | 2,2 volte | 1,8-2,5 |

Letture: in media 1,8-2,1 sbuffi per punto della griglia, ma **12-16 dentro il vapore, 14-22 con le ombre**. Memoria: 4 KB di sbuffi e 32 KB di griglia.

## Limiti

- Con un solo fotogramma 16 passi sono granulosi (errore tipico 0,05): serve la storia o la sfocatura che `frazione/` ha già.
- Dentro una nuvola fitta si leggono molti sbuffi. È il costo da guardare per primo sulla scheda vera; si abbassa con meno sbuffi al secondo in `tipi.json`.
- Il moto è in GDScript: con 96 sbuffi vivi circa 1,1 ms a fotogramma su questo processore (condiviso con altri lavori), troppo per il gioco. Va spostato sulla scheda o in codice compilato, oppure aggiornato a turni.
- Gli sbuffi non sanno dei muri: ci passano attraverso. Conoscono solo la quota del suolo della sorgente, non la pendenza.
- Il vapore non fa ombra a terra.
- La luce rimbalzata è una formula scelta a occhio, non un calcolo esatto. Il patto dice "un solo rimbalzo": senza, il vapore visto di lato restava grigio.
- L'aria copre i granelli come se fossero sulla parete dietro: un poco troppo scuri.
- Provato su foto ferme: il movimento in video va ancora guardato.
