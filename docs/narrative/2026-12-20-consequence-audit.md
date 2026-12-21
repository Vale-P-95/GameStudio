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
| Variabili scritte e mai lette | 19 su 22 | 16 su 25 |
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

## Aggiornamento con l'atto III

Ambito: sette file di dialogo. Fatto con il procedimento A della skill `gd-narrative-design` (tabella delle scelte prima dei dialoghi, in `design/narrative/act3-pulpwater-stillmere-script.md`) e con il suo script.

| Controllo | Esito |
| --- | --- |
| Salti verso titoli che non esistono | 0 |
| Titoli irraggiungibili | 0 |
| Variabili scritte e mai lette | 11 su 42, tutte di tipo (b) |
| Variabili lette e mai scritte | 6, tutte scritte dal gioco e non dai dialoghi |
| Scelte senza effetto | 49: domande e, nello scontro finale, risposte sbagliate che fanno riprovare |
| Compilazione con Dialogue Manager 4.3.0 dentro Godot 4.7.2 | 7 file, 0 errori |

Seguiti pagati con l'atto III: `wild_man_choice` (9.5), `tessel_read_page` (8.1, 8.4, 10.2), `humbaba_path` e `humbaba_bound` (13.3, 13.9), `driven_out` e `answer_to_saved` (12.1, 13.9), `fence_built` (13.9), i cinque indizi `clue_*` (8.5), `heard_gran` (9.2).

Variabili scritte e mai lette che restano, tutte stato delle missioni: `council_quest`, `elders_quest`, `fell_quest`, `first_lines_quest`, `gates_quest`, `ice_quest`, `entered_city`, `first_stitch_cut`, `felling_stopped`, `met_tessel`, `squonk_left_blank`.

Variabili lette e mai scritte, da fornire dal sistema delle missioni: `lands_done`, `vats_promised`, `gran_told` (fine di S-AQ1), `menehune_drums` (S-ST2), `munaciello_way` (S-CA1), `calla_trust` (F-01).

Scelte nuove, tutte con un seguito scritto: tenere o lasciare la brutta copia, quale versione di Tarantasio, la creatura di Lady Ilda, Tessel o i suoi rivali, la rupe o il gorgo, le due rive insieme o separate, il fuoco diviso con Calla, cosa mostrare al Correttore.

### Come ripetere la compilazione

Con Godot 4.7.2 nella radice del repository, dopo un primo `godot --headless --import`, uno script che chiama `DMCompiler.compile_string` su ogni file di `design/narrative/dialogue/` e stampa `errors`. L'importazione aggiunge i file di dialogo a `locale/translations_pot_files` in `project.godot`: quella modifica non va salvata nel repository.

### Conflitto tra due skill, da decidere

La skill `dialogue-manager` chiede la notazione nuova: `$>` per i cambi di stato, `if` senza i due punti. Lo script della skill `gd-narrative-design` riconosce come effetto di una scelta solo le righe che iniziano con `set` e `do`: con `$>` conta come "senza effetto" anche le scelte che un effetto lo hanno (73 anziché 49). I numeri qui sopra vengono da una copia dello script con una sola riga cambiata, `RE_EFFECT = (?:do|set|\$>>?)`. Lo script nel repository non è stato toccato, perché non appartiene alla sessione della trama.

I quattro file di dialogo più vecchi usano ancora `set`, `do` e i due punti. L'addon li compila senza errori, ma segna `set` e `do` come superati.


### Conflitto risolto

Su indicazione del coordinatore, lo script della skill nel repository ora riconosce `$>` e `$>>` (nota in `docs/SKILLS.md`), e i quattro file di dialogo più vecchi sono stati convertiti alla notazione nuova insieme alle loro sceneggiature. Dopo la conversione: stessi numeri della tabella qui sopra, e 7 file compilati con 0 errori dentro Godot. Nel documento Claude le schede 8 e da 11 a 13 mostrano ancora la notazione vecchia: fa fede la copia nel repository.
