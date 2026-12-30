# Menu, audio, inventario, viaggi

Stato al 25/12/2026, ore 16 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- **Menu (30/12):** il titolo è «The Narrows» e c'è solo il porto: Gioca, Continua (dall'ultima sosta nel porto), Grafica e prestazioni, Opzioni, Crediti, Esci. Le altre terre restano nel repo, fuori dal menù. Sfondo: tavola approvata del porto. Opzioni, Gioco: camera, barra di salute e fatica Sì/No, mappa piccola Sì/No. Opzioni, Audio: generale, musica, effetti, passi, voce; poi l'ambiente tutto insieme e uno per uno (mare, gabbiani, vento, pini, fuochi, barche pontili e funi, panni, pioggia, gocce in cantina, relitto), ognuno con volume e silenzio; tutto resta salvato. [Schermate](../../production/qa/evidence/menu-solo-porto-2026-12-30.jpg).
- **Porto (29/12):** suoni di base e passi secondo il terreno ([schede](../tecniche/suono.md)); punto di sosta al fuoco della locanda, che cura, riempie la borsa, fa ricrescere le piante, cambia luce e salva.
- **Terre di prova (27/12, fuori dal menù dal 30/12):** `TEST_LANDS` porta Wren in mezzo al suo villaggio (punto in `TEST_LANDS`, `src/ui/menu/main_menu.gd`; lo controlla `tests/integration/levels/test_menu_village_spawn.gd`: se si spostano case o oggetti, il test dice il punto libero più vicino). Aggiunti al menu il castello di Wyrmcrest e la sua Sentina. «Nuova partita», salvataggi e viaggi non cambiano.
- Menu e sottomenu con gamepad (D-067), suoni in sincrono, luoghi e armi che suonano (PR 712), raccolte, scrigni.
- Suoni, lotto 1 del 26/12: più varianti per passi su erba e ghiaccio, schivata e fendente; zoccoli e tuffo propri del kelpie; gabbiani, corvi e piccioni con voce quando scappano; tende, insegne e api si sentono dove si muovono (`src/levels/audio/air_sounds.gd`).
- Suoni, lotto 2 del 26/12: più varianti per freccia, fionda (prima era muta, E-188), lama a segno, passi di hodag e leshy; sonagli e campanelle si sentono dove sono appesi, gru e nibbi chiamano dagli stormi, i granchi corrono, le due caldaie della ceralacca bollono, la pesca nel ghiaccio ha il suo suono e la marea si sente lungo il crepaccio del Floe.
- Suoni, lotto 3 del 26/12: 4 o 5 varianti per i passi su legno, pietra, fango, acqua, ghiaia, foglie e neve, per fendente e colpo pesante, atterraggio, hodag e Tarantasio colpiti. Tutte le varianti nuove dei tre lotti hanno lo stesso volume percepito di quelle vecchie (E-189). Scopa, zappa e telaio degli abitanti, già registrati, ora si sentono (`work_sounds.gd`).
- Suoni, lotto 4 del 26/12: 14 gesti di lavoro degli abitanti hanno il loro suono (martello, sega, pialla, pala, cote, tagliere, mestolo, panno, corda, manovella, bucato, rastrello). Ogni colpo del gesto suona al suo momento (`WorkSounds.STROKES`), non più uno solo per giro: vale anche per zappa e scopa. Se cambia un'animazione di lavoro, vanno aggiornate le sue fasi.
- Suoni, lotto 5 del 26/12: il passo sulla sabbia passa da 2 a 6 varianti, tutte vicine a quelle di prima; hanno un suono anche corda ritorta, mangime, lenza, impasto, intaglio e fuso; più varianti per telaio e incudine, la scopa suona un colpo per volta.
- Suoni, lotto 6 del 26/12: più varianti per la lama su pelle (5), corteccia (5) e guscio (4), maglio e correggiato a segno e nell'aria, schivata perfetta (4), passi di kappa e Humbaba (5); chi pulisce il pesce ha il suo suono.
- Suoni, lotto 7 del 26/12: più prese per lama su squame (4), scopa (2), coltello da pesce (2), erbe e canne raccolte (4), porta che si chiude (4), ricarica della balestra (4), rampino (3), freccia su pietra (3) e legno (4), clava dell'uomo selvatico (3), artiglio del sasabonsam (3).
- Suoni d'ambiente, lotto 1 del 26/12: cedri, erba secca e pini nel vento, corvo, gracchi, beccacce di mare, rondoni, bambù, ghiaccio e travi, ciascuno dai suoi pezzi (`sounds` nei file `src/levels/life/data/`). Lotto 2: canneto e airone a Stillmere, porta nelle case in rovina delle Pianure, acqua sotto il ghiaccio lungo la riva del Floe (al posto dello sciabordio del lago). Misurati nel gioco il 26/12: il filtro di distanza di Godot li copriva (E-195), ora stanno intorno al livello del sottofondo. Da ascoltare a orecchio, anche insieme ai mestieri.
- Prova nel gioco completo del 26/12 (Otto Valli, Scrivenhold, Stillmere, Cedar Deep, Pianure, Narrows, Floe, arena di Humbaba, campo armi), senza schermo e con i bus registrati: i gesti di lavoro trovati suonano al loro colpo, telaio compreso; maglio e correggiato suonano a vuoto e a segno; i mestieri troppo deboli sono stati alzati (E-193); in combattimento il picco resta sotto -1 dB. Da ascoltare a orecchio. Restano un po' sotto l'ambiente il panno in ginocchio di Floe e la scopa di Scrivenhold. Non provati: bucato e schivata perfetta; nei Narrows nessun lavoro trovato, solo i passi.
- Interni, luce del 26/12: ogni terra ha il suo file in `src/levels/interiors/data/light/` (sole dalle finestre, lampade più basse di giorno, angoli freddi). Tutte le 115 stanze fotografate prima e dopo, di giorno e di notte; quelle senza una tavola propria sono regolate sulla tavola della loro terra.
- Interni: 115 stanze visitabili. Con la PR 756, 30 arredate da capo (5 nuove: mulino di pietra, granaio tondo, cartai) e 14 allargate.
- Musica: temi di Stillmere, Cedar Deep, Eight Vales, Hollow Plains, Narrows (35 s) e Floe nel gioco. Floe è provvisorio: troppo simile a Cedar Deep, si rifà. Mancano Scrivenhold (da rifare, ripetitiva) e Stillmere B per confronto: prompt e filmati pronti, si generano dal 22 gennaio 2027 (scelta di Valerio) ([identità](../../design/audio/identita-musicale.md)).

## Decisioni e perché
- Inventario senza peso, abilità senza livelli (D-057).
- Viaggio: rifugi e strade conosciute (D-062).

## PR
- Unite: 518, 522, 712, 721, 731, 756.
- Aperte: 544 (pagina del viaggio).

## Problemi aperti
- PR 544 mai vista a schermo.
- Sul pad non restano tasti liberi (L3 condiviso).
- Scena d'interni non provata in una build completa sul PC: mancano millisecondi e memoria video con Wren e le armi (la stanza più pesante, `elders_hall`, è un file da 40,6 MB; una sola stanza in memoria per volta).
- Interni, dati da correggere nel generatore Blender: quattro finestre di `paper_loft` e due di `nr_tide_tower` sono scritte al centro della stanza (il gioco ora non ne fa uscire luce). `potter_cellar` e `inn_cellar` non hanno la botola luminosa della tavola.
- Interni, difetti minori: pietre del focolare chiare in `cd_root_hut`; solo uno dei due granai tondi si apre.
- Raccolte: mancano Eight Vales, Hollow Plains, Scrivenhold e i pezzi nelle case di Stillmere.
- Suoni nuovi non ancora ascoltati nel gioco.
- Ambiente abbassato il 27/12 dopo la prova di Valerio (bus Ambience -6 dB, letto -9 dB, tetto e suoni singoli radi) e passo sul legno per pontili, scale a pioli, scala a chiocciola e rampe di banchina: da riprovare sul PC.
- Idee approvate in pausa: I-139, 140, 141, 144, 146, 149, 151, poi I-60 e I-73.
- Non esiste ancora un sistema per la musica di combattimento: il brano c'è, manca chi lo fa partire.
- **Mappa del porto (29/12):** tasto M o croce in su; posizione di Wren, 20 luoghi, destinazione con segnale nel gioco, note con quattro segni, salvate subito in un file a parte. Nel ramo da giocare; aspetta il parere di Valerio.

## Prossimo passo
Verificare la PR 544 a schermo.

## Dove leggere
- [interni](../../assets/art/3d/environments/hollow_plains/interiors/README.md)
- [audio](../../design/audio/direzione-audio.md)
- [interfaccia](../../design/ui-ux/)
- [scrigni](../../design/mechanics/scrigni-e-ricompense.md)
- [idee](../IDEAS.md)
