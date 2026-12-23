# L'incontro con il leshy

23 dicembre 2026 · Specifica dell'incontro costruito in Godot a Cedar Deep (Lower Forest, scena 5.2)

**In una frase.** Il bosco riporta Wren da dove è entrata finché non lascia pane e sale sul ceppo o non mette il cappotto al rovescio; il leshy guarda, indica la parte sbagliata e non combatte mai.

Fonti: [incontri-cedar-deep.md](incontri-cedar-deep.md) §2, la scena 5.2 di [act2_cedar_deep.dialogue](../narrative/dialogue/act2_cedar_deep.dialogue), i luoghi C04b–C04j di [cedar-deep-level-design.md](../levels/cedar-deep/cedar-deep-level-design.md), la scheda in [cedar-deep.md](../bestiary/schede-dettaglio/cedar-deep.md).

## Il giro

| Cosa | Valore | Dove si regola |
| --- | --- | --- |
| Il giro | Cerchio di 120 m di raggio attorno al ceppo | `arenas` del layout |
| Quando Wren è persa | Appena è 16 m dentro il bordo | `INSIDE` |
| La nebbia | Comincia a 14 m dal bordo e al bordo copre tutto | `MIST_DEPTH` |
| Dove si riesce | Sulla strada da cui si entra, girati verso l'indizio non ancora letto | `ENTRY_PATH` |
| Un indizio nuovo | Ogni 90 s di giro | `CLUE_EVERY` |
| Un'offesa (colpire lui o un albero vivo) | +90 s al prossimo indizio, mai oltre 180 s | `OFFENCE`, `LONGEST_WAIT` |

Il cambio di luogo avviene quando non si vede più niente, Wren compresa: nessuno stacco. Chi riposa o viaggia esce dal giro; gli indizi già usciti e letti restano, anche nel salvataggio (`leshy_clues`).

## Gli indizi, in quest'ordine

| Tempo | Indizio | Luogo | Cosa scrive |
| --- | --- | --- | --- |
| 90 s | Briciole e sale sul ceppo | C04c | riga `offering`: da qui il ceppo si può usare |
| 180 s | Erba schiacciata dalla sagoma di un uomo, in pieno sole | C04g | appunto `no_shadow_mark` |
| 270 s | Un cappotto appeso al rovescio | C04e | riga `inside_out`: da qui si può girare il cappotto, lì o al ceppo |
| 360 s | Muschio strappato ad altezza d'uomo | C04f | appunto `moss_on_bark` |

Un indizio si legge guardandolo da vicino (4,2 m) per 0,8 s. Compare solo dove Wren non sta guardando. Chi ha parlato con la moglie del boscaiolo (C04b) conosce già tutte e due le vie d'uscita e può usare il ceppo subito.

## Il leshy nel giro

- **Compare** crescendo dall'erba tra i tronchi, da 25 a 34 m, dove Wren può vederlo. Resta al massimo 26 s; torna dopo 10–18 s.
- **Mai più vicino di 20 m**: se Wren si avvicina, torna piccolo come un filo d'erba.
- **Non fa ombra.** Guardarlo per 1,2 s scrive la riga `no_shadow`.
- **Svia**: quando Wren lo guarda, indica il punto opposto all'indizio da trovare. Chi se ne accorge sa dove andare. Se dalla sua posizione il gesto non può puntare giusto, cammina dietro il tronco vicino.
- **Colpito**: la lama passa nel muschio (`Part`), lui non c'è più. Non perde niente, e nemmeno Wren.

## Le due uscite

| | Pane e sale | Cappotto al rovescio |
| --- | --- | --- |
| Dove | Al ceppo | Al ceppo, o dal cappotto appeso (C04e) |
| Cosa fa | Compare dall'altra parte del ceppo, guarda il pane a lungo, lo annusa, si fa da parte, si inchina e sparisce | Ride senza suono e sparisce |
| Il sentiero | Si apre dove stava | Si apre |
| I tre boscaioli | Escono da dove stava e tornano dalla moglie | Non escono |
| Salvataggio | `leshy_offered = true` | `leshy_offered = false` |

In tutti e due i casi `leshy_path_open = true` e il giro finisce. Al ceppo compare «Scrivi il leshy nel Bestiario»: lo decide chi gioca, nessuno lo chiede. Il leshy non lascia un passaggio.

## I gesti

`Idle`, `Watch`, `Walk` (1,02 m/s), `Palm`, `Mislead`, `Regard`, `StepAside`, `Laugh`, `Part`, `Vanish`, `Bow`. I gesti nella scena seguono l'inizio della riga del copione: un test avvisa se una di quelle righe cambia.

## Dove si regola

`src/gameplay/creatures/leshy/leshy.gd` (gesti, crescita, passo), `src/levels/cedar_deep/leshy_scenes.gd` (giro, visite, patto), `leshy_clues.gd` (indizi), `leshy_mist.gd` (nebbia), `data/leshy_woodcutters.json` (i tre boscaioli).

Suoni: `sfx_leshy_presence_01`, `_laugh_01`, `_path_turn_01`, e i tre scelti da Valerio il 23 dicembre, `_struck_01` (0,05 s di `Part`), `_sniff_01` (4,1 s di `Regard`), `_step_01` (0,6 e 1,9 s di `StepAside`). A ogni ritorno sulla strada se ne sente uno lontano, a turno, dalla parte dell'indizio da trovare: `_woodpecker_01`, `_brook_01`, e `_voices_01` quando ci sarà.

## Differenze dal progetto, da decidere

- **Il cappotto "in qualunque punto del giro"**: oggi si gira al ceppo o al cappotto appeso, perché Wren non ha ancora un gesto suo per farlo ovunque, né un cappotto che si veda al rovescio.
- **Quattro indizi e non sei**: il [level design](../levels/cedar-deep/cedar-deep-level-design.md) §3.2 ne elenca sei. Mancano il segno d'ascia e le voci dei boscaioli, che è un suono; il muschio al contrario è diventato muschio strappato ad altezza d'uomo.
- **Le voci dei boscaioli** tra i suoni dei giri: da rifare; entrano da sole quando c'è il file.
- **Il pane** non consuma un oggetto: nessun personaggio vende ancora pane e sale, e il giro non deve bloccare chi ne è privo.
- **I boscaioli e la moglie** usano figure dei villaggi, in attesa di figure loro.
