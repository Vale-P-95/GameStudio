# L'incontro con l'uomo selvatico

23 dicembre 2026 · Specifica dell'incontro costruito in Godot a Stillmere (Wild Man's Woods)

**In una frase.** Ferma Wren sotto la quercia, si avvicina ad annusare, insegna a leggere le tracce e torna a casa con la clava in spalla; chi lo colpisce prende uno spavento, non una ferita.

Fonti: la scheda in [stillmere.md](../bestiary/schede-dettaglio/stillmere.md) (movimento, prova di rispetto, spavento), la sezione 5 di [incontri-e-bestiario.md](incontri-e-bestiario.md), le scene 2.1, 2.2 e 4.2 di [vertical_slice.dialogue](../narrative/dialogue/vertical_slice.dialogue) e i luoghi S07b e S07c di [stillmere-level-design.md](../levels/stillmere/stillmere-level-design.md).

## Dove sta e cosa dice

| Quando | Dove | Conversazione | Come si apre |
| --- | --- | --- | --- |
| Primo incontro | In piedi alla Boundary Oak (S07b) | `s2_wild_man` | Da sola, entrando nel luogo; poi con il tasto per parlare |
| Dopo aver insegnato le tracce | Seduto su un ontano caduto nella radura (S07c) | `s2_wild_man_book` | Tasto per parlare |
| Kappa nella pagina, Tarantasio ancora libero | Radura | `s4_wild_man_advice`, una volta sola | Tasto per parlare |

Finita la prima conversazione prende il sentiero verso casa a 1,1 m/s: Wren può seguirlo. Se Wren si allontana più di 45 m da lui e dalla radura, lo ritrova già seduto.

`Slice.teach("tracking")` segna nel salvataggio che Wren conosce le tracce (`tracking_taught`). Oggi serve solo alla storia: la pista del cervo si vede già.

## I gesti nella conversazione

| Riga | Gesto |
| --- | --- |
| "Stop there" | Studia: testa bassa, peso sulla clava, mano aperta; intanto cammina fino a 1,3 m da Wren |
| "He leans in and smells..." | Si china e annusa capelli, colletto e mani |
| "First watch where it drinks", "Look low" | Insegna: indica a terra, poi l'acqua lontana, e pianta la clava |
| Le altre sue righe | Parla con la mano libera |
| Quando parla Wren | Studia |

I gesti sono legati al numero della riga: un test avvisa se qualcuno aggiunge o toglie righe al copione.

## Se Wren lo offende

- **Un colpo a vuoto entro 4 m**: si fa grande, come avviso. Il secondo entro 12 s è un'offesa.
- **Un colpo a segno**: offesa subito. Non perde nulla e non barcolla.
- **Lo spavento** (`Scare`, 5,6 s): alza la clava, la batte a terra a 1,02 s e le foglie cadono (è il segnale), poi si allarga e urla a 1,9 s. Entro 5 m l'urlo spinge Wren indietro a 7 m/s, senza togliere salute.
- **Dopo**: non parla finché Wren non riposa o non passa un giorno. Il resto riprende da dove era: nessuna conversazione si perde.

## Dove si regola

`src/gameplay/creatures/wild_man/wild_man.gd` (portata e forza dell'urlo, tempo dell'avviso, passo), `leaf_fall.gd` (foglie), `src/levels/stillmere/wild_man_scenes.gd` (luoghi, gesti, conversazioni).

Suoni scelti da Valerio: `audio/sfx/sfx_wild_man_sniff_01.wav`, `_club_01` e `_grunt_01`. Manca l'urlo, che entra da solo quando c'è il file `_shout_01`.

## Fuori da qui

- **La scelta 4.5** (catalogarlo o lasciarlo): passa dal Redactor ed è in sospeso con la Cancelleria (D-046). Le pose sono pronte: `Yield` (clava posata, testa china) e `SitIdle` (clava sulle ginocchia).
- La sua pagina nel Bestiario e il "non entrare con l'arma in mano": oggi Wren non ha un'arma riposta o sguainata, quindi conta il colpo a vuoto.
