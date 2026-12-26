# Menu, audio, inventario, viaggi

Stato al 25/12/2026, ore 16 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- Menu e sottomenu con gamepad (D-067), suoni in sincrono, luoghi e armi che suonano (PR 712), raccolte, scrigni.
- Interni: 115 stanze visitabili. Con la PR 756, 30 arredate da capo (5 nuove: mulino di pietra, granaio tondo, cartai) e 14 allargate.
- Musica: temi di Stillmere, Cedar Deep ed Eight Vales nel gioco. Da rifare Narrows (fruscio) e Scrivenhold (monotona), da fare Stillmere B: prompt e filmati pronti, si generano dal 22 gennaio 2027 (scelta di Valerio). Hollow Plains e Floe aspettano il giudizio di Valerio ([identità](../../design/audio/identita-musicale.md)).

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
- Interni, difetti minori: pietre del focolare chiare in `cd_root_hut`; solo uno dei due granai tondi si apre.
- Raccolte: mancano Eight Vales, Hollow Plains, Scrivenhold e i pezzi nelle case di Stillmere.
- Suoni nuovi non ancora ascoltati nel gioco.
- Idee approvate in pausa: I-139, 140, 141, 144, 146, 149, 151, poi I-60 e I-73.
- Non esiste ancora un sistema per la musica di combattimento: il brano c'è, manca chi lo fa partire.

## Prossimo passo
Verificare la PR 544 a schermo.

## Dove leggere
- [interni](../../assets/art/3d/environments/hollow_plains/interiors/README.md)
- [audio](../../design/audio/direzione-audio.md)
- [interfaccia](../../design/ui-ux/)
- [scrigni](../../design/mechanics/scrigni-e-ricompense.md)
- [idee](../IDEAS.md)
