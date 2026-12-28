# Studio della luce al porto di The Narrows (27/12/2026)

**Stato: generata il 27/12/2026 alle 18:33 UTC, dopo il "Procedi" di Valerio.** Valerio (18:38 UTC) approva cinque luci e chiede un mezzogiorno più vivo. Job `76a2a7f1-d1ac-481d-a248-372c8e5b94a9`, 3,25 crediti, saldo 156,67, originale in `/mnt/project-files/porto-narrows/luce-sei-ore.png`. Valerio (18:31 UTC): «A partire da questa tavola, farei uno studio della luce, per scegliere gli effetti migliori, anche in funzione dell'ora del giorno». La base è il [secondo giro del porto medievale](porto-narrows-medievale-2026-12-27.md), job `737d7847-5c7e-42a4-b74c-2e41745bff99`.

## Una regola sola per il sole

Il mare aperto è a ovest, dietro la torre; la rupe del villaggio è a est. Il sole nasce dietro la rupe, a mezzogiorno è alto, tramonta sul mare. Per pochi minuti, al tramonto, passa dentro l'arco e la sua luce entra nel porto. Nel gioco un giorno dura già 24 minuti (D-056). Nelle sei immagini cambia solo la luce: stesso luogo, stessa bassa marea.

## Le sei luci

| Luce | Cosa si vede | A cosa serve nel gioco |
| --- | --- | --- |
| 1. Alba, dietro la rupe | Porto in ombra fresca, luce rosa solo su torre e pini, velo di nebbia sull'acqua, fuochi ancora accesi | Calma e partenza; la torre illuminata dice dove andare |
| 2. Mattino sereno | Luce chiara da destra, ombre lunghe sulla sabbia, colori fedeli | Luce di lavoro ed esplorazione: tutto si legge bene |
| 3. Mezzogiorno con nuvole | Sole alto, ombre delle nuvole che corrono sulla rupe, acqua turchese con riflessi di luce sul fondo | Vedere nell'acqua bassa; il paesaggio cambia anche da fermi |
| 4. Tramonto nell'arco | Un fascio dorato attraversa l'arco e arriva alla banchina, la vela si accende in trasparenza, ombre viola | Il momento da ricordare del luogo, e il segnale di rientrare |
| 5. Notte di luna | Luna sul mare, pozze d'argento, fuoco della torre, poche finestre e torce lungo la scala | Le luci calde segnano il percorso; ombre in cui nascondersi |
| 6. Mareggiata, senza pioggia | Cielo grigio, vento, onde sull'arco, spruzzi, foschia, porta chiusa | Tensione: il porto si chiude e il fuoco guida le barche |

Niente pioggia: a Cedar Deep Valerio l'ha tolta perché cambiava i colori e disturbava il gioco (D-070).

## Cosa è realizzabile in Godot sulla sua scheda da 6 GB

| Effetto | Stato |
| --- | --- |
| Sole e luna che si muovono, cielo, nuvole, colori per ora | Già nel gioco |
| Ombre nitide vicino e morbide lontano | Tecniche già nostre |
| Vela che lascia passare la luce, sabbia bagnata più scura e lucida, spuma | Shader leggeri, da costruire |
| Ombre delle nuvole, riflessi di luce sul fondo | Texture che scorrono, costo basso da misurare |
| Luci della notte | Fattibile: solo 2 o 3 fonti con ombra vera, le altre senza |
| Fascio di luce nell'arco e nebbia sull'acqua | **Da misurare.** Il nostro effetto costava 2,3 ms; è stato alleggerito e va riprovato. Riserva: raggi dipinti che seguono il sole, già in uso |
| Riflessi precisi del porto nelle pozze | **Da provare.** I riflessi a schermo sono esclusi (D-053): si usa una sonda aggiornata al cambio di ora, meno precisa della tavola |
| Luce che rimbalza fra muri e rupe, diversa a ogni ora | **Approssimata**, pesando luce già calcolata |

Ogni effetto scelto si misura sul PC prima di entrare, con millisecondi e memoria prima e dopo.

## Modello e costo

Una sola tavola con sei riquadri, `gpt_image_2_6` high, 4K 16:9, **3,25 crediti** dalla riserva ambienti; saldo 159,92. Ogni riquadro è largo circa 1280 pixel, abbastanza per scegliere. Con sei immagini separate a 2K il costo sarebbe 12. Le luci scelte si possono poi rifare a piena grandezza, 2 crediti l'una, solo con un nuovo via libera.

## Testo in inglese

```text
Lighting study of the attached medieval fantasy harbour. One 16:9 sheet with six equal panels, three columns and two rows, thin plain dark gaps between them, no labels. Every panel shows the same harbour from the same camera, with identical buildings, tower, crane, arch, stair, cliff, beached boat and low tide. Only light, sky, air, water surface and wind change from panel to panel. Do not add, move or remove any structure.

ONE SUN PATH. The open sea behind the tower and the sea arch is west; the village cliff on the right is east. The sun rises behind the cliff, stands high at midday and sets over the sea. Every shadow, reflection and highlight obeys this.

PANEL 1, top left, DAWN. Sun still hidden behind the cliff. Harbour in cool blue-grey shade with readable detail; the first pink light touches only the top of the tower, the pines and the headland. A thin low mist lies on the water. The tower fire and two small torches by the gate still burn.
PANEL 2, top centre, CLEAR MORNING. Clean, slightly warm sun from the right, over the cliff. Long crisp shadows on the quay and sand, true local colours, clear air, calm blue water. The most readable of the six.
PANEL 3, top right, MIDDAY WITH CLOUDS. High white sun, short shadows. Large soft cloud shadows cross the cliff and headland while the quay stays lit. Turquoise shallows with a moving net of light on the sand below the surface.
PANEL 4, bottom left, SUNSET THROUGH THE ARCH. The low sun stands exactly inside the sea arch. One golden beam comes through it, visible in light sea haze, crosses the water and reaches the quay and the harbour gate. The ochre sail glows with light passing through the cloth, tower and crane are dark shapes with thin bright edges, shadows are violet, a long golden reflection lies on wet sand.
PANEL 5, bottom centre, MOONLIT NIGHT. A moon over the sea with a silver path on the water and silver tide pools. Deep blue, never black, shapes still readable. Warm light only from real sources: the wood fire on the tower, a few open windows, torches at each landing of the main stair, marking the route to the inn.
PANEL 6, bottom right, STORM SURGE WITHOUT RAIN. Heavy grey sky, strong wind from the sea, tall waves breaking white on the arch and the tower rock, spray and sea haze, water restless at the foot of the quay, pines and sail pulled the same way, harbour gate doors closed. The tower fire is a warm soft point in the haze. Colours stay natural, darker and cooler, not drained.

LOOK. Photographic, in-engine quality of a high-end third-person fantasy RPG, natural exposure for each hour, readable shadows, no crushed blacks, no neon, no oversaturation. References for light only: Dishonored 2 for one clear dominant light, A Plague Tale: Requiem for sea air, The Witcher 3 for sunsets and storms, Ghost of Yotei for visible wind, Clair Obscur: Expedition 33 for one colour mood per scene. No people, no creatures, no magic, no rain, no lightning, no text, no numbers, no logos, no watermark, original design.
```

## Controllo dopo la generazione

Stesse costruzioni in ogni riquadro; ombre coerenti con il percorso del sole; luce calda solo da fuochi, finestre e torce; percorso leggibile in tutte e sei.

## Esito

Edifici uguali in tutti i riquadri, luci calde solo da fonti vere, percorso leggibile. Correzioni da portare nel gioco, senza rifare la tavola:

- **Riquadro 2:** chiesto come mattino da destra, ma il sole arriva dal mare. È un pomeriggio, ed è la luce che legge meglio le facciate, perché il villaggio guarda a ovest. Al mattino le facciate stanno in ombra con luce di cielo.
- **Alba:** il primo sole deve toccare anche la cima della torre.
- **Mezzogiorno:** ombre delle nuvole poco visibili.
- **Di giorno** il fuoco della torre resta acceso in tutti i riquadri: nel gioco si spegne, la legna serve di notte e nella foschia.
- **Mareggiata:** barca sulla sabbia e vela stesa vanno messe al riparo.

## Mezzogiorno più vivo

Valerio: «Mezzogiorno userei una luce un po' più viva e vivace per non rendere il gioco troppo cupo e scuro». Il riquadro è stato corretto a mano, senza crediti: luminosità media da 0,45 a 0,60, ombre aperte, pietra e legno più caldi, mare e cielo più saturi, nessun bianco bruciato (meno dello 0,01% dei pixel). È l'obiettivo da raggiungere in Godot, con sole più forte, più luce dal cielo e meno foschia grigia: nessun costo sulla scheda video. Non serve rifare la tavola.
