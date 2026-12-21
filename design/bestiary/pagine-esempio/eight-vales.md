# Pagine d'esempio del Bestiario: Eight Vales

Stato: Draft, esempio per l'interfaccia. Sei pagine delle Eight Vales da usare come dati di prova per il Bestiario in Godot (`BestiaryPanel`, `BestiaryPageText`). Stesso formato di [cedar-deep.md](cedar-deep.md) e [stillmere.md](stillmere.md).

Fonti: sezioni **Pagina.**, **Comportamento nel mondo.** e **Combattimento o prova.** di `design/bestiary/schede-dettaglio/eight-vales.md`; sezione **Storia.** di `design/bestiary/bestiario.md` (`### Yamata no Orochi`, `### Tengu`, `### Tatzelwurm`, `### Janas`, `### Simurgh`, `### Anzû`); testi di gioco già scritti in `design/narrative/act2-eight-vales-script.md` (scene 7.1-7.7 e sezione Bestiary pages, uguali a `design/narrative/dialogue/act2_eight_vales.dialogue`); ruoli da `design/narrative/regioni-e-creature.md` e `design/narrative/capitoli-atto2.md` (EV-1…EV-8); missioni S-VA1 e S-VA2 da `design/narrative/quests/`; nome inglese del Simurgh da `design/narrative/nomi.md`; parti rompibili dell'Orochi da `tools/creature_pipeline/blender/breakable_parts.py`. Per queste sei creature non esistono ancora `.tres` in `src/resources/bestiary/`, né righe in `design/mechanics/data/*.json` o in `incontri-*.md`, né un livello in `design/levels/`.

Creature: tutte e sei. **Yamata no Orochi** (Warden, caccia con l'inganno dei tini), **Tengu** (patto, prova della superbia), **Tatzelwurm** (caccia, una sola creatura: quella del valico), **Janas** (patto), **Simurgh** (prova, nessuna lotta), **Anzû** (caccia). Rispetto a Cedar Deep l'interfaccia si prova su due casi nuovi: la riga `by_choice` su una pagina Warden (la riga di Maren) e una pagina `SIGHTED` di una creatura vista solo da lontano (il Simurgh in EV-8).

Regole rispettate:
- D-004: le spiegazioni sono in italiano, tutto ciò che legge il giocatore è in inglese.
- D-046: ogni creatura ha una sola forma. Le righe aiutano Wren (`reveals`), non cambiano la creatura. Nessuno stato della pagina è legato alla forma. Il tatzelwurm non ha uno stato "redatto": lo script lo prevede, ma è superato (sezione 10).
- Canone delle forme: il tengu ha una sola forma, il grande tengu dal volto rosso e dal naso lunghissimo, e la sua pagina non parla di santuari né di forme di nibbio; Anzû ha la testa di leone, senza becco; le janas filano fili d'oro e d'argento.
- D-020: nessuna riga e nessun appunto suggerisce di prendere parti dai corpi. Le parti rompibili (zanne dell'Orochi, ventaglio del tengu, ali di Anzû) compaiono solo come eventi FIGHT, e gli appunti di Wren non le nominano come bottino.
- C-14: una riga di pagina e l'As found dicono solo il pericolo, mai la soluzione. Per questo due righe della scheda cambiano: "It loves strong drink. Drunk, it sleeps." (Orochi) e "Only a strike to the wings undoes it." (Anzû). La soluzione passa negli appunti di Wren, come "Bow first." è passato sul palo del guado.
- Nel testo per il giocatore non compaiono popoli, paesi o religioni reali, né la Cancelleria, né divinità: il racconto di Anzû perde gli dèi della Storia del bestiario. La `curator_note` resta vuota, come in `cedar-deep.md`.
- Niente fatti del mito oltre quelli delle schede. Gli appunti di Wren sono nuovi (lo chiede il compito), in prima persona, e dicono solo dove cercare e come comportarsi.

Quale testo esistente ho usato, quando le fonti non coincidono:
1. **Testi dello script dell'atto II** (sezione Bestiary pages e note a margine `Story.add_note`): riusati identici per l'As found e il racconto dell'Orochi, per le righe del tengu e per la riga del tatzelwurm sul fiato, salvo dove violano C-14 o il canone (sezione 10).
2. **Righe della scheda di dettaglio** dove lo script non ha testo: tutte le altre righe, copiate identiche salvo le due cambiate per C-14 e la riga delle janas sui fili.
3. **Racconti nuovi** per tatzelwurm, janas, Simurgh e Anzû: lo script non li ha, quindi sono la sezione **Storia.** del bestiario resa in inglese, frase per frase, senza fatti aggiunti. Vanno nella tabella `TEXTS` del generatore se accettati.
4. **As found del tatzelwurm**: "Spits poison." della scheda, non lo stato redatto dello script.

---

## 1. Come il codice mostra una pagina

Uguale a `cedar-deep.md` §1. Classi lette: `BestiaryPage`, `PageLineData`, `DiscoveryRoute`, `NoteData`, `TaleVersion`, `BestiaryCatalog` (`src/data/`), `Bestiary` e `BestiaryDiscovery` (`src/gameplay/bestiary/`), `BestiaryPageText` e `BestiaryPanel` (`src/ui/bestiary/`).

### Campi usati

| Campo in questo documento | Campo GDScript | Note |
| --- | --- | --- |
| Id della creatura | `BestiaryPage.creature_id` (`StringName`) | Uguale a `CreatureData.id`. `orochi` è l'id già usato dallo script (`Story.catalogue("orochi")`) e dalla pipeline delle creature |
| Nome | `BestiaryPage.display_name` | Titolo della pagina (`font_size=30`) e voce dell'indice |
| Warden | `BestiaryPage.warden` | `true` solo per l'Orochi: le deduzioni si confermano a blocchi di tre (I-32) |
| As found | `BestiaryPage.as_found` (e `CreatureData.page_as_found`) | Living ink, preceduto da "As found:". Se è vuoto la pagina mostra `Only the name.` |
| Riga | `PageLineData` in `BestiaryPage.lines` | L'ordine dell'array è l'ordine sulla pagina |
| Id della riga | `PageLineData.id` | Per l'Orochi coincide con l'id di `Story.add_note` nello script, dove esiste |
| Testo della riga | `PageLineData.text` | |
| Tipo seen/heard | `PageLineData.kind` (`SEEN` = 0, `HEARD` = 1) | |
| Categoria | `PageLineData.category` (`APPEARANCE` 0, `PLACE` 1, `HABIT` 2, `FEAR_RESPECT` 3, `TALE` 4) | Unica cosa visibile di una riga mancante (I-38) |
| Solo per scelta | `PageLineData.by_choice` | `true` solo per la riga di Maren (scelta "Write it" in 7.6) |
| Via di scoperta | `DiscoveryRoute` in `PageLineData.routes` | `kind`: `OBSERVE` 0, `DEDUCE` 1, `FIGHT` 2, `LISTEN` 3 |
| Chiave della via | `DiscoveryRoute.key` | Id dell'indizio (observe), della fonte (listen: una persona o una scena), dell'evento (fight, con `:parte` o `:fase`) |
| Appunti da collegare | `DiscoveryRoute.note_a`, `note_b` | Solo per `DEDUCE` |
| Dove (per il level design) | `DiscoveryRoute.where` | Nota interna in italiano, mai mostrata al giocatore |
| Cosa aiuta | `PageLineData.reveals` | Id letti da UI, lock-on e incontri |
| Appunto del taccuino | `NoteData` in `BestiaryPage.notes` (`id`, `text`) | |
| Racconto intero | `TaleVersion` in `BestiaryPage.tale_versions` (`id`, `teller`, `text`) | Mostrato solo da `CATALOGUED` in su |
| Stato della pagina | `Bestiary.state_of(id)` | `UNKNOWN`, `SIGHTED`, `STUDIED`, `CATALOGUED`, `REDACTED`; `UNKNOWN` non va nell'indice. `REDACTED` non si usa (D-046) |
| Righe scritte / udite | `Bestiary.lines_of(id)`, `Bestiary.heard_of(id)` | Progresso del giocatore, non dati statici |
| Collegamenti in attesa | `Bestiary.pending_link_count(id)` | Solo pagine Warden: `Links waiting: n of 3` |
| Appunti posseduti | `Bestiary.notes()` | |

### I tre stati di una riga (da `BestiaryPageText.line_bbcode`)

| Stato | Quando | Come appare |
| --- | --- | --- |
| **Scritta, seen** | `lines_of(id)` contiene la riga e `kind = SEEN` | Testo in inchiostro comune |
| **Scritta, heard** | `lines_of(id)` contiene la riga e `kind = HEARD` | Testo in corsivo (la grafia inclinata di Wren) |
| **Udita, non scritta** | `heard_of(id)` contiene la riga | Corsivo grigio grafite: `Heard, not yet written: <testo>` |
| **Non scoperta** | nessuno dei due | Grafite: `. . . . . . . . . . . .  (<categoria>)` |

Etichette delle categorie per le righe mancanti (`CATEGORY_NAMES`): `What it looks like`, `Where it lives`, `What it does`, `What it fears or respects`, `Its tale`.

Come si scrive una riga: come in `cedar-deep.md` §1. Observe, fight e listen scrivono subito una riga seen; una riga heard resta "udita, non scritta" finché Wren non la scrive con **Annotate** (inchiostro vivo, atto II); deduce scrive subito sulle pagine comuni e resta in attesa sulla pagina Warden finché i collegamenti non sono tre. Ogni via observe aggiunge l'appunto con lo stesso id della chiave (I-16). Nello script `Story.add_note(creature, id)` scrive direttamente una nota a margine, cioè la riga con quell'id.

Convenzione dei riquadri: `[living ink]`, `[grafite]` e `[corsivo]` indicano colore e stile del BBCode; il resto è il testo esatto.

---

## 2. Yamata no Orochi

| Campo | Valore |
| --- | --- |
| `creature_id` | `orochi` |
| `display_name` | `Yamata no Orochi` |
| `warden` | `true` |
| `as_found` | `Eight heads. Eight tails. Invincible.` |
| Prova | Hunt con l'inganno dei tini, recinto delle otto porte (EV-6, scena 7.6). Resta legato nel libro per il resto del gioco |

### Pagina completa (stato `CATALOGUED`, tutte le righe scritte)

```text
Yamata no Orochi
[living ink] As found: Eight heads. Eight tails. Invincible.

Eight heads. Eight tails. The body lies across eight valleys.

Moss, cypress and cedar grow on its back.

Its eyes are red as winter cherries.

[corsivo] It takes a young woman each year.

[corsivo] Greedy, and fond of strong drink.

[corsivo] In one tail there was a sword.

[corsivo] The eighth daughter held a gate.

Its eyes are red as winter cherries. Its eight heads and eight tails each move
alone, moss and cypress and cedar grow on its body, and it is long enough to
cover eight valleys and eight hills. Each year it demands a young woman.
A stranger cast out of the sky met two old people weeping: the serpent had
taken seven of their eight daughters. He promised to kill it for the hand of
the last, whom he hid as a comb in his hair. He had eight vats of strong wine
set behind eight gates. The serpent drank, slept, and he cut it apart. In its
tail he found a sword.
```

As found e racconto dallo script (sezione Bestiary pages), identici. Righe 1-4 dalla scheda. Righe 5-7 dalle note a margine dello script: la 6 e la 7 identiche, la 5 tiene solo la prima frase della nota (C-14, sezione 10). La riga 7 c'è solo se in 7.6 il giocatore sceglie "Write it": il racconto, invece, si legge comunque, perché è il mito e non dice come si vince nel gioco.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `eight_heads` | SEEN | APPEARANCE | Eight heads. Eight tails. The body lies across eight valleys. | OBSERVE `heads_at_river` (dal ponte alto, contare teste e code mentre bevono al fiume) · FIGHT `tail_sweep_survived` (sopravvivere a una spazzata di code) | `hud:heads_awake` |
| 2 | `trees_on_back` | SEEN | APPEARANCE | Moss, cypress and cedar grow on its back. | OBSERVE `moving_hill` (una collina che si muove al tramonto) · DEDUCE `breathing_hills` + `trees_in_river` | `sense:tail_sweep_warning`, `outline:orochi_coils` |
| 3 | `cherry_eyes` | SEEN | APPEARANCE | Its eyes are red as winter cherries. | OBSERVE `red_eyes_in_mist` (gli occhi rossi nella nebbia del mattino) · FIGHT `part_broken:fangs` (rompere le zanne della testa ferita: da vicino si vedono gli occhi) | `sense:mist_breath_warning` |
| 4 | `young_woman` | HEARD | HABIT | It takes a young woman each year. | LISTEN `c7_elders` (7.1, Old Tam e Old Edda) · DEDUCE `seven_beds_made` + `mourning_houses` | `map_hint:lowest_vale` |
| 5 | `loves_strong_drink` | HEARD | HABIT | Greedy, and fond of strong drink. | LISTEN `c7_bridge` (7.4, Maren) · FIGHT `head_drank` (una testa che ha bevuto smette di colpire) | `prompt:tale_action:strike_sleeping_head`, `hud:vats_promised` |
| 6 | `sword_in_the_tail` | HEARD | TALE | In one tail there was a sword. | LISTEN `c7_bridge` (7.4, Maren) · FIGHT `tail_struck:4` (7.6, la lama suona nella quarta coda) | `highlight_part:fourth_tail` |
| 7 | `maren_held_a_gate` | HEARD | TALE | The eighth daughter held a gate. | LISTEN `c7_orochi_binding` (7.6, Maren: "Write that I held a gate") | — |

`by_choice = true` sulla riga 7: la via rende possibile la scelta "Write it", non scrive la riga. Le righe 1-3 accorciano lo scontro con le teste sveglie; le righe 4 e 5 portano al piano dei tini senza dirlo.

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `eight_heads` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `trees_on_back` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `cherry_eyes` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `young_woman` | `Heard, not yet written: It takes a young woman each year.` | `. . . . . . . . . . . .  (What it does)` |
| `loves_strong_drink` | `Heard, not yet written: Greedy, and fond of strong drink.` | `. . . . . . . . . . . .  (What it does)` |
| `sword_in_the_tail` | `Heard, not yet written: In one tail there was a sword.` | `. . . . . . . . . . . .  (Its tale)` |
| `maren_held_a_gate` | (non succede: si scrive solo per scelta) | `. . . . . . . . . . . .  (Its tale)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `breathing_hills` | At dusk a wooded hill in the low vale breathed. I'll watch the hills from the high bridge, not from the river. | Dove: guardarlo dal ponte alto; insieme a `trees_in_river` dà la riga 2 |
| `eight_gates_eight_vats` | Maren's tale is a plan. Eight gates, a vat of strong drink behind each. When it has drunk too much, it sleeps. Every head needs its own vat. | Come: il piano dei tini (la soluzione che la riga 5 non dice) |
| `heads_without_vats` | A head without a vat stays awake. I'll count the carts at the bridge before dusk, and deal with the waking heads first. | Come: con meno di otto tini, prima le teste sveglie |

`eight_gates_eight_vats` è l'id che lo script dà a una nota a margine (`Story.add_note("orochi", "eight_gates_eight_vats")`); qui diventa un appunto del taccuino (sezione 10). `heads_without_vats` è un appunto sciolto, dato in 7.5. Appunti di servizio: `heads_at_river` "Eight heads drinking at the river. I counted the tails twice." · `moving_hill` "A hill moved at sunset. Then it lay still again." · `trees_in_river` "Whole trees in the river, roots and all. No storm last night." · `red_eyes_in_mist` "Two red lights in the morning mist. Then two more." · `seven_beds_made` "Seven beds made up for guests who will not come." · `mourning_houses` "Every year the lot falls on the lowest vale. Every house there is in mourning."

### Pagina parziale (2 righe scritte su 7, un collegamento in attesa)

Wren ha contato teste e code dal ponte (`eight_heads`), ha visto gli occhi nella nebbia (`cherry_eyes`), ha ascoltato i due anziani senza spendere l'inchiostro (`young_woman` udita). Ha collegato le colline che respirano e gli alberi nel fiume: su una pagina Warden il collegamento aspetta altri due. Stato `STUDIED`: niente racconto.

```text
Yamata no Orochi
[living ink] As found: Eight heads. Eight tails. Invincible.

Eight heads. Eight tails. The body lies across eight valleys.

[grafite] . . . . . . . . . . . .  (What it looks like)

Its eyes are red as winter cherries.

[grafite, corsivo] Heard, not yet written: It takes a young woman each year.

[grafite] . . . . . . . . . . . .  (What it does)

[grafite] . . . . . . . . . . . .  (Its tale)

[grafite] . . . . . . . . . . . .  (Its tale)

[grafite] Links waiting: 1 of 3
```

Progresso: `lines_of(&"orochi") = [&"eight_heads", &"cherry_eyes"]`, `heard_of(&"orochi") = [&"young_woman"]`, `pending_links = {"orochi": [["breathing_hills", "trees_in_river"]]}`.

---

## 3. Tengu

| Campo | Valore |
| --- | --- |
| `creature_id` | `tengu` |
| `display_name` | `Tengu` |
| `warden` | `false` |
| `as_found` | `Deceives.` |
| Prova | Pact (prova della superbia, lotta di spada possibile), cresta dei pini (EV-3, scena 7.3), secondaria S-VA1 |

### Pagina completa (stato `CATALOGUED`)

Lo script dice che il tengu non entra nel libro in questo capitolo: "It decides for itself when to go back on the page." Nell'atto II la pagina resta `STUDIED`. Questo è l'aspetto da `CATALOGUED`, quando tornerà.

```text
Tengu
[living ink] As found: Deceives.

Half bird, half man. Red face, long nose, feather fan.

It lives on high wooded peaks.

[corsivo] Tests the proud with tricks.

[corsivo] Teaches the sword to those who are worthy.

The tengu has a red face and a very long nose. It dresses as a mountain hermit
and carries a feather fan that raises the wind. It guards forests and mountains
from those who offend them. The king of the tengu lived on a holy mountain, and
there taught the sword to a young prince in exile, who became a legend.
```

As found dallo script. Righe 3 e 4: le due frasi della nota dello script ("Note, if the test is passed"), identiche, divise in due righe. Righe 1 e 2 dalla scheda. Racconto dallo script, accorciato e corretto per il canone (niente forma di nibbio, una sola forma: sezione 10).

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `red_face` | SEEN | APPEARANCE | Half bird, half man. Red face, long nose, feather fan. | OBSERVE `tengu_on_branch` (dal bosco, mentre scende sul ramo) · FIGHT `fan_struck` (il ventaglio viene colpito e cade) | `highlight_part:fan` |
| 2 | `high_peaks` | SEEN | PLACE | It lives on high wooded peaks. | OBSERVE `black_feathers_cedars` (piume nere sui rami dei cedri alti) · DEDUCE `path_pranks` + `black_feathers_cedars` | `map_hint:pine_ridge` |
| 3 | `tests_proud` | HEARD | HABIT | Tests the proud with tricks. | LISTEN `tricked_travellers` (viaggiatori beffati sul sentiero) · DEDUCE `moved_signpost` + `boasting_traveller` | `prompt:trial:keep_calm` |
| 4 | `teaches_sword` | HEARD | HABIT | Teaches the sword to those who are worthy. | LISTEN `c7_tengu` (7.3, il tengu stesso: "I taught a prince once") · FIGHT `precise_parry` (parare un colpo preciso al momento giusto) | — |

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `red_face` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `high_peaks` | (seen) | `. . . . . . . . . . . .  (Where it lives)` |
| `tests_proud` | `Heard, not yet written: Tests the proud with tricks.` | `. . . . . . . . . . . .  (What it does)` |
| `teaches_sword` | `Heard, not yet written: Teaches the sword to those who are worthy.` | `. . . . . . . . . . . .  (What it does)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `moved_signpost` | Someone turned the signpost on the pine ridge, and laughed up in the cedars. I'll look for it high, not on the path. | Dove: in alto, sui cedri della cresta |
| `boasting_traveller` | A traveller bragged about his climb and woke up sitting in a stream. Whatever lives up here hates the proud. I'll keep my voice down. | Come: non vantarsi; insieme a `moved_signpost` dà la riga 3 |
| `ask_again` | If it takes something of mine, I won't grab. I'll ask. Then ask again, in the same voice. | Come: la prova, chiedere tre volte senza alzare la voce |

`ask_again` è un appunto sciolto, dato prima di 7.3. Appunti di servizio: `tengu_on_branch` "A red face on a cedar branch, watching the path. Then only wind." · `black_feathers_cedars` "Black feathers caught high on the cedar branches." · `path_pranks` "Stones moved on the path, a hat in a tree, wind blowing the wrong way."

### Pagina parziale (1 riga scritta su 4)

Wren l'ha visto scendere sul ramo (`red_face`), ha sentito i viaggiatori beffati senza scrivere (`tests_proud` udita), non sa dove vive né della spada.

```text
Tengu
[living ink] As found: Deceives.

Half bird, half man. Red face, long nose, feather fan.

[grafite] . . . . . . . . . . . .  (Where it lives)

[grafite, corsivo] Heard, not yet written: Tests the proud with tricks.

[grafite] . . . . . . . . . . . .  (What it does)
```

Progresso: `lines_of(&"tengu") = [&"red_face"]`, `heard_of(&"tengu") = [&"tests_proud"]`.

---

## 4. Tatzelwurm

| Campo | Valore |
| --- | --- |
| `creature_id` | `tatzelwurm` |
| `display_name` | `Tatzelwurm` |
| `warden` | `false` |
| `as_found` | `Spits poison.` |
| Prova | Hunt, il valico avvelenato (EV-2, scena 7.2). Uno solo: dopo lo scontro resta tra le rocce del valico e morde solo se disturbato |

### Pagina completa (stato `CATALOGUED`)

```text
Tatzelwurm
[living ink] As found: Spits poison.

A small dragon with a cat's head.

It hisses or whistles among the stones.

[corsivo] Its breath or venom can kill.

It hides in crevices near the pastures.

Lives hidden. Seldom seen. Strikes when disturbed.

Farmers and herders tell of meeting it among the stones of the high valleys.
A learned man gathered what they said. All of them spoke of a small dragon
with a cat's head. Many had heard it hiss or whistle among the rocks. All of
them said its breath or its venom could kill.
```

As found e righe 1, 2 e 4 dalla scheda. Riga 3 uguale nella scheda e nello script. Riga 5 dallo script (`c7_tatzelwurm_after`), identica. Racconto nuovo, dalla Storia del bestiario (lo script ha solo la descrizione).

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `cat_head` | SEEN | APPEARANCE | A small dragon with a cat's head. | OBSERVE `cat_face_at_dusk` (tra i sassi al crepuscolo) · FIGHT `shield_block` (bloccarlo con uno scudo e vederne il muso) | `highlight_part:jaws` |
| 2 | `hisses` | SEEN | HABIT | It hisses or whistles among the stones. | OBSERVE `hiss_between_rocks` (un fischio tra le rocce del valico) · DEDUCE `whistle_in_scree` + `sheep_stay_up` | `sense:hiss_warning` |
| 3 | `deadly_breath` | HEARD | FEAR_RESPECT | Its breath or venom can kill. | LISTEN `c7_tatzelwurm_warning` (7.2, il capraio: "Then your chest shuts") · FIGHT `breath_survived` (sopravvivere al soffio e vederne il colore) | `outline:venom_cloud` |
| 4 | `crevices` | SEEN | PLACE | It hides in crevices near the pastures. | OBSERVE `dens_by_pasture` (tane vicino ai pascoli) · DEDUCE `lost_sheep` + `avoided_path` | `map_hint:tatzelwurm_dens` |
| 5 | `strikes_when_disturbed` | SEEN | HABIT | Lives hidden. Seldom seen. Strikes when disturbed. | FIGHT `tatzelwurm_freed` (fine dello scontro del valico) · OBSERVE `quiet_scree` (dopo EV-2, passare piano accanto alla tana: non esce) | — |

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `cat_head` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `hisses` | (seen) | `. . . . . . . . . . . .  (What it does)` |
| `deadly_breath` | `Heard, not yet written: Its breath or venom can kill.` | `. . . . . . . . . . . .  (What it fears or respects)` |
| `crevices` | (seen) | `. . . . . . . . . . . .  (Where it lives)` |
| `strikes_when_disturbed` | (seen) | `. . . . . . . . . . . .  (What it does)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `whistle_in_scree` | A hiss, then a whistle, from the scree under the pass. I'll look between the low rocks, and walk wide of them. | Dove: la pietraia del valico |
| `sheep_stay_up` | The goats won't come down that way. If its neck goes flat and the whistle rises, I'll step back. | Pericolo: il morso (collo piatto, fischio che sale) |
| `breath_runs_out` | Its breath comes in one green cloud, then it has to stop. I'll stay out of the cloud and strike when it's done. | Come: l'azione del racconto, colpire a fiato finito |

`breath_runs_out` è un appunto sciolto, dato dopo il primo soffio. Appunti di servizio: `cat_face_at_dusk` "Between the stones at dusk: a cat's face on a lizard's body." · `hiss_between_rocks` "Something hissed between the rocks, then whistled." · `dens_by_pasture` "Holes in the rocks right by the pasture." · `lost_sheep` "Two sheep missing from the high pasture." · `avoided_path` "The herders take the long way round these rocks." · `quiet_scree` "I passed its rocks slowly. It stayed in."

### Pagina parziale (2 righe scritte su 5)

Wren l'ha visto al crepuscolo (`cat_head`) e l'ha sentito fischiare (`hisses`), ha ascoltato il capraio senza scrivere (`deadly_breath` udita).

```text
Tatzelwurm
[living ink] As found: Spits poison.

A small dragon with a cat's head.

It hisses or whistles among the stones.

[grafite, corsivo] Heard, not yet written: Its breath or venom can kill.

[grafite] . . . . . . . . . . . .  (Where it lives)

[grafite] . . . . . . . . . . . .  (What it does)
```

Progresso: `lines_of(&"tatzelwurm") = [&"cat_head", &"hisses"]`, `heard_of(&"tatzelwurm") = [&"deadly_breath"]`.

---

## 5. Janas

| Campo | Valore |
| --- | --- |
| `creature_id` | `janas` |
| `display_name` | `Janas` |
| `warden` | `false` |
| `as_found` | `Rock-house fairies.` |
| Prova | Pact (silenzio, rispetto, un filo o un piccolo dono, mai di giorno), le case nella roccia (secondaria S-VA2) |

### Pagina completa (stato `CATALOGUED`)

```text
Janas
[living ink] As found: Rock-house fairies.

Tiny, lovely women in fine dress and a bright kerchief.

They live in small rooms cut in the rock.

[corsivo] By night they weave gold and silver thread.

[corsivo] They help who respects them and punish who offends.

On an old island, people found small rooms cut into the stone. Nobody
remembered who had made them. People said they were the houses of the janas.
At night, whoever passed close by heard the weavers singing and the sound of
the golden looms. The janas helped those who respected them, and punished
those who offended them with tricks.
```

As found e righe 1, 2 e 4 dalla scheda. Riga 3 riscritta per il canone dei fili d'oro e d'argento (sezione 10). Racconto nuovo, dalla Storia del bestiario.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `tiny_women` | SEEN | APPEARANCE | Tiny, lovely women in fine dress and a bright kerchief. | OBSERVE `from_threshold` (dalla soglia, di notte) · FIGHT `scattered_by_light` (le si vede quando la luce le fa scappare) | `outline:janas_in_dark` |
| 2 | `rock_rooms` | SEEN | PLACE | They live in small rooms cut in the rock. | OBSERVE `little_doors` (porticine nella roccia) · DEDUCE `cut_rooms` + `no_builders_marks` | `map_hint:rock_houses` |
| 3 | `gold_and_silver` | HEARD | HABIT | By night they weave gold and silver thread. | OBSERVE `loom_song` (il canto dei telai nella notte, sul colle) · DEDUCE `gold_thread` + `sound_from_hill` | `prompt:pact:bring_thread` |
| 4 | `help_or_punish` | HEARD | FEAR_RESPECT | They help who respects them and punish who offends. | LISTEN `old_man_helped_house` (il vecchio che racconta di una casa aiutata) · DEDUCE `moved_path` + `pranks_after_offence` | `prompt:pact:keep_silence` |

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `tiny_women` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `rock_rooms` | (seen) | `. . . . . . . . . . . .  (Where it lives)` |
| `gold_and_silver` | `Heard, not yet written: By night they weave gold and silver thread.` | `. . . . . . . . . . . .  (What it does)` |
| `help_or_punish` | `Heard, not yet written: They help who respects them and punish who offends.` | `. . . . . . . . . . . .  (What it fears or respects)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `little_doors` | Little doors cut in the rock above the terraces. Too small for any builder. Something hums in there after dark. | Dove: le case nella roccia, di notte |
| `gold_thread` | A gold thread on a thorn by the rock houses, and a silver one beside it. I'll come back at night, quietly, with a gift. No lantern. | Come: il patto, di notte, con un dono e senza luce |
| `pranks_after_offence` | A herder laughed at the little doors. Next morning his hair was full of knots and his path was gone. I won't laugh. | Pericolo: i dispetti a chi le offende |

Appunti di servizio: `from_threshold` "From the doorway, at night: three tiny women at a loom." · `cut_rooms` "Rooms cut in the rock, smooth and very old." · `no_builders_marks` "No tool marks. No footprints. Nobody remembers who made them." · `loom_song` "Singing from the hill at night, and the clack of a loom." · `sound_from_hill` "A sound from the hill after dark, like a shuttle going back and forth." · `moved_path` "The path to the rock houses is not where it was yesterday."

### Pagina parziale (1 riga scritta su 4)

Wren ha trovato le stanze nella roccia (`rock_rooms`) e ha sentito il canto dei telai senza scriverlo (`gold_and_silver` udita): la via observe di una riga heard la scrive subito, quindi qui la riga è udita per via di un dialogo, non per l'indizio. Non le ha ancora viste.

```text
Janas
[living ink] As found: Rock-house fairies.

[grafite] . . . . . . . . . . . .  (What it looks like)

They live in small rooms cut in the rock.

[grafite, corsivo] Heard, not yet written: By night they weave gold and silver thread.

[grafite] . . . . . . . . . . . .  (What it fears or respects)
```

Progresso: `lines_of(&"janas") = [&"rock_rooms"]`, `heard_of(&"janas") = [&"gold_and_silver"]`.

---

## 6. Simurgh

| Campo | Valore |
| --- | --- |
| `creature_id` | `simurgh` |
| `display_name` | `The Simurgh` |
| `warden` | `false` |
| `as_found` | `Sacred. Heals.` |
| Prova | Trial (conoscerla, poi chiamarla), la vetta più alta sopra le Eight Vales. EV-8 la mostra solo da lontano. Nessuna lotta; il giocatore può scegliere di non catalogarla |

### Pagina completa (stato `CATALOGUED`)

Se il giocatore sceglie di non catalogarla, la pagina resta `STUDIED` con le quattro righe e senza racconto.

```text
The Simurgh
[living ink] As found: Sacred. Heals.

A huge peacock-like bird with a dog's head and lion's claws.

It carries an elephant.

[corsivo] It rests on the Tree of Life.

[corsivo] Burn a feather and it will come.

When the Simurgh rises in flight, the seeds of every plant fall from its tree
and the wind scatters them. A newborn boy with white hair was left on the
mountains by his father. The Simurgh raised him in its nest and gave him three
feathers. If he burned one, it would come to help him. So the bird guided the
birth of his son, a great hero, and later healed him. One day thirty birds set
out to find it, and found that they themselves were the Simurgh.
```

As found e righe dalla scheda. Racconto nuovo, dalla Storia del bestiario; "albino" diventa "with white hair" come nello script dell'atto III ("a boy with white hair").

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `peacock_shape` | SEEN | APPEARANCE | A huge peacock-like bird with a dog's head and lion's claws. | OBSERVE `rises_from_ridge` (dalla cresta, quando si leva) · DEDUCE `copper_feather` + `claw_prints` | — |
| 2 | `carries_elephant` | SEEN | APPEARANCE | It carries an elephant. | OBSERVE `shadow_on_vale` (l'ombra sulla valle) · LISTEN `old_man_flight` (il vecchio che ne ricorda il volo) | — |
| 3 | `tree_of_life` | HEARD | PLACE | It rests on the Tree of Life. | LISTEN `tree_in_sea_tale` (il racconto dell'albero nel mare) · DEDUCE `seeds_on_wind` + `unseen_tree` | `map_hint:last_peak` |
| 4 | `burn_a_feather` | HEARD | FEAR_RESPECT | Burn a feather and it will come. | LISTEN `abandoned_child_tale` (la storia del bambino abbandonato) · DEDUCE `three_feathers` + `young_mans_call` | `prompt:feather_call` |

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `peacock_shape` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `carries_elephant` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `tree_of_life` | `Heard, not yet written: It rests on the Tree of Life.` | `. . . . . . . . . . . .  (Where it lives)` |
| `burn_a_feather` | `Heard, not yet written: Burn a feather and it will come.` | `. . . . . . . . . . . .  (What it fears or respects)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `copper_feather` | A copper feather as long as my arm, on the last ridge. Whatever dropped it lives higher still. | Dove: oltre l'ultima cresta, sulla vetta |
| `three_feathers` | The three feathers in my coat grow warm when I look at the last peak. I won't burn one just to see. | Come: non sprecare le piume |
| `right_questions` | It answers, but only the right questions. Before I climb, I'll learn its tale: the child, the feathers, the thirty birds. | Come: la prova, portare gli appunti sulla sua storia |

`right_questions` è un appunto sciolto. Appunti di servizio: `rises_from_ridge` "From the ridge: something huge and copper rose, and the seeds fell like snow." · `claw_prints` "Claw prints in the snow, wide as a lion's, deep as a cart's." · `shadow_on_vale` "A shadow crossed the whole vale. It took a long time." · `seeds_on_wind` "Seeds on the wind, from plants that do not grow up here." · `unseen_tree` "The seeds come from above the clouds. I see no tree." · `young_mans_call` "An old song in the vales: a boy with white hair burned a feather, and the sky answered."

### Pagina parziale (0 righe su 4)

Dalla cima, in EV-8, Wren l'ha vista solo da lontano ("That is not on any page I carry."). Stato `SIGHTED`.

```text
The Simurgh
[living ink] As found: Sacred. Heals.

[grafite] . . . . . . . . . . . .  (What it looks like)

[grafite] . . . . . . . . . . . .  (What it looks like)

[grafite] . . . . . . . . . . . .  (Where it lives)

[grafite] . . . . . . . . . . . .  (What it fears or respects)
```

Progresso: `lines_of(&"simurgh") = []`, `heard_of(&"simurgh") = []`.

---

## 7. Anzû

| Campo | Valore |
| --- | --- |
| `creature_id` | `anzu` |
| `display_name` | `Anzû` |
| `warden` | `false` |
| `as_found` | `Steals destiny.` |
| Prova | Hunt, le cime nude sopra le valli (nessuna scena nello script: da fissare con le Meccaniche) |

### Pagina completa (stato `CATALOGUED`)

```text
Anzû
[living ink] As found: Steals destiny.

A giant eagle with a lion's head.

It nests on the highest peaks.

[corsivo] It stole the Tablet of Fates.

[corsivo] Its charm turns weapons to raw stuff.

[corsivo] When hunted, it flees to the peaks.

One day Anzû stole the Tablet of Fates while its keeper bathed. On the tablet
was written the fate of every living thing. The bird fled to the mountains,
and silence fell on the world. A young warrior went out against it, but Anzû
turned his arrows back into the stuff they were made of. On the advice of a
wise counsellor, the warrior cut its wings, killed it and brought the tablet
back.
```

As found e righe 1-4 dalla scheda. Riga 5 nuova al posto di "Only a strike to the wings undoes it." (C-14), dal Comportamento del bestiario ("Si rifugia sulle vette quando è inseguito"). Racconto nuovo, dalla Storia del bestiario, senza dèi (sezione 10).

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `lion_head` | SEEN | APPEARANCE | A giant eagle with a lion's head. | OBSERVE `gliding_from_peak` (dalla vetta, quando plana) · FIGHT `dive_survived` (sopravvivere alla picchiata) | `sense:dive_warning` |
| 2 | `highest_peaks` | SEEN | PLACE | It nests on the highest peaks. | OBSERVE `nest_high_rocks` (il nido tra le rocce più alte) · DEDUCE `bones_on_nest` + `shadows_on_passes` | `map_hint:anzu_nest` |
| 3 | `tablet_of_fates` | HEARD | TALE | It stole the Tablet of Fates. | LISTEN `theft_tale` (il racconto del furto) · DEDUCE `silence_on_world` + `sudden_wind` | — |
| 4 | `weapon_charm` | HEARD | FEAR_RESPECT | Its charm turns weapons to raw stuff. | LISTEN `old_hunter_arrows` (il cacciatore che ricorda frecce diventate legno e piume) · FIGHT `weapon_turned` (vedere l'arma trasformarsi) | `hud:weapon_charm` |
| 5 | `flees_to_peaks` | HEARD | HABIT | When hunted, it flees to the peaks. | LISTEN `old_climber` (il vecchio delle cime; la scheda: "il vecchio che dice dove colpirlo") · FIGHT `wing_struck` (ferire un'ala e vederlo fuggire) | `highlight_part:wings` |

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `lion_head` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `highest_peaks` | (seen) | `. . . . . . . . . . . .  (Where it lives)` |
| `tablet_of_fates` | `Heard, not yet written: It stole the Tablet of Fates.` | `. . . . . . . . . . . .  (Its tale)` |
| `weapon_charm` | `Heard, not yet written: Its charm turns weapons to raw stuff.` | `. . . . . . . . . . . .  (What it fears or respects)` |
| `flees_to_peaks` | `Heard, not yet written: When hunted, it flees to the peaks.` | `. . . . . . . . . . . .  (What it does)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `shadows_on_passes` | A shadow crossed three passes in one breath. Nothing flies like that except up on the bare peaks. I'll climb above the clouds. | Dove: le cime nude, sopra le nuvole |
| `arrows_to_sticks` | The old hunter's arrows came back as sticks and loose feathers. I won't waste good steel on its body. | Pericolo: l'incantesimo sulle armi colpite al corpo |
| `open_wings` | When it turns in the air, its wings are wide open. The charm doesn't hold there. That's where I'll aim. | Come: colpire le ali, la soluzione che la pagina non dice |

`open_wings` è un appunto sciolto, dato dopo la prima arma trasformata. Appunti di servizio: `gliding_from_peak` "From the peak: a huge bird gliding below me. It had a lion's head." · `nest_high_rocks` "A nest of whole trees, wedged in the highest rocks." · `bones_on_nest` "Old bones under the nest. Big ones." · `silence_on_world` "The old song says the whole world went quiet once." · `sudden_wind` "A wind out of nowhere, and every bird in the vale fell silent." · `old_hunter_arrows` è una fonte LISTEN, non un appunto.

### Pagina parziale (2 righe scritte su 5)

Wren l'ha visto planare (`lion_head`) e ha trovato il nido (`highest_peaks`), ha ascoltato il vecchio cacciatore senza scrivere (`weapon_charm` udita).

```text
Anzû
[living ink] As found: Steals destiny.

A giant eagle with a lion's head.

It nests on the highest peaks.

[grafite] . . . . . . . . . . . .  (Its tale)

[grafite, corsivo] Heard, not yet written: Its charm turns weapons to raw stuff.

[grafite] . . . . . . . . . . . .  (What it does)
```

Progresso: `lines_of(&"anzu") = [&"lion_head", &"highest_peaks"]`, `heard_of(&"anzu") = [&"weapon_charm"]`.

---

## 8. Il taccuino come appare (`BestiaryPageText.notebook_bbcode`)

Con gli appunti di Wren di ogni creatura nel taccuino:

```text
Notebook

Yamata no Orochi
- At dusk a wooded hill in the low vale breathed. I'll watch the hills from the high bridge, not from the river.
- Maren's tale is a plan. Eight gates, a vat of strong drink behind each. When it has drunk too much, it sleeps. Every head needs its own vat.
- A head without a vat stays awake. I'll count the carts at the bridge before dusk, and deal with the waking heads first.

Tengu
- Someone turned the signpost on the pine ridge, and laughed up in the cedars. I'll look for it high, not on the path.
- A traveller bragged about his climb and woke up sitting in a stream. Whatever lives up here hates the proud. I'll keep my voice down.
- If it takes something of mine, I won't grab. I'll ask. Then ask again, in the same voice.

Tatzelwurm
- A hiss, then a whistle, from the scree under the pass. I'll look between the low rocks, and walk wide of them.
- The goats won't come down that way. If its neck goes flat and the whistle rises, I'll step back.
- Its breath comes in one green cloud, then it has to stop. I'll stay out of the cloud and strike when it's done.

Janas
- Little doors cut in the rock above the terraces. Too small for any builder. Something hums in there after dark.
- A gold thread on a thorn by the rock houses, and a silver one beside it. I'll come back at night, quietly, with a gift. No lantern.
- A herder laughed at the little doors. Next morning his hair was full of knots and his path was gone. I won't laugh.

The Simurgh
- A copper feather as long as my arm, on the last ridge. Whatever dropped it lives higher still.
- The three feathers in my coat grow warm when I look at the last peak. I won't burn one just to see.
- It answers, but only the right questions. Before I climb, I'll learn its tale: the child, the feathers, the thirty birds.

Anzû
- A shadow crossed three passes in one breath. Nothing flies like that except up on the bare peaks. I'll climb above the clouds.
- The old hunter's arrows came back as sticks and loose feathers. I won't waste good steel on its body.
- When it turns in the air, its wings are wide open. The charm doesn't hold there. That's where I'll aim.
```

Il codice elenca gli appunti nell'ordine di `BestiaryPage.notes`, raggruppati per pagina, e salta le pagine senza appunti posseduti. Oggi mostra anche gli appunti di servizio: il campo `hint` proposto in `stillmere.md` §7 li separerebbe.

---

## 9. Campi proposti per il codice

Valgono tutte le proposte di `stillmere.md` §7 e `cedar-deep.md` §11. Qui sotto solo ciò che è **nuovo rispetto a quei due file**.

| Dove | Proposta | Perché |
| --- | --- | --- |
| `tools/scripts/gen_bestiary_pages.py` | `SETS` con un nuovo `design/mechanics/data/incontri-eight-vales.json`; `orochi` in `WARDENS` (o la chiave `warden` nel JSON); `NAMES` e `TEXTS` per le sei creature | Oggi non c'è nessun dato delle Eight Vales |
| JSON degli incontri | `land: "eight_vales"` | Come `cedar_deep` |
| JSON degli incontri | `by_choice: true` su una riga di pagina Warden (`maren_held_a_gate`) | Caso nuovo: va controllato che una riga per scelta non conti nei blocchi di tre collegamenti |
| Script dell'atto II | `Story.add_note("orochi", "eight_gates_eight_vats")` scrive un appunto del taccuino (`Bestiary.add_note`), non una riga di pagina | C-14: il piano dei tini è la soluzione. Decide la Narrativa (sezione 10) |
| Script dell'atto II | `Story.unredact("tatzelwurm")` e lo stato redatto tolti; `Story.catalogue("tatzelwurm")` resta | D-046 |
| `BestiaryPageText` | nessuna | |

Nuovi id usati qui, da aggiungere dove UI e incontri li leggono, se accettati:
- Creature: `orochi` (già nello script e nella pipeline), `tengu`, `tatzelwurm`, `janas`, `simurgh`, `anzu`.
- `reveals`: `hud:heads_awake`, `sense:tail_sweep_warning`, `outline:orochi_coils`, `sense:mist_breath_warning`, `map_hint:lowest_vale`, `prompt:tale_action:strike_sleeping_head`, `hud:vats_promised`, `highlight_part:fourth_tail`; `highlight_part:fan`, `map_hint:pine_ridge`, `prompt:trial:keep_calm`; `highlight_part:jaws`, `sense:hiss_warning`, `outline:venom_cloud`, `map_hint:tatzelwurm_dens`; `outline:janas_in_dark`, `map_hint:rock_houses`, `prompt:pact:bring_thread`, `prompt:pact:keep_silence`; `map_hint:last_peak`, `prompt:feather_call`; `sense:dive_warning`, `map_hint:anzu_nest`, `hud:weapon_charm`, `highlight_part:wings`.
- Eventi FIGHT: `tail_sweep_survived`, `part_broken:fangs`, `head_drank`, `tail_struck:4`; `fan_struck`, `precise_parry`; `shield_block`, `breath_survived`, `tatzelwurm_freed`; `scattered_by_light`; `dive_survived`, `weapon_turned`, `wing_struck`.
- Fonti LISTEN: `c7_elders`, `c7_bridge`, `c7_orochi_binding`, `c7_tengu`, `c7_tatzelwurm_warning` (scene dello script); `tricked_travellers`, `old_man_helped_house`, `old_man_flight`, `tree_in_sea_tale`, `abandoned_child_tale`, `theft_tale`, `old_hunter_arrows`, `old_climber` (persone ancora da mettere nei livelli).
- Righe: tutte quelle di questo file. Le uniche con un id già esistente sono `loves_strong_drink`, `sword_in_the_tail` e `maren_held_a_gate` (note a margine dello script).
- Appunti: tutti quelli con testo inglese di questo file; `eight_gates_eight_vats` riusa l'id dello script.

---

## 10. Differenze con i dati esistenti

| Creatura | Cosa | Nei dati esistenti | In questo file | Perché |
| --- | --- | --- | --- | --- |
| Orochi | As found | Scheda: `Eight heads. Invincible.` | `Eight heads. Eight tails. Invincible.` (script, `regioni-e-creature.md`, `capitoli-atto2.md`) | Vale lo script, come in C-14 |
| Orochi | Riga 5 | Scheda: "It loves strong drink. Drunk, it sleeps."; script: nota `loves_strong_drink` "Greedy, and fond of strong drink. When it has drunk too much it falls into a deep sleep." | "Greedy, and fond of strong drink." (prima frase dello script); il sonno va nell'appunto `eight_gates_eight_vats` | C-14: il sonno dopo il vino è la soluzione |
| Orochi | Nota `eight_gates_eight_vats` | Script: riga a margine "A fence with eight gates, a vat behind each. It was cut apart while it slept." | Appunto del taccuino di Wren | C-14. **Conflitto con lo script**: in 7.4-7.5 la pagina "diventa un piano" e Wren legge i margini al ponte. Da registrare in DECISIONS.md e da decidere con la Narrativa |
| Orochi | Righe 6 e 7 | Script: "In one tail there was a sword." e "The eighth daughter held a gate." | Uguali; la 7 con `by_choice` | La 7 si scrive solo con "Write it" (7.6) |
| Orochi | Righe 1-4 | Solo scheda (lo script non le ha come note) | Uguali alla scheda | Lo script le ha come prosa: "Its eyes are winter cherries." in 7.6 |
| Orochi | Via FIGHT della riga 3 | Scheda: "rompere gli occhi" | `part_broken:fangs` | Le parti rompibili della scheda e della pipeline (`Breakable_Fangs_1..8`) sono le zanne. La scheda dice anche che le zanne "scrivono la riga sul veleno", ma nessuna riga parla di veleno |
| Tengu | As found | Scheda: `Tricks. Proud.` | `Deceives.` (script) | Vale lo script. Nota: anche la volpe a nove code ha `Deceives.` (`cedar-deep.md`); due As found uguali in due terre |
| Tengu | Righe 3 e 4 | Scheda: "It tests the proud with tricks." / "It teaches the sword to the worthy."; script: una nota "Tests the proud with tricks. Teaches the sword to those who are worthy." | Le due frasi dello script, una per riga | Testo di gioco già scritto |
| Tengu | Racconto | Script: "The oldest are like kites that take human form. The great ones have red faces…" | Senza la frase sui nibbi; "The great ones" diventa "The tengu" al singolare | Canone: una sola forma, il grande tengu. Il resto è identico. "holy mountain" resta (bestiario: "monte sacro"); niente santuari |
| Tengu | Stato | Script: non catalogato nell'atto II | Pagina completa mostrata come futura | Per l'interfaccia; nell'atto II resta `STUDIED` |
| Tatzelwurm | As found | Script: stato redatto "Poisons the paths of those who leave. [black bars]" | `Spits poison.` (scheda) | D-046: niente stato redatto. Lo script (7.2, `Story.unredact`) parla ancora di "redacted tatzelwurm" e va allineato dalla Narrativa |
| Tatzelwurm | Aspetto | Script: "Short, serpent-bodied, with two or four small legs and a head like a cat's." | Scheda: "A small dragon with a cat's head." | D-046: "two or four legs" sono due forme; il prompt della scheda ha due zampe anteriori |
| Tatzelwurm | Riga 5 | Script (`c7_tatzelwurm_after`): "Lives hidden. Seldom seen. Strikes when disturbed." | Aggiunta, identica | Testo di gioco già scritto, e la scheda non ce l'ha |
| Tatzelwurm | Via della riga 2 | Scheda: "Ascoltare: un fischio tra le rocce" | OBSERVE `hiss_between_rocks` | Nel codice LISTEN vuol dire ascoltare una persona o una scena; un suono sentito da Wren è un indizio |
| Janas | Riga 3 | Scheda: "They weave on golden looms by night." | "By night they weave gold and silver thread." | Canone: fili d'oro e d'argento (bestiario). Il prompt della scheda ha solo "golden threads": da allineare. I telai d'oro restano nel racconto |
| Janas | Via della riga 3 | Scheda: "Ascoltare: il canto dei telai" | OBSERVE `loom_song` | Come sopra |
| Janas | Parte rompibile | Scheda: "i telai (scrive la riga sui telai d'oro)" | Non usata come via | La riga ha già due vie dalla scheda; rompere i telai è la lotta "sbagliata" |
| Janas | Missione | S-VA2: il committente è un messo della Cancelleria | Non citato | Il testo di gioco non cita la Cancelleria; la pagina non dipende dal committente |
| Simurgh | Nome | `nomi.md` e glossario: "The Simurgh" | `display_name = The Simurgh` | Uguale |
| Simurgh | Racconto | Nessun testo inglese | Dalla Storia del bestiario; "albino" diventa "with white hair" | Come lo script dell'atto III ("a boy with white hair") |
| Anzû | Riga 5 | Scheda: "Only a strike to the wings undoes it." | "When hunted, it flees to the peaks." (Comportamento del bestiario) | C-14. La soluzione va nell'appunto `open_wings` |
| Anzû | Racconto | Bestiario: "re degli dèi", "giovane dio guerriero", "dio della saggezza" | "its keeper", "a young warrior", "a wise counsellor" | Niente divinità nel testo di gioco (come "The gods" di Ḫumbaba in `cedar-deep.md`). La scheda, nel Combattimento, cita ancora "il dio della saggezza" (testo interno, va bene) |
| Tatzelwurm, janas, Simurgh, Anzû | Racconto | Solo in italiano nel bestiario | Resi in inglese, senza fatti aggiunti | Proposta per `TEXTS` del generatore |
| Tutte | `curator_note` | Nessuna | Vuota | Come `cedar-deep.md` |
| Tutte | Dati | Nessun `.tres`, nessun JSON, nessun livello | Tutto è proposta | Le schede dicono già: "Le righe e le vie sono proposte provvisorie: vanno verificate con la sessione meccaniche" |

Da segnalare anche, senza cambiare niente: "Sacred." (As found del Simurgh), "Tree of Life" e "holy mountain" (tengu) non nominano una religione reale ma hanno un sapore religioso; "Rock-house fairies." e "Sacred. Heals." non dicono un pericolo, ma il Simurgh e le janas non sono ostili e C-14 chiede solo di non dire la soluzione. "Burn a feather and it will come." dice come chiamare il Simurgh, non come superare un pericolo: resta. "It takes a young woman each year." è il centro della storia delle Eight Vales e resta, senza dettagli.

Chi possiede i dati degli incontri decide quale versione vale; questo file non cambia nulla in `src/`, nei JSON né nello script.

---

## 11. Dati pronti da copiare

Formato del file degli incontri letto da `tools/scripts/gen_bestiary_pages.py` (`encounters[]` con `id`, `page_as_found`, `lines`, `notes`). Le chiavi `display_name`, `warden`, `land`, `tales`, `notes[].text` e `notes[].hint` sono **proposte** (sezione 9, `cedar-deep.md` §11 e `stillmere.md` §7): il generatore di oggi le ignora. Per le vie observe, `where` resta la nota interna in italiano; il testo per il giocatore dell'appunto con lo stesso id sta in `notes`. "PROPOSTA" nel `where` segna ciò che non esiste ancora in nessun livello o script.

```json
{
  "version": 1,
  "source": "design/bestiary/pagine-esempio/eight-vales.md",
  "encounters": [
    {
      "id": "orochi",
      "display_name": "Yamata no Orochi",
      "warden": true,
      "land": "eight_vales",
      "page_as_found": "Eight heads. Eight tails. Invincible.",
      "lines": [
        {
          "id": "eight_heads", "category": "appearance", "kind": "seen",
          "text": "Eight heads. Eight tails. The body lies across eight valleys.",
          "routes": [
            {"type": "observe", "clue": "heads_at_river", "where": "PROPOSTA: dal ponte alto, contare teste e code mentre bevono al fiume"},
            {"type": "fight", "event": "tail_sweep_survived", "detail": "PROPOSTA: sopravvivere a una spazzata di code"}
          ],
          "reveals": ["hud:heads_awake"]
        },
        {
          "id": "trees_on_back", "category": "appearance", "kind": "seen",
          "text": "Moss, cypress and cedar grow on its back.",
          "routes": [
            {"type": "observe", "clue": "moving_hill", "where": "PROPOSTA: una collina che si muove al tramonto, dalle valli basse"},
            {"type": "deduce", "notes": ["breathing_hills", "trees_in_river"], "where": "appunti: colline che respirano + alberi interi nel fiume"}
          ],
          "reveals": ["sense:tail_sweep_warning", "outline:orochi_coils"]
        },
        {
          "id": "cherry_eyes", "category": "appearance", "kind": "seen",
          "text": "Its eyes are red as winter cherries.",
          "routes": [
            {"type": "observe", "clue": "red_eyes_in_mist", "where": "PROPOSTA: gli occhi rossi nella nebbia del mattino, lungo il fiume"},
            {"type": "fight", "event": "part_broken", "part": "fangs", "detail": "rompere le zanne della testa ferita: da vicino si vedono gli occhi"}
          ],
          "reveals": ["sense:mist_breath_warning"]
        },
        {
          "id": "young_woman", "category": "habit", "kind": "heard",
          "text": "It takes a young woman each year.",
          "routes": [
            {"type": "listen", "source": "c7_elders", "where": "7.1, la casa di Old Tam e Old Edda nella valle più bassa"},
            {"type": "deduce", "notes": ["seven_beds_made", "mourning_houses"], "where": "appunti: sette letti rifatti + il lutto nelle case della valle più bassa"}
          ],
          "reveals": ["map_hint:lowest_vale"]
        },
        {
          "id": "loves_strong_drink", "category": "habit", "kind": "heard",
          "text": "Greedy, and fond of strong drink.",
          "routes": [
            {"type": "listen", "source": "c7_bridge", "where": "7.4, Maren al ponte, di notte"},
            {"type": "fight", "event": "head_drank", "detail": "una testa che ha bevuto smette di colpire"}
          ],
          "reveals": ["prompt:tale_action:strike_sleeping_head", "hud:vats_promised"]
        },
        {
          "id": "sword_in_the_tail", "category": "tale", "kind": "heard",
          "text": "In one tail there was a sword.",
          "routes": [
            {"type": "listen", "source": "c7_bridge", "where": "7.4, Maren al ponte"},
            {"type": "fight", "event": "tail_struck", "phase": 4, "detail": "7.6, la lama suona nella quarta coda"}
          ],
          "reveals": ["highlight_part:fourth_tail"]
        },
        {
          "id": "maren_held_a_gate", "category": "tale", "kind": "heard", "by_choice": true,
          "text": "The eighth daughter held a gate.",
          "routes": [
            {"type": "listen", "source": "c7_orochi_binding", "where": "7.6, Maren: 'Write that I held a gate'; la riga si scrive solo con la scelta 'Write it'"}
          ],
          "reveals": []
        }
      ],
      "notes": [
        {"id": "breathing_hills", "hint": true, "text": "At dusk a wooded hill in the low vale breathed. I'll watch the hills from the high bridge, not from the river.", "where": "PROPOSTA: valli basse, al tramonto"},
        {"id": "eight_gates_eight_vats", "hint": true, "text": "Maren's tale is a plan. Eight gates, a vat of strong drink behind each. When it has drunk too much, it sleeps. Every head needs its own vat.", "where": "7.4, dopo il racconto di Maren (id della nota a margine dello script)"},
        {"id": "heads_without_vats", "hint": true, "text": "A head without a vat stays awake. I'll count the carts at the bridge before dusk, and deal with the waking heads first.", "where": "7.5, al ponte"},
        {"id": "heads_at_river", "hint": false, "text": "Eight heads drinking at the river. I counted the tails twice."},
        {"id": "moving_hill", "hint": false, "text": "A hill moved at sunset. Then it lay still again."},
        {"id": "trees_in_river", "hint": false, "text": "Whole trees in the river, roots and all. No storm last night.", "where": "PROPOSTA: il fiume della valle bassa"},
        {"id": "red_eyes_in_mist", "hint": false, "text": "Two red lights in the morning mist. Then two more."},
        {"id": "seven_beds_made", "hint": false, "text": "Seven beds made up for guests who will not come.", "where": "7.1, la casa di Old Tam e Old Edda"},
        {"id": "mourning_houses", "hint": false, "text": "Every year the lot falls on the lowest vale. Every house there is in mourning.", "where": "la valle più bassa"}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "Its eyes are red as winter cherries. Its eight heads and eight tails each move alone, moss and cypress and cedar grow on its body, and it is long enough to cover eight valleys and eight hills. Each year it demands a young woman. A stranger cast out of the sky met two old people weeping: the serpent had taken seven of their eight daughters. He promised to kill it for the hand of the last, whom he hid as a comb in his hair. He had eight vats of strong wine set behind eight gates. The serpent drank, slept, and he cut it apart. In its tail he found a sword."}
      ]
    },
    {
      "id": "tengu",
      "display_name": "Tengu",
      "land": "eight_vales",
      "page_as_found": "Deceives.",
      "lines": [
        {
          "id": "red_face", "category": "appearance", "kind": "seen",
          "text": "Half bird, half man. Red face, long nose, feather fan.",
          "routes": [
            {"type": "observe", "clue": "tengu_on_branch", "where": "7.3, dal bosco della cresta dei pini, mentre scende sul ramo"},
            {"type": "fight", "event": "fan_struck", "detail": "il ventaglio viene colpito e cade"}
          ],
          "reveals": ["highlight_part:fan"]
        },
        {
          "id": "high_peaks", "category": "place", "kind": "seen",
          "text": "It lives on high wooded peaks.",
          "routes": [
            {"type": "observe", "clue": "black_feathers_cedars", "where": "PROPOSTA: piume nere sui rami dei cedri alti, salendo alla cresta"},
            {"type": "deduce", "notes": ["path_pranks", "black_feathers_cedars"], "where": "appunti: scherzi sul sentiero + piume sui rami alti"}
          ],
          "reveals": ["map_hint:pine_ridge"]
        },
        {
          "id": "tests_proud", "category": "habit", "kind": "heard",
          "text": "Tests the proud with tricks.",
          "routes": [
            {"type": "listen", "source": "tricked_travellers", "where": "PROPOSTA: viaggiatori beffati sul sentiero della cresta"},
            {"type": "deduce", "notes": ["moved_signpost", "boasting_traveller"], "where": "appunti: cartello girato + il viaggiatore che se ne vantava"}
          ],
          "reveals": ["prompt:trial:keep_calm"]
        },
        {
          "id": "teaches_sword", "category": "habit", "kind": "heard",
          "text": "Teaches the sword to those who are worthy.",
          "routes": [
            {"type": "listen", "source": "c7_tengu", "where": "7.3, il tengu stesso: 'I taught a prince once'"},
            {"type": "fight", "event": "precise_parry", "detail": "parare un colpo preciso al momento giusto"}
          ],
          "reveals": []
        }
      ],
      "notes": [
        {"id": "moved_signpost", "hint": true, "text": "Someone turned the signpost on the pine ridge, and laughed up in the cedars. I'll look for it high, not on the path.", "where": "PROPOSTA: il cartello all'imbocco della cresta dei pini"},
        {"id": "boasting_traveller", "hint": true, "text": "A traveller bragged about his climb and woke up sitting in a stream. Whatever lives up here hates the proud. I'll keep my voice down.", "where": "PROPOSTA: un viaggiatore bagnato vicino al torrente"},
        {"id": "ask_again", "hint": true, "text": "If it takes something of mine, I won't grab. I'll ask. Then ask again, in the same voice.", "where": "prima di 7.3"},
        {"id": "tengu_on_branch", "hint": false, "text": "A red face on a cedar branch, watching the path. Then only wind."},
        {"id": "black_feathers_cedars", "hint": false, "text": "Black feathers caught high on the cedar branches."},
        {"id": "path_pranks", "hint": false, "text": "Stones moved on the path, a hat in a tree, wind blowing the wrong way.", "where": "il sentiero della cresta"}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "The tengu has a red face and a very long nose. It dresses as a mountain hermit and carries a feather fan that raises the wind. It guards forests and mountains from those who offend them. The king of the tengu lived on a holy mountain, and there taught the sword to a young prince in exile, who became a legend."}
      ]
    },
    {
      "id": "tatzelwurm",
      "display_name": "Tatzelwurm",
      "land": "eight_vales",
      "page_as_found": "Spits poison.",
      "lines": [
        {
          "id": "cat_head", "category": "appearance", "kind": "seen",
          "text": "A small dragon with a cat's head.",
          "routes": [
            {"type": "observe", "clue": "cat_face_at_dusk", "where": "PROPOSTA: tra i sassi del valico, al crepuscolo"},
            {"type": "fight", "event": "shield_block", "detail": "bloccarlo con uno scudo e vederne il muso"}
          ],
          "reveals": ["highlight_part:jaws"]
        },
        {
          "id": "hisses", "category": "habit", "kind": "seen",
          "text": "It hisses or whistles among the stones.",
          "routes": [
            {"type": "observe", "clue": "hiss_between_rocks", "where": "7.2, un fischio tra le rocce del valico"},
            {"type": "deduce", "notes": ["whistle_in_scree", "sheep_stay_up"], "where": "appunti: fischi nella pietraia + capre che non scendono"}
          ],
          "reveals": ["sense:hiss_warning"]
        },
        {
          "id": "deadly_breath", "category": "fear_respect", "kind": "heard",
          "text": "Its breath or venom can kill.",
          "routes": [
            {"type": "listen", "source": "c7_tatzelwurm_warning", "where": "7.2, il capraio: 'Then your chest shuts'"},
            {"type": "fight", "event": "breath_survived", "detail": "sopravvivere al soffio e vederne il colore"}
          ],
          "reveals": ["outline:venom_cloud"]
        },
        {
          "id": "crevices", "category": "place", "kind": "seen",
          "text": "It hides in crevices near the pastures.",
          "routes": [
            {"type": "observe", "clue": "dens_by_pasture", "where": "PROPOSTA: tane nelle rocce accanto ai pascoli alti"},
            {"type": "deduce", "notes": ["lost_sheep", "avoided_path"], "where": "PROPOSTA: pecore smarrite + sentiero evitato dai pastori"}
          ],
          "reveals": ["map_hint:tatzelwurm_dens"]
        },
        {
          "id": "strikes_when_disturbed", "category": "habit", "kind": "seen",
          "text": "Lives hidden. Seldom seen. Strikes when disturbed.",
          "routes": [
            {"type": "fight", "event": "tatzelwurm_freed", "detail": "fine dello scontro del valico (EV-2, c7_tatzelwurm_after)"},
            {"type": "observe", "clue": "quiet_scree", "where": "PROPOSTA: dopo EV-2, passare piano accanto alla tana: non esce"}
          ],
          "reveals": []
        }
      ],
      "notes": [
        {"id": "whistle_in_scree", "hint": true, "text": "A hiss, then a whistle, from the scree under the pass. I'll look between the low rocks, and walk wide of them.", "where": "la pietraia sotto il valico"},
        {"id": "sheep_stay_up", "hint": true, "text": "The goats won't come down that way. If its neck goes flat and the whistle rises, I'll step back.", "where": "7.2, dopo il capraio"},
        {"id": "breath_runs_out", "hint": true, "text": "Its breath comes in one green cloud, then it has to stop. I'll stay out of the cloud and strike when it's done.", "where": "7.2, dopo il primo soffio"},
        {"id": "cat_face_at_dusk", "hint": false, "text": "Between the stones at dusk: a cat's face on a lizard's body."},
        {"id": "hiss_between_rocks", "hint": false, "text": "Something hissed between the rocks, then whistled."},
        {"id": "dens_by_pasture", "hint": false, "text": "Holes in the rocks right by the pasture."},
        {"id": "lost_sheep", "hint": false, "text": "Two sheep missing from the high pasture."},
        {"id": "avoided_path", "hint": false, "text": "The herders take the long way round these rocks."},
        {"id": "quiet_scree", "hint": false, "text": "I passed its rocks slowly. It stayed in."}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "Farmers and herders tell of meeting it among the stones of the high valleys. A learned man gathered what they said. All of them spoke of a small dragon with a cat's head. Many had heard it hiss or whistle among the rocks. All of them said its breath or its venom could kill."}
      ]
    },
    {
      "id": "janas",
      "display_name": "Janas",
      "land": "eight_vales",
      "page_as_found": "Rock-house fairies.",
      "lines": [
        {
          "id": "tiny_women", "category": "appearance", "kind": "seen",
          "text": "Tiny, lovely women in fine dress and a bright kerchief.",
          "routes": [
            {"type": "observe", "clue": "from_threshold", "where": "PROPOSTA: dalla soglia di una casa nella roccia, di notte"},
            {"type": "fight", "event": "scattered_by_light", "detail": "le si vede quando la luce le fa scappare (la via sbagliata)"}
          ],
          "reveals": ["outline:janas_in_dark"]
        },
        {
          "id": "rock_rooms", "category": "place", "kind": "seen",
          "text": "They live in small rooms cut in the rock.",
          "routes": [
            {"type": "observe", "clue": "little_doors", "where": "S-VA2: porticine nella roccia sopra le terrazze"},
            {"type": "deduce", "notes": ["cut_rooms", "no_builders_marks"], "where": "appunti: stanze scavate + nessuna traccia di costruttori"}
          ],
          "reveals": ["map_hint:rock_houses"]
        },
        {
          "id": "gold_and_silver", "category": "habit", "kind": "heard",
          "text": "By night they weave gold and silver thread.",
          "routes": [
            {"type": "observe", "clue": "loom_song", "where": "PROPOSTA: il canto dei telai di notte, sul colle delle case nella roccia"},
            {"type": "deduce", "notes": ["gold_thread", "sound_from_hill"], "where": "appunti: filo d'oro e d'argento + rumore dal colle"}
          ],
          "reveals": ["prompt:pact:bring_thread"]
        },
        {
          "id": "help_or_punish", "category": "fear_respect", "kind": "heard",
          "text": "They help who respects them and punish who offends.",
          "routes": [
            {"type": "listen", "source": "old_man_helped_house", "where": "PROPOSTA: il vecchio che racconta di una casa aiutata"},
            {"type": "deduce", "notes": ["moved_path", "pranks_after_offence"], "where": "appunti: sentiero spostato + dispetti dopo un'offesa"}
          ],
          "reveals": ["prompt:pact:keep_silence"]
        }
      ],
      "notes": [
        {"id": "little_doors", "hint": true, "text": "Little doors cut in the rock above the terraces. Too small for any builder. Something hums in there after dark.", "where": "S-VA2, le case nella roccia"},
        {"id": "gold_thread", "hint": true, "text": "A gold thread on a thorn by the rock houses, and a silver one beside it. I'll come back at night, quietly, with a gift. No lantern.", "where": "PROPOSTA: un rovo vicino alle case nella roccia"},
        {"id": "pranks_after_offence", "hint": true, "text": "A herder laughed at the little doors. Next morning his hair was full of knots and his path was gone. I won't laugh.", "where": "PROPOSTA: un pastore delle terrazze"},
        {"id": "from_threshold", "hint": false, "text": "From the doorway, at night: three tiny women at a loom."},
        {"id": "cut_rooms", "hint": false, "text": "Rooms cut in the rock, smooth and very old."},
        {"id": "no_builders_marks", "hint": false, "text": "No tool marks. No footprints. Nobody remembers who made them."},
        {"id": "loom_song", "hint": false, "text": "Singing from the hill at night, and the clack of a loom."},
        {"id": "sound_from_hill", "hint": false, "text": "A sound from the hill after dark, like a shuttle going back and forth."},
        {"id": "moved_path", "hint": false, "text": "The path to the rock houses is not where it was yesterday."}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "On an old island, people found small rooms cut into the stone. Nobody remembered who had made them. People said they were the houses of the janas. At night, whoever passed close by heard the weavers singing and the sound of the golden looms. The janas helped those who respected them, and punished those who offended them with tricks."}
      ]
    },
    {
      "id": "simurgh",
      "display_name": "The Simurgh",
      "land": "eight_vales",
      "page_as_found": "Sacred. Heals.",
      "lines": [
        {
          "id": "peacock_shape", "category": "appearance", "kind": "seen",
          "text": "A huge peacock-like bird with a dog's head and lion's claws.",
          "routes": [
            {"type": "observe", "clue": "rises_from_ridge", "where": "PROPOSTA: dall'ultima cresta, quando si leva in volo"},
            {"type": "deduce", "notes": ["copper_feather", "claw_prints"], "where": "appunti: piuma color rame + orme di artigli"}
          ],
          "reveals": []
        },
        {
          "id": "carries_elephant", "category": "appearance", "kind": "seen",
          "text": "It carries an elephant.",
          "routes": [
            {"type": "observe", "clue": "shadow_on_vale", "where": "PROPOSTA: l'ombra che attraversa una valle intera"},
            {"type": "listen", "source": "old_man_flight", "where": "PROPOSTA: il vecchio che ne ricorda il volo"}
          ],
          "reveals": []
        },
        {
          "id": "tree_of_life", "category": "place", "kind": "heard",
          "text": "It rests on the Tree of Life.",
          "routes": [
            {"type": "listen", "source": "tree_in_sea_tale", "where": "PROPOSTA: chi racconta dell'albero nel mare"},
            {"type": "deduce", "notes": ["seeds_on_wind", "unseen_tree"], "where": "appunti: semi sparsi dal vento + albero che non si vede"}
          ],
          "reveals": ["map_hint:last_peak"]
        },
        {
          "id": "burn_a_feather", "category": "fear_respect", "kind": "heard",
          "text": "Burn a feather and it will come.",
          "routes": [
            {"type": "listen", "source": "abandoned_child_tale", "where": "PROPOSTA: la storia del bambino abbandonato"},
            {"type": "deduce", "notes": ["three_feathers", "young_mans_call"], "where": "appunti: le tre piume + la chiamata del giovane"}
          ],
          "reveals": ["prompt:feather_call"]
        }
      ],
      "notes": [
        {"id": "copper_feather", "hint": true, "text": "A copper feather as long as my arm, on the last ridge. Whatever dropped it lives higher still.", "where": "EV-8, la cima"},
        {"id": "three_feathers", "hint": true, "text": "The three feathers in my coat grow warm when I look at the last peak. I won't burn one just to see.", "where": "7.7, dalla cima (le piume vengono da M-04)"},
        {"id": "right_questions", "hint": true, "text": "It answers, but only the right questions. Before I climb, I'll learn its tale: the child, the feathers, the thirty birds."},
        {"id": "rises_from_ridge", "hint": false, "text": "From the ridge: something huge and copper rose, and the seeds fell like snow."},
        {"id": "claw_prints", "hint": false, "text": "Claw prints in the snow, wide as a lion's, deep as a cart's."},
        {"id": "shadow_on_vale", "hint": false, "text": "A shadow crossed the whole vale. It took a long time."},
        {"id": "seeds_on_wind", "hint": false, "text": "Seeds on the wind, from plants that do not grow up here."},
        {"id": "unseen_tree", "hint": false, "text": "The seeds come from above the clouds. I see no tree."},
        {"id": "young_mans_call", "hint": false, "text": "An old song in the vales: a boy with white hair burned a feather, and the sky answered."}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "When the Simurgh rises in flight, the seeds of every plant fall from its tree and the wind scatters them. A newborn boy with white hair was left on the mountains by his father. The Simurgh raised him in its nest and gave him three feathers. If he burned one, it would come to help him. So the bird guided the birth of his son, a great hero, and later healed him. One day thirty birds set out to find it, and found that they themselves were the Simurgh."}
      ]
    },
    {
      "id": "anzu",
      "display_name": "Anzû",
      "land": "eight_vales",
      "page_as_found": "Steals destiny.",
      "lines": [
        {
          "id": "lion_head", "category": "appearance", "kind": "seen",
          "text": "A giant eagle with a lion's head.",
          "routes": [
            {"type": "observe", "clue": "gliding_from_peak", "where": "PROPOSTA: dalla vetta, mentre plana sotto di Wren"},
            {"type": "fight", "event": "dive_survived", "detail": "sopravvivere alla picchiata"}
          ],
          "reveals": ["sense:dive_warning"]
        },
        {
          "id": "highest_peaks", "category": "place", "kind": "seen",
          "text": "It nests on the highest peaks.",
          "routes": [
            {"type": "observe", "clue": "nest_high_rocks", "where": "PROPOSTA: il nido tra le rocce più alte"},
            {"type": "deduce", "notes": ["bones_on_nest", "shadows_on_passes"], "where": "appunti: ossa sotto il nido + ombre sui valichi"}
          ],
          "reveals": ["map_hint:anzu_nest"]
        },
        {
          "id": "tablet_of_fates", "category": "tale", "kind": "heard",
          "text": "It stole the Tablet of Fates.",
          "routes": [
            {"type": "listen", "source": "theft_tale", "where": "PROPOSTA: chi racconta del furto"},
            {"type": "deduce", "notes": ["silence_on_world", "sudden_wind"], "where": "appunti: il silenzio sul mondo + vento improvviso"}
          ],
          "reveals": []
        },
        {
          "id": "weapon_charm", "category": "fear_respect", "kind": "heard",
          "text": "Its charm turns weapons to raw stuff.",
          "routes": [
            {"type": "listen", "source": "old_hunter_arrows", "where": "PROPOSTA: il cacciatore che ricorda frecce diventate legno e piume"},
            {"type": "fight", "event": "weapon_turned", "detail": "vedere l'arma trasformarsi colpendo il corpo"}
          ],
          "reveals": ["hud:weapon_charm"]
        },
        {
          "id": "flees_to_peaks", "category": "habit", "kind": "heard",
          "text": "When hunted, it flees to the peaks.",
          "routes": [
            {"type": "listen", "source": "old_climber", "where": "PROPOSTA: il vecchio delle cime"},
            {"type": "fight", "event": "wing_struck", "detail": "ferire un'ala e vederlo fuggire"}
          ],
          "reveals": ["highlight_part:wings"]
        }
      ],
      "notes": [
        {"id": "shadows_on_passes", "hint": true, "text": "A shadow crossed three passes in one breath. Nothing flies like that except up on the bare peaks. I'll climb above the clouds.", "where": "PROPOSTA: i valichi alti"},
        {"id": "arrows_to_sticks", "hint": true, "text": "The old hunter's arrows came back as sticks and loose feathers. I won't waste good steel on its body.", "where": "dopo il vecchio cacciatore"},
        {"id": "open_wings", "hint": true, "text": "When it turns in the air, its wings are wide open. The charm doesn't hold there. That's where I'll aim.", "where": "dopo la prima arma trasformata"},
        {"id": "gliding_from_peak", "hint": false, "text": "From the peak: a huge bird gliding below me. It had a lion's head."},
        {"id": "nest_high_rocks", "hint": false, "text": "A nest of whole trees, wedged in the highest rocks."},
        {"id": "bones_on_nest", "hint": false, "text": "Old bones under the nest. Big ones."},
        {"id": "silence_on_world", "hint": false, "text": "The old song says the whole world went quiet once."},
        {"id": "sudden_wind", "hint": false, "text": "A wind out of nowhere, and every bird in the vale fell silent."}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "One day Anzû stole the Tablet of Fates while its keeper bathed. On the tablet was written the fate of every living thing. The bird fled to the mountains, and silence fell on the world. A young warrior went out against it, but Anzû turned his arrows back into the stuff they were made of. On the advice of a wise counsellor, the warrior cut its wings, killed it and brought the tablet back."}
      ]
    }
  ],
  "partial_examples": {
    "orochi":     {"state": "STUDIED", "lines": ["eight_heads", "cherry_eyes"], "heard": ["young_woman"], "pending_links": [["breathing_hills", "trees_in_river"]]},
    "tengu":      {"state": "STUDIED", "lines": ["red_face"],                   "heard": ["tests_proud"]},
    "tatzelwurm": {"state": "STUDIED", "lines": ["cat_head", "hisses"],         "heard": ["deadly_breath"]},
    "janas":      {"state": "STUDIED", "lines": ["rock_rooms"],                 "heard": ["gold_and_silver"]},
    "simurgh":    {"state": "SIGHTED", "lines": [],                             "heard": []},
    "anzu":       {"state": "STUDIED", "lines": ["lion_head", "highest_peaks"], "heard": ["weapon_charm"]}
  }
}
```

`partial_examples` riproduce le pagine parziali delle sezioni 2-7 nel formato del salvataggio di `Bestiary` (`lines` e `heard` per creatura; `pending_links` come in `Bestiary.save_state()`), da usare come stato di prova o in un test di `BestiaryPageText`.
