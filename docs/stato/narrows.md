# The Narrows: stato del porto

Aggiornata al 30/12/2026, sul ramo del gioco `claude/project-thread-so3ybj` (571f4992). Aspetto: [direzione artistica](../../design/art/art-direction.md). Mappa e scelte: D-072..D-092 in [DECISIONS](../DECISIONS.md). I percorsi citati sono in quel ramo.

**Scena da giocare:** `src/levels/narrows_porto/zone/narrows_zone.tscn`. Le misure stanno solo in `tools/blender/narrows_porto/pianta.py` e `zone/zone.py`: si cambiano lì e si riesporta.

## 1. Che cosa c'è

"Finito" vuol dire modello e materiali definitivi. "Da vedere" vuol dire che manca il parere di Valerio.

| Zona | Parte | Stato |
| --- | --- | --- |
| Porto | Loggia, porta, rimessa, tre case, banchina, scala, scivolo | Finiti |
| | Torre con scala a giro, gru a manovella, due barche, cengia, protezioni dei tetti | Finiti, approvati |
| | Corderia e vedetta con corno | Finiti, approvati; suono del corno provvisorio |
| | Orti con quattro piante da raccogliere | Finiti; piante approvate, orti da vedere |
| | Scaletta, discesa agli scogli, spiazzo dei sacchi, massi della spiaggia | Finiti, da vedere |
| | Interni di casa, rimessa, loggia, locanda | Finiti, vanno bene per il momento |
| | Esterno di locanda e veleria, ponte di corda, pontile della spiaggia, panca | **Grigi** |
| A. Cantina del mare | Cantina, casotto, montacarichi | Finiti, da vedere |
| B. Cava e pineta | Cava | Finita, da vedere |
| | Cancello dello scivolo | **Grigio** |
| C. Secca del relitto | Relitto, secca, zattera | **Grigi**; tavole approvate |
| Natura | Rupe, spiaggia, piante, pini, tre alberi nuovi | Finiti; da scegliere quali pini sostituire |
| Mare e meteo | Acqua, riva bagnata, pioggia, coperto, foschia | Nel gioco; la pioggia non parte da sola |
| Luci | Mezzogiorno e tramonto | Tarati, approvati |
| | Alba, notte | **Provvisorie**, da rifare sulla tavola |
| | Pomeriggio, mareggiata | Da confrontare con la tavola |

## 2. Problemi aperti

1. **Fluidità:** sotto i 60 fps in spiaggia, alla porta e nella cava ([dati](grafica-prestazioni.md)).
2. **Telecamera** che in due punti degli orti finisce addosso a Wren o a un palo; scatto ai gradini della gru.
3. **Erba di marea** troppo scura in mano, **agrifoglio** semitrasparente.
4. **Prova dei sacchi** rossa: verifica lo spazio per spada, capriola e telecamera.
5. **Roccia staccata** dal muro della torre, lato mare: ricontrollare dopo il muro pieno.
6. **Mai provati sul PC:** scala della torre, discesa, note della mappa, suoni.

## 3. Prossimi passi, in ordine proposto

1. Pareri di Valerio dopo aver giocato.
2. Ombre del sole e lanterne della porta.
3. Parti grigie, una alla volta: pontile della spiaggia, poi secca con relitto, esterni di locanda e veleria, ponte, cancello, zattera, panca.
4. Alba, notte, pomeriggio e mareggiata, confrontati con le tavole.
5. **Dopo il porto** (D-087): molo vecchio, saline, ciglio e mulino. Per ognuna sì al grigio, modello, misura.

## 4. Come si chiude una parte

Ordine di lavoro in [REGOLE](../REGOLE.md) §3.4. Una parte del porto passa a "finita" quando:

- ingombri e passaggi coincidono con il grigio approvato e i percorsi si fanno avanti e indietro;
- collisioni e protezioni si vedono: niente barriere invisibili;
- c'è il confronto con la tavola a mezzogiorno e al tramonto;
- le voci "costo" e "memoria" sono misurate, oppure segnate come mancanti;
- questa tabella è aggiornata.

## 5. Dove leggere

| Che cosa | Dove |
| --- | --- |
| Edifici, materiali, piante, acqua, luce | [Schede delle tecniche](../TECNICHE.md) |
| Zone, relitto, ampliamento, alberi | `design/levels/narrows/`, nel ramo del gioco |
| Tavole e prompt | `assets/ai-generated/prompts/`, file con `narrows` dal 27/12 in poi |
| Prove visive | `production/qa/evidence/narrows-porto/` |

La terra di The Narrows precedente resta nel repository solo come magazzino di pezzi (D-079).
