# Wren: stato del protagonista

Aggiornata al 30/12/2026, sul ramo del gioco `claude/project-thread-so3ybj` (571f4992). Dice **a che punto è** Wren. Le scelte sono in [DECISIONS](../DECISIONS.md), le regole in [REGOLE](../REGOLE.md) §3.7, il procedimento per animarlo nella [guida alle animazioni](../../design/art/guida-animazioni.md).

> **Attenzione ai rami.** `main` contiene ancora il gioco e il corpo precedenti. Il Wren da usare è quello del ramo del gioco, acceso con `game/wren/realistic`. Percorsi e schede citati qui si riferiscono a quel ramo.

> **Si usa solo questo Wren** (D-104): nel gioco, nelle prove automatiche, nelle tavole e nelle animazioni. Il corpo precedente è archiviato: non si prova, non si corregge e non si usa come riferimento.

## 1. Chi è

| Voce | Valore | Decisione |
| --- | --- | --- |
| Persona | Uomo, 20 anni, 1,80 m con la suola e senza capelli | D-071, D-080 |
| Vestito | Uno solo: giacca ocra aperta, farsetto trapuntato verde salvia, bracciale a sinistra | D-076 |
| Arma | Una sola: spada a foglia, 100,6 cm, con fodero alla cintura | D-076 |
| Impugnatura | Mani libere di norma, la spada si estrae per scelta o per colpire | |
| Telecamera | Dietro la spalla, da 3,2 a 4,4 m | D-077, da confermare con i comandi in mano |

Oggetti, interni, prese e porte si misurano su di lui. Altezza, volto, occhi e vestito non si cambiano senza il sì di Valerio.

## 2. Modello

| Parte | Stato | Dati |
| --- | --- | --- |
| Volto e occhi | Approvati il 28/12; gli occhi non si toccano più | 52 espressioni |
| Corpo e vestiti | Approvati il 28/12; ginocchio, orlo e collo corretti il 29/12 | Scheletro da 102 ossa nel file di gioco |
| Mani | Approvate per il momento | Dita separate |
| Capelli | Nel gioco; restano granulosi e scuri a distanza | Strisce, mosse da quattro ossa |
| Livelli di dettaglio | Tre, con cambio a 4 e 14 m | 302, 133 e 28 mila triangoli |
| Ombra leggera | Pronta per le lanterne | 27 mila triangoli |

- **File:** `assets/art/3d/characters/wren/definitivo/`, con istruzioni in `LEGGIMI.md`.
- **Costruzione:** `tools/blender/wren/`. Tecniche: `docs/tecniche/wren.md`.
- **Costo, 29/12, scheda di riferimento a 2560 × 1440:** 4,5 ms in primo piano; alla distanza di gioco come il corpo precedente. Il costo con tutte le mosse nel porto è ancora da misurare a parte.

## 3. Mosse

**Approvata** vuol dire che Valerio ha visto quel movimento e lo tiene. **Nel gioco** vuol dire che si può provare con i comandi. Una mossa può essere approvata e mostrare difetti in gioco.

| Mossa | Nel gioco | Parere | Che cosa resta |
| --- | --- | --- | --- |
| Camminata, 1,36 m/s | Sì | Approvata | |
| Corsa, 6 m/s | Sì | Approvata | Nelle ripartenze e inversioni manca un controllo |
| Fermo, con tre gesti | Sì, dopo 7 s | Approvato | Il gesto che guarda intorno si nota poco |
| Salto | Sì | Approvato | Manca un arrivo che si fermi in circa 2 m |
| Salto lungo | Sì | Approvato, poi difetto | Posa quasi ferma in aria; portare la spinta a 3,2 m/s |
| Discesa dall'alto | Sì | Approvata | |
| Capriola | Sì | Approvata come base, poi difetto | Sembra una caduta; fa 2,8 m, ne servono più di 3,3 |
| Scavalco | Sì, tre altezze | Approvato | Muretti profondi oltre 0,6 m; borsa nella coscia di circa 3 cm |
| Arrampicata | Sì, solo salita | Approvata | Discesa e spostamento di lato |
| Appiglio e risalita | Sì | Va bene per ora | Renderlo più faticoso; mosse laterali, appeso a una mano; calce sul bordo delle pietre, oltre alla sporgenza (D-107), da provare ([direzione artistica](../../design/art/art-direction.md) §6) |
| Estrazione e rinfodero | Sì, tasto T | Da vedere | Primo colpo più lento di 0,45 s a spada riposta |
| Colpo leggero | Sì | Tenuto per ora | |
| Colpo pesante | Sì | Approvato come base | |
| Presa di oggetti | Sì, da terra e da un tavolo | Da vedere | Erba di marea troppo scura in mano |
| Manovella della gru | Sì | Movimento approvato, corpo nuovo da vedere | Manca il gesto delle mani al timone |
| Scala a pioli | Con la clip di prima | | Da rifare |
| Ferita, morte | Mancano | | Da fare |

**Comandi spenti** perché non hanno ancora una mossa del corpo realistico: parata, scivolata, abilità e tutte le altre armi. I colpi personalizzati si fanno dopo le mosse di base e la mappa completa.

## 4. Problemi aperti

1. **Capriola e salto lungo** (tabella sopra).
2. **Spada nel terreno** quando Wren è accovacciato.
3. **Telecamera** che in due punti degli orti finisce addosso a Wren o a un palo.
4. **Prove automatiche rosse** nel ramo del gioco: in gran parte misurano il corpo precedente o mosse spente. Vanno adattate, non disattivate; finché restano rosse possono coprire un guasto vero.
5. **Texture del corpo precedente** ancora caricate insieme a quelle nuove: memoria sprecata.
6. **Mosse provate solo sul terreno di prova**, non lungo tutti i percorsi del porto: scavalco, arrampicata, spada.

## 5. Prossimi passi, in ordine proposto

1. Pareri di Valerio dopo aver giocato.
2. Prove automatiche adattate al corpo realistico.
3. Capriola e salto lungo, da video veri e pose da approvare.
4. Appiglio più faticoso, poi mosse laterali e appeso a una mano.
5. Scala a pioli, ferita e morte.
6. Misura con Wren e spada nel porto, in Full HD e QHD ([REGOLE](../REGOLE.md) §6).

## 6. Pull request

| PR | Contenuto | Che cosa farne |
| --- | --- | --- |
| 890, 953 | Modello, scheletro, mosse, scavalco e arrampicata | Aperte verso `main`, in attesa dell'approvazione del piano |
| 962, 964 | Spada, presa e gru | Unite nel ramo del gioco |
| 563, 580 | Mosse sul corpo precedente | Chiuse il 30/12/2026 senza unirle, con il sì di Valerio; i rami restano |
| 869 | Effetti sul corpo precedente | Guardare se le orme servono ancora sul corpo nuovo |

## 7. Dove leggere

| Che cosa | Dove |
| --- | --- |
| Come è fatta ogni mossa, con misure e limiti | [tecniche/animazioni.md](../tecniche/animazioni.md) |
| Volto, capelli, vestiti, pelle | [tecniche/wren.md](../tecniche/wren.md) |
| Video veri e licenze | [ricerche/](../ricerche/) |
| Aspetto dentro la direzione artistica | [art-direction.md](../../design/art/art-direction.md) §7 |

I documenti `design/art/wren-animazioni.md`, `wren-personalizzazione.md` e `wren-proporzioni-nuovo-3d.md` descrivono il corpo precedente e non fanno testo.
