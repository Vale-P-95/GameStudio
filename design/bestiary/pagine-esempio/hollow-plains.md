# Pagine d'esempio del Bestiario: The Hollow Plains

Stato: Draft, esempio per l'interfaccia. Otto pagine delle Hollow Plains da usare come dati di prova per il Bestiario in Godot (`BestiaryPanel`, `BestiaryPageText`). Stesso formato di [cedar-deep.md](cedar-deep.md) e [stillmere.md](stillmere.md).

Fonti: sezioni **Pagina.**, **Comportamento nel mondo.** e **Combattimento o prova.** di `design/bestiary/schede-dettaglio/hollow-plains.md`; sezione **Storia.** di `design/bestiary/bestiario.md` (`### Khodumodumo`, `### Bonnacon`, `### Basilisco`, `### Haetae`, `### Qilin`, `### Karkadann`, `### Bulgasari`, `### Manticora`); testi di gioco già scritti in `design/narrative/act2-hollow-plains-script.md` (scene 6.1-6.8 e sezione Bestiary pages) e `design/narrative/dialogue/act2_hollow_plains.dialogue` (stessi id di `Story.add_note`); ruoli e condizioni da `design/narrative/capitoli-atto2.md` (HP-1…HP-9), `design/narrative/regioni-e-creature.md` e `design/narrative/missioni.md` (S-PI1, S-PI2). Non esistono ancora dati degli incontri (`design/mechanics/data/`), pagine `.tres` né un level design delle Hollow Plains: i luoghi vengono dallo script e dalle schede.

Creature: tutte e otto. **Khodumodumo** (Warden, caccia, nessun patto possibile), **Bonnacon** (patto: non inseguirlo), **Basilisco** (caccia, secondaria S-PI2), **Haetae** (prova, secondaria S-PI1), **Qilin** (prova, compare solo se S-PI1 è finita con giustizia), **Karkadann** (caccia con via di patto), **Bulgasari** (patto con lotta possibile), **Manticora** (caccia, la guardia del consiglio). Rispetto a Cedar Deep l'interfaccia si prova su due casi nuovi: una pagina **Warden di sola caccia** (Khodumodumo, cinque righe, collegamenti in attesa) e una pagina **`SIGHTED` con una riga udita e nessuna scritta** (il qilin visto solo all'orizzonte).

Regole rispettate:
- D-004: le spiegazioni sono in italiano, tutto ciò che legge il giocatore è in inglese.
- D-046: ogni creatura ha una sola forma. Le righe aiutano Wren (`reveals`), non cambiano la creatura. Nessuno stato della pagina è legato alla forma. Per questo il racconto di Khodumodumo perde "with no clear form" dello script (il corpo non è amorfo: circa 60 m al garrese e 140 m di lunghezza, come la scheda), e la pagina "redatta" della manticora dello script (barre nere, "Devours those who go east.") non c'è.
- C-14 (21/12/2026): l'As found e le righe dicono il pericolo, mai la soluzione. Una riga può dire un fatto del mito (che cosa la creatura teme o di che cosa ha bisogno) ma non dà un ordine al giocatore. Per questo la riga dello script "Cut it open and they walk out." si ferma a "In its belly whole villages stay alive.", e l'As found del qilin non è "Appears for the just." (dice la condizione della prova). Le soluzioni stanno negli appunti di Wren, che sono suoi.
- Canone di Khodumodumo: è lungo circa 140 m; l'eroe del racconto si salva dalla gente che ha liberato **con l'astuzia** (bestiario: "L'eroe si salvò ogni volta con l'astuzia"). Lo script dice "by changing his shape": qui la riga e il racconto dicono "by cunning". Non c'è patto: si affronta in campo aperto o dall'interno (HP-7, M-06).
- D-020: nessuna riga e nessun appunto suggerisce di prendere parti dai corpi. Le parti rompibili (denti e zampe di Khodumodumo, macchia bianca del basilisco, corno del karkadann, proboscide del bulgasari, pungiglione della manticora) compaiono solo come eventi FIGHT, e gli appunti di Wren non le nominano. Il racconto del karkadann non riporta il commercio del suo corno (bestiario: "re e mercanti pagano fortune per averne un pezzo").
- Nel testo per il giocatore non compaiono popoli, paesi o religioni reali, né la Cancelleria. Il monaco del racconto del bulgasari diventa "a man running from soldiers". La `curator_note` resta vuota, come in `stillmere.md` e `cedar-deep.md`.
- Niente fatti del mito oltre quelli delle schede e del bestiario. Gli appunti di Wren sono nuovi (lo chiede il compito): prima persona, frasi brevi, dicono dove cercare e come comportarsi.

Quale testo esistente ho usato, quando le fonti non coincidono:
1. **As found, righe e racconti dello script** (sezione Bestiary pages e `Story.add_note` della scena) per Khodumodumo, haetae e bonnacon: riusati identici, tranne i tre tagli per D-046, C-14 e il canone (sezione 12). Gli id delle righe sono gli id di `Story.add_note` (`one_woman_hid`, `belly_holds_them_alive`, `the_saved_feared_him`, `hesitates`, `never_first`, `burning_trail`), come a Cedar Deep, dove le note dello script sono le righe della pagina.
2. **Righe della scheda di dettaglio** dove lo script non copre un fatto: le righe d'aspetto e d'abitudine di Khodumodumo, haetae e bonnacon, e tutte le righe di basilisco, qilin, karkadann, bulgasari e manticora, copiate identiche.
3. **As found della scheda** per basilisco, karkadann, bulgasari e manticora; per il qilin un As found nuovo dal bestiario ("Si mostra di rado"), sezione 12.
4. **Racconti**: Khodumodumo, haetae e bonnacon dallo script; gli altri cinque tradotti dalla **Storia.** del bestiario, senza fatti nuovi.

---

## 1. Come il codice mostra una pagina

Classi lette: `BestiaryPage`, `PageLineData`, `DiscoveryRoute`, `NoteData`, `TaleVersion`, `BestiaryCatalog` (`src/data/`), `Bestiary` e `BestiaryDiscovery` (`src/gameplay/bestiary/`), `BestiaryPageText` e `BestiaryPanel` (`src/ui/bestiary/`). La mappa è quella di `cedar-deep.md` §1, ripetuta qui perché il file si legga da solo.

### Campi usati

| Campo in questo documento | Campo GDScript | Note |
| --- | --- | --- |
| Id della creatura | `BestiaryPage.creature_id` (`StringName`) | Uguale a `CreatureData.id` |
| Nome | `BestiaryPage.display_name` | Titolo della pagina (`font_size=30`) e voce dell'indice |
| Warden | `BestiaryPage.warden` | `true` solo per Khodumodumo: le deduzioni si confermano a blocchi di tre (I-32) |
| As found | `BestiaryPage.as_found` (e `CreatureData.page_as_found`) | Living ink, preceduto da "As found:". Se è vuoto la pagina mostra `Only the name.` in grafite corsivo |
| Riga | `PageLineData` in `BestiaryPage.lines` | L'ordine dell'array è l'ordine sulla pagina |
| Id della riga | `PageLineData.id` | |
| Testo della riga | `PageLineData.text` | |
| Tipo seen/heard | `PageLineData.kind` (`SEEN` = 0, `HEARD` = 1) | |
| Categoria | `PageLineData.category` (`APPEARANCE` 0, `PLACE` 1, `HABIT` 2, `FEAR_RESPECT` 3, `TALE` 4) | Unica cosa visibile di una riga mancante (I-38) |
| Solo per scelta | `PageLineData.by_choice` | Sempre `false` qui |
| Via di scoperta | `DiscoveryRoute` in `PageLineData.routes` | `kind`: `OBSERVE` 0, `DEDUCE` 1, `FIGHT` 2, `LISTEN` 3 |
| Chiave della via | `DiscoveryRoute.key` | Id dell'indizio (observe), della fonte (listen), dell'evento (fight, con `:parte` come fa il generatore) |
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

Come si scrive una riga (`BestiaryDiscovery.route_completed` e `Bestiary.try_link`):
- Una via **observe, fight o listen** scrive subito una riga seen. Una riga heard resta "udita, non scritta" finché Wren non la scrive con `Story.add_note`, che costa inchiostro vivo (script dell'atto II, tabella degli hook di Cedar Deep). Nelle Hollow Plains lo script chiama `add_note` nelle scene 6.1, 6.3 e 6.4.
- Una via **deduce** (due appunti collegati) scrive la riga subito sulle pagine comuni, anche se è heard: appare in corsivo. Sulla pagina **Warden** il collegamento resta in attesa finché non sono tre; poi il blocco si conferma e le righe giuste si scrivono insieme.
- Ogni via **observe** aggiunge anche l'appunto con lo stesso id della chiave (I-16).

Convenzione dei riquadri qui sotto: `[living ink]`, `[grafite]` e `[corsivo]` indicano colore e stile del BBCode; il resto è il testo esatto.

---

## 2. Khodumodumo

| Campo | Valore |
| --- | --- |
| `creature_id` | `khodumodumo` |
| `display_name` | `Khodumodumo` |
| `warden` | `true` |
| `as_found` | `Immense. Swallows everything.` |
| Prova | Hunt, M-06, The edge of the sky (scene 6.6-6.7, HP-7): in campo aperto, oppure lasciandosi inghiottire e aprendo il ventre da dentro. Nessun patto. Dopo lo scontro va nel libro (`Story.catalogue`) e resta legato |

### Pagina completa (stato `CATALOGUED`, tutte le righe scritte)

```text
Khodumodumo
[living ink] As found: Immense. Swallows everything.

It is too large to see whole. It looks like a hill that walks.

It never stops eating. Nothing is too small or too large.

[corsivo] It swallowed until one woman was left, with child, hidden.

[corsivo] In its belly whole villages stay alive.

[corsivo] The one who freed them was feared by them. They tried to kill him. He escaped by cunning.

So vast it covers the horizon. It devours people and animals and is never
full, and it does not tell small prey from large. It ate until only one woman
was left alive, with child, in hiding. She bore a son who became a grown man at
once. He fought the monster, killed it and opened its belly, and everyone it
had swallowed came out. But the people he had saved were afraid of him and
tried more than once to kill him. Each time he saved himself by cunning.
```

As found e racconto dallo script (sezione Bestiary pages), con due tagli: "with no clear form" (D-046) e "by changing his shape" diventato "by cunning" (canone). Righe 3-5 dalle note dello script, con gli stessi id; la riga 4 perde "Cut it open and they walk out." (C-14) e la riga 5 cambia come il racconto. Righe 1-2 dalla scheda. Il racconto è il mito: Wren non uccide Khodumodumo, lo lega nel libro, e la pagina non lo dice.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `hill_that_walks` | SEEN | APPEARANCE | It is too large to see whole. It looks like a hill that walks. | OBSERVE `moving_horizon` (dall'altopiano più alto, l'orizzonte si muove) · DEDUCE `shadow_over_villages` + `silent_herds` | `map_hint:swallow_path`, `outline:khodumodumo_bulk` |
| 2 | `never_full` | SEEN | HABIT | It never stops eating. Nothing is too small or too large. | FIGHT `swallow_seen` (vederlo inghiottire senza scegliere) · OBSERVE `gone_alike` (recinti, aratri e carri spariti lungo la rotta) | `sense:swallow_pull`, `outline:stamp_shadow` |
| 3 | `one_woman_hid` | HEARD | TALE | It swallowed until one woman was left, with child, hidden. | LISTEN `old_woman` (6.4, cantina sotto il granaio, `c6_old_woman`) · LISTEN `old_woman_lullaby` (la ninna nanna di una vecchia nel villaggio vuoto) | — |
| 4 | `belly_holds_them_alive` | HEARD | HABIT | In its belly whole villages stay alive. | LISTEN `old_woman` (6.4) · DEDUCE `gold_in_folds` + `sealed_houses_open_doors` · FIGHT `belly_opened` (aprire il ventre, 6.7) | `prompt:tale_action:open_belly`, `dialogue:c6_inside` |
| 5 | `the_saved_feared_him` | HEARD | TALE | The one who freed them was feared by them. They tried to kill him. He escaped by cunning. | LISTEN `old_woman_ending` (6.4, "Tell me the end") · DEDUCE `marked_door` + `village_stone_tale` | `dialogue:c6_rest` |

La riga 4 apre la via "Let it swallow you" di 6.6 (`Story.khodumodumo_path = "inside"`); le righe 1 e 2 aiutano lo scontro in campo aperto. La riga 5 è quella che 6.8 controlla con `Story.has_note("khodumodumo", "the_saved_feared_him")`.

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `hill_that_walks` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `never_full` | (seen) | `. . . . . . . . . . . .  (What it does)` |
| `one_woman_hid` | `Heard, not yet written: It swallowed until one woman was left, with child, hidden.` | `. . . . . . . . . . . .  (Its tale)` |
| `belly_holds_them_alive` | `Heard, not yet written: In its belly whole villages stay alive.` | `. . . . . . . . . . . .  (What it does)` |
| `the_saved_feared_him` | `Heard, not yet written: The one who freed them was feared by them. They tried to kill him. He escaped by cunning.` | `. . . . . . . . . . . .  (Its tale)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `moving_horizon` | From the high plateau the horizon moved. Not cloud. It comes from the east and leaves the ground empty behind it. | Dove: l'altopiano più alto, la rotta da est |
| `dust_runs_to_it` | The dust and the grass ran toward its mouth. I ran sideways and it missed me. Never straight away from it. | Come: l'inghiottire si evita di lato |
| `gold_in_folds` | Warm gold light in the folds of its belly, like windows at night. Someone is alive in there. | Come: la via da dentro; insieme a `sealed_houses_open_doors` dà la riga 4 |

Appunti di servizio: `shadow_over_villages` "A shadow crossing the empty villages. No cloud above it." · `silent_herds` "No herds on the pastures. They left long before it came." · `gone_alike` "Along its path: a fence, a plough, a cart. All gone the same way." · `sealed_houses_open_doors` "Doors open, bread on the table. Nothing taken. Only the people." · `marked_door` "A door hacked by many blades. The man behind it was never caught." · `village_stone_tale` "Small marks on the village stone. A tale of a man they chased, who always got away."

### Pagina parziale (2 righe scritte su 5, un collegamento in attesa)

Wren ha visto i recinti e i carri spariti (`never_full`), ha annotato l'inizio del racconto della vecchia (`one_woman_hid`), ha sentito il resto ma non ha speso l'inchiostro (`belly_holds_them_alive` udita). Ha collegato l'ombra sui villaggi e le mandrie sparite: su una pagina Warden il collegamento aspetta altri due. Non ha ancora la fine (`the_saved_feared_him` mancante). Stato `STUDIED`: niente racconto.

```text
Khodumodumo
[living ink] As found: Immense. Swallows everything.

[grafite] . . . . . . . . . . . .  (What it looks like)

It never stops eating. Nothing is too small or too large.

[corsivo] It swallowed until one woman was left, with child, hidden.

[grafite, corsivo] Heard, not yet written: In its belly whole villages stay alive.

[grafite] . . . . . . . . . . . .  (Its tale)

[grafite] Links waiting: 1 of 3
```

Progresso: `lines_of(&"khodumodumo") = [&"never_full", &"one_woman_hid"]`, `heard_of(&"khodumodumo") = [&"belly_holds_them_alive"]`, `pending_links = {"khodumodumo": [["shadow_over_villages", "silent_herds"]]}`.

---

## 3. Bonnacon

| Campo | Valore |
| --- | --- |
| `creature_id` | `bonnacon` |
| `display_name` | `Bonnacon` |
| `warden` | `false` |
| `as_found` | `Burns.` |
| Prova | Pact, On the road (scena 6.3, HP-3): offrirgli un pascolo aperto e protetto, senza inseguirlo; via difficile: rincorrerlo sul fianco e chiudergli le vie di fuga |

### Pagina completa (stato `CATALOGUED`)

```text
Bonnacon
[living ink] As found: Burns.

Bull's body. Horse's mane. Horns curled back, useless.

Grazes in peace and does not attack first. Its horns curl back and wound no one.

Chased, it flees, and leaves a burning trail a long way behind it.

[corsivo] It needs open ground to escape.

A bull’s head and body with a horse’s mane. Hunters ringed one with spears and
dogs, sure of the kill. It did not lower its horns. It ran, and what it left
behind it burned them. They went home scorched and ashamed, and the beast went
on grazing.
```

As found, righe 2-3 e racconto dallo script, senza modifiche. Righe 1 e 4 dalla scheda. Le righe dello script prendono il posto di "It would rather run than fight." e "Its dung burns whoever follows it." della scheda, che dicono lo stesso fatto.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `horns_curled` | SEEN | APPEARANCE | Bull's body. Horse's mane. Horns curled back, useless. | OBSERVE `grazing_far` (da lontano mentre bruca) · FIGHT `horns_harmless` (le corna non feriscono mai) | `outline:bonnacon_in_grass` |
| 2 | `never_first` | SEEN | HABIT | Grazes in peace and does not attack first. Its horns curl back and wound no one. | OBSERVE `lets_it_graze` (6.3, scelta "Let it graze", `c6_bonnacon`) · DEDUCE `no_fight_marks` + `burnt_grass_line` | `prompt:trial:offer_pasture` |
| 3 | `burning_trail` | SEEN | HABIT | Chased, it flees, and leaves a burning trail a long way behind it. | OBSERVE `scorched_hunters` (6.3, scelta "Help them drive it") · LISTEN `burnt_herder` (un pastore con la mano scottata) · DEDUCE `burnt_grass_line` + `acrid_smell` | `sense:trail_warning`, `outline:burning_trail` |
| 4 | `open_ground` | HEARD | FEAR_RESPECT | It needs open ground to escape. | DEDUCE `never_in_gullies` + `burnt_grass_line` · FIGHT `cornered` (chiuso in una forra) | `map_hint:narrow_gullies` |

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `horns_curled` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `never_first` | (seen) | `. . . . . . . . . . . .  (What it does)` |
| `burning_trail` | (seen) | `. . . . . . . . . . . .  (What it does)` |
| `open_ground` | (non succede: nessuna via listen) | `. . . . . . . . . . . .  (What it fears or respects)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `burnt_grass_line` | Long lines of burnt grass across the pasture, all running away from the road. Something fled here. I won't walk behind it. | Dove: le strisce bruciate; pericolo: mai da dietro |
| `acrid_smell` | Smoke on its back and a sharp stink on the wind. If I smell that, I step out of its line. | Come: uscire dalla scia |
| `never_in_gullies` | It grazes only where the plain is wide, never between the tight hills. It wants room. I'll give it a quiet field and keep the hunters off. | Come: il patto, un pascolo aperto e protetto |

Appunti di servizio: `grazing_far` "A bull with a horse's mane, grazing. It looks at me and goes on eating." · `lets_it_graze` "It lifted its head, looked at us both, and went back to the grass." · `scorched_hunters` "The hunters ran behind it. Their legs are burnt." · `no_fight_marks` "No torn ground, no blood in these pastures. Nothing fights here."

### Pagina parziale (2 righe scritte su 4)

Wren l'ha visto bruciare da lontano (`horns_curled`) e l'ha lasciato pascolare (`never_first`). Non ha seguito i cacciatori (`burning_trail` mancante) e non ha capito di che cosa ha bisogno (`open_ground` mancante). Nessuna riga udita: il bonnacon non ha righe heard con una via listen.

```text
Bonnacon
[living ink] As found: Burns.

Bull's body. Horse's mane. Horns curled back, useless.

Grazes in peace and does not attack first. Its horns curl back and wound no one.

[grafite] . . . . . . . . . . . .  (What it does)

[grafite] . . . . . . . . . . . .  (What it fears or respects)
```

Progresso: `lines_of(&"bonnacon") = [&"horns_curled", &"never_first"]`, `heard_of(&"bonnacon") = []`.

---

## 4. Basilisco

| Campo | Valore |
| --- | --- |
| `creature_id` | `basilisk` |
| `display_name` | `Basilisk` |
| `warden` | `false` |
| `as_found` | `Kills by sight.` |
| Prova | Hunt, la tana al margine del deserto; secondaria S-PI2 (lo specchio lo ferma nel campo, la donnola lo scaccia nel campo del vicino) |

### Pagina completa (stato `CATALOGUED`)

```text
Basilisk
[living ink] As found: Kills by sight.

No longer than a dozen fingers. A white crown on its head.

Where it lives, the grass is dead and the stones are split.

It rises on the front of its body when it walks.

[corsivo] It fears the weasel, and its own reflection.

A small serpent of the dry lands. Its name means little king. A bright white
mark like a crown sits on its head, and it moves with the front of its body
held high. Its touch and its breath kill plants. Its breath scorches the grass
and splits the stones, and some say its look kills too. The people of the dry
lands feared it more than any other beast. Then they learned that the weasel
was its only enemy. Later a brave traveller faced it with a mirror. It saw its
own gaze and fell dead.
```

As found e righe dalla scheda, copiati identici. Racconto tradotto dal bestiario; la parte delle donnole gettate nelle tane, dove muoiono le due bestie, è lasciata fuori (età del pubblico). Nessun dato e nessuna pagina `.tres` esistono ancora.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `white_crown` | SEEN | APPEARANCE | No longer than a dozen fingers. A white crown on its head. | OBSERVE `basking_far` (da lontano mentre prende il sole) · FIGHT `part_broken:crown_spot` (rompere la macchia bianca) | `highlight_part:crown_spot` |
| 2 | `dead_ground` | SEEN | PLACE | Where it lives, the grass is dead and the stones are split. | OBSERVE `dead_ring` (il cerchio di terra morta intorno alla tana) · DEDUCE `dry_grass_patch` + `split_stones` | `map_hint:basilisk_den` |
| 3 | `walks_upright` | SEEN | HABIT | It rises on the front of its body when it walks. | OBSERVE `upright_glide` (lo si vede muoversi senza strisciare) · LISTEN `caravaner` (il carovaniere che lo evita) | `sense:gaze_warning` |
| 4 | `weasel_mirror` | HEARD | FEAR_RESPECT | It fears the weasel, and its own reflection. | LISTEN `snake_catchers` (i cacciatori di serpenti della piana) · FIGHT `mirror_shown` (usare uno specchio nello scontro) | `prompt:tale_action:show_mirror`, `prompt:tale_action:free_weasel` |

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `white_crown` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `dead_ground` | (seen) | `. . . . . . . . . . . .  (Where it lives)` |
| `walks_upright` | (seen) | `. . . . . . . . . . . .  (What it does)` |
| `weasel_mirror` | `Heard, not yet written: It fears the weasel, and its own reflection.` | `. . . . . . . . . . . .  (What it fears or respects)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `dead_ring` | A ring of dead grass where the plain turns to desert. The stones in it are split. Its den is in the middle. | Dove: il margine del deserto, il cerchio morto |
| `heavy_air` | When it looked at me the air went heavy and the ground turned pale. Next time I turn my face away first. | Come: lo sguardo si evita voltandosi |
| `polished_tin` | The snake catchers carry polished tin, not sticks. I'll find something that shines. | Come: l'azione del racconto, lo specchio |

`heavy_air` è un appunto sciolto, dato dopo il primo sguardo nello scontro. Appunti di servizio: `basking_far` "Something tiny on a hot rock, with a white mark on its head." · `upright_glide` "It moves with its head and chest held up. It doesn't crawl." · `dry_grass_patch` "Dry grass in one round patch. Green all around it." · `split_stones` "Stones split clean, as if by fire."

### Pagina parziale (2 righe scritte su 4)

Wren l'ha visto da lontano (`white_crown`) e ha trovato il cerchio morto (`dead_ground`), ha sentito i cacciatori di serpenti senza scrivere (`weasel_mirror` udita), non l'ha ancora visto muoversi (`walks_upright` mancante).

```text
Basilisk
[living ink] As found: Kills by sight.

No longer than a dozen fingers. A white crown on its head.

Where it lives, the grass is dead and the stones are split.

[grafite] . . . . . . . . . . . .  (What it does)

[grafite, corsivo] Heard, not yet written: It fears the weasel, and its own reflection.
```

Progresso: `lines_of(&"basilisk") = [&"white_crown", &"dead_ground"]`, `heard_of(&"basilisk") = [&"weasel_mirror"]`.

---

## 5. Haetae

| Campo | Valore |
| --- | --- |
| `creature_id` | `haetae` |
| `display_name` | `Haetae` |
| `warden` | `false` |
| `as_found` | `Horned.` |
| Prova | Trial, The empty village (scena 6.1, HP-1) e la lite di S-PI1: rispondere con gli appunti giusti, senza mentire; torna in 6.7 al margine della folla |

### Pagina completa (stato `CATALOGUED`)

```text
Haetae
[living ink] As found: Horned.

A lion's shape. Scales. One horn. A bell at the neck.

[corsivo] It lowers its horn at the guilty and spares the innocent. Before me it could not decide.

[corsivo] It guards houses from fire.

It sits where judgment is done.

Lion-shaped, covered in sharp scales, with a single horn and a bell at its
neck. It is brought before judges: when two people quarrel, it points its horn
at the one who lies. It does not attack the honest. Judges wear its likeness on
their robes, and its statues keep a house from fire.
```

As found, riga 2 e racconto dallo script, senza modifiche. Righe 1, 3 e 4 dalla scheda. La riga dello script prende il posto di "It strikes the guilty and spares the innocent." della scheda.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `lion_bell` | SEEN | APPEARANCE | A lion's shape. Scales. One horn. A bell at the neck. | OBSERVE `seated_close` (6.1, seduto in mezzo alla strada) · DEDUCE `bell_note` + `hall_statue` | `sense:bell_lie` |
| 2 | `hesitates` | HEARD | FEAR_RESPECT | It lowers its horn at the guilty and spares the innocent. Before me it could not decide. | OBSERVE `horn_lowered_raised` (6.1, `c6_empty_village`) · LISTEN `household_head` (il racconto di un capofamiglia) · OBSERVE `during_quarrel` (S-PI1, la sua reazione al litigio) | `prompt:trial:answer_true`, `dialogue:s_pi1_dispute` |
| 3 | `guards_fire` | HEARD | HABIT | It guards houses from fire. | DEDUCE `unburnt_houses` + `hall_statue` · LISTEN `old_man_fire` (un vecchio che ricorda l'incendio della piana) | — |
| 4 | `where_judged` | SEEN | PLACE | It sits where judgment is done. | OBSERVE `where_it_stops` (dove si ferma) · DEDUCE `seats_in_circle` + `bell_note` | `map_hint:judgment_halls` |

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `lion_bell` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `hesitates` | `Heard, not yet written: It lowers its horn at the guilty and spares the innocent. Before me it could not decide.` | `. . . . . . . . . . . .  (What it fears or respects)` |
| `guards_fire` | `Heard, not yet written: It guards houses from fire.` | `. . . . . . . . . . . .  (What it does)` |
| `where_judged` | (seen) | `. . . . . . . . . . . .  (Where it lives)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `bell_note` | Its bell rang once while a man spoke. Only once, and only for him. I won't tell it anything I can't prove. | Come: la prova, niente menzogne |
| `seats_in_circle` | Empty halls with the seats set in a circle. If it sits anywhere, it sits here. I'll wait at the door. | Dove: le sale vuote dove si giudicava |
| `far_behind` | When it gets up and walks between the houses, I'll follow far back. It wants to be watched, not crowded. | Come: seguirlo da distanza senza farsi vedere |

`far_behind` è un appunto sciolto, dato quando si alza la prima volta. Appunti di servizio: `seated_close` "A scaled beast with one horn, sitting in the road. A small bell at its neck." · `horn_lowered_raised` "It lowered its horn at me and raised it again. Each time the bell rang." · `during_quarrel` "Two families shouting over a field. It watched only one of them." · `hall_statue` "A stone beast with one horn by the hall door." · `unburnt_houses` "The houses near the statue never burned. The rest did." · `where_it_stops` "It stopped on the hall's threshold, and sat."

### Pagina parziale (2 righe scritte su 4)

Wren l'ha visto in strada (`lion_bell`) e ha annotato l'esitazione in 6.1 (`hesitates`), ha sentito del fuoco senza scrivere (`guards_fire` udita), non sa ancora dove si siede (`where_judged` mancante).

```text
Haetae
[living ink] As found: Horned.

A lion's shape. Scales. One horn. A bell at the neck.

[corsivo] It lowers its horn at the guilty and spares the innocent. Before me it could not decide.

[grafite, corsivo] Heard, not yet written: It guards houses from fire.

[grafite] . . . . . . . . . . . .  (Where it lives)
```

Progresso: `lines_of(&"haetae") = [&"lion_bell", &"hesitates"]`, `heard_of(&"haetae") = [&"guards_fire"]`.

---

## 6. Qilin

| Campo | Valore |
| --- | --- |
| `creature_id` | `qilin` |
| `display_name` | `Qilin` |
| `warden` | `false` |
| `as_found` | `Seldom seen.` |
| Prova | Trial, all'alba tra i campi dopo M-06 (HP-9): compare solo se in S-PI1 il campo è tornato a chi ne aveva diritto; non si combatte e non si insegue. Torna nell'epilogo, a Scrivenhold |

### Pagina completa (stato `CATALOGUED`)

```text
Qilin
[living ink] As found: Seldom seen.

A deer's body, an ox's tail, one horn.

Its fire does not burn.

[corsivo] It comes only where rule is just.

[corsivo] It harms no living thing.

[corsivo] It leaves again, for ages.

A gentle beast of good omen, with a deer's body, an ox's tail and one horn.
At times it is wrapped in flames that do not burn. It harms no living thing.
It shows itself only in times of great virtue, and keeps away from lands
ruled unjustly. Old songs praise its feet as a sign of nobility. In a year of
war, hunters caught one without knowing what it was. Only a great sage
understood, and he wept, because he felt his own end was near. Then it
appears no more, for ages.
```

Righe dalla scheda, copiate identiche. As found nuovo (sezione 12). Racconto tradotto dal bestiario, senza l'episodio degli animali dal collo lunghissimo.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `deer_ox_horn` | SEEN | APPEARANCE | A deer's body, an ox's tail, one horn. | OBSERVE `qilin_appears` (HP-9, nel momento in cui compare) · DEDUCE `light_prints` + `unbent_grass` | `outline:qilin_at_dawn` |
| 2 | `cold_fire` | SEEN | APPEARANCE | Its fire does not burn. | OBSERVE `grass_under_flames` (l'erba intatta sotto le fiamme) · LISTEN `girl_who_touched` (la storia di una bambina che lo ha toccato) | — |
| 3 | `just_rule` | HEARD | FEAR_RESPECT | It comes only where rule is just. | LISTEN `heads_favour` (i capifamiglia che ne parlano come di un favore) · DEDUCE `untouched_garden` + `field_returned` | `prompt:trial:just_deed` |
| 4 | `harms_nothing` | HEARD | HABIT | It harms no living thing. | OBSERVE `spares_insects` (non calpesta insetti né fiori) · LISTEN `farmer_tale` (il racconto di un contadino) | — |
| 5 | `leaves_again` | HEARD | HABIT | It leaves again, for ages. | LISTEN `plains_song` (una canzone della piana) · DEDUCE `lasting_bloom` + `light_prints` | — |

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `deer_ox_horn` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `cold_fire` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `just_rule` | `Heard, not yet written: It comes only where rule is just.` | `. . . . . . . . . . . .  (What it fears or respects)` |
| `harms_nothing` | `Heard, not yet written: It harms no living thing.` | `. . . . . . . . . . . .  (What it does)` |
| `leaves_again` | `Heard, not yet written: It leaves again, for ages.` | `. . . . . . . . . . . .  (What it does)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `light_prints` | Hoof prints at the edge of the fields that don't bend the grass. It was here at dawn. I won't run after it. | Dove: il margine dei campi all'alba; come: mai inseguirlo |
| `field_returned` | The field went back to the family it belonged to. If it comes at all, it will come after that. | Come: la condizione, la lite di S-PI1 risolta con giustizia |
| `flames_go_out` | If its flames go out and its ears drop, I've done something wrong. I'll stand still and let it look at me. | Come: il tell del ritiro; restare fermi |

Appunti di servizio: `qilin_appears` "At dawn, far off between the fields: a slim beast with one horn." · `unbent_grass` "The grass stands straight where something walked." · `grass_under_flames` "Flames on its shoulders. The grass under them is still green." · `untouched_garden` "A garden left whole where it stopped." · `spares_insects` "It stepped around a beetle." · `lasting_bloom` "Flowers still open where it stood, days later."

### Pagina parziale (0 righe scritte su 5, una udita)

È la pagina se in S-PI1 il campo non è tornato a chi ne aveva diritto: il qilin resta una sagoma all'orizzonte (HP-9). Wren ha sentito la canzone della piana ma non l'ha scritta. Stato `SIGHTED`.

```text
Qilin
[living ink] As found: Seldom seen.

[grafite] . . . . . . . . . . . .  (What it looks like)

[grafite] . . . . . . . . . . . .  (What it looks like)

[grafite] . . . . . . . . . . . .  (What it fears or respects)

[grafite] . . . . . . . . . . . .  (What it does)

[grafite, corsivo] Heard, not yet written: It leaves again, for ages.
```

Progresso: `lines_of(&"qilin") = []`, `heard_of(&"qilin") = [&"leaves_again"]`.

---

## 7. Karkadann

| Campo | Valore |
| --- | --- |
| `creature_id` | `karkadann` |
| `display_name` | `Karkadann` |
| `warden` | `false` |
| `as_found` | `Charges. Tames not.` |
| Prova | Hunt, pascoli aperti lungo un corso d'acqua (luogo da decidere nel level design); via alternativa Pact: una persona pura e disarmata lo calma senza lotta |

### Pagina completa (stato `CATALOGUED`)

```text
Karkadann
[living ink] As found: Charges. Tames not.

Black scaly skin. A buffalo's frame. One horn on the nose.

Three yellow hooves on each foot.

[corsivo] It drives even elephants from its plain.

[corsivo] Force never tames it.

[corsivo] It grows calm before a pure girl.

A fierce beast of the hot plains, with a buffalo's frame, black scaly skin and
one horn that curves up from its nose. It drives even elephants from its
pastures, and no hunter has ever tamed it by force. It grows calm only before
a pure girl. At first the wise described it as a common animal. Over the
generations it became more and more wondrous.
```

As found e righe dalla scheda, copiati identici. Racconto dal bestiario (aspetto, comportamento e la parte sui sapienti); il corno come medicina e come tesoro di re e mercanti è lasciato fuori (D-020).

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `nose_horn` | SEEN | APPEARANCE | Black scaly skin. A buffalo's frame. One horn on the nose. | OBSERVE `grazing_by_stream` (da lontano mentre pascola) · FIGHT `part_broken:horn` (rompere il corno) | `highlight_part:horn` |
| 2 | `three_hooves` | SEEN | APPEARANCE | Three yellow hooves on each foot. | OBSERVE `prints_by_water` (le impronte vicino all'acqua) · DEDUCE `three_part_tracks` + `mud_by_stream` | `sense:charge_dust` |
| 3 | `drives_elephants` | HEARD | HABIT | It drives even elephants from its plain. | LISTEN `merchant_lost_cart` (un mercante che ha perso un carro) · DEDUCE `trampled_ground` + `no_big_beasts` | `map_hint:karkadann_pasture` |
| 4 | `force_never` | HEARD | FEAR_RESPECT | Force never tames it. | LISTEN `failed_hunters` (cacciatori falliti alla locanda) · FIGHT `force_failed` (cariche inutili contro la sua forza) | — |
| 5 | `calm_before_pure` | HEARD | FEAR_RESPECT | It grows calm before a pure girl. | LISTEN `grandmother_song` (la canzone di una nonna) · OBSERVE `stops_before_unarmed` (si ferma di fronte a una persona disarmata) | `prompt:tale_action:unarmed_presence` |

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `nose_horn` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `three_hooves` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `drives_elephants` | `Heard, not yet written: It drives even elephants from its plain.` | `. . . . . . . . . . . .  (What it does)` |
| `force_never` | `Heard, not yet written: Force never tames it.` | `. . . . . . . . . . . .  (What it fears or respects)` |
| `calm_before_pure` | `Heard, not yet written: It grows calm before a pure girl.` | `. . . . . . . . . . . .  (What it fears or respects)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `trampled_ground` | Trampled grass along the stream, and no other big beast anywhere near. This is its pasture. I'll keep the water between us. | Dove: il pascolo lungo l'acqua; come: l'acqua rallenta la carica |
| `three_hoof_dust` | When it scrapes the ground, dust rises from three hooves at once. Then it comes. I'll step aside at the last moment. | Come: il tell della carica |
| `empty_hands` | The hunters with spears came back broken. I'll try it with empty hands. | Come: la via del patto, disarmati |

Appunti di servizio: `grazing_by_stream` "A black beast with one horn, grazing by the stream." · `prints_by_water` "Prints by the water. Three hooves to a foot." · `three_part_tracks` "Tracks in three parts, pressed deep." · `mud_by_stream` "Soft mud all along the stream." · `no_big_beasts` "No large animal grazes anywhere near here." · `stops_before_unarmed` "It stopped. In front of someone with empty hands, it just stopped."

### Pagina parziale (2 righe scritte su 5)

Wren l'ha visto pascolare (`nose_horn`) e ha letto le impronte (`three_hooves`), ha sentito i cacciatori alla locanda senza scrivere (`force_never` udita), non sa del suo territorio (`drives_elephants` mancante) né di che cosa lo calma (`calm_before_pure` mancante).

```text
Karkadann
[living ink] As found: Charges. Tames not.

Black scaly skin. A buffalo's frame. One horn on the nose.

Three yellow hooves on each foot.

[grafite] . . . . . . . . . . . .  (What it does)

[grafite, corsivo] Heard, not yet written: Force never tames it.

[grafite] . . . . . . . . . . . .  (What it fears or respects)
```

Progresso: `lines_of(&"karkadann") = [&"nose_horn", &"three_hooves"]`, `heard_of(&"karkadann") = [&"force_never"]`.

---

## 8. Bulgasari

| Campo | Valore |
| --- | --- |
| `creature_id` | `bulgasari` |
| `display_name` | `Bulgasari` |
| `warden` | `false` |
| `as_found` | `Eats iron. Cannot be killed.` |
| Prova | Pact, fattorie abbandonate con attrezzi arrugginiti (luogo da decidere nel level design): offrire metallo comune, mai l'arma di Wren, e farlo seguire fino a un punto sicuro; via di lotta lenta |

### Pagina completa (stato `CATALOGUED`)

```text
Bulgasari
[living ink] As found: Eats iron. Cannot be killed.

A bear's body, an elephant's trunk, a rhino's eyes, a tiger's claws.

[corsivo] It is born tiny and grows with every piece of metal.

It eats needles, nails, tools and, above all, weapons.

[corsivo] Fire does not kill it. It makes it burn.

[corsivo] Its image on a wall keeps nightmares and plague away.

A man running from soldiers hid in a house. To pass the time he shaped a tiny
figure from grains of rice and fed it needles. The figure grew, and began to
eat the weapons of the kingdom. The soldiers attacked it with fire, but the
creature, burning, set a whole village alight. Some say it was stopped in the
end. Others say it still wanders.
```

As found e righe dalla scheda, copiati identici. Racconto tradotto dal bestiario: "un monaco" diventa "a man", e "i monaci la sconfissero" diventa "it was stopped" (niente religioni nel testo di gioco).

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `composite` | SEEN | APPEARANCE | A bear's body, an elephant's trunk, a rhino's eyes, a tiger's claws. | OBSERVE `chewing_plough` (da vicino mentre mangia) · FIGHT `part_broken:trunk` (rompere la proboscide) | `highlight_part:trunk` |
| 2 | `grows_with_metal` | HEARD | HABIT | It is born tiny and grows with every piece of metal. | LISTEN `old_woman_small_one` (una vecchia che ne ricorda uno piccolo) · DEDUCE `small_prints` + `large_prints` | — |
| 3 | `eats_weapons` | SEEN | HABIT | It eats needles, nails, tools and, above all, weapons. | OBSERVE `stripped_farm` (i resti del metallo nelle case svuotate) · FIGHT `weapon_snatched` (gli sfila un'arma) | `sense:weapon_sniff`, `prompt:trial:offer_metal` |
| 4 | `fire_burns` | HEARD | FEAR_RESPECT | Fire does not kill it. It makes it burn. | LISTEN `field_burners` (i contadini che bruciarono un campo) · FIGHT `set_alight` (il fuoco lo infuria) | `sense:fire_rage` |
| 5 | `image_wards` | HEARD | TALE | Its image on a wall keeps nightmares and plague away. | LISTEN `empty_villagers` (la gente dei villaggi vuoti) · DEDUCE `effigy_on_column` + `effigy_on_chimney` | — |

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `composite` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `grows_with_metal` | `Heard, not yet written: It is born tiny and grows with every piece of metal.` | `. . . . . . . . . . . .  (What it does)` |
| `eats_weapons` | (seen) | `. . . . . . . . . . . .  (What it does)` |
| `fire_burns` | `Heard, not yet written: Fire does not kill it. It makes it burn.` | `. . . . . . . . . . . .  (What it fears or respects)` |
| `image_wards` | `Heard, not yet written: Its image on a wall keeps nightmares and plague away.` | `. . . . . . . . . . . .  (Its tale)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `stripped_farm` | Every nail pulled from the doors of this farm, and the plough blade chewed. It goes where the metal is. I'll keep my blade sheathed. | Dove: le fattorie col metallo; come: non estrarre l'arma |
| `nail_trail` | It follows the smell of iron. I'll lay old nails on the ground, far from me, and lead it somewhere safe. | Come: il patto, l'offerta di metallo comune |
| `glowing_seams` | The farmers burned a field to stop it. It walked out glowing red at the seams. No fire, then. | Pericolo: il fuoco lo rende furioso |

`nail_trail` è un appunto sciolto, dato dopo averlo visto mangiare. Appunti di servizio: `chewing_plough` "It chews a plough blade. Sparks fall from its trunk." · `small_prints` "Small prints by an old forge." · `large_prints` "The same prints by the barn, much larger." · `effigy_on_column` "Its shape carved on a column." · `effigy_on_chimney` "The same shape painted on a chimney."

### Pagina parziale (2 righe scritte su 5)

Wren l'ha visto mangiare (`composite`) e ha trovato la fattoria spogliata (`eats_weapons`), ha sentito la vecchia senza scrivere (`grows_with_metal` udita), non sa ancora del fuoco (`fire_burns` mancante) né delle effigi (`image_wards` mancante).

```text
Bulgasari
[living ink] As found: Eats iron. Cannot be killed.

A bear's body, an elephant's trunk, a rhino's eyes, a tiger's claws.

[grafite, corsivo] Heard, not yet written: It is born tiny and grows with every piece of metal.

It eats needles, nails, tools and, above all, weapons.

[grafite] . . . . . . . . . . . .  (What it fears or respects)

[grafite] . . . . . . . . . . . .  (Its tale)
```

Progresso: `lines_of(&"bulgasari") = [&"composite", &"eats_weapons"]`, `heard_of(&"bulgasari") = [&"grows_with_metal"]`.

---

## 9. Manticora

| Campo | Valore |
| --- | --- |
| `creature_id` | `manticore` |
| `display_name` | `Manticore` |
| `warden` | `false` |
| `as_found` | `Eats men. Obeys.` |
| Prova | Hunt, The east road (scena 6.5, HP-6): la guardia del consiglio dei capifamiglia. Dopo lo scontro va nel libro (`Story.catalogue("manticore")`) |

### Pagina completa (stato `CATALOGUED`)

```text
Manticore
[living ink] As found: Eats men. Obeys.

A red lion's body, a human face, three rows of teeth.

Its tail is a scorpion's, thick with spines.

[corsivo] Its voice is a flute and a trumpet at once.

[corsivo] Of all prey, it loves men.

A healer at the court of a great king told of this beast. It threw the spines
of its tail at its enemies, then ate them with its three rows of teeth. Its
voice was like a flute and a trumpet together. Since then travellers fear that
sound on the open plains.
```

As found e righe dalla scheda, copiati identici. Racconto tradotto dal bestiario; "like a flute and a trumpet together" viene dalla pagina dello script. Lo stato "redatto" dello script ("Devours those who go east." e le barre nere) e la scena `Story.unredact` non ci sono: dipendono dalla Cancelleria (D-046, P-07).

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `human_face` | SEEN | APPEARANCE | A red lion's body, a human face, three rows of teeth. | OBSERVE `behind_rock` (da dietro una roccia) · FIGHT `leap_dodged` (vederla da vicino dopo un balzo schivato) | `outline:manticore_on_mound` |
| 2 | `scorpion_tail` | SEEN | APPEARANCE | Its tail is a scorpion's, thick with spines. | OBSERVE `tail_watching` (la coda mentre scruta) · FIGHT `volley_blocked` (parare la raffica) | `highlight_part:stinger`, `sense:volley_warning` |
| 3 | `flute_trumpet` | HEARD | HABIT | Its voice is a flute and a trumpet at once. | LISTEN `c6_council` (6.2, Wren lo ripete ai capifamiglia) · LISTEN `escaped_traveller` (un viandante sfuggito) · DEDUCE `sound_before` + `silent_birds` | `prompt:tale_action:cover_voice` |
| 4 | `loves_men` | HEARD | FEAR_RESPECT | Of all prey, it loves men. | LISTEN `heads_whisper` (i capifamiglia che ne parlano a bassa voce) · DEDUCE `travellers_packs` + `east_road_empty` | — |

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `human_face` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `scorpion_tail` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `flute_trumpet` | `Heard, not yet written: Its voice is a flute and a trumpet at once.` | `. . . . . . . . . . . .  (What it does)` |
| `loves_men` | `Heard, not yet written: Of all prey, it loves men.` | `. . . . . . . . . . . .  (What it fears or respects)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `east_road_guard` | The heads keep a guard on the east road. It sits on a mound and watches for the curious. I'll come at it from behind the rocks. | Dove: la strada dell'est; come: avvicinarsi coperti |
| `tail_glows_red` | Its tail arched over its back and glowed red. Then the spines flew. Next time I'm behind stone before it arches. | Come: il tell della raffica, cercare riparo |
| `head_ringing` | When it called, my head rang like a struck pot. I need something to drown that sound out. | Come: l'azione del racconto, coprire la voce |

`tail_glows_red` e `head_ringing` sono appunti sciolti, dati nello scontro. Appunti di servizio: `behind_rock` "From behind a rock: a red lion with a man's face." · `tail_watching` "Its tail curls over its back while it watches the road." · `sound_before` "A sound like a flute and a trumpet, just before it came." · `silent_birds` "No birds on the east road." · `travellers_packs` "Travellers' packs by its mound. Nobody came back for them." · `east_road_empty` "Nobody walks the east road any more."

### Pagina parziale (2 righe scritte su 4)

Wren l'ha vista da dietro una roccia (`human_face`) e ha guardato la coda (`scorpion_tail`), ha sentito della voce dai capifamiglia senza scrivere (`flute_trumpet` udita), non ha collegato gli zaini e la strada vuota (`loves_men` mancante).

```text
Manticore
[living ink] As found: Eats men. Obeys.

A red lion's body, a human face, three rows of teeth.

Its tail is a scorpion's, thick with spines.

[grafite, corsivo] Heard, not yet written: Its voice is a flute and a trumpet at once.

[grafite] . . . . . . . . . . . .  (What it fears or respects)
```

Progresso: `lines_of(&"manticore") = [&"human_face", &"scorpion_tail"]`, `heard_of(&"manticore") = [&"flute_trumpet"]`.

---

## 10. Il taccuino come appare (`BestiaryPageText.notebook_bbcode`)

Con gli appunti di Wren di ogni creatura nel taccuino:

```text
Notebook

Khodumodumo
- From the high plateau the horizon moved. Not cloud. It comes from the east and leaves the ground empty behind it.
- The dust and the grass ran toward its mouth. I ran sideways and it missed me. Never straight away from it.
- Warm gold light in the folds of its belly, like windows at night. Someone is alive in there.

Bonnacon
- Long lines of burnt grass across the pasture, all running away from the road. Something fled here. I won't walk behind it.
- Smoke on its back and a sharp stink on the wind. If I smell that, I step out of its line.
- It grazes only where the plain is wide, never between the tight hills. It wants room. I'll give it a quiet field and keep the hunters off.

Basilisk
- A ring of dead grass where the plain turns to desert. The stones in it are split. Its den is in the middle.
- When it looked at me the air went heavy and the ground turned pale. Next time I turn my face away first.
- The snake catchers carry polished tin, not sticks. I'll find something that shines.

Haetae
- Its bell rang once while a man spoke. Only once, and only for him. I won't tell it anything I can't prove.
- Empty halls with the seats set in a circle. If it sits anywhere, it sits here. I'll wait at the door.
- When it gets up and walks between the houses, I'll follow far back. It wants to be watched, not crowded.

Qilin
- Hoof prints at the edge of the fields that don't bend the grass. It was here at dawn. I won't run after it.
- The field went back to the family it belonged to. If it comes at all, it will come after that.
- If its flames go out and its ears drop, I've done something wrong. I'll stand still and let it look at me.

Karkadann
- Trampled grass along the stream, and no other big beast anywhere near. This is its pasture. I'll keep the water between us.
- When it scrapes the ground, dust rises from three hooves at once. Then it comes. I'll step aside at the last moment.
- The hunters with spears came back broken. I'll try it with empty hands.

Bulgasari
- Every nail pulled from the doors of this farm, and the plough blade chewed. It goes where the metal is. I'll keep my blade sheathed.
- It follows the smell of iron. I'll lay old nails on the ground, far from me, and lead it somewhere safe.
- The farmers burned a field to stop it. It walked out glowing red at the seams. No fire, then.

Manticore
- The heads keep a guard on the east road. It sits on a mound and watches for the curious. I'll come at it from behind the rocks.
- Its tail arched over its back and glowed red. Then the spines flew. Next time I'm behind stone before it arches.
- When it called, my head rang like a struck pot. I need something to drown that sound out.
```

Il codice elenca gli appunti nell'ordine di `BestiaryPage.notes`, raggruppati per pagina, e salta le pagine senza appunti posseduti. Oggi mostra anche gli appunti di servizio: il campo `hint` proposto in `stillmere.md` §7 li separerebbe.

---

## 11. Campi proposti per il codice

Valgono tutte le proposte di `stillmere.md` §7 e di `cedar-deep.md` §11 (`warden`, `land`, `by_choice` nel JSON, `state` e `pending_links` in `partial_examples`, `SETS`, `NAMES` e `TEXTS` nel generatore). Qui sotto solo ciò che è **nuovo rispetto a `cedar-deep.md`**.

| Dove | Proposta | Perché |
| --- | --- | --- |
| JSON degli incontri | `requires_flag` sull'incontro (qui `"Story.spi1_field_returned"` per il qilin) | Il qilin compare solo se S-PI1 finisce con giustizia (HP-9). Oggi nessun dato degli incontri dice quando una creatura si mostra. Il nome del flag è da decidere con la Trama: lo script non lo definisce ancora |
| `partial_examples` | `heard` non vuoto con `state: "SIGHTED"` e `lines` vuoto (qilin) | Prova che `BestiaryPageText` mostri una riga udita anche su una pagina senza righe scritte |
| `tools/scripts/gen_bestiary_pages.py` | `WARDENS` con `khodumodumo`; `SETS` con un futuro `incontri-hollow-plains.json`; `NAMES` e `TEXTS` per le otto creature | Oggi nessuna pagina delle Hollow Plains si genera. Con la chiave `warden` nel JSON (proposta di `cedar-deep.md`) `WARDENS` non servirebbe più |
| `design/mechanics/data/` | un nuovo `incontri-hollow-plains.json` col blocco della sezione 13 | Il file non esiste; il blocco ha già il formato del generatore |
| `BestiaryPageText` | nessuna | Tutti gli stati usati qui ci sono già |

Nuovi id usati qui, da aggiungere dove UI e incontri li leggono, se accettati:
- `reveals`: `map_hint:swallow_path`, `outline:khodumodumo_bulk`, `sense:swallow_pull`, `outline:stamp_shadow`, `prompt:tale_action:open_belly`, `dialogue:c6_inside`, `dialogue:c6_rest`, `outline:bonnacon_in_grass`, `prompt:trial:offer_pasture`, `sense:trail_warning`, `outline:burning_trail`, `map_hint:narrow_gullies`, `highlight_part:crown_spot`, `map_hint:basilisk_den`, `sense:gaze_warning`, `prompt:tale_action:show_mirror`, `prompt:tale_action:free_weasel`, `sense:bell_lie`, `prompt:trial:answer_true`, `dialogue:s_pi1_dispute`, `map_hint:judgment_halls`, `outline:qilin_at_dawn`, `prompt:trial:just_deed`, `highlight_part:horn`, `sense:charge_dust`, `map_hint:karkadann_pasture`, `prompt:tale_action:unarmed_presence`, `highlight_part:trunk`, `sense:weapon_sniff`, `prompt:trial:offer_metal`, `sense:fire_rage`, `outline:manticore_on_mound`, `highlight_part:stinger`, `sense:volley_warning`, `prompt:tale_action:cover_voice`.
- Eventi FIGHT: `swallow_seen`, `belly_opened`, `horns_harmless`, `cornered`, `part_broken:crown_spot`, `mirror_shown`, `part_broken:horn`, `force_failed`, `part_broken:trunk`, `weapon_snatched`, `set_alight`, `leap_dodged`, `volley_blocked`.
- Fonti LISTEN: `old_woman`, `old_woman_lullaby`, `old_woman_ending`, `burnt_herder`, `caravaner`, `snake_catchers`, `household_head`, `old_man_fire`, `girl_who_touched`, `heads_favour`, `farmer_tale`, `plains_song`, `merchant_lost_cart`, `failed_hunters`, `grandmother_song`, `old_woman_small_one`, `field_burners`, `empty_villagers`, `c6_council`, `escaped_traveller`, `heads_whisper`. `old_woman`, `old_woman_ending` e `c6_council` corrispondono a dialoghi che esistono già (`c6_old_woman`, `c6_council`).
- Righe: tutte, tranne le sei che hanno l'id di `Story.add_note` nello script (`one_woman_hid`, `belly_holds_them_alive`, `the_saved_feared_him`, `hesitates`, `never_first`, `burning_trail`).
- Appunti: tutti quelli di questo file.
- Nomi inglesi da confermare in `nomi.md`: `Basilisk`, `Qilin`, `Karkadann`, `Bulgasari`. `Khodumodumo`, `Bonnacon`, `Haetae` e `Manticore` sono già nello script.

---

## 12. Differenze con i dati esistenti

| Creatura | Cosa | Nei dati esistenti | In questo file | Perché |
| --- | --- | --- | --- | --- |
| Khodumodumo | As found | Scheda: `Immense. Swallows all.` Script e dialoghi: `Immense. Swallows everything.` | `Immense. Swallows everything.` | Vale lo script (C-14, livello 3); lo dicono tre scene (6.2, 6.4 e la pagina) |
| Khodumodumo | Riga "alive inside" | Script: "In its belly whole villages stay alive. Cut it open and they walk out." Scheda: "Those it swallowed are still alive inside." | "In its belly whole villages stay alive." (id dello script) | C-14: "Cut it open" è la soluzione. Resta nel racconto, che si legge solo da `CATALOGUED` |
| Khodumodumo | Riga e racconto, fine | Script: "He escaped by changing shape." / "by changing his shape". Bestiario: "con l'astuzia. Una volta si trasformò in una pietra" | "He escaped by cunning." / "by cunning" | Canone del compito. Le battute della vecchia (6.4) e di Tessel (6.8) parlano ancora di cambiare forma: da allineare dalla Trama |
| Khodumodumo | Racconto, aspetto | Script: "So vast it covers the horizon, with no clear form." Bestiario: "una massa senza forma precisa" | "So vast it covers the horizon." | D-046: niente versione amorfa; la scheda gli dà un corpo (circa 140 m) |
| Khodumodumo | Righe | Scheda: 5 righe, tra cui "Its son was born grown, and killed it." | Righe 1-2 della scheda + 3 dello script | "Its son" è un errore (il figlio è della donna nascosta), e la riga dice la soluzione. `one_woman_hid` dello script copre l'inizio del racconto. "The people it freed feared the one who freed them." della scheda è sostituita da `the_saved_feared_him`, che 6.8 controlla |
| Khodumodumo | Warden | Script: "There is no pact with this Warden." `WARDENS` del generatore: solo `tarantasio` e `humbaba` | `true` | Da aggiungere al generatore |
| Bonnacon | As found | Scheda: `Flees, burning.` Script e HP-3: `Burns.` | `Burns.` | Vale lo script (C-14) |
| Bonnacon | Righe | Scheda: "It would rather run than fight." e "Its dung burns whoever follows it." (heard) | `never_first` e `burning_trail` dello script, seen | Stessi fatti; lo script le scrive nella scena 6.3, dove Wren le vede |
| Haetae | As found | Scheda: `Judges. Burns not.` Script e 6.1: `Horned.` | `Horned.` | Vale lo script (C-14) |
| Haetae | Righe | Scheda: "It strikes the guilty and spares the innocent." | `hesitates` dello script | Stesso fatto, più la reazione a Wren che 6.1 e 6.7 mettono in scena |
| Qilin | As found | Scheda: `Appears for the just.` | `Seldom seen.` | C-14: la scheda dice la condizione della prova. "Seldom seen." viene dal bestiario ("Si mostra di rado"). Da confermare dal Bestiario |
| Manticora | As found | Script: `Devours those who go east. [black bars]` (redatta). Scheda: `Eats men. Obeys.` | `Eats men. Obeys.` | D-046 e P-07: niente stato redatto; il ruolo della Cancelleria è in ripensamento |
| Manticora | Racconto | Script: la pagina "after undoing the redaction" (descrizione) | Storia del bestiario tradotta | La pagina dello script è legata alla redazione; il racconto del bestiario non lo è |
| Basilisco, qilin, karkadann, bulgasari, manticora | Righe | Solo la scheda | Uguali alla scheda | Nessun dato esiste |
| Basilisco, qilin, karkadann, bulgasari | Racconto | Nessun testo inglese | Tradotto dal bestiario | Lasciati fuori: le donnole che muoiono nelle tane (basilisco), gli animali dal collo lungo (qilin), il corno come medicina e tesoro (karkadann, D-020), il monaco (bulgasari) |
| Tutte | Testo degli appunti | Nessun appunto nei dati | Inglese, voce di Wren | Come in `stillmere.md` e `cedar-deep.md` |
| Tutte | `curator_note` | Nessuna | Vuota | Regola del testo per il giocatore |

Da segnalare anche, senza cambiare niente:
- Lo script delle Hollow Plains nomina ancora la Cancelleria ("The Redactor was kind enough to lend it.", 6.2) e la manticora "redacted" (6.5): da riscrivere dopo la scelta di P-07, come dice la nota del 21/12/2026 in `capitoli-atto2.md`.
- "It grows calm before a pure girl." (karkadann) è la riga della scheda, fedele al mito; da rivedere per l'età del pubblico se serve.
- "Of all prey, it loves men." e "Eats men." (manticora) sono crudi ma sono il mito; il racconto non dice come divora.
- La scheda del karkadann mette i cacciatori falliti "nella locanda": le Hollow Plains non hanno ancora una locanda nel level design.

Chi possiede i dati degli incontri decide quale versione vale; questo file non cambia nulla in `src/` né nei JSON.

---

## 13. Dati pronti da copiare

Formato del file degli incontri letto da `tools/scripts/gen_bestiary_pages.py` (`encounters[]` con `id`, `page_as_found`, `lines`, `notes`). Le chiavi `display_name`, `warden`, `land`, `requires_flag`, `tales`, `notes[].text` e `notes[].hint` sono **proposte** (sezione 11, `cedar-deep.md` §11 e `stillmere.md` §7): il generatore di oggi le ignora. Per le vie observe, `where` resta la nota interna in italiano; il testo per il giocatore dell'appunto con lo stesso id sta in `notes`. Tutte le vie sono proposte (non esistono dati delle Hollow Plains); "PROPOSTA" segna i luoghi che non sono né nello script né in `capitoli-atto2.md`.

```json
{
  "version": 1,
  "source": "design/bestiary/pagine-esempio/hollow-plains.md",
  "encounters": [
    {
      "id": "khodumodumo",
      "display_name": "Khodumodumo",
      "warden": true,
      "land": "hollow_plains",
      "page_as_found": "Immense. Swallows everything.",
      "lines": [
        {
          "id": "hill_that_walks", "category": "appearance", "kind": "seen",
          "text": "It is too large to see whole. It looks like a hill that walks.",
          "routes": [
            {"type": "observe", "clue": "moving_horizon", "where": "PROPOSTA: dall'altopiano più alto, l'orizzonte che si muove verso ovest"},
            {"type": "deduce", "notes": ["shadow_over_villages", "silent_herds"], "where": "appunti: l'ombra che cammina sui villaggi vuoti + il silenzio delle mandrie"}
          ],
          "reveals": ["map_hint:swallow_path", "outline:khodumodumo_bulk"]
        },
        {
          "id": "never_full", "category": "habit", "kind": "seen",
          "text": "It never stops eating. Nothing is too small or too large.",
          "routes": [
            {"type": "fight", "event": "swallow_seen", "detail": "6.6-6.7: vederlo inghiottire senza scegliere durante lo scontro in campo aperto"},
            {"type": "observe", "clue": "gone_alike", "where": "PROPOSTA: lungo la rotta, resti di recinti, aratri e carri spariti allo stesso modo"}
          ],
          "reveals": ["sense:swallow_pull", "outline:stamp_shadow"]
        },
        {
          "id": "one_woman_hid", "category": "tale", "kind": "heard",
          "text": "It swallowed until one woman was left, with child, hidden.",
          "routes": [
            {"type": "listen", "source": "old_woman", "where": "6.4, la vecchia nella cantina sotto il granaio in rovina (c6_old_woman)"},
            {"type": "listen", "source": "old_woman_lullaby", "where": "PROPOSTA: la ninna nanna di una vecchia nel villaggio vuoto (scheda)"}
          ],
          "reveals": []
        },
        {
          "id": "belly_holds_them_alive", "category": "habit", "kind": "heard",
          "text": "In its belly whole villages stay alive.",
          "routes": [
            {"type": "listen", "source": "old_woman", "where": "6.4, la vecchia (c6_old_woman)"},
            {"type": "deduce", "notes": ["gold_in_folds", "sealed_houses_open_doors"], "where": "appunti: il bagliore dorato nelle pieghe del ventre + le case con le porte aperte e niente preso"},
            {"type": "fight", "event": "belly_opened", "detail": "6.7: aprire il ventre, come nel racconto"}
          ],
          "reveals": ["prompt:tale_action:open_belly", "dialogue:c6_inside"]
        },
        {
          "id": "the_saved_feared_him", "category": "tale", "kind": "heard",
          "text": "The one who freed them was feared by them. They tried to kill him. He escaped by cunning.",
          "routes": [
            {"type": "listen", "source": "old_woman_ending", "where": "6.4, la scelta 'Tell me the end'"},
            {"type": "deduce", "notes": ["marked_door", "village_stone_tale"], "where": "PROPOSTA: il segno di molte armi su una porta + il racconto inciso sulla pietra del villaggio"}
          ],
          "reveals": ["dialogue:c6_rest"]
        }
      ],
      "notes": [
        {"id": "moving_horizon", "hint": true, "text": "From the high plateau the horizon moved. Not cloud. It comes from the east and leaves the ground empty behind it.", "where": "PROPOSTA: l'altopiano più alto, prima di 6.6"},
        {"id": "dust_runs_to_it", "hint": true, "text": "The dust and the grass ran toward its mouth. I ran sideways and it missed me. Never straight away from it.", "where": "6.6-6.7, dopo il primo inghiottire schivato"},
        {"id": "gold_in_folds", "hint": true, "text": "Warm gold light in the folds of its belly, like windows at night. Someone is alive in there.", "where": "6.6, guardando il ventre da vicino"},
        {"id": "shadow_over_villages", "hint": false, "text": "A shadow crossing the empty villages. No cloud above it.", "where": "6.1, dal villaggio vuoto"},
        {"id": "silent_herds", "hint": false, "text": "No herds on the pastures. They left long before it came.", "where": "pascoli intorno al villaggio vuoto"},
        {"id": "gone_alike", "hint": false, "text": "Along its path: a fence, a plough, a cart. All gone the same way."},
        {"id": "sealed_houses_open_doors", "hint": false, "text": "Doors open, bread on the table. Nothing taken. Only the people.", "where": "6.1, il villaggio vuoto"},
        {"id": "marked_door", "hint": false, "text": "A door hacked by many blades. The man behind it was never caught.", "where": "PROPOSTA: nel villaggio abitato"},
        {"id": "village_stone_tale", "hint": false, "text": "Small marks on the village stone. A tale of a man they chased, who always got away.", "where": "PROPOSTA: la pietra del villaggio abitato"}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "So vast it covers the horizon. It devours people and animals and is never full, and it does not tell small prey from large. It ate until only one woman was left alive, with child, in hiding. She bore a son who became a grown man at once. He fought the monster, killed it and opened its belly, and everyone it had swallowed came out. But the people he had saved were afraid of him and tried more than once to kill him. Each time he saved himself by cunning."}
      ]
    },
    {
      "id": "bonnacon",
      "display_name": "Bonnacon",
      "land": "hollow_plains",
      "page_as_found": "Burns.",
      "lines": [
        {
          "id": "horns_curled", "category": "appearance", "kind": "seen",
          "text": "Bull's body. Horse's mane. Horns curled back, useless.",
          "routes": [
            {"type": "observe", "clue": "grazing_far", "where": "6.3, da lontano mentre bruca sulla prateria"},
            {"type": "fight", "event": "horns_harmless", "detail": "via del fianco: le corna non feriscono mai"}
          ],
          "reveals": ["outline:bonnacon_in_grass"]
        },
        {
          "id": "never_first", "category": "habit", "kind": "seen",
          "text": "Grazes in peace and does not attack first. Its horns curl back and wound no one.",
          "routes": [
            {"type": "observe", "clue": "lets_it_graze", "where": "6.3, la scelta 'Let it graze' (c6_bonnacon)"},
            {"type": "deduce", "notes": ["no_fight_marks", "burnt_grass_line"], "where": "appunti: nessun segno di scontro nei pascoli + erba bruciata in linea"}
          ],
          "reveals": ["prompt:trial:offer_pasture"]
        },
        {
          "id": "burning_trail", "category": "habit", "kind": "seen",
          "text": "Chased, it flees, and leaves a burning trail a long way behind it.",
          "routes": [
            {"type": "observe", "clue": "scorched_hunters", "where": "6.3, la scelta 'Help them drive it' (c6_bonnacon)"},
            {"type": "listen", "source": "burnt_herder", "where": "PROPOSTA: un pastore con la mano scottata"},
            {"type": "deduce", "notes": ["burnt_grass_line", "acrid_smell"], "where": "appunti: erba bruciata + puzzo acre nell'aria"}
          ],
          "reveals": ["sense:trail_warning", "outline:burning_trail"]
        },
        {
          "id": "open_ground", "category": "fear_respect", "kind": "heard",
          "text": "It needs open ground to escape.",
          "routes": [
            {"type": "deduce", "notes": ["never_in_gullies", "burnt_grass_line"], "where": "appunti: dove non pascola mai (tra colline strette) + le strisce bruciate sempre in pianura"},
            {"type": "fight", "event": "cornered", "detail": "via del fianco: chiuderlo in una forra lo immobilizza"}
          ],
          "reveals": ["map_hint:narrow_gullies"]
        }
      ],
      "notes": [
        {"id": "burnt_grass_line", "hint": true, "text": "Long lines of burnt grass across the pasture, all running away from the road. Something fled here. I won't walk behind it.", "where": "la prateria lungo la strada di 6.3"},
        {"id": "acrid_smell", "hint": true, "text": "Smoke on its back and a sharp stink on the wind. If I smell that, I step out of its line.", "where": "6.3, prima della fuga"},
        {"id": "never_in_gullies", "hint": true, "text": "It grazes only where the plain is wide, never between the tight hills. It wants room. I'll give it a quiet field and keep the hunters off.", "where": "le colline strette ai margini della prateria"},
        {"id": "grazing_far", "hint": false, "text": "A bull with a horse's mane, grazing. It looks at me and goes on eating."},
        {"id": "lets_it_graze", "hint": false, "text": "It lifted its head, looked at us both, and went back to the grass."},
        {"id": "scorched_hunters", "hint": false, "text": "The hunters ran behind it. Their legs are burnt."},
        {"id": "no_fight_marks", "hint": false, "text": "No torn ground, no blood in these pastures. Nothing fights here.", "where": "i pascoli di 6.3"}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "A bull’s head and body with a horse’s mane. Hunters ringed one with spears and dogs, sure of the kill. It did not lower its horns. It ran, and what it left behind it burned them. They went home scorched and ashamed, and the beast went on grazing."}
      ]
    },
    {
      "id": "basilisk",
      "display_name": "Basilisk",
      "land": "hollow_plains",
      "page_as_found": "Kills by sight.",
      "lines": [
        {
          "id": "white_crown", "category": "appearance", "kind": "seen",
          "text": "No longer than a dozen fingers. A white crown on its head.",
          "routes": [
            {"type": "observe", "clue": "basking_far", "where": "PROPOSTA: da lontano mentre prende il sole su una roccia, al margine del deserto"},
            {"type": "fight", "event": "part_broken", "part": "crown_spot", "detail": "rompere la macchia bianca: perde lo sguardo"}
          ],
          "reveals": ["highlight_part:crown_spot"]
        },
        {
          "id": "dead_ground", "category": "place", "kind": "seen",
          "text": "Where it lives, the grass is dead and the stones are split.",
          "routes": [
            {"type": "observe", "clue": "dead_ring", "where": "PROPOSTA: il cerchio di terra morta intorno alla tana; in S-PI2 il campo del contadino"},
            {"type": "deduce", "notes": ["dry_grass_patch", "split_stones"], "where": "appunti: erba secca + rocce spaccate in un punto preciso"}
          ],
          "reveals": ["map_hint:basilisk_den"]
        },
        {
          "id": "walks_upright", "category": "habit", "kind": "seen",
          "text": "It rises on the front of its body when it walks.",
          "routes": [
            {"type": "observe", "clue": "upright_glide", "where": "PROPOSTA: vederlo muoversi senza strisciare"},
            {"type": "listen", "source": "caravaner", "where": "PROPOSTA: il racconto del carovaniere che lo evita"}
          ],
          "reveals": ["sense:gaze_warning"]
        },
        {
          "id": "weasel_mirror", "category": "fear_respect", "kind": "heard",
          "text": "It fears the weasel, and its own reflection.",
          "routes": [
            {"type": "listen", "source": "snake_catchers", "where": "PROPOSTA: i cacciatori di serpenti della piana"},
            {"type": "fight", "event": "mirror_shown", "detail": "usare uno specchio durante lo scontro (azione del racconto)"}
          ],
          "reveals": ["prompt:tale_action:show_mirror", "prompt:tale_action:free_weasel"]
        }
      ],
      "notes": [
        {"id": "dead_ring", "hint": true, "text": "A ring of dead grass where the plain turns to desert. The stones in it are split. Its den is in the middle.", "where": "PROPOSTA: margine del deserto"},
        {"id": "heavy_air", "hint": true, "text": "When it looked at me the air went heavy and the ground turned pale. Next time I turn my face away first.", "where": "dopo il primo sguardo nello scontro"},
        {"id": "polished_tin", "hint": true, "text": "The snake catchers carry polished tin, not sticks. I'll find something that shines.", "where": "PROPOSTA: dopo i cacciatori di serpenti"},
        {"id": "basking_far", "hint": false, "text": "Something tiny on a hot rock, with a white mark on its head."},
        {"id": "upright_glide", "hint": false, "text": "It moves with its head and chest held up. It doesn't crawl."},
        {"id": "dry_grass_patch", "hint": false, "text": "Dry grass in one round patch. Green all around it.", "where": "PROPOSTA: vicino alla tana"},
        {"id": "split_stones", "hint": false, "text": "Stones split clean, as if by fire.", "where": "PROPOSTA: vicino alla tana"}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "A small serpent of the dry lands. Its name means little king. A bright white mark like a crown sits on its head, and it moves with the front of its body held high. Its touch and its breath kill plants. Its breath scorches the grass and splits the stones, and some say its look kills too. The people of the dry lands feared it more than any other beast. Then they learned that the weasel was its only enemy. Later a brave traveller faced it with a mirror. It saw its own gaze and fell dead."}
      ]
    },
    {
      "id": "haetae",
      "display_name": "Haetae",
      "land": "hollow_plains",
      "page_as_found": "Horned.",
      "lines": [
        {
          "id": "lion_bell", "category": "appearance", "kind": "seen",
          "text": "A lion's shape. Scales. One horn. A bell at the neck.",
          "routes": [
            {"type": "observe", "clue": "seated_close", "where": "6.1, seduto in mezzo alla strada del villaggio vuoto"},
            {"type": "deduce", "notes": ["bell_note", "hall_statue"], "where": "appunti: il suono della campanella + la statua davanti alla sala"}
          ],
          "reveals": ["sense:bell_lie"]
        },
        {
          "id": "hesitates", "category": "fear_respect", "kind": "heard",
          "text": "It lowers its horn at the guilty and spares the innocent. Before me it could not decide.",
          "routes": [
            {"type": "observe", "clue": "horn_lowered_raised", "where": "6.1, abbassa il corno e lo rialza (c6_empty_village)"},
            {"type": "listen", "source": "household_head", "where": "il racconto di un capofamiglia (6.2 o S-PI1)"},
            {"type": "observe", "clue": "during_quarrel", "where": "S-PI1, la sua reazione durante il litigio per il campo"}
          ],
          "reveals": ["prompt:trial:answer_true", "dialogue:s_pi1_dispute"]
        },
        {
          "id": "guards_fire", "category": "habit", "kind": "heard",
          "text": "It guards houses from fire.",
          "routes": [
            {"type": "deduce", "notes": ["unburnt_houses", "hall_statue"], "where": "appunti: case intatte vicino alla sua statua + la statua"},
            {"type": "listen", "source": "old_man_fire", "where": "PROPOSTA: un vecchio che ricorda l'incendio della piana"}
          ],
          "reveals": []
        },
        {
          "id": "where_judged", "category": "place", "kind": "seen",
          "text": "It sits where judgment is done.",
          "routes": [
            {"type": "observe", "clue": "where_it_stops", "where": "dove si ferma: la soglia della sala"},
            {"type": "deduce", "notes": ["seats_in_circle", "bell_note"], "where": "appunti: le sale vuote con i seggi in cerchio + la campanella"}
          ],
          "reveals": ["map_hint:judgment_halls"]
        }
      ],
      "notes": [
        {"id": "bell_note", "hint": true, "text": "Its bell rang once while a man spoke. Only once, and only for him. I won't tell it anything I can't prove.", "where": "6.2 o S-PI1, mentre parla un capofamiglia"},
        {"id": "seats_in_circle", "hint": true, "text": "Empty halls with the seats set in a circle. If it sits anywhere, it sits here. I'll wait at the door.", "where": "PROPOSTA: le sale vuote del villaggio"},
        {"id": "far_behind", "hint": true, "text": "When it gets up and walks between the houses, I'll follow far back. It wants to be watched, not crowded.", "where": "quando si alza la prima volta"},
        {"id": "seated_close", "hint": false, "text": "A scaled beast with one horn, sitting in the road. A small bell at its neck."},
        {"id": "horn_lowered_raised", "hint": false, "text": "It lowered its horn at me and raised it again. Each time the bell rang."},
        {"id": "during_quarrel", "hint": false, "text": "Two families shouting over a field. It watched only one of them."},
        {"id": "hall_statue", "hint": false, "text": "A stone beast with one horn by the hall door.", "where": "PROPOSTA: davanti alla sala del villaggio"},
        {"id": "unburnt_houses", "hint": false, "text": "The houses near the statue never burned. The rest did.", "where": "PROPOSTA: intorno alla statua"},
        {"id": "where_it_stops", "hint": false, "text": "It stopped on the hall's threshold, and sat."}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "Lion-shaped, covered in sharp scales, with a single horn and a bell at its neck. It is brought before judges: when two people quarrel, it points its horn at the one who lies. It does not attack the honest. Judges wear its likeness on their robes, and its statues keep a house from fire."}
      ]
    },
    {
      "id": "qilin",
      "display_name": "Qilin",
      "land": "hollow_plains",
      "requires_flag": "Story.spi1_field_returned",
      "page_as_found": "Seldom seen.",
      "lines": [
        {
          "id": "deer_ox_horn", "category": "appearance", "kind": "seen",
          "text": "A deer's body, an ox's tail, one horn.",
          "routes": [
            {"type": "observe", "clue": "qilin_appears", "where": "HP-9, all'alba tra i campi, nel momento in cui compare"},
            {"type": "deduce", "notes": ["light_prints", "unbent_grass"], "where": "appunti: impronte leggere + l'erba che non si piega"}
          ],
          "reveals": ["outline:qilin_at_dawn"]
        },
        {
          "id": "cold_fire", "category": "appearance", "kind": "seen",
          "text": "Its fire does not burn.",
          "routes": [
            {"type": "observe", "clue": "grass_under_flames", "where": "l'erba intatta sotto le fiamme"},
            {"type": "listen", "source": "girl_who_touched", "where": "PROPOSTA: la storia di una bambina che lo ha toccato"}
          ],
          "reveals": []
        },
        {
          "id": "just_rule", "category": "fear_respect", "kind": "heard",
          "text": "It comes only where rule is just.",
          "routes": [
            {"type": "listen", "source": "heads_favour", "where": "i capifamiglia che ne parlano come di un favore"},
            {"type": "deduce", "notes": ["untouched_garden", "field_returned"], "where": "appunti: il giardino intatto dove si è fermato + il campo restituito in S-PI1"}
          ],
          "reveals": ["prompt:trial:just_deed"]
        },
        {
          "id": "harms_nothing", "category": "habit", "kind": "heard",
          "text": "It harms no living thing.",
          "routes": [
            {"type": "observe", "clue": "spares_insects", "where": "non calpesta insetti né fiori"},
            {"type": "listen", "source": "farmer_tale", "where": "PROPOSTA: il racconto di un contadino"}
          ],
          "reveals": []
        },
        {
          "id": "leaves_again", "category": "habit", "kind": "heard",
          "text": "It leaves again, for ages.",
          "routes": [
            {"type": "listen", "source": "plains_song", "where": "PROPOSTA: una canzone della piana"},
            {"type": "deduce", "notes": ["lasting_bloom", "light_prints"], "where": "appunti: la fioritura che dura dopo la partenza + le impronte leggere"}
          ],
          "reveals": []
        }
      ],
      "notes": [
        {"id": "light_prints", "hint": true, "text": "Hoof prints at the edge of the fields that don't bend the grass. It was here at dawn. I won't run after it.", "where": "HP-9, margine dei campi all'alba"},
        {"id": "field_returned", "hint": true, "text": "The field went back to the family it belonged to. If it comes at all, it will come after that.", "where": "fine di S-PI1, se il campo torna a chi ne aveva diritto"},
        {"id": "flames_go_out", "hint": true, "text": "If its flames go out and its ears drop, I've done something wrong. I'll stand still and let it look at me.", "where": "HP-9, alla prima apparizione"},
        {"id": "qilin_appears", "hint": false, "text": "At dawn, far off between the fields: a slim beast with one horn."},
        {"id": "unbent_grass", "hint": false, "text": "The grass stands straight where something walked."},
        {"id": "grass_under_flames", "hint": false, "text": "Flames on its shoulders. The grass under them is still green."},
        {"id": "untouched_garden", "hint": false, "text": "A garden left whole where it stopped."},
        {"id": "spares_insects", "hint": false, "text": "It stepped around a beetle."},
        {"id": "lasting_bloom", "hint": false, "text": "Flowers still open where it stood, days later."}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "A gentle beast of good omen, with a deer's body, an ox's tail and one horn. At times it is wrapped in flames that do not burn. It harms no living thing. It shows itself only in times of great virtue, and keeps away from lands ruled unjustly. Old songs praise its feet as a sign of nobility. In a year of war, hunters caught one without knowing what it was. Only a great sage understood, and he wept, because he felt his own end was near. Then it appears no more, for ages."}
      ]
    },
    {
      "id": "karkadann",
      "display_name": "Karkadann",
      "land": "hollow_plains",
      "page_as_found": "Charges. Tames not.",
      "lines": [
        {
          "id": "nose_horn", "category": "appearance", "kind": "seen",
          "text": "Black scaly skin. A buffalo's frame. One horn on the nose.",
          "routes": [
            {"type": "observe", "clue": "grazing_by_stream", "where": "PROPOSTA: da lontano mentre pascola vicino al corso d'acqua"},
            {"type": "fight", "event": "part_broken", "part": "horn", "detail": "rompere il corno: perde la carica"}
          ],
          "reveals": ["highlight_part:horn"]
        },
        {
          "id": "three_hooves", "category": "appearance", "kind": "seen",
          "text": "Three yellow hooves on each foot.",
          "routes": [
            {"type": "observe", "clue": "prints_by_water", "where": "PROPOSTA: le impronte vicino all'acqua"},
            {"type": "deduce", "notes": ["three_part_tracks", "mud_by_stream"], "where": "appunti: la forma delle tracce + il fango lungo il corso d'acqua"}
          ],
          "reveals": ["sense:charge_dust"]
        },
        {
          "id": "drives_elephants", "category": "habit", "kind": "heard",
          "text": "It drives even elephants from its plain.",
          "routes": [
            {"type": "listen", "source": "merchant_lost_cart", "where": "PROPOSTA: un mercante che ha perso un carro"},
            {"type": "deduce", "notes": ["trampled_ground", "no_big_beasts"], "where": "appunti: erba calpestata lungo il corso d'acqua + nessun grande animale intorno"}
          ],
          "reveals": ["map_hint:karkadann_pasture"]
        },
        {
          "id": "force_never", "category": "fear_respect", "kind": "heard",
          "text": "Force never tames it.",
          "routes": [
            {"type": "listen", "source": "failed_hunters", "where": "PROPOSTA: cacciatori falliti alla locanda (la scheda dice locanda; il luogo non esiste ancora)"},
            {"type": "fight", "event": "force_failed", "detail": "cariche inutili contro la sua forza"}
          ],
          "reveals": []
        },
        {
          "id": "calm_before_pure", "category": "fear_respect", "kind": "heard",
          "text": "It grows calm before a pure girl.",
          "routes": [
            {"type": "listen", "source": "grandmother_song", "where": "PROPOSTA: la canzone di una nonna"},
            {"type": "observe", "clue": "stops_before_unarmed", "where": "PROPOSTA: si ferma di fronte a una persona disarmata"}
          ],
          "reveals": ["prompt:tale_action:unarmed_presence"]
        }
      ],
      "notes": [
        {"id": "trampled_ground", "hint": true, "text": "Trampled grass along the stream, and no other big beast anywhere near. This is its pasture. I'll keep the water between us.", "where": "PROPOSTA: pascolo lungo il corso d'acqua"},
        {"id": "three_hoof_dust", "hint": true, "text": "When it scrapes the ground, dust rises from three hooves at once. Then it comes. I'll step aside at the last moment.", "where": "dopo la prima carica"},
        {"id": "empty_hands", "hint": true, "text": "The hunters with spears came back broken. I'll try it with empty hands.", "where": "PROPOSTA: dopo i cacciatori falliti"},
        {"id": "grazing_by_stream", "hint": false, "text": "A black beast with one horn, grazing by the stream."},
        {"id": "prints_by_water", "hint": false, "text": "Prints by the water. Three hooves to a foot."},
        {"id": "three_part_tracks", "hint": false, "text": "Tracks in three parts, pressed deep."},
        {"id": "mud_by_stream", "hint": false, "text": "Soft mud all along the stream."},
        {"id": "no_big_beasts", "hint": false, "text": "No large animal grazes anywhere near here."},
        {"id": "stops_before_unarmed", "hint": false, "text": "It stopped. In front of someone with empty hands, it just stopped."}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "A fierce beast of the hot plains, with a buffalo's frame, black scaly skin and one horn that curves up from its nose. It drives even elephants from its pastures, and no hunter has ever tamed it by force. It grows calm only before a pure girl. At first the wise described it as a common animal. Over the generations it became more and more wondrous."}
      ]
    },
    {
      "id": "bulgasari",
      "display_name": "Bulgasari",
      "land": "hollow_plains",
      "page_as_found": "Eats iron. Cannot be killed.",
      "lines": [
        {
          "id": "composite", "category": "appearance", "kind": "seen",
          "text": "A bear's body, an elephant's trunk, a rhino's eyes, a tiger's claws.",
          "routes": [
            {"type": "observe", "clue": "chewing_plough", "where": "PROPOSTA: da vicino mentre mastica un vomere, accanto a una fattoria abbandonata"},
            {"type": "fight", "event": "part_broken", "part": "trunk", "detail": "rompere la proboscide, che cattura le lame"}
          ],
          "reveals": ["highlight_part:trunk"]
        },
        {
          "id": "grows_with_metal", "category": "habit", "kind": "heard",
          "text": "It is born tiny and grows with every piece of metal.",
          "routes": [
            {"type": "listen", "source": "old_woman_small_one", "where": "PROPOSTA: una vecchia che ne ricorda uno piccolo"},
            {"type": "deduce", "notes": ["small_prints", "large_prints"], "where": "appunti: le dimensioni diverse delle sue impronte"}
          ],
          "reveals": []
        },
        {
          "id": "eats_weapons", "category": "habit", "kind": "seen",
          "text": "It eats needles, nails, tools and, above all, weapons.",
          "routes": [
            {"type": "observe", "clue": "stripped_farm", "where": "PROPOSTA: i resti del metallo nelle case svuotate"},
            {"type": "fight", "event": "weapon_snatched", "detail": "gli sfila un'arma con la proboscide"}
          ],
          "reveals": ["sense:weapon_sniff", "prompt:trial:offer_metal"]
        },
        {
          "id": "fire_burns", "category": "fear_respect", "kind": "heard",
          "text": "Fire does not kill it. It makes it burn.",
          "routes": [
            {"type": "listen", "source": "field_burners", "where": "PROPOSTA: i contadini che bruciarono un campo"},
            {"type": "fight", "event": "set_alight", "detail": "il fuoco lo infuria (le fessure diventano rosse)"}
          ],
          "reveals": ["sense:fire_rage"]
        },
        {
          "id": "image_wards", "category": "tale", "kind": "heard",
          "text": "Its image on a wall keeps nightmares and plague away.",
          "routes": [
            {"type": "listen", "source": "empty_villagers", "where": "PROPOSTA: la gente dei villaggi vuoti"},
            {"type": "deduce", "notes": ["effigy_on_column", "effigy_on_chimney"], "where": "appunti: la sua effigie sulle colonne e sui camini"}
          ],
          "reveals": []
        }
      ],
      "notes": [
        {"id": "stripped_farm", "hint": true, "text": "Every nail pulled from the doors of this farm, and the plough blade chewed. It goes where the metal is. I'll keep my blade sheathed.", "where": "PROPOSTA: una fattoria abbandonata"},
        {"id": "nail_trail", "hint": true, "text": "It follows the smell of iron. I'll lay old nails on the ground, far from me, and lead it somewhere safe.", "where": "dopo averlo visto mangiare"},
        {"id": "glowing_seams", "hint": true, "text": "The farmers burned a field to stop it. It walked out glowing red at the seams. No fire, then.", "where": "PROPOSTA: un campo bruciato"},
        {"id": "chewing_plough", "hint": false, "text": "It chews a plough blade. Sparks fall from its trunk."},
        {"id": "small_prints", "hint": false, "text": "Small prints by an old forge.", "where": "PROPOSTA: una vecchia forgia"},
        {"id": "large_prints", "hint": false, "text": "The same prints by the barn, much larger.", "where": "PROPOSTA: il fienile"},
        {"id": "effigy_on_column", "hint": false, "text": "Its shape carved on a column.", "where": "PROPOSTA: villaggio vuoto"},
        {"id": "effigy_on_chimney", "hint": false, "text": "The same shape painted on a chimney.", "where": "PROPOSTA: villaggio vuoto"}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "A man running from soldiers hid in a house. To pass the time he shaped a tiny figure from grains of rice and fed it needles. The figure grew, and began to eat the weapons of the kingdom. The soldiers attacked it with fire, but the creature, burning, set a whole village alight. Some say it was stopped in the end. Others say it still wanders."}
      ]
    },
    {
      "id": "manticore",
      "display_name": "Manticore",
      "land": "hollow_plains",
      "page_as_found": "Eats men. Obeys.",
      "lines": [
        {
          "id": "human_face", "category": "appearance", "kind": "seen",
          "text": "A red lion's body, a human face, three rows of teeth.",
          "routes": [
            {"type": "observe", "clue": "behind_rock", "where": "6.5, da dietro una roccia lungo la strada dell'est"},
            {"type": "fight", "event": "leap_dodged", "detail": "vederla da vicino dopo un balzo schivato"}
          ],
          "reveals": ["outline:manticore_on_mound"]
        },
        {
          "id": "scorpion_tail", "category": "appearance", "kind": "seen",
          "text": "Its tail is a scorpion's, thick with spines.",
          "routes": [
            {"type": "observe", "clue": "tail_watching", "where": "6.5, la coda mentre scruta la strada"},
            {"type": "fight", "event": "volley_blocked", "detail": "parare la raffica di aculei"}
          ],
          "reveals": ["highlight_part:stinger", "sense:volley_warning"]
        },
        {
          "id": "flute_trumpet", "category": "habit", "kind": "heard",
          "text": "Its voice is a flute and a trumpet at once.",
          "routes": [
            {"type": "listen", "source": "c6_council", "where": "6.2, Wren lo ripete ai capifamiglia ('Like a flute and a trumpet at once.')"},
            {"type": "listen", "source": "escaped_traveller", "where": "PROPOSTA: un viandante sfuggito"},
            {"type": "deduce", "notes": ["sound_before", "silent_birds"], "where": "appunti: il suono prima della comparsa + il silenzio degli uccelli"}
          ],
          "reveals": ["prompt:tale_action:cover_voice"]
        },
        {
          "id": "loves_men", "category": "fear_respect", "kind": "heard",
          "text": "Of all prey, it loves men.",
          "routes": [
            {"type": "listen", "source": "heads_whisper", "where": "i capifamiglia che ne parlano a bassa voce (6.2)"},
            {"type": "deduce", "notes": ["travellers_packs", "east_road_empty"], "where": "appunti: zaini di viandanti presso la sua postazione + la strada dell'est vuota"}
          ],
          "reveals": []
        }
      ],
      "notes": [
        {"id": "east_road_guard", "hint": true, "text": "The heads keep a guard on the east road. It sits on a mound and watches for the curious. I'll come at it from behind the rocks.", "where": "dopo 6.2"},
        {"id": "tail_glows_red", "hint": true, "text": "Its tail arched over its back and glowed red. Then the spines flew. Next time I'm behind stone before it arches.", "where": "6.5, dopo la prima raffica"},
        {"id": "head_ringing", "hint": true, "text": "When it called, my head rang like a struck pot. I need something to drown that sound out.", "where": "6.5, dopo il primo verso"},
        {"id": "behind_rock", "hint": false, "text": "From behind a rock: a red lion with a man's face."},
        {"id": "tail_watching", "hint": false, "text": "Its tail curls over its back while it watches the road."},
        {"id": "sound_before", "hint": false, "text": "A sound like a flute and a trumpet, just before it came.", "where": "strada dell'est"},
        {"id": "silent_birds", "hint": false, "text": "No birds on the east road.", "where": "strada dell'est"},
        {"id": "travellers_packs", "hint": false, "text": "Travellers' packs by its mound. Nobody came back for them.", "where": "presso la postazione"},
        {"id": "east_road_empty", "hint": false, "text": "Nobody walks the east road any more.", "where": "inizio della strada dell'est"}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "A healer at the court of a great king told of this beast. It threw the spines of its tail at its enemies, then ate them with its three rows of teeth. Its voice was like a flute and a trumpet together. Since then travellers fear that sound on the open plains."}
      ]
    }
  ],
  "partial_examples": {
    "khodumodumo": {"state": "STUDIED", "lines": ["never_full", "one_woman_hid"],  "heard": ["belly_holds_them_alive"], "pending_links": [["shadow_over_villages", "silent_herds"]]},
    "bonnacon":    {"state": "STUDIED", "lines": ["horns_curled", "never_first"], "heard": []},
    "basilisk":    {"state": "STUDIED", "lines": ["white_crown", "dead_ground"],  "heard": ["weasel_mirror"]},
    "haetae":      {"state": "STUDIED", "lines": ["lion_bell", "hesitates"],      "heard": ["guards_fire"]},
    "qilin":       {"state": "SIGHTED", "lines": [],                              "heard": ["leaves_again"]},
    "karkadann":   {"state": "STUDIED", "lines": ["nose_horn", "three_hooves"],   "heard": ["force_never"]},
    "bulgasari":   {"state": "STUDIED", "lines": ["composite", "eats_weapons"],   "heard": ["grows_with_metal"]},
    "manticore":   {"state": "STUDIED", "lines": ["human_face", "scorpion_tail"], "heard": ["flute_trumpet"]}
  }
}
```

`partial_examples` riproduce le pagine parziali delle sezioni 2-9 nel formato del salvataggio di `Bestiary` (`lines` e `heard` per creatura; `pending_links` come in `Bestiary.save_state()`), da usare come stato di prova o in un test di `BestiaryPageText`. Nel `where` delle vie e degli appunti, "PROPOSTA" segna i luoghi che non sono ancora né nello script né in `capitoli-atto2.md`: vanno fissati nel level design delle Hollow Plains.
