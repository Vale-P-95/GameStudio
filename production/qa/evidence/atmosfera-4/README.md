# Cielo, luce, acqua e vento: quarta serie (22/12/2026)

Commit provati: `a274f8e6` per Hollow Plains; `64377b2d` per Stillmere e Cedar Deep (tra i due
cambiano solo le luci di Hollow Plains). GTX 1660 SUPER, Forward+, finestra 1920x1080.

## File
- `<livello>_{alba,mattina,mezzogiorno,tramonto,sera,notte}.jpg`
- `hollow_plains_pomeriggio.jpg` (14.8), `_controsole_mattina` (7.0), `_controsole_tramonto`
  (17.2), `_alto_mattina`.
- `stillmere_riva_pontile_*`: camera (-138, 1.6, 46), guarda (-200, 2.5, 74).
- `stillmere_riva_villaggio_*`: camera (-150, 2.1, 110), guarda (-215, 3, 62).
- `cedar_deep_strada_mezzogiorno.jpg`: camera (-150, 285) a 1,7 m, verso (-175, 265).
  La vista `cedar_strada` non c'è in `nature_shots.gd`: l'ho rifatta con queste coordinate.
- `bench_stillmere_cedar.json`: tempo GPU (finestra con barra del titolo, 3D a circa 1920x1061).

## Tempo GPU (ms)
| Vista | Con atmosfera | Senza |
|---|---|---|
| Stillmere, lago e borgo | 10,63 | 7,83 |
| Stillmere, lago e cielo | 10,49 | 9,08 |
| Stillmere, guado al tramonto | 10,35 | 9,56 |
| Cedar Deep, raggi | 10,94 | 9,99 |
| Cedar Deep, mezzogiorno | 9,92 | 9,58 |

Sotto i 16,7 ms dei 60 fps. L'acqua con riflessi è la voce più cara (2,8 ms sul lago).

## Hollow Plains
Bene: mezzogiorno e 14.8 con cielo azzurro, ombre nette, colori caldi; controsole con disco
del sole visibile, alone e ombre lunghe.

Stona:
- Cielo di mattina e vista dall'alto ancora crema e lattiginoso, senza azzurro; il concept ha
  azzurro intenso con nuvole a pennellate oblique.
- A mezzogiorno il cielo è azzurro ma quasi liscio e slavato: le nuvole del concept mancano.
- Tramonto (18.0) e sera: terreno viola-marrone molto scuro, senza luce radente calda.
- Notte: parte bassa poco leggibile.
- Il sole è un disco morbido giallo chiaro, meno netto e caldo del concept.
- A sinistra dell'inquadratura al villaggio c'è un blocco color sabbia liscio in primo piano.

## Stillmere
Bene: cielo di alba e tramonto; l'acqua prende il colore del cielo; nei riflessi non ho visto
scie né buchi.

Stona:
- Riflessi di torre, case e pontile molto deboli: nel concept l'acqua è scura e specchiante.
- Acqua verde latte con il fondo che si ripete in primo piano.
- Terra piatta e spoglia, tre casette sparse: il concept ha un borgo fitto su palafitte
  sopra l'acqua, ontani e nebbia a strati.
- Strisce nere piatte dei sentieri (mezzogiorno, mattina).
- Nessun sole visibile da queste inquadrature.
- Sera e notte: quasi tutto blu uniforme; si leggono solo le finestre.
- Il bordo dell'acqua ha una linea chiara netta.

## Cedar Deep
Stona:
- Cedri a facce piatte con contorno spesso (regola: seppia sottile); il concept ha tronchi
  rossi giganti e chiome scure fitte, con cielo quasi coperto.
- Raggi a bande piatte gialle, paralleli, che tagliano gli oggetti (mattina, mezzogiorno).
- Nebbia a chiazze orizzontali staccate dal terreno.
- Alba e tramonto: chiome grigie, come di carta o innevate. Sera e notte: poco leggibile.
- Cataste e ceppi sono forme a tinta unita; la strada è una striscia nera piatta.

## Non controllato
Vento e pioggia (solo immagini ferme), `--god-rays`.
