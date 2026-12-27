# Eight Vales

Stato al 25/12/2026, ore 16 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- **Collaudo a piedi (26/12):** le aiuole del tè ora fermano Wren, l'arco fasciato sta sul piano fra le due scarpate invece che sul bordo, la cassa del ponte rosso non sfiora più il sentiero.
- **Superfici con volume (26/12):** intonaco avorio e pietra di campo; pareti di ardesia, muretti e sassi con strati veri, fango delle risaie. Costo sul PC da misurare ([tecnica](../TECNICHE.md#atlante-con-volume-e-rocce-della-libreria)).
- **Montagne (26/12):** due cime alte 31 gradi riempivano il cielo a destra del borgo come un muro grigio. Ora fra 17 e 28 gradi di bussola la catena si abbassa e le cime stanno staccate, con cielo e cumuli attorno; oltre i 32 gradi risale, con una vetta innevata sopra le risaie. Prima e dopo: `production/qa/evidence/environments/eight-vales-montagne-2026-12-26.jpg`.
- **Vita negli ambienti (26/12):** gru e rondoni sopra le terrazze, nibbi, carpe e rane dove c'è acqua, polline dei pini, api al glicine, lanterne, parasoli e nastri mossi dal vento. Dati in `src/levels/life/`, `src/levels/wildlife/data/` e `src/levels/kit/data/sway/` ([tecnica](../TECNICHE.md#vita-dellaria-stormi-pulviscolo-sciami)). Costo sul PC da misurare.
- **Muri e muschio (26/12):** i muri di terrazza sono bastioni brevi e curvi, con torrioni, parapetti inclinati lungo le scale e 12 affioramenti di roccia; il muschio sul ciglio è a cuscini staccati invece del cordone continuo (`late_vales_muri.py`: `mountain_retain_300_straight/_b/_c/_round/_ramp/_crag`). Sette case ingrandite fra 1,08 e 1,15, nessuna spostata. Camini, travicelli e altri pezzi staccati riattaccati. Restano: case meno fitte che nella tavola, muro alto due file sotto la casa da tè, montagne di fondo poco definite, conci del basamento della casa da tè con luce fra le pietre.
- **Secondo passaggio sulla tavola (26/12):** a destra si apre il vuoto (terreno abbassato, abeti tolti), case di tre quarti su bastioni ad angolo, una sola scala larga in diagonale con parapetti di pietra, casa da tè a scala 1,42 con ponte coperto e padiglione più grande, più lastricato e meno verde. Restano lontani dalla tavola: montagne alte e innevate dietro, luce meno dorata, verde acceso sotto il mulino.
- **Ricomposta sulla tavola (26/12):** borgo inquadrato come la tavola 06 (`gen_village.py`, `extra_borgo.py`): terrazze strette, scala in diagonale, forno accanto al ruscello, mulino a sinistra, casa da tè al centro. `place_props.py` non va rilanciato: `props_placed.json` è corretto a mano. Prima e dopo: `production/qa/evidence/environments/eight-vales-tavola-2026-12-26.jpg`.
- Cielo e sfondo lontano (26/12): catene innevate cotte nel cielo al posto delle montagne modellate (69 MB di memoria video in meno); cumuli. Si regola in `tools/art/sky/ranges/eight_vales.py` e nel blocco `range` dei preset di luce ([tecnica](../TECNICHE.md#nuvole-e-sfondi-lontani-cotti-con-la-luce)).
- Nuvole (27/12): una dozzina di forme diverse che nascono, viaggiano col vento e si sciolgono; non più una striscia fissa. Si regolano nel blocco `clouds` dei preset di luce ([tecnica](../TECNICHE.md#nuvole-che-vivono)). Costo sul PC da misurare.
- Cortecce nuove con rilievo vero su ginkgo, glicine, ginepro, cedri (variante propria), pini di rupe aceri (due varianti proprie), ciliegi, gelsi, frutteto e albero dei desideri: [elenco](../../design/art/cortecce-per-terra.md).
- Erba alleggerita, risaie, pinnacoli, poderi e mercato, scrigni.
- Roccia scavata dietro le cascate, valle coltivata, eremo del campanaro, acqua al mulino (PR 753).
- Luce portata verso le tavole, rivista il 26/12 sulla scena ricomposta: prati e muschi verde oliva invece che acidi (`leaf` nel blocco `grade`), pietra più calda, cielo più chiaro.
- Chiome e foglie più piene e dettagliate da vicino: ginkgo a ventaglio, glicine, ortensia, ginepro, cachi, erba rossa, aceri, ciliegi, frutteto e gelso ([scheda](../TECNICHE.md#chiome-a-rametti-dal-bordo-ritagliato), 26/12). Misurato sul PC: nessun costo percepibile (da -0,33 a +0,13 ms di media).
- Luce, ombra e nervature nelle chiome (cedri, aceri rossi, ginkgo): fatto e misurato sul PC, nessun costo ([scheda](../TECNICHE.md#toni-di-luce-ombra-e-singola-foglia-nelle-chiome), 26/12).
- Alberi non più fatti con lo stampo (cedri, querce, glicini e cachi): sagoma e verde propri per ogni albero, radici che seguono il terreno, rami raccordati al tronco ([sagoma](../TECNICHE.md#una-sagoma-per-ogni-albero), [radici](../TECNICHE.md#radici-e-raccordi-aggiunti-ai-modelli-finiti), 27/12). Millisecondi da misurare sul PC.
- **Acqua (26/12, PR 840):** risaie con acqua ferma sopra il fango (`WATER_LOOK` in `rice_banks.gd`), fiume e polle più limpidi; cascate invariate.

## Decisioni e perché
- L'erba fuori dalle distanze di dissolvenza non viene calcolata: stessa immagine (0,05% di pixel diversi), meno lavoro.

## PR
- Unite: 560, 564, 573 (pinnacoli e oggetti variati), 753.

## Problemi aperti
- Collisioni di rastrelliere e legna; sentieri, lanterne sulle scale, prato mosso; ciglio dei muretti di risaia.
- Scale interne (26/12): tutte a misura di Wren. La casa col balcone sale ad angolo, con le alzate tinte d'indaco sempre più scuro; casa da tè e mulino sbucano in un vano aperto nel soffitto. Controllo: `tools/godot/stairs_check.gd`.
- Gola vicino al limite di 16,7 ms.

## Prossimo passo
Vedi STATO.md nella cartella condivisa ambienti/eight-vales.

## Dove leggere
- [livelli](../../design/levels/eight-vales/)
