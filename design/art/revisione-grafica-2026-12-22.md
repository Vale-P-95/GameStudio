# Revisione grafica: Pianure, Stillmere, Cedar Deep (22/12/2026)

Confronto fra concept, [bibbia visiva](stillmere-bibbia-visiva.md) e stato su `main`. Fonti: gli screenshot di oggi in `production/qa/evidence/` e il codice dei tre livelli. Non ho rifatto le catture in questa sessione (l'import del gioco senza GPU era troppo lento), quindi alcune viste possono essere già cambiate: chi prende una voce la controlla prima sulla GTX. Nessun credito speso.

Sono **esclusi** i punti che Valerio ha già segnalato e che sono in lavorazione: erba in alcuni punti, alberi e rocce delle Pianure, fiume, passi su legno e acqua, scale e gradini, fionda, telecamera in casa, panni appesi, lampi di luce e oggetti che compaiono di botto.

## In ordine di impatto

| # | Cosa resta provvisorio o incoerente | Dove | Immagine o prova | Thread |
| --- | --- | --- | --- | --- |
| 1 | **Sagome di blockout ancora nel gioco.** Cedar Deep: i cinque cedri giganti e il gran cedro sono cilindri lisci, i ponti di corda tavole piatte, la linea delle asce una scatola gialla, le fiamme dei sette fuochi cilindri arancioni, indizi e uscita pilastri colorati. Stillmere, arena del Tarantasio: isole cilindri verdi, relitti scatole marroni, zone di febbre cilindri gialli; leva della trappola e barra del kappa scatole | Cedar Deep, Stillmere | `cedar_deep_world.gd` (`_build_watch_ridge`, `_build_great_cedars`, `_add_fire`, `_add_pillar`), `stillmere_world.gd` (`_build_hollow`); i dischi sul lago si vedono in [villaggio sull'acqua](../../production/qa/evidence/environments/stillmere-villaggio-acqua-2026-12-22.jpg) | Ambienti |
| 2 | **Scatole rosse al posto delle creature**: Sasabonsam e Humbaba a Cedar Deep (sempre), creature senza modello a Stillmere | Cedar Deep | `_build_cedar_placeholders`, `_build_placeholders` | Pipeline 3D |
| 3 | **Luce e colore di Cedar Deep** lontani dal concept: chiome quasi nere e blu a mezzogiorno, suolo rosso-arancio saturo, raggi sottili, foschia piatta invece di strati caldi e freddi | Cedar Deep | [mezzogiorno](../../production/qa/evidence/atmosfera-5/cedar_deep_strada_mezzogiorno.jpg), [boscaioli contro concept](../../production/qa/evidence/environments/cedar-deep-ritocchi-concept-2026-12-22.jpg) | Cielo, luce, acqua e vento |
| 4 | **Cedri**: chiome a coni sfaccettati con riga nera su ogni faccia, corteccia a mattoncini, niente radici né muschio al piede | Cedar Deep | le stesse due immagini | Alberi e terreni |
| 5 | **Suolo dei luoghi abitati e strade**: il piazzale dei boscaioli è una distesa liscia color sabbia (il concept ha fango, solchi, pozze, segatura, ciuffi); le strade sono nastri piatti monocolore senza bordo, neri o marroni | Cedar Deep, Stillmere, Pianure | [boscaioli](../../production/qa/evidence/environments/cedar-deep-boscaioli-concept-2026-12-22.jpg), [villaggio a terra](../../production/qa/evidence/environments/stillmere-villaggio-terra-2026-12-22.jpg) | Material Maker (suolo), Ambienti (bordi strada) |
| 6 | **Borgo sotto la rovina** posato su un disco piatto in mezzo al nulla: il concept ha un colle roccioso alto, con la torre che domina | Pianure | [luoghi d'insieme](../../production/qa/evidence/environments/hollow-plains-luoghi-insieme-2026-12-22.jpg) | Ambienti su più livelli |
| 7 | **Piazza, cortile e aia spogli**: mancano banchi carichi, verdure, vasi, tende, piante appese e il disordine vissuto; la pianura attorno è vuota | Pianure | stessa immagine, [piazza](../../production/qa/evidence/environments/hollow-plains-piazza-stretta-2026-12-22.jpg) | Ambienti |
| 8 | **Colore della piazza**: selciato in ombra viola-nero, tetti rossi e blu piatti e ripetuti; il concept ha pietra crema, luce ambra, tegole e paglia variate | Pianure | stesse immagini | Cielo e luce (ombra), Material Maker (tetti e selciato) |
| 9 | **Stillmere senza profondità né calore**: villaggio a terra sparso su un prato liscio, bordo del lago netto e bianco, orizzonte piatto, cielo slavato; il concept ha fasce di nebbia, sagome d'alberi lontane, finestre calde | Stillmere | [villaggio a terra](../../production/qa/evidence/environments/stillmere-villaggio-terra-2026-12-22.jpg), [dall'acqua](../../production/qa/evidence/environments/stillmere-villaggio-acqua-2026-12-22.jpg) | Ambienti (arredo e riva), Cielo e luce (nebbia) |
| 10 | **Case vuote**: stanze senza arredo, pareti e soffitti a tinta unica e scuri | Stillmere, altre case non arredate | screenshot di Valerio del 22/12 | Interni |
| 11 | **Contorni incoerenti**: pesanti su muretti e rocce, a rete nera sulle chiome sfaccettate, assenti altrove | tutte | screenshot di Valerio, [cedri](../../production/qa/evidence/atmosfera-5/cedar_deep_strada_mezzogiorno.jpg) | Ambienti, Alberi e terreni (regola sotto) |

## Regola dei contorni del mondo

Sostituisce la riga sui contorni di props ed edifici nella bibbia visiva. Creature, Wren e paesani non cambiano.

| Categoria | `width` | `distance_gain` | `max_width` |
| --- | --- | --- | --- |
| Edifici e arredi (oggi 0,004 / 0,0009 / 0,022) | 0,003 | 0,0006 | 0,012 |
| Rocce e muretti | 0,002 | 0,0004 | 0,007 |
| Chiome, erba, canne, terreno, strade | nessun contorno | | |
| Tronchi | 0,003 | 0,0005 | 0,010 |

Colore: su rocce, muretti, case e arredi seppia chiaro `#7C5A42` che prende la luce del luogo (Valerio ha visto nero il bordo scuro). Creature, Wren e paesani restano come sono. Valori da confermare sulla GTX.
