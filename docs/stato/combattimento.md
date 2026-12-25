# Combattimento

Stato al 25/12/2026. Valerio ha chiuso qui il tema: niente nuove sessioni sul combattimento, si riprende più avanti insieme alla trama.

## Stato
Punti del [piano approvato](../../design/mechanics/piano-sistema-combattimento.md) (D-058):

| Punto | Stato |
| --- | --- |
| A1. Parte sottolineata in oro (I-134) | nel gioco |
| A2. Postura che si legge sul corpo (I-135) | nel gioco |
| B1. Colpo basso da saltare (I-136) | nel gioco, sulla spazzata di coda di Tarantasio |
| B3. Aiuti regolabili, "Pagine a matita" | nel gioco |
| B4. Aggancio delle singole parti e avviso degli attacchi fuori schermo (I-98) | nel gioco |
| B5. Scontri di gruppo (I-137) | nel gioco con la PR 765 |
| B6. Quota (I-138) | non nel codice |

Famiglie d'arma: asta, lama, fionda, arco, mazza, correggiato, uncino, attrezzi doppi e balestra.

## Decisioni e perché
- L'arma va in mano solo per scelta del giocatore (T, o cambio arma tenuto premuto).
- Attacca una creatura alla volta, due solo in quattro terre: con tre insieme i colpi si sovrapponevano. Regole e numeri in [scontri-di-gruppo.md](../../design/mechanics/scontri-di-gruppo.md).

## PR
- Unite: 632, 635, 655, 570, 681.
- Scontri di gruppo: 765.

## Problemi aperti
1. **Prova di Valerio**: dieci minuti contro hodag e Tarantasio (I-46). I numeri sono provvisori.
2. **Gruppi veri**: nelle terre le creature che combattono sono tutte sole, quindi i turni si vedranno solo con le nidiate. Mancano il cedimento dei piccoli dopo 3-4 colpi e l'azione del racconto che calma il gruppo.
3. **Quota**: nessuna risposta verticale, nessun ritiro se Wren è irraggiungibile.
4. **Ostacoli**: le creature vanno dritte verso Wren e non aggirano muri, burroni e acqua.
5. **Corpi vicini**: le creature si evitano, ma a tratti due corpi si toccano ancora.
6. **Presa delle armi**: al 24/12 la balestra da caccia risultava impugnata male. Da ricontrollare ogni arma, in mano e riposta, con ogni vestito: l'ultima misura è sul solo vestito base, prima del Wren nuovo.
7. **Gesto di estrazione** solo per la lama; le altre armi cambiano di mano subito.
8. **Suono di pennino** quando una parte si sottolinea.

## Prossimo passo
Nessuno finché Valerio non riapre il tema. Poi: la prova di dieci minuti, prima di aggiungere altro.

## Dove leggere
- Scontro di gruppo, misurato o filmato: `tools/godot/group_fight.tscn`
- Ogni attacco contro Wren: `tools/godot/fight_audit.tscn`
- Arma contro corpo e polsi: `tools/audit/wren_weapon_fit.gd`
