# Giro di misura del porto, 29/12/2026 pomeriggio

PC di Valerio: GTX 1660 Super, Godot 4.7.2 Forward+, 2560 × 1440 nativi (senza ingrandimento), Wren con le armi, commit `bf6692dba`. PC impolverato: scheda in media a 77 °C sotto carico, massimo 83,6 °C, 1785–1920 MHz. Ogni voce è confrontata con il "tutto acceso" misurato subito prima e subito dopo; le due righe di confronto differiscono fra loro di 0,06–0,10 ms in media, quindi valori di quell'ordine sono rumore. Memoria video di texture e modelli: circa 3,0 GB (2,9 in Full HD).

La misura "interventi" si è segnata "non riuscita" per un falso allarme (il controllo confronta in modo esatto un `lod_bias` salvato a 32 bit): i dati sono completi. I file grezzi sono sul PC in `C:\Dev\giro-uscita-3`.

## Risparmio per voce (ms di scheda video, 18 viste)

"Pini" e "ombre di prima" rimettono com'era: il segno negativo è quello che il gioco risparmia. "Torre" è il costo della torre.

| Voce | Media | Min | Max |
|---|---|---|---|
| pini che colorano anche il nascosto | -0,844 | -5,574 | +0,082 |
| ombre di giorno morbide come prima | -0,868 | -3,064 | +0,113 |
| torre | +0,420 | -0,012 | +2,261 |
| schiuma e bagnato con le scorciatoie | +0,064 | -0,036 | +0,287 |
| bagnato solo dove serve | +0,026 | -0,119 | +0,249 |
| sabbia con le scorciatoie | +0,002 | -0,140 | +0,170 |
| 48 orme, sabbia di prima | -0,261 | -1,062 | +0,255 |
| sabbia con le scorciatoie e 48 orme | +0,019 | -0,065 | +0,191 |
| sagome d'ombra più semplici | -0,004 | -0,146 | +0,088 |
| sagome d'ombra molto più semplici | +0,023 | -0,125 | +0,133 |

## Punti diversi nelle immagini (media / massimo / viste toccate su 18)

Controllo 0; pini 10.831 / 57.725 / 4; ombre di giorno 10.703 / 90.686 / 7; sagome molto più semplici 3 / 21 / 4; schiuma, bagnato, sabbia, orme, sagome più semplici: 0 ovunque. In movimento (6 viste) schiuma, bagnato e sabbia danno gli stessi salti del gioco com'è in ogni vista.

## Porto di oggi (ms di scheda video, tutto acceso)

| Vista | QHD giorno | QHD tramonto | Full HD giorno | Full HD tramonto |
|---|---|---|---|---|
| x-12,0 z-52,0 verso 90 | 24,83 | 30,26 | 17,34 | 21,03 |
| x3,9 z-52,1 verso 93 | 16,73 | 20,31 | 11,19 | 13,52 |
| x25,5 z-12,9 verso 180 | 14,99 | 24,60 | 10,12 | 17,32 |
| x19,0 z-4,2 verso 90 | 15,19 | 20,09 | 10,33 | 13,23 |
