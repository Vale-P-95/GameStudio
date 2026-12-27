# Il prato come materia (prototipo)

PROTOTIPO, spento nel gioco. Stato: concluso, manca la prova su scheda video vera. Ipotesi: se la luce si perde davvero tra i fili, il prato guadagna profondità senza ombre in più e senza texture. Prima e dopo: `shots/confronto.jpg`, `shots/da_vicino.jpg`, `shots/raffica.jpg`.

## Problema

Oggi il controluce dell'erba è `pow(dot(-VIEW, LIGHT), 3) * altezza` e l'ombra del prato su sé stesso è un'occlusione fissa per altezza: uguale all'alba e a mezzogiorno, col sole davanti o alle spalle.

## Come funziona

1. **Quanta erba c'è sopra.** Sui modelli veri, l'area di foglia sopra l'altezza `h` è `1,3 * area * exp(-3,35 h/H)`. Un raggio con pendenza `sen(e)` ne attraversa `G * area / sen(e)`, dove `G = 0,64 * √(1 − 0,23 − 0,31 (raggio·asse)²)` è quanta foglia si presenta al raggio. Sole basso, prato buio in fondo; mezzogiorno, luce fino a terra. Conta anche la pendenza del terreno.
2. **Ombra di ogni filo.** Ogni filo tira a sorte una volta per tutte fin dove arriva il sole: sotto quel punto è in ombra. La media torna quella giusta e niente cambia da un fotogramma all'altro. Lontano resta solo la media.
3. **Sole alle spalle.** I raggi di occhio e sole vicini condividono i buchi (Kuusk): si vedono meno ombre.
4. **Il filo è una grondaia.** Il canale libero `COLOR.a` dice su quale bordo sta il vertice. Una metà può riflettere e l'altra lasciar passare. Il colore che passa viene dalla pittura del filo (Kubelka-Munk).
5. **Luce già rimbalzata**, canale per canale: i colori chiari scendono più in fondo, quindi il profondo diventa dorato e non grigio.
6. **Vento.** La raffica piega l'asse dei fili: verso il sole il prato si apre, contro si chiude. Sostituisce `wave_sheen`.
7. **Spighe**: corpi sfumati, senza faccia, con più luce in avanti.

Tutto nel vertice. `meadow.gdshaderinc` contiene la matematica, `meadow_grass.gdshader` lo shader, `ground.gdshader` il suolo di prova (con `under_grass` anche la terra sta in fondo al prato).

## Come si esegue

```sh
godot --headless --path . --import
godot --headless --path . -s res://test_meadow.gd           # codice 0 se tutto passa
GODOT=/percorso/godot ./shoot.sh /tmp/scatti back:today back:meadow+ground
GODOT=/percorso/godot ./shoot.sh /tmp/film back:meadow+ground:3-3.18/12
python3 misure/flicker.py /tmp/film back meadow_ground
misure/rifai.sh ; cd misure && python3 adatta.py            # rifà la verità e le costanti
```

## Numeri

Verità: raggi contro i triangoli veri dell'erba (`misure/tracer.c`), tre prati fermi e uno piegato dal vento.

| Grandezza (da 0 a 1) | Errore medio | Massimo |
|---|---|---|
| Foglia che si presenta al raggio, G | 0,018-0,035 | 0,064 |
| Sole che arriva a un'altezza | 0,036-0,063 | 0,18 |
| Cielo che arriva | 0,030-0,079 | 0,12 |
| Luce rimbalzata | 0,007-0,009 | 0,035 |
| Sole sui punti visti (senza la correzione del punto 3: 0,074-0,090) | 0,057-0,083 | 0,33 |

Le costanti sono adattate su questi stessi prati: l'errore dice quanto la formula li descrive, non quanto varrebbe su un'erba nuova.

| Vista (parte bassa dell'immagine) | Luminosità | Contrasto |
|---|---|---|
| Sole davanti, 12° | −21% | 0,096 → 0,154 |
| idem, solo erba, suolo di oggi | −9,5% | 0,096 → 0,106 |
| Sole alle spalle, 12° | −19% | 0,082 → 0,150 |
| Di lato, 25° | −7% | 0,078 → 0,120 |
| Mezzogiorno, 62° | −2,6% | 0,077 → 0,095 |
| Ombra di un muro | −13,5% | 0,073 → 0,095 |
| Notte | −9% | 0,061 → 0,079 |

**Tremolio**, 12 fotogrammi a 60 al secondo, MSAA 4x: 0,044 → 0,063 in assoluto, ma 0,449 → 0,434 rispetto al contrasto. Smorzare la luce del singolo filo da lontano non lo riduce: viene dai fili più sottili di un pixel che si muovono su un fondo più scuro.

**Costo** (contato a mano, non misurato): nessuna lettura di texture in più, né per pixel né per vertice; circa 240 operazioni in più per vertice visibile, 25 per pixel, 9 valori interpolati in più, 0 byte per vertice e per ciuffo (`COLOR.a` e `INSTANCE_CUSTOM.a` erano liberi).

## Limiti

- L'onda del vento si vede bene se la raffica si allontana dal sole (escursione 0,56% → 1,20%), meno di oggi se gli va incontro (0,79% → 0,70%). La vernice di oggi si legge meglio da lontano.
- A sole basso l'immagine è più scura di circa un quinto, soprattutto per il suolo.
- Serve anche il suolo: con la sola erba il guadagno a 12° è piccolo.
- Il suolo di prova è una tinta unita con densità fissa: nelle radure l'ombra è troppo uniforme. Nel gioco servono la texture e la densità vera.
- Il prato è trattato come largo e uguale tutto intorno: sul bordo di una strada il lato al sole resta più scuro del vero.
- `sun_glint` deve essere la direzione del sole. Le lampade illuminano come oggi.
- La rampa a tre toni resta una scelta di stile: il bilancio di energia (al massimo 0,96 nel prato più fitto) vale per le formule, non per la rampa. Su un prato senza fondo sale a 1,05.
- Un riflesso della cera dei fili è stato provato e tolto: costava 25 operazioni e non si vedeva.
