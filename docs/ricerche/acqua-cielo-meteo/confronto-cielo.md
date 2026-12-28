# Cielo e meteo veri e del gioco: che cosa non torna

Studio del 28/12/2026, chiesto da Valerio. Porto nuovo di Narrows sotto cinque cieli veri fotografati e sotto il nostro di oggi, dagli stessi punti e con la stessa esposizione ([scena](../../../tools/godot/harbour_sky/README.md)). Tavola: [cielo-meteo-confronto-2026-12-28.jpg](../../../production/qa/evidence/narrows-porto/cielo-meteo-confronto-2026-12-28.jpg).

**Stato:** Valerio ha scelto "tutto, partendo dalla pioggia" (28/12/2026). Fatte nel porto di prova le correzioni 2, 3, 4, 5, 6 e 7 ([prima e dopo](../../../production/qa/evidence/narrows-porto/meteo-prima-dopo-2026-12-28.jpg)), da approvare e misurare sul PC. Coperto e foschia valgono solo per il porto: lo shader comune del cielo ha due voci nuove, spente per tutte le altre terre. Tramonto (8) e giorno (9) sono **proposti, non attivi**: valori in [`proposte.json`](../../../tools/godot/harbour_sky/proposte.json), da approvare su un prima e dopo con Wren, una stanza e il mare. Restano 1 (tempi nei dati) e 10 (forme nuove delle nuvole).

| N. | Che cosa non torna | Causa | Correzione proposta | Tocca la scena comune? |
|---|---|---|---|---|
| 1 | Nel porto non piove mai, e coperto e foschia non esistono | `porto_luci.json` non ha rovesci né pioggia; alba, mattina e notte sono ancora da regolare | tempi del porto nei dati: sereno, coperto, pioggia, foschia di mare, con passaggi lenti | sì, aggiunge dati |
| 2 | Con la pioggia pietra, tetti e gradini diventano blu: blu/rosso del lastricato 1,63 contro 0,74 della foto asciutta | un velo a tutto schermo di colore fisso steso sulle superfici piatte (`storybook_wet`) | bagnato dentro i materiali: pietra e legno più scuri e lucidi, con il riflesso del cielo vero; acqua ferma solo nelle fughe e nei punti bassi. Si parte dal velo bagnato della riva (`harbour_wet_coat`) | no |
| 3 | Piove dentro la loggia, sotto gli archi | gocce e bagnato non sanno dove c'è un tetto | mappa dei tetti vista dall'alto, letta da gocce e materiali; gocce che cadono dalle gronde | no |
| 4 | La pioggia è fatta di righe bianche lunghe e rade | strisce di 55 cm a 17 m/s, 3000, con un colore fisso | strisce più corte e sottili, molte di più ma tenui, visibili soprattutto contro lo scuro; velo grigio in lontananza | no |
| 5 | Cielo coperto piatto, senza forme, con il sole a raggi che passa attraverso | un soffitto quasi uniforme; corona e raggi restano accesi | strati e pance scure cotti come le nuvole di oggi, orizzonte più chiaro, sole spento sotto le nuvole | sì, lo shader del cielo è di tutte le terre |
| 6 | Sotto il coperto restano le ombre nette del sole, e il lastricato ha circa metà della luce (0,14 contro 0,25) | `Showers.overcast` abbassa il sole ma non lo toglie, e non alza la luce del cielo | sole quasi a zero, più luce diffusa, ombre morbide solo sotto le cose | sì |
| 7 | Foschia blu, con nuvole e raggi di sole nitidi sopra | la nebbia ha il colore del sereno e non copre il cielo | colore preso dal cielo basso e cielo velato con la distanza; più fitta sul mare | no, se vale solo per quel tempo |
| 8 | Tramonto viola e arancio dappertutto: blu/rosso del cielo 0,67 contro 1,92 | tinta unica su cielo, nebbia e pietra | caldo solo attorno al sole e sui bordi delle nuvole; il resto azzurro grigio, le ombre fredde. Cieli del tutto accesi esistono ([foto](https://polyhaven.com/a/the_sky_is_on_fire)), ma il rosa sta sulle nuvole: si può tenere per alcune sere | sì |
| 9 | Di giorno il sole conta poco: la pietra illuminata è la metà del vero (0,29 contro 0,56) e il cielo è più chiaro (0,36 contro 0,24) | rapporto fra sole e cielo più basso del vero | piccolo aumento del sole e cielo un po' più scuro, con un prima e dopo da approvare | sì, riguarda anche Wren, stanze e mare |
| 10 | Nuvole di giorno e al tramonto senza volume: bordi netti, sembrano ritagliate, piccole e simili. Nelle foto vere i bordi sono sfrangiati, la base è larga e più scura, e vicino al sole la luce le attraversa | forme cotte di una sola famiglia, con un bordo quasi pieno e poca differenza fra cima e base | nuove forme cotte, senza nuvole volumetriche (D-053): bordo che si dirada in filamenti, spessore cotto nella texture per scurire la base e far passare la luce vicino al sole, due o tre banchi grandi accanto a quelle di oggi | le forme no; lo shader del cielo sì, è di tutte le terre |

I numeri sono valori lineari delle immagini, letti da `confronto.py` nella vista verso il mare. Servono a vedere la direzione, non sono bersagli: la luminosità della foto è scelta a occhio e ogni foto è un giorno solo.

**Ordine consigliato:** prima 2, 3 e 4 (pioggia e bagnato, i difetti più evidenti, senza toccare la scena comune), poi 5, 6, 7 e 1, poi 8, 10, e 9 alla fine. Pioggia sull'acqua e bagnato della riva sono già fatti dal lavoro sul mare e si riusano.

**Scena comune per ultima:** sole, esposizione e cielo di tutte le terre si toccano solo dopo il sì di Valerio su un prima e dopo che comprenda anche Wren, una stanza e l'acqua.

## Tramonto e giorno proposti

- **Tramonto.** L'orizzonte ha due colori: caldo dalla parte del sole, azzurro grigio dall'altra (`far_side` nello shader del cielo, spento per tutte le terre finché Valerio non approva). Le ombre erano viola perché la luce diffusa era malva (`#A294BC`): ora è bruna (`#B8A48E`) e prende meno blu dal cielo (0,3 invece di 0,5). Il sole passa da arancio a oro (`#FFA04C`), così il caldo sta solo dove batte.
- **Giorno.** Sole da 2,3 a 3,1 e cielo un po' più scuro: la pietra al sole si stacca dall'ombra, come nella foto.
- **Costo:** solo valori, più un prodotto per punto di cielo.

## Costo atteso

Il tramonto nel porto è già a 12,8 ms su 16,7 (PC di Valerio). Le previsioni qui sotto sono stime senza misura, da sostituire con i numeri di `harbour_sky_bench`. Ogni correzione riporterà il suo costo vero prima di entrare.

| Correzione | Costo atteso | Perché |
|---|---|---|
| 1 tempi nei dati, 6 coperto, 8 tramonto, 9 giorno | quasi nullo | cambiano solo valori; col coperto senza ombre nette può scendere |
| 2 bagnato | da misurare, solo quando è bagnato | un passaggio a tutto schermo, illuminato, al posto di quello vecchio; il riflesso si calcola solo nelle pozze |
| 3 mappa dei tetti | quasi nullo a regime | una mappa calcolata una volta sola, una lettura per goccia e per superficie bagnata |
| 4 pioggia più fitta | da misurare, solo quando piove | 9000 strisce invece di 3000, ma lunghe la metà e larghe un terzo |
| 5 cielo coperto, 10 nuvole | da misurare | qualche lettura in più per punto di cielo; più memoria video per le forme nuove |
| 7 foschia | quasi nullo | stessa nebbia con altri valori |

### Pioggia a 2560 × 1440, strato per strato

Stime dal numero di letture per punto e dalla parte di schermo coperta, per la scheda di Valerio. **Nessuna è una misura**: i numeri veri li darà il giro unico sul PC.

| Strato | Letture per punto | Schermo coperto | Stima |
|---|---|---|---|
| Bagnato e ombra sotto i tetti | 5 su terra aperta, 18-30 su muri e sotto i tetti, più 16 passi solo nelle pozze | circa 60% | 0,6-1,2 ms |
| Quattro veli in un foglio solo | 1 più 2 per ogni velo davanti a ciò che si vede | 100% | 0,3-0,6 ms |
| 9000 gocce vicine | 2 | pochi punti | 0,1-0,3 ms |
| 1400 schizzi e gronde | 1-2 | pochissimi punti | sotto 0,1 ms |
| Nubi basse | 12 | solo il cielo | 0,1-0,2 ms |
| Lanterne accese di giorno | luci piccole, senza ombra | vicino alla loggia | sotto 0,2 ms |

Già alleggerito a parità di resa: i veli erano quattro cilindri fusi uno sull'altro e ora sono uno; oltre 25 m la mappa dei tetti si legge metà delle volte (meno dello 0,3% dei punti cambia in modo visibile). Se la misura supera 1,5 ms in tutto, il passo seguente è calcolare i veli a metà risoluzione. Col coperto il sole quasi spento può togliere le sue ombre: è il risparmio più grande possibile, da provare.

## Limiti

- La foto porta cielo e luce, non pioggia né bagnato: per quelli valgono i video. La foschia vera è calcolata per 90 m di visibilità.
- Mancano video liberi di nebbia sul mare, legno bagnato e pioggia fitta su una banchina.
- Il cielo coperto e la foschia "nostri" sono ottenuti chiedendo al gioco un rovescio al 70% e una nebbia più fitta, perché nel porto non esistono ancora.
- Costo sul PC da misurare: comando nel README della scena.

## Riferimenti

Otto foto di [Poly Haven](https://polyhaven.com/hdris) (CC0) e cinque video di Mixkit (Free License). Stanno nei file del progetto, `ricerche/riferimenti-reali/cielo-mare/cielo-e-meteo/`, con fonti, licenze e che cosa insegna ognuno.
