# Grafica e prestazioni: stato

Aggiornata al 30/12/2026, sul ramo del gioco `claude/project-thread-so3ybj`. Metodo di prova: [REGOLE](../REGOLE.md) §6. Traguardo: **60 fps stabili a 2560 × 1440** sulla scheda di riferimento, GTX 1660 Super, anche nell'1% peggiore (D-086).

## 1. Dove siamo

Ultimo giro del 30/12, fps giorno / tramonto. Valori medi: **il traguardo sull'1% peggiore non è ancora verificato.**

| Punto | 2560 × 1440 | 1920 × 1080 | Traguardo in QHD |
| --- | --- | --- | --- |
| Banchina | 76 / 65 | 110 / 93 | Media raggiunta |
| Porta | 62 / 51 | 83 / 67 | Non al tramonto |
| Spiaggia | 55 / 51 | 74 / 72 | No |
| Cava, in cima | 87 / 58 | 128 / 78 | Non al tramonto |
| Cava, sul fondo | 57 / 52 | 77 / 71 | No |

**Memoria video:** 5,7 GB occupati su 6 in QHD, contando tutti i programmi aperti. Non c'è un limite fisso (D-097), ma il margine è quasi finito: ogni zona nuova si misura prima e dopo.

## 2. Che cosa pesa

| Voce | Indizio | Stato |
| --- | --- | --- |
| Ombre del sole | Senza, al tramonto in QHD: cava in cima da 58 a 94 fps, spiaggia circa +12 | Primo intervento da fare |
| Lanterne della porta al tramonto | Più luci con ombra nello stesso punto | Rimedio pensato, non provato |
| Loggia | Circa 2,8 ms in una misura del 28/12 | Da rimisurare |

## 3. Interventi già nel gioco

| Intervento | Effetto misurato | Decisione |
| --- | --- | --- |
| FSR 2 al 67%, regolabile dal menu | In media 5,3 ms in meno in QHD | D-096 |
| Ombre meno morbide solo di giorno | Da 1,5 a 4 ms in meno | D-092 |
| Ciò che i muri nascondono non si disegna; ombre leggere delle piante basse; bordi dei pini | Parte del passaggio della media in QHD da 40 a 66 fps, con FSR 2 | |

**Scartati:** ombre a 90 m, sagome d'ombra semplici, ombra ferma del focolare. Motivi nelle [schede](../TECNICHE.md): si controllano lì prima di riprovare un'idea.

## 4. Problemi aperti

1. L'1% peggiore e gli scatti non sono riportati per ogni punto.
2. Le texture del corpo precedente di Wren si caricano ancora insieme a quelle nuove.
3. Con FSR 2 la banchina in QHD trema più che a risoluzione piena quando la camera scivola.
4. Molte tecniche nate nella fase iniziale non sono mai state misurate nel porto: non si accendono senza una prova.

## 5. Prossimi passi, in ordine proposto

1. Trovare quali oggetti pesano nelle ombre in cima alla cava e alleggerirli senza cambiare l'immagine.
2. Lanterne della porta.
3. Non caricare le texture inutilizzate e rimisurare la memoria.
4. Nuovo giro completo con 1% peggiore, scatti e confronto con questa tabella.

## 6. Dove leggere

[Misure e protocollo](../tech/misure-prestazioni.md) · [memoria delle texture](../tech/memoria-texture.md) · [errori](../ERRORI.md) · nel ramo del gioco: `docs/ricerche/alleggerimento/`, `docs/misure/REGISTRO.md`.
