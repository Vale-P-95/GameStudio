# Eight Vales

Stato al 25/12/2026, ore 16 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- **Ricomposta sulla tavola (26/12):** borgo inquadrato come la tavola 06 (`gen_village.py`, `extra_borgo.py`): terrazze strette, scala in diagonale, forno accanto al ruscello, mulino a sinistra, casa da tè al centro. `place_props.py` non va rilanciato: `props_placed.json` è corretto a mano. A destra resta il pendio di abeti: per aprire il vuoto della tavola bisogna abbassare la cresta est. Prima e dopo: `production/qa/evidence/environments/eight-vales-tavola-2026-12-26.jpg`.
- Cielo e sfondo lontano (26/12): catene innevate cotte nel cielo al posto delle montagne modellate (69 MB di memoria video in meno); cumuli. Si regola in `tools/art/sky/ranges/eight_vales.py` e nel blocco `range` dei preset di luce ([tecnica](../TECNICHE.md#nuvole-e-sfondi-lontani-cotti-con-la-luce)).
- Cortecce nuove con rilievo vero su ginkgo, glicine, ginepro, cedri (variante propria), pini di rupe aceri (due varianti proprie), ciliegi, gelsi, frutteto e albero dei desideri: [elenco](../../design/art/cortecce-per-terra.md).
- Erba alleggerita, risaie, pinnacoli, poderi e mercato, scrigni.
- Roccia scavata dietro le cascate, valle coltivata, eremo del campanaro, acqua al mulino (PR 753).
- Luce portata verso le tavole: più contrasto e verdi più profondi, cielo più azzurro.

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
