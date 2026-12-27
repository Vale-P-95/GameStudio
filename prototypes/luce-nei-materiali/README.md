# Luce nei materiali (prototipi)

PROTOTIPO, NON PER LA PRODUZIONE. Il gioco non carica nulla da qui (`.gdignore`).

**Ipotesi.** Se ogni vertice sa quanta materia c'è fra lui e l'aria aperta in ogni direzione (quattro numeri, 4 byte, calcolati una volta), foglie, prato, ghiaccio, stoffe e pelo possono lasciar passare la luce con il colore giusto, calcolato dalla materia e non scelto a mano.
**Stato.** In prova. Letteratura in `docs/ricerche/luce-nei-materiali/`.

| Cartella | Esito | Nota |
|---|---|---|
| `chiome/` | **vince** al secondo giro: masse in luce e in ombra al posto di un blocco | portata in `src/`, spenta (`light-in-matter`) |
| `prato/` | **vince** con il sole basso, se cambia anche il suolo | portato in `src/`, spento; la versione del gioco non è più scura |
| `stoffe-cera/` | **vince** su vela, tenda, lanterna e candela | secondo giro sui modelli del gioco; per portarlo servono superfici separate nei modelli |
| `neve-ghiaccio/` | pareti e cristalli meglio di oggi e spenti al buio | secondo giro: arco e ghiaccioli al crepuscolo perdono ancora; neve quasi uguale |
| `pelo-piume/` | buono in controluce sulle creature | perde sui capelli di Wren e sul tarabuso |
| `rimbalzo/` | piccolo e credibile | sull'erba vira al grigio-verde; porta in controluce troppo scura |
| `pelle/` | nessun guadagno sul viso di Wren, solo le orecchie delle creature | da non portare nel gioco per Wren |
| `riferimento/` | la verità: simulazione esatta della luce e prove | da qui viene `comune/light_path_v2.gdshaderinc` |

I prototipi del primo giro usano `comune/light_path.gdshaderinc` (v1), che il riferimento ha smentito sul bagliore delle chiome. Il lavoro nuovo usa la v2.

## Difetti trovati dal controllo matematico, da correggere prima di portare nel gioco

1. Pelle: con le lampade la distanza viene letta come penombra e la pelle vira al rosso.
2. Foglie (giro 1), piume, pelo e pelle: luce riflessa più luce che passa può superare quella che arriva. Serve un limite unico, `T *= min(1, min((1-R)/T))`.
3. Neve: il colore viene applicato due volte alla luce che la attraversa.
4. Ghiaccio, neve, pelo, piume: il campo è sbagliato su modelli ingranditi.
5. Stoffe: valori negativi possibili su carta molto chiara; niente luce avvolgente sui fogli sottili.
6. `LIGHT_VERTEX` sposta anche le lampade: va usato solo con il sole.

I punti 2, 4, 5 e 6 sono corretti nel secondo giro di ghiaccio e stoffe e nella versione del gioco di chiome e prato. Restano aperti in `pelle/`, `pelo-piume/`, nella neve e in `rimbalzo/`.

## Regole per ogni prototipo

- Il colore della luce che passa si calcola dalla materia, mai scelto a mano.
- Non deve sembrare emissione: di notte e in ombra piena è zero.
- A mezzogiorno con il sole di fronte la luminosità media resta entro il 5% da oggi.
- I tre toni di `storybook_ramp` restano per la luce riflessa.
- Ogni cartella ha il suo `project.godot`; `comune` è un collegamento simbolico. I modelli del gioco vanno copiati in `tmp_assets/` (non in git).
