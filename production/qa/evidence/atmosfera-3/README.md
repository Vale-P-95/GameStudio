# Cielo, luce, acqua e vento: terza serie (22/12/2026)

Commit provato: `45a8cc4d` per Hollow Plains; Stillmere e Cedar Deep a `2ea804fa`
(tra i due cambiano solo le luci di Hollow Plains). GTX 1660 SUPER, Forward+, 1920x1080.

## File
- `<livello>_{alba,mattina,mezzogiorno,tramonto,sera,notte}.jpg`
- `hollow_plains_pomeriggio.jpg` (ore 14.8), `_controsole_mattina` (7.0),
  `_controsole_tramonto` (17.2), `_alto_mattina` (38 m dal suolo).
- `hollow_plains_film.mp4` (erba al vento), `stillmere_film.mp4` (onde): 6 s a 20 fps.
- `bench_hollow_plains.json`: tempo GPU al villaggio.

Inquadrature cambiate nel tool: Stillmere ora guarda il borgo dall'alto (il video resta
sul lago), Cedar Deep guarda il piazzale del legname più da vicino.

## Tempo GPU al villaggio di Hollow Plains (ms)
| Ora | Con atmosfera | Senza | Ombre delle nuvole |
|---|---|---|---|
| mattina | 13,39 | 12,63 | 0,25 |
| mezzogiorno | 13,32 | 13,48 | 0,40 |
| 14.8 | 13,07 | 12,97 | 0,48 |
| tramonto | 12,81 | 12,69 | spente |
| notte | 12,71 | 12,65 | spente |

Circa 75 fps. La serie precedente dava circa 9 ms, con un commit senza il prato nuovo.

## Cosa funziona
- Mezzogiorno e 14.8: cielo azzurro, ombre nette, colori caldi vicini al concept del
  Villaggio Vuoto. Nessun pixel bianco saturo; il muretto di pietra a mezzogiorno è molto
  chiaro ma conserva il disegno.
- Dall'alto al mattino gli altopiani all'orizzonte si vedono bene.
- Controsole: ombre lunghe verso la camera, al tramonto e al mattino.

## Cosa stona: Hollow Plains
- Il sole non ha un disco leggibile: è un alone pallido (concept: disco netto e caldo).
- Alba, mattina, tramonto e la vista dall'alto: cielo crema coperto e uniforme, quasi senza
  azzurro; le nuvole sembrano fumo, non pennellate come nel concept.
- Tramonto (18.0): terreno molto scuro e spento; sera quasi uguale, solo più viola.
- Notte leggibile a fatica nelle zone basse.

## Cosa stona: Stillmere
- Sul terreno compaiono strisce nere piatte (sentieri senza materiale).
- Tre casette isolate e sparse: il concept ha un borgo fitto su palafitte sopra l'acqua.
- Slavata, poco contrasto; l'acqua è lattiginosa e il fondo si ripete. Di notte quasi
  tutto blu scuro, le canne sembrano galleggiare.
- Il cielo di alba e tramonto è quello più vicino al concept.

## Cosa stona: Cedar Deep
- Alberi a facce piatte con contorno nero e spesso (regola: seppia sottile); il concept ha
  tronchi rossi giganti e chiome scure.
- Cataste, ceppi e cartello sono forme grezze a tinta unita.
- Alba e tramonto: chiome grigio-bianche, sembrano innevate; suolo quasi nero.
- I raggi di luce sono bande piatte che attraversano gli oggetti.

## Non controllato
Pioggia e `--god-rays`. Il vento nei video non è stato valutato a occhio: l'ho registrato,
ma ho guardato solo fotogrammi singoli.
