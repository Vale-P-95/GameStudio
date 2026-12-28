# Acqua vera e acqua del gioco: che cosa non torna

Studio del 28/12/2026, chiesto da Valerio. Acqua del porto di prova di Narrows (`harbour_sea.gdshader`, PR 889) nelle [vasche](../../../tools/godot/water_tanks/README.md), accanto ad acqua vera con la stessa luce. Tavola: [acqua-vasche-2026-12-28.jpg](../../../production/qa/evidence/narrows-porto/acqua-vasche-2026-12-28.jpg).

**Aggiornamento del 28/12/2026:** Valerio ha approvato le correzioni 1, 2, 3, 4, 5 e 7, e poi le altre: sono tutte nel mare del porto di prova ([prima e dopo](../../../production/qa/evidence/narrows-porto/acqua-porto-prima-dopo-2026-12-28.jpg)). Sono viste nel porto, a mezzogiorno e al tramonto; le colonne dicono che cosa manca ancora. "Provata" descrive lo studio di partenza.

| N. | Che cosa non torna | Dove si vede | Correzione proposta | Provata | Nel porto |
|---|---|---|---|---|---|
| 1 | Colore da piscina: turchese, e a 2,4 m il fondo è ancora nitido | tutte, di più mezzogiorno e controluce | `murk` da 0,16 a circa 0,75; `body_color` da (0,01; 0,19; 0,24) a circa (0,10; 0,16; 0,14); valori per terra | sì | fatta; nel porto il grigio verde sembrava spento, quindi (0,075; 0,17; 0,165) |
| 2 | Il sole e la luna fanno una macchia sola, non una scia di punti | controluce, luna | `ripple_strength` da 0,42 a circa 0,8; increspature che crescono col vento | sì, migliora ma la scia è ancora corta | fatta, con una luce propria: scia lunga e spezzata |
| 3 | Le onde attraversano pali, blocco e banchina: niente cerchi, risucchio o rimbalzo | coperto | distanza dagli ostacoli in una seconda mappa fine attorno al porto; da lì cerchi, acqua che sale e scende, onda riflessa dal muro | no | fatta (`porto_sponde.bin`): onde che ripartono dalla parete a ogni cresta; manca l'acqua che sale lungo il palo |
| 4 | Lanterne: chiazza tonda invece di strisce verticali lunghe e spezzate | lanterne, tramonto | riflesso delle luci vicine calcolato nello shader, allungato verso chi guarda | no | fatta, vista anche nel porto con una lanterna di prova sull'acqua (quelle vere sono lontane) |
| 5 | Riflessi con bordi a scaletta e schegge; spariscono ai lati dello schermo | tramonto, pali | riflesso filtrato secondo la distanza, stirato in verticale; sonda di riflesso dove lo schermo non basta | no | fatta: riflesso intero e sfumato con la distanza; fuori dallo schermo la parete prosegue con i colori del bordo, poi sfuma nel cielo |
| 6 | Schiuma di riva a celle regolari e trattini bianchi isolati | mattino | schiuma che nasce dall'onda, si stira con l'acqua che torna indietro e si consuma; bordo a grana fine | no | fatta: rotolo pieno sul fronte, poi filamenti stirati dall'acqua che torna indietro |
| 7 | Filo bianco di spessore fisso attorno a pali, muri e gradini | pali, radente | si toglie dai muri; resta una schiuma irregolare solo dove l'onda batte | no | fatta |
| 8 | Pioggia: nessun effetto sull'acqua | pioggia | cerchi delle gocce nello shader, legati al meteo; superficie più opaca quando piove forte | no | fatta; nel porto non piove ancora in nessuna ora, la pioggia si accende da `RainWeather` |
| 9 | Il barile segue solo l'onda lunga e non muove l'acqua | radente | anche le onde corte nel galleggiamento, e un anello con `ripples`, che lo shader ha già per i passi di Wren | no | fatta: `HarbourSea.carry()`; nel porto non c'è ancora niente che galleggia |
| 10 | Rete di luce sul fondo uguale a ogni profondità; bordi dentellati degli oggetti sott'acqua | da sopra | maglia più larga e sfocata col fondo; rifrazione più dolce ai bordi | no | fatta |
| 11 | La riva torna asciutta subito e l'onda sale pochissimo | riva | risalita di 13 cm, bagnato e schiuma calcolati dalle ultime quattro onde | no | fatta, anche su muri, scogli e pali |

Ordine consigliato: 1 e 2 subito (tre valori, costo quasi nullo), poi 3, 4 e 5, che si notano di più camminando nel porto, poi 6 e 7, infine 8, 9 e 10.

## Limiti

- Le foto a 360 gradi fondono più scatti: onde e luccichii veri sono più morbidi del vero, e nella vasca Pioggia la foto non mostra gocce. Per il movimento valgono i video.
- Con increspature più forti il tramonto si scurisce in lontananza: il valore va legato al vento e alla distanza.
- Fondo grigio neutro: il colore è stato ricontrollato e ritoccato nel porto.
- Millisecondi sul PC non misurati. Le correzioni 3, 4 e 5 hanno un costo e vanno misurate con Wren in scena.

## Riferimenti

Usati: otto foto a 360 gradi di [Poly Haven](https://polyhaven.com/hdris) (CC0, elenco nel README delle vasche); video [onda che si rompe sulla sabbia](https://zenodo.org/records/8070591) di G. Lipari da F. Vincentz (CC BY-SA 4.0, solo riferimento). Le immagini stanno nei file del progetto, `ricerche/riferimenti-reali/cielo-mare/`.

Scelti e non scaricati: Wikimedia Commons limita gli scarichi dal cloud (errore 429, 28/12/2026).

| File | Serve per | Autore | Licenza |
|---|---|---|---|
| [Antigua Caleta de Fuste - Port (oT) 01 ies.ogv](https://commons.wikimedia.org/wiki/File:Antigua_Caleta_de_Fuste_-_Port_%28oT%29_01_ies.ogv) | mare di porto | Frank Vincentz | CC BY-SA 3.0 |
| [DSCN1474.webm](https://commons.wikimedia.org/wiki/File:DSCN1474.webm) | tramonto | Armineaghayan | CC BY-SA 3.0 |
| [Malta - Grand Harbour (Lower Barrakka Gardens) 01 (1) ies.webm](https://commons.wikimedia.org/wiki/File:Malta_-_Grand_Harbour_%28Lower_Barrakka_Gardens%29_01_%281%29_ies.webm) | mare di porto | Frank Vincentz | CC BY-SA 3.0 |
| [P1014717.webm](https://commons.wikimedia.org/wiki/File:P1014717.webm) | onda contro uno scoglio | Maoileann | CC BY-SA 4.0 |
| [Andaman Sea at night, Moonset, Moonlight.jpg](https://commons.wikimedia.org/wiki/File:Andaman_Sea_at_night%2C_Moonset%2C_Moonlight.jpg) | luna sul mare | Vyacheslav Argenberg | CC BY 4.0 |
| [Capillary waves from rain drops - Kanagawa - 2026 June 20.webm](https://commons.wikimedia.org/wiki/File:Capillary_waves_from_rain_drops_-_Kanagawa_-_2026_June_20.webm) | gocce di pioggia | Nesnad | CC BY 4.0 |
| [Caustic Shallow Water.webm](https://commons.wikimedia.org/wiki/File:Caustic_Shallow_Water.webm) | rete di luce sul fondo | Peacelovedeathmetal2 | CC BY-SA 4.0 |
| [Groyne and sea waves at Curonian Spit.webm](https://commons.wikimedia.org/wiki/File:Groyne_and_sea_waves_at_Curonian_Spit.webm) | onde contro i pali | Alexander Grebenkov | CC BY 3.0 |
| [Moonlight on water (Pixabay 2297212).jpg](https://commons.wikimedia.org/wiki/File:Moonlight_on_water_%28Pixabay_2297212%29.jpg) | scia della luna | jameswheeler | CC0 |
| [Otaru Canal Night.jpg](https://commons.wikimedia.org/wiki/File:Otaru_Canal_Night.jpg) | lanterne sul canale | Haha169 | CC BY-SA 4.0 |
| [Overhead view of waves on the shore.webm](https://commons.wikimedia.org/wiki/File:Overhead_view_of_waves_on_the_shore.webm) | riva da sopra | MGA Photography | CC BY 3.0 |
| [Rain drops (Unsplash).jpg](https://commons.wikimedia.org/wiki/File:Rain_drops_%28Unsplash%29.jpg) | pioggia | Inge Maria ingemusic | CC0 |
| [View of wooden pier pillars (Unsplash).jpg](https://commons.wikimedia.org/wiki/File:View_of_wooden_pier_pillars_%28Unsplash%29.jpg) | pali di un molo | Ruben Lopez Jr. sdruben | CC0 |
| [Water Surface 3 --FREE FOOTAGE--.webm](https://commons.wikimedia.org/wiki/File:Water_Surface_3_--FREE_FOOTAGE--.webm) | superficie da vicino | VFX FOOTAGE | CC BY 3.0 |
| [Waves of the sea (Video).webm](https://commons.wikimedia.org/wiki/File:Waves_of_the_sea_%28Video%29.webm) | mare aperto | Amada44 | CC BY-SA 4.0 |
