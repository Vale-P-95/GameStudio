# Stillmere e la Sentina di Wyrmcrest

Stato al 25/12/2026, ore 16 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- Cortecce nuove con rilievo vero sui primi due alberi (ontano alto e salice); gli altri alberi della terra sono da rifare: [elenco](../../design/art/cortecce-per-terra.md).
- Terra giocabile con menu di partenza, prime scene, suolo mosso, sentieri vestiti, incontro con il kelpie alle Whisper Reeds, scrigni posati.
- La Sentina (dungeon di Wyrmcrest) ha ambienti interni ed esterni, archi fioriti e intagli (PR 734 e 752).
- Acqua bassa sotto le palafitte (`village_fen.py`), due case a scafo su pali, torbiera con pontile e barca (`extra_still.py`).

## Decisioni e perché
- Meccaniche del dungeon rimandate, nessuna scelta della leva nella Gola, nessun legame con inchiostro o trama nelle tavole (Valerio; finora scritto solo negli appunti del thread).
- La scena 1.3 (sangue nero) resta fuori finché la trama non è decisa.

## PR
- Unite: 477, 532, 558, 734, 752, 753, 771.

## Problemi aperti
- Kelpie: in 1080p il limite di 16,7 ms è rispettato in media e al 95%, non al 99%; in QHD no.
- Sentina non misurata in QHD (PC).
- Video della partenza mai mandato a Valerio.
- Lavatoio, reti e nasse accanto al molo sopra l'acqua (controllo di posizionamento, PR 696).

## Prossimo passo
Misurare in QHD; zoccoli del kelpie sul terreno (thread ancora al lavoro). Dopo le meccaniche: collegamento Sentina-Stillmere, suoni, rifiniture del boss.

## Dove leggere
- [level design](../../design/levels/stillmere-level-design.md)
- [Sentina](../../design/levels/stillmere/dungeon-sentina-wyrmcrest.md)
- [incontro con il kelpie](../../design/mechanics/incontro-kelpie.md)
