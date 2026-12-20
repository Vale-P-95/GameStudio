# Verifica delle conseguenze: le scelte del giocatore contano?

Data: 20 dicembre 2026. Ambito: i quattro file di dialogo in `design/narrative/dialogue/` (prologo, atto I, atto II). Fatta con la skill `gd-narrative-design`, procedimento B, e con il suo script.

Per ripeterla, dalla radice del repository:

```
python3 -I .claude/skills/gd-narrative-design/scripts/dialogue_audit.py .
python3 .claude/skills/game-quest-narrative-architect/scripts/validate_quest_graph.py design/narrative/quests
```

La configurazione dello script è in `docs/design/gd.config.json`.

## Esito dello script

| Controllo | Prima | Dopo le correzioni |
| --- | --- | --- |
| Salti verso titoli che non esistono | 0 | 0 |
| Titoli irraggiungibili | 0 | 0 |
| Variabili scritte e mai lette | 22 su 22 | 16 su 25 |
| Variabili lette e mai scritte | 0 | 2, entrambe scritte dal gioco e non dai dialoghi |
| Scelte senza alcun effetto | 31 | 26 |

Le due variabili lette e mai scritte sono `lands_done` e `vats_promised`: le aggiorna il gioco (terre finite, tini promessi), non un dialogo. Vanno fornite dal sistema delle missioni.

## Variabili scritte e mai lette, classificate

Tipo (a): scelta importante, serve un seguito. Tipo (b): solo registro, da usare per la scheda del personaggio o per lo stato delle missioni. Tipo (c): da togliere.

| Variabile | Tipo | Seguito previsto |
| --- | --- | --- |
| `wild_man_choice` | a | Capitolo 9: l'uomo selvatico accoglie Wren, oppure va liberato dalla pagina. Da scrivere con l'atto III |
| `humbaba_bound` | a | Atto III: se è nel libro, il taglio è ripreso e il bosco è aperto; se è di guardia, entra nel libro solo quando la prima parola della pagina cambia |
| `tessel_read_page` | a | Capitolo 8: a Pulpwater Mill Wren riconosce che Tessel aveva detto il vero |
| `driven_out` | a | Atto III: i villaggi delle Hollow Plains ricevono Wren in modo diverso quando la pagina di Khodumodumo viene riscritta |
| `squonk_left_blank` | b | Stato della pagina dello squonk: una riga, oppure solo il nome |
| `clue_blank_page`, `clue_wild_man_page`, `clue_not_in_register`, `clue_storm`, `clue_brother` | b | Scheda del personaggio al capitolo 8: elenca solo gli indizi che il giocatore ha visto |
| `met_tessel` | b | Stato delle missioni di fazione |
| `fell_quest`, `council_quest`, `elders_quest` | b | Avvio di M-05, M-06, M-07: appartengono al sistema delle missioni |
| `felling_stopped`, `fence_built` | b | Passi interni di M-05 e M-07 |

Nessuna variabile di tipo (c).

## Seguiti aggiunti in questa verifica

| Scelta | Dove si scrive | Dove si legge ora |
| --- | --- | --- |
| Pim mostra le tracce o segue | `s1_landing` | `s1_rest`: Pim spiega perché resta ad ascoltare |
| Kappa vinto con l'inchino o con la lotta | `s2_kappa` | `s4_redactor`: il Correttore lo commenta |
| Dire all'uomo selvatico cosa c'è sulla sua pagina | `s2_wild_man_book` | `s4_wild_man_catalogue` |
| Offerta al leshy | `c5_leshy` | `c5_pact`: Ḫumbaba lo sa |
| Risposta a chi tira i sassi | `c6_belly_opened` | `c6_rest`: Tessel lo commenta |
| Prova del tengu superata | `c7_tengu` | `c7_summit` |

## Scelte senza effetto che restano

Le 26 scelte rimaste sono domande: servono a far parlare un personaggio e non cambiano la storia. È la struttura meno costosa indicata dalla skill ("lineare con battute di colore"), e resta così di proposito. Le scelte che il giocatore ricorderà hanno tutte un effetto: l'uomo selvatico, il patto o la forza con Ḫumbaba, entrare o no nel ventre, i tini.

## I quattro strati per capitolo

Controllo della tabella nella skill (gioco, racconto, mondo, tema).

| Capitolo | Cosa fa il giocatore | Cosa racconta | Cosa mostra del mondo | Tema |
| --- | --- | --- | --- | --- |
| Atto I | Studia, affronta, cataloga | Un apprendista bravo nel suo mestiere | Le pagine sono corte, la gente ne sa di più | Chi scrive la storia di un altro |
| Capitolo 5 | Ascolta, annota, legge ad alta voce | Il mostro fa il suo dovere | Un signore che manda a morire | Il dovere scambiato per ferocia |
| Capitolo 6 | Combatte, apre il ventre | Chi salva viene scacciato | Chi resta si è preso i campi | L'ingratitudine verso chi salva |
| Capitolo 7 | Mette d'accordo otto valli, poi combatte | Il racconto è un piano | Le valli si odiano | L'astuzia contro la forza |

## Cosa non è stato controllato

- I dialoghi non sono stati aperti dentro Godot con Dialogue Manager: lo script controlla la struttura, non che l'addon li compili.
- Le variabili con nome composto, come le note a margine (`add_note`, `has_note`), vanno controllate a mano: lo script non le segue.
