# Hollow Plains: granai e mulino (nota di livello, come costruita)

Aia a ovest del Villaggio Vuoto (zona `granary_yard`), circa x da -142 a -105, z da 265 a 318 (X est, Z sud).
Fonti: `zones/granai.json`, `hollow_plains_granai.py`, `rotten_board.gd`, `hollow_plains_gathering.json`.

## Schema (indicativo, nord in alto)

```text
              [granaio tondo, da solo]
 [granaio chiuso]
        ||  passerella       (aia)          [botola -> cantina]
 [granaio aperto, offerta]
                                              [forno HP02c]  erbe
             [mulino, ballatoio]        [casa col solaio, offerta]
```

## I luoghi e a che cosa servono a Wren

| Luogo | Posizione (x, z) | Per Wren |
| --- | --- | --- |
| Aia | -122, 287 | Spazio aperto al centro, con terra battuta, carri, balle e sacchi intorno. |
| Granaio ovest sud (aperto) | -136, 292 | Salita con scala al piano (2,2 m); dentro, `offering_granary` (2 offerte). |
| Granaio ovest nord (porta chiusa) | -136, 282,5 | Scala e piano; serve da secondo capo della passerella. |
| Granaio tondo isolato (aperto) | -126,5, 272 | Scala e interno visitabile, a nord dell'aia. |
| Mulino col tetto di paglia | -132, 307 | Verticale di riferimento; ballatoio a 4 m come punto di vista. Porta chiusa. |
| Forno sotto la tettoia | -110, 297 | Riposo (`HP02c`, raggio 5 m), con una luce calda alla bocca. |
| Casa col solaio marcio | -113, 314 | Salita al solaio (2,35 m); `offering_loft` (3 offerte) e l'asse che cede. |
| Botola della cantina | -111, 283 | Ingresso a una stanza interna. |
| Erbe | -106,5, 299 | `herbs_oven` (2 erbe), vicino al forno, sul lato est. |

## Percorsi

- **Scale:** una per ciascuno dei tre granai, una per il mulino, una nella casa col solaio.
- **Passerella:** unisce i piani dei due granai ovest (stessa quota), con parapetti sui due lati; si percorre nei due sensi.
- **Ballatoio del mulino:** ci si sale dalla scala sul fianco, dove il parapetto ha il varco. La vista prevista
  (`mulino_vista`) guarda a est.
- **Forno:** riposo sotto la tettoia. Nota del punto: "Il forno ancora tiepido: si riposa sotto la tettoia".
- **Cantina:** la botola porta alla stanza `barn_cellar`, riusata (non ne ha una propria).
  **Non è un passaggio:** non attraversa la zona e non collega due punti diversi dell'aia.

## L'asse marcia

- Si trova nel solaio (-111,15, 314,1, quota 22,48), sopra un buco nel tavolato.
- Al primo passo si piega per 0,45 s, poi cede: Wren cade al piano terra, **2,35 m, senza danno**
  (la soglia di caduta in `player_stats.gd` è 6 m).
- Torna al suo posto dopo 14 s più il tempo di caduta; se qualcosa occupa il punto, aspetta.
- Il buco è largo 0,9 m (Wren è largo 0,7 m). Ai due lati lunghi il tavolato è solido: l'asse si può aggirare.

## Lettura dello spazio

- Il mulino è il riferimento alto dell'aia, coerente con la regola delle poche verticali isolate del design di livello.
- Inquadrature di controllo in `granai.json`: `granai`, `granai_aia`, `granai_alto`, `mulino`, `mulino_vista`,
  `forno`, `solaio`.
- Test esistente: `tests/integration/levels/test_hollow_plains_granary_walk.gd` (scale, passerella, porta del
  granaio tondo, asse, botola), tutto superato.

## Arredo dalle tavole di dettaglio

Muri a graticcio, intonaco rotto e assi (con un cancello), tettoia di paglia, montacarichi, carro rotto, catasta,
panni stesi, macina, mola, carriola, forcone, cesto e secchio del grano. Due case (`house_thatch`, `house_a`,
senza interno) chiudono l'aia a nord est e verso il mulino, come nella tavola 3.

## Cosa non è ancora fatto

- `HP02c` non ha quest, dialoghi né lore collegati.
- Il file della zona non colloca incontri né creature.
- Nessuna cantina dedicata ai granai: si usa `barn_cellar`.
- Il mulino non ha interno (porta chiusa); il granaio ovest nord non si apre.
- Lo script dell'asse muove solo la tavola e la collisione: nessun suono né polvere.
