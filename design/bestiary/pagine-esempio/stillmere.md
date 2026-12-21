# Pagine d'esempio del Bestiario: Stillmere

Stato: Draft, esempio per l'interfaccia. Quattro pagine complete di Stillmere da usare come dati di prova per il Bestiario in Godot (`BestiaryPanel`, `BestiaryPageText`).

Fonti: sezione **Pagina.** di `design/bestiary/schede-dettaglio/stillmere.md` (As found, righe, vie), `design/bestiary/bestiario.md` (`### Kappa`, `### Hodag`, `### Anguana`, `### Cuero`), luoghi da `design/levels/stillmere/stillmere-level-design.md`, regole dell'interfaccia da `design/mechanics/incontri-e-bestiario.md` §8.

Creature scelte: **Kappa** e **Hodag** (hanno già immagini e un `.tres`), **Anguana** (un patto senza combattimento) e **Cuero** (una caccia nel lago aperto). Così l'interfaccia si prova su due patti e due cacce, su righe seen e heard, e su tutte e quattro le vie.

Regole rispettate:
- D-004: le spiegazioni sono in italiano, tutto ciò che legge il giocatore è in inglese.
- D-046: ogni creatura ha una sola forma. Le righe aiutano Wren (`reveals`), non cambiano la creatura. Nessuno stato della pagina è legato alla forma: niente abbozzo o disegno "tagliato".
- D-020: nessuna riga e nessun appunto suggerisce di prendere parti dai corpi.
- Nel testo per il giocatore non compaiono popoli, paesi o religioni reali, né la Cancelleria. Per questo la `curator_note` (mito reale e fonte) qui resta vuota: va scritta a parte, se la regola lo permette sul retro della pagina.
- Niente fatti del mito oltre quelli delle schede.

---

## 1. Come il codice mostra una pagina

Classi lette: `BestiaryPage`, `PageLineData`, `DiscoveryRoute`, `NoteData`, `TaleVersion`, `BestiaryCatalog` (`src/data/`), `Bestiary` e `BestiaryDiscovery` (`src/gameplay/bestiary/`), `BestiaryPageText` e `BestiaryPanel` (`src/ui/bestiary/`).

### Campi usati

| Campo in questo documento | Campo GDScript | Note |
| --- | --- | --- |
| Id della creatura | `BestiaryPage.creature_id` (`StringName`) | Uguale a `CreatureData.id` |
| Nome | `BestiaryPage.display_name` | Titolo della pagina (`font_size=30`) e voce dell'indice |
| Warden | `BestiaryPage.warden` | `false` per tutte e quattro: deduzioni confermate subito |
| As found | `BestiaryPage.as_found` (e `CreatureData.page_as_found`) | Living ink, preceduto da "As found:" |
| Riga | `PageLineData` in `BestiaryPage.lines` | L'ordine dell'array è l'ordine sulla pagina |
| Id della riga | `PageLineData.id` | |
| Testo della riga | `PageLineData.text` | |
| Tipo seen/heard | `PageLineData.kind` (`SEEN` = 0, `HEARD` = 1) | |
| Categoria | `PageLineData.category` (`APPEARANCE` 0, `PLACE` 1, `HABIT` 2, `FEAR_RESPECT` 3, `TALE` 4) | Unica cosa visibile di una riga mancante (I-38) |
| Via di scoperta | `DiscoveryRoute` in `PageLineData.routes` | `kind`: `OBSERVE` 0, `DEDUCE` 1, `FIGHT` 2, `LISTEN` 3 |
| Chiave della via | `DiscoveryRoute.key` | Id dell'indizio (observe), della fonte (listen), dell'evento (fight) |
| Appunti da collegare | `DiscoveryRoute.note_a`, `note_b` | Solo per `DEDUCE` |
| Dove (per il level design) | `DiscoveryRoute.where` | Nota interna in italiano, mai mostrata al giocatore |
| Cosa aiuta | `PageLineData.reveals` | Id letti da UI, lock-on e incontri |
| Appunto del taccuino | `NoteData` in `BestiaryPage.notes` (`id`, `text`) | |
| Racconto intero | `TaleVersion` in `BestiaryPage.tale_versions` (`id`, `teller`, `text`) | Mostrato solo da `CATALOGUED` in su |
| Stato della pagina | `Bestiary.state_of(id)` | `UNKNOWN` non va nell'indice |
| Righe scritte / udite | `Bestiary.lines_of(id)`, `Bestiary.heard_of(id)` | Progresso del giocatore, non dati statici |
| Appunti posseduti | `Bestiary.notes()` | |

### I tre stati di una riga (da `BestiaryPageText.line_bbcode`)

| Stato | Quando | Come appare |
| --- | --- | --- |
| **Scritta, seen** | `lines_of(id)` contiene la riga e `kind = SEEN` | Testo in inchiostro comune |
| **Scritta, heard** | `lines_of(id)` contiene la riga e `kind = HEARD` | Testo in corsivo (la grafia inclinata di Wren) |
| **Udita, non scritta** | `heard_of(id)` contiene la riga | Corsivo grigio grafite: `Heard, not yet written: <testo>` |
| **Non scoperta** | nessuno dei due | Grafite: `. . . . . . . . . . . .  (<categoria>)` |

Etichette delle categorie per le righe mancanti (`CATEGORY_NAMES`): `What it looks like`, `Where it lives`, `What it does`, `What it fears or respects`, `Its tale`.

Come si scrive una riga nell'atto I (`BestiaryDiscovery.route_completed` e `Bestiary.try_link`):
- Una via **observe, fight o listen** scrive subito una riga seen; una riga heard resta "udita, non scritta" finché l'atto II non permette di scriverla (`write_heard`).
- Una via **deduce** (due appunti collegati) scrive la riga subito, anche se è heard: appare in corsivo.
- Ogni via **observe** aggiunge anche l'appunto con lo stesso id della chiave (I-16).

Convenzione dei riquadri qui sotto: `[living ink]`, `[grafite]` e `[corsivo]` indicano colore e stile del BBCode; il resto è il testo esatto.

---

## 2. Kappa

| Campo | Valore |
| --- | --- |
| `creature_id` | `kappa` |
| `display_name` | `Kappa` |
| `warden` | `false` |
| `as_found` | `Drowns. Bow first.` |
| Prova | Pact, The Ford (S08b) |

### Pagina completa (stato `CATALOGUED`, tutte le righe scritte)

```text
Kappa
[living ink] As found: Drowns. Bow first.

The size of a child. A beak, a shell, and a dish of water on its head.

[corsivo] It drowns people and drags horses and oxen into the water.

Bow to it, and it bows back. The water spills from its dish, and it grows weak.

[corsivo] It loves cucumbers and wrestling.

A spirit of rivers, ponds and fords. Once it was a killer: it drowned people
and dragged horses and oxen under. Now it is more mischief than malice.
A farmer saw one hauling his horse into the river. The horse hauled the kappa
to the stable instead, and the farmer tore off its arm. The kappa wept and
begged for it. In return it swore to do no more harm and gave him the recipe
for a medicine. People still leave cucumbers in the stream.
```

Il racconto è il `TaleVersion` `whole` già presente in `src/resources/bestiary/page_kappa.tres`, copiato senza modifiche.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `seen` | SEEN | APPEARANCE | The size of a child. A beak, a shell, and a dish of water on its head. | OBSERVE `kappa_on_gravel` (S08b, dalla sponda mentre siede sulla ghiaia) · FIGHT `grabbed` (il piatto da vicino nella lotta) | `highlight_part:dish` |
| 2 | `drowns` | HEARD | HABIT | It drowns people and drags horses and oxen into the water. | LISTEN `drover` (S08a Drover's Camp, il mandriano al fuoco) · DEDUCE `hoof_furrows` + `bow_first_post` | — |
| 3 | `bow` | SEEN | FEAR_RESPECT | Bow to it, and it bows back. The water spills from its dish, and it grows weak. | OBSERVE `kappa_bows_back` (il kappa che risponde al saluto di un passante) · DEDUCE `bow_first_post` + `worn_flat_stone` | `prompt:tale_action:bow` |
| 4 | `cucumbers` | HEARD | HABIT | It loves cucumbers and wrestling. | LISTEN `village_children` (i bambini che portano cetrioli al fiume) · FIGHT `wrestle_accepted` (accettare la lotta sulla barra di ghiaia) | `prompt:tale_action:leave_cucumber` |

Come appare ogni riga non ancora scoperta:

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `seen` | (non succede: è seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `drowns` | `Heard, not yet written: It drowns people and drags horses and oxen into the water.` | `. . . . . . . . . . . .  (What it does)` |
| `bow` | (non succede: è seen) | `. . . . . . . . . . . .  (What it fears or respects)` |
| `cucumbers` | `Heard, not yet written: It loves cucumbers and wrestling.` | `. . . . . . . . . . . .  (What it does)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `bow_first_post` | An old post at the Ford says BOW FIRST. It's older than the village. | Come affrontarlo: salutare prima di passare |
| `worn_flat_stone` | There's a flat stone on the north bank, worn smooth. People stand there. I think I should too. | Dove: il sasso piatto da cui inchinarsi, a 3-4 m da lui |
| `hoof_furrows` | Hoof marks run into the Ford and stop. None come out. I'm not wading in without saying hello. | Pericolo: non entrare in acqua senza salutare |

Appunti di servizio creati dalle vie observe (I-16), con testo breve proposto: `kappa_on_gravel` "Something small sits on the gravel bar at dusk. It has a shell." · `kappa_bows_back` "A traveller bowed at the Ford. Something in the water bowed back."

### Pagina parziale (2 righe scritte su 4)

Esempio: Wren ha osservato il kappa sulla ghiaia (`seen`), ha collegato il palo e il sasso (`bow`), ha sentito i bambini (`cucumbers` udita), non ha ancora parlato con il mandriano (`drowns` mancante). Stato `STUDIED`: niente racconto.

```text
Kappa
[living ink] As found: Drowns. Bow first.

The size of a child. A beak, a shell, and a dish of water on its head.

[grafite] . . . . . . . . . . . .  (What it does)

Bow to it, and it bows back. The water spills from its dish, and it grows weak.

[grafite, corsivo] Heard, not yet written: It loves cucumbers and wrestling.
```

Progresso: `lines_of(&"kappa") = [&"seen", &"bow"]`, `heard_of(&"kappa") = [&"cucumbers"]`.

---

## 3. Hodag

| Campo | Valore |
| --- | --- |
| `creature_id` | `hodag` |
| `display_name` | `Hodag` |
| `warden` | `false` |
| `as_found` | `Horned. Stinks.` |
| Prova | Hunt, Cut Clearing (S06e) |

### Pagina completa (stato `CATALOGUED`)

```text
Hodag
[living ink] As found: Horned. Stinks.

Horned, with a row of spines.

A sickening smell goes before it.

[corsivo] Hides in marsh and cut woods. Frightens woodcutters, but keeps away from them.

[corsivo] A merchant caught one and showed it at a fair. Later he said it was a trick.

A beast of the wooded marsh, horned and spined, foul-smelling and loud. It hides
near the cut woods and frightens the woodcutters without ever coming close.
A timber merchant swore he had caught one and showed it at a fair, behind
a curtain, where it moved and bellowed and many paid to look. Later he owned
that it was a trick. By then nobody cared. The hodag had been told too many
times to stop being true.
```

Il racconto è il `TaleVersion` `whole` di `page_hodag.tres`, senza modifiche.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `tracks` | SEEN | APPEARANCE | Horned, with a row of spines. | OBSERVE `stump_gouges` (S06b Gouged Stumps, due solchi alla stessa altezza) · FIGHT `spines_raised` (vederlo da vicino quando drizza le spine) | `highlight_part:spines`, `highlight_part:horns` |
| 2 | `smell` | SEEN | PLACE | A sickening smell goes before it. | DEDUCE `reek_vent_cloud` + `woodcutters_cover_noses` · OBSERVE `smell_thickens` (l'odore giallo che si addensa prima della carica) | `sense:smell_ring_15m` |
| 3 | `bellow` | HEARD | HABIT | Hides in marsh and cut woods. Frightens woodcutters, but keeps away from them. | LISTEN `bellow_heard` (S06d Woodcutters' Lookout) · LISTEN `woodcutters_fire` (S06f, i boscaioli al fuoco) | `map_hint:lair_S06g` |
| 4 | `fair` | HEARD | TALE | A merchant caught one and showed it at a fair. Later he said it was a trick. | DEDUCE `fair_crate` + `fair_ticket` · FIGHT `trap_capture` (la trappola M-01 scrive la riga come colpo del racconto) | `prompt:tale_action:trap` |

`smell` resta `PLACE` e `bellow` resta `HABIT` come nel `.tres` esistente, per non cambiare i test.

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `tracks` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `smell` | (seen) | `. . . . . . . . . . . .  (Where it lives)` |
| `bellow` | `Heard, not yet written: Hides in marsh and cut woods. Frightens woodcutters, but keeps away from them.` | `. . . . . . . . . . . .  (What it does)` |
| `fair` | `Heard, not yet written: A merchant caught one and showed it at a fair. Later he said it was a trick.` | `. . . . . . . . . . . .  (Its tale)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `woodcutters_cover_noses` | The woodcutters cover their noses near the Reek Vent. Whatever it is, I'll smell it first. | Dove: seguire l'odore verso il Cut Woods |
| `fair_crate` | Its lair is an old fair crate. Wood and wire. Someone caught it once. The lever on the Lookout might do it again. | Come: la trappola del belvedere (M-01) |
| `false_charge` | It charged with its head down and stopped two steps away. I didn't run. It didn't hit me. | Come: restare fermi alla finta carica |

`false_charge` è un appunto sciolto (`notes` nel JSON), dato dopo la prima finta carica. Appunti di servizio: `stump_gouges` "Two gouges on each stump, at the same height." · `smell_thickens` "The yellow smell got thicker. Then it charged." · `reek_vent_cloud` "A low yellow cloud sits over the Reek Vent." · `fair_ticket` "An old fair ticket in the rotten wagon."

### Pagina parziale (2 righe scritte su 4)

Wren ha visto i ceppi (`tracks`) e collegato nube e boscaioli (`smell`), ha sentito il verso dal belvedere (`bellow` udita), non ha ancora trovato il biglietto (`fair` mancante).

```text
Hodag
[living ink] As found: Horned. Stinks.

Horned, with a row of spines.

A sickening smell goes before it.

[grafite, corsivo] Heard, not yet written: Hides in marsh and cut woods. Frightens woodcutters, but keeps away from them.

[grafite] . . . . . . . . . . . .  (Its tale)
```

Progresso: `lines_of(&"hodag") = [&"tracks", &"smell"]`, `heard_of(&"hodag") = [&"bellow"]`.

---

## 4. Anguana

| Campo | Valore |
| --- | --- |
| `creature_id` | `anguana` |
| `display_name` | `Anguana` |
| `warden` | `false` |
| `as_found` | `Sings. Hides.` |
| Prova | Pact, Washers' Brook (F08), secondaria S-AQ2 |

### Pagina completa (stato `CATALOGUED`)

```text
Anguana
[living ink] As found: Sings. Hides.

A young woman with long loose hair. Under her dress, goat's feet.

[corsivo] At night she washes clothes in the brook and sings.

[corsivo] She is generous to those who respect her. She teaches useful work.

[corsivo] Her name must never be spoken. Say it, and she goes back to the water.

A woman of the springs and brooks, neither kind nor cruel. One loved a man
of the village and agreed to marry him, on one condition: he must never tell
what she was. For years they lived well, and the house was rich. One day,
in anger, he spoke her secret name. She went back to the water and never
came again.
```

Il racconto è nuovo (`TaleVersion` `whole`, `teller` vuoto), riscritto in inglese dalla sezione Storia di `bestiario.md` senza aggiunte.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `seen` | SEEN | APPEARANCE | A young woman with long loose hair. Under her dress, goat's feet. | OBSERVE `anguana_washing` (F08, da lontano mentre lava) · DEDUCE `hoof_prints_bank` + `bare_prints_bank` | — |
| 2 | `washing` | HEARD | PLACE | At night she washes clothes in the brook and sings. | LISTEN `night_song` (il canto vicino all'acqua dopo il tramonto) · DEDUCE `linen_at_dawn` + `bare_prints_bank` | `map_hint:washers_brook_night` |
| 3 | `gifts` | HEARD | HABIT | She is generous to those who respect her. She teaches useful work. | LISTEN `shepherdess` (S07e Herders' High Pasture, la pastora del formaggio) · OBSERVE `anguana_gift` (il dono dopo un gesto rispettoso) | `prompt:tale_action:hang_linen` |
| 4 | `name` | HEARD | FEAR_RESPECT | Her name must never be spoken. Say it, and she goes back to the water. | LISTEN `husband_tale` (la storia del marito) · DEDUCE `empty_house_brook` + `cradle_no_mother` | `prompt:tale_action:keep_secret` |

La scheda dà una sola traccia per le deduzioni delle righe 1 e 2; qui la traccia è divisa in due appunti (riga 1) o unita a un appunto vicino (riga 2). È una proposta di questo documento, da confermare con il level design.

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `seen` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `washing` | `Heard, not yet written: At night she washes clothes in the brook and sings.` | `. . . . . . . . . . . .  (Where it lives)` |
| `gifts` | `Heard, not yet written: She is generous to those who respect her. She teaches useful work.` | `. . . . . . . . . . . .  (What it does)` |
| `name` | `Heard, not yet written: Her name must never be spoken. Say it, and she goes back to the water.` | `. . . . . . . . . . . .  (What it fears or respects)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `linen_at_dawn` | Clean linen on the stones of Washers' Brook at dawn. Nobody around. I'll come back after sunset. | Dove e quando: il ruscello, di notte |
| `hoof_prints_bank` | Small hoof prints on the bank, next to bare feet. I won't stare. Whoever she is, she hides them. | Come: non guardarle i piedi |
| `empty_house_brook` | An empty house by the brook. Nobody in the village says her name. Neither will I. | Come: non dire il nome |

Appunti di servizio: `anguana_washing` "Someone is washing in the brook at night. She sings." · `bare_prints_bank` "Bare footprints on the bank. Only one pair." · `anguana_gift` "She left something on the stone for me." · `cradle_no_mother` "The village tells of a cradle with no mother to rock it."

### Pagina parziale (2 righe scritte su 4)

Wren l'ha vista lavare (`seen`), ha collegato panni e impronte (`washing`, scritta per deduzione e quindi in corsivo), ha sentito la pastora (`gifts` udita), non conosce ancora il divieto (`name` mancante).

```text
Anguana
[living ink] As found: Sings. Hides.

A young woman with long loose hair. Under her dress, goat's feet.

[corsivo] At night she washes clothes in the brook and sings.

[grafite, corsivo] Heard, not yet written: She is generous to those who respect her. She teaches useful work.

[grafite] . . . . . . . . . . . .  (What it fears or respects)
```

Progresso: `lines_of(&"anguana") = [&"seen", &"washing"]`, `heard_of(&"anguana") = [&"gifts"]`.

---

## 5. Cuero

| Campo | Valore |
| --- | --- |
| `creature_id` | `cuero` |
| `display_name` | `Cuero` |
| `warden` | `false` |
| `as_found` | `A skin that drowns.` |
| Prova | Hunt, lago aperto (dal molo S04a o in barchino) |

### Pagina completa (stato `CATALOGUED`)

```text
Cuero
[living ink] As found: A skin that drowns.

It looks like a cow's hide floating on the water. Claws line its edges.

[corsivo] It wraps whoever enters the water and drags them to the bottom.

It seizes anything that falls into the water.

[corsivo] Throw it a thorny branch. It grabs it like prey and wounds itself.

The fishers say it is a wicked spirit with a body made of skin. It lies still
on the water. Whoever goes in, it wraps and drags down. To stop it, throw
a thorny branch into the water. It seizes the branch like prey and wounds
itself. They say a healer saved a whole village this way.
```

Il racconto è nuovo, dalla Storia di `bestiario.md`. "Si ferisce a morte" diventa "wounds itself", come nella scheda: nel gioco le creature non muoiono.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `seen` | SEEN | APPEARANCE | It looks like a cow's hide floating on the water. Claws line its edges. | OBSERVE `still_hide` (dal molo S04a, una pelle ferma dove la corrente non la porta) · FIGHT `edge_lifted` (gli artigli quando si alza) | `highlight_part:edge_claws` |
| 2 | `wraps` | HEARD | HABIT | It wraps whoever enters the water and drags them to the bottom. | LISTEN `fishers` (S04b Boatmen's Hall, chi non ripesca mai una pelle) · FIGHT `wrap_escaped` (liberarsi dall'avvolgimento) | — |
| 3 | `seizes` | SEEN | HABIT | It seizes anything that falls into the water. | OBSERVE `branch_vanishes` (un ramo che cade e sparisce) · DEDUCE `torn_nets` + `missing_oars` | — |
| 4 | `thorns` | HEARD | FEAR_RESPECT | Throw it a thorny branch. It grabs it like prey and wounds itself. | LISTEN `healer_tale` (la storia della guaritrice) · DEDUCE `cut_brambles_boats` + `branch_vanishes` | `prompt:tale_action:throw_thorns` |

La coppia della riga 4 è una proposta: la scheda dà solo i rovi nelle barche; il ramo che sparisce completa il ragionamento.

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `seen` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `wraps` | `Heard, not yet written: It wraps whoever enters the water and drags them to the bottom.` | `. . . . . . . . . . . .  (What it does)` |
| `seizes` | (seen) | `. . . . . . . . . . . .  (What it does)` |
| `thorns` | `Heard, not yet written: Throw it a thorny branch. It grabs it like prey and wounds itself.` | `. . . . . . . . . . . .  (What it fears or respects)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `torn_nets` | Torn nets, always where the lake is calmest. | Dove: l'acqua più ferma del lago aperto |
| `cut_brambles_boats` | The old fishers keep cut brambles in their boats. Why thorns? | Come: l'azione del racconto con i rovi |
| `branch_vanishes` | A branch fell in next to the floating skin. It never came up. I'm holding my oar tight. | Pericolo: non far cadere nulla vicino a lui |

Appunti di servizio: `still_hide` "A hide floats off the pier. The current doesn't move it." · `missing_oars` "Oars go missing on the calm side of the lake."

### Pagina parziale (2 righe scritte su 4)

Wren ha visto la pelle dal molo (`seen`) e il ramo sparire (`seizes`), ha sentito i pescatori (`wraps` udita), non sa ancora dei rovi (`thorns` mancante).

```text
Cuero
[living ink] As found: A skin that drowns.

It looks like a cow's hide floating on the water. Claws line its edges.

[grafite, corsivo] Heard, not yet written: It wraps whoever enters the water and drags them to the bottom.

It seizes anything that falls into the water.

[grafite] . . . . . . . . . . . .  (What it fears or respects)
```

Progresso: `lines_of(&"cuero") = [&"seen", &"seizes"]`, `heard_of(&"cuero") = [&"wraps"]`.

---

## 6. Il taccuino come appare (`BestiaryPageText.notebook_bbcode`)

Con i tre appunti di Wren di ogni creatura nel taccuino:

```text
Notebook

Kappa
- An old post at the Ford says BOW FIRST. It's older than the village.
- There's a flat stone on the north bank, worn smooth. People stand there. I think I should too.
- Hoof marks run into the Ford and stop. None come out. I'm not wading in without saying hello.

Hodag
- The woodcutters cover their noses near the Reek Vent. Whatever it is, I'll smell it first.
- Its lair is an old fair crate. Wood and wire. Someone caught it once. The lever on the Lookout might do it again.
- It charged with its head down and stopped two steps away. I didn't run. It didn't hit me.

Anguana
- Clean linen on the stones of Washers' Brook at dawn. Nobody around. I'll come back after sunset.
- Small hoof prints on the bank, next to bare feet. I won't stare. Whoever she is, she hides them.
- An empty house by the brook. Nobody in the village says her name. Neither will I.

Cuero
- Torn nets, always where the lake is calmest.
- The old fishers keep cut brambles in their boats. Why thorns?
- A branch fell in next to the floating skin. It never came up. I'm holding my oar tight.
```

Il codice elenca gli appunti nell'ordine di `BestiaryPage.notes`, raggruppati per pagina, e salta le pagine senza appunti posseduti. Con nessun appunto mostra `No notes yet. Watch, listen, follow the signs.`

---

## 7. Campi proposti per il codice

Nessuno è necessario per mostrare queste pagine: le classi attuali bastano. Questi campi servirebbero per renderle come le vuole il design.

| Classe | Campo proposto | Perché |
| --- | --- | --- |
| `NoteData` | `place: String` (inglese, per il giocatore, es. `"Washers' Brook"`) | Il commento di `notebook_bbcode` dice "with where it was found", ma il codice non lo mostra: manca il dato. In `incontri-e-bestiario.md` §8 il campo si chiama `source` |
| `NoteData` | `hint: bool` (o `shown_in_notebook`) | Distingue i 2-3 appunti di Wren, scritti per il giocatore, dagli appunti di servizio che ogni via observe crea (I-16). Oggi tutti finiscono nel taccuino |
| `NoteData` | `creature_id: StringName` | Previsto da §8; oggi si ricava con `BestiaryCatalog.creature_of_note`. Utile solo se gli appunti escono dalla pagina |
| `BestiaryPage` | `land: StringName` (es. `&"stillmere"`) | L'indice del libro è "diviso per terra e ambiente" (§8); oggi non c'è il dato. §8 lo mette su `CreatureData` |
| `BestiaryPage` | `portrait: Texture2D` | Il disegno in alto sulla pagina. Una sola immagine per creatura (D-046): nessuna variante abbozzo/completo |
| `PageLineData` | nessuno | `kind`, `category`, `routes`, `reveals` bastano |
| `tools/scripts/gen_bestiary_pages.py` | leggere `notes[].text` dal JSON | Oggi il generatore usa `where` (italiano) come testo dell'appunto, per le vie observe e per gli appunti sciolti. Con `text` il giocatore legge l'inglese (lo chiede già §10 di `incontri-e-bestiario.md`) |
| `gen_bestiary_pages.py` | `NAMES` e `TEXTS` per `anguana` e `cuero` | Senza voce in `TEXTS` il generatore salta la creatura |

Nuovi id di `reveals` usati qui, da aggiungere dove UI e incontri li leggono: `highlight_part:edge_claws`, `map_hint:washers_brook_night`, `prompt:tale_action:trap`, `prompt:tale_action:hang_linen`, `prompt:tale_action:keep_secret`, `prompt:tale_action:throw_thorns`. Nuovi eventi FIGHT: `spines_raised`, `trap_capture`, `wrestle_accepted`, `edge_lifted`, `wrap_escaped`.

### Differenze con i dati già nel codice

Kappa e Hodag hanno già una pagina in `src/resources/bestiary/` (generata da `design/mechanics/data/incontri-slice.json`). Questo documento segue le schede di dettaglio, che sono più recenti, e quindi differisce:

| Creatura | Nel codice | In questo documento (dalla scheda) |
| --- | --- | --- |
| Kappa | As found `Drowns.`; 3 righe, tutte seen; testo `seen` più lungo ("Green, beaked, web-handed...") | As found `Drowns. Bow first.`; 4 righe (nuova `drowns`, heard); `cucumbers` diventa heard |
| Hodag | As found `Savage.`; 3 righe; `bellow` seen con "Bellows, but keeps away from those who fell the trees" | As found `Horned. Stinks.`; 4 righe (nuova `fair`, heard); `bellow` heard con il testo della scheda |
| Note | Testo degli appunti = nota `where` in italiano | Testo in inglese, voce di Wren |

Chi possiede i dati degli incontri decide quale versione vale; questo file non cambia nulla in `src/` né nel JSON.

---

## 8. Dati pronti da copiare

Formato del file degli incontri letto da `tools/scripts/gen_bestiary_pages.py` (`encounters[]` con `id`, `page_as_found`, `lines`, `notes`). Le chiavi `display_name`, `tales` e `notes[].text`, `notes[].hint` sono **proposte** (sezione 7): il generatore di oggi le ignora. Per le vie observe, `where` resta la nota interna in italiano; il testo per il giocatore dell'appunto con lo stesso id sta in `notes`.

```json
{
  "version": 1,
  "source": "design/bestiary/pagine-esempio/stillmere.md",
  "encounters": [
    {
      "id": "kappa",
      "display_name": "Kappa",
      "page_as_found": "Drowns. Bow first.",
      "lines": [
        {
          "id": "seen", "category": "appearance", "kind": "seen",
          "text": "The size of a child. A beak, a shell, and a dish of water on its head.",
          "routes": [
            {"type": "observe", "clue": "kappa_on_gravel", "where": "S08b The Ford, dalla sponda mentre siede sulla ghiaia"},
            {"type": "fight", "event": "grabbed", "detail": "il piatto da vicino durante la lotta"}
          ],
          "reveals": ["highlight_part:dish"]
        },
        {
          "id": "drowns", "category": "habit", "kind": "heard",
          "text": "It drowns people and drags horses and oxen into the water.",
          "routes": [
            {"type": "listen", "source": "drover", "where": "S08a Drover's Camp, il mandriano al fuoco del guado"},
            {"type": "deduce", "notes": ["hoof_furrows", "bow_first_post"], "where": "solchi di zoccoli che finiscono in acqua + palo BOW FIRST"}
          ],
          "reveals": []
        },
        {
          "id": "bow", "category": "fear_respect", "kind": "seen",
          "text": "Bow to it, and it bows back. The water spills from its dish, and it grows weak.",
          "routes": [
            {"type": "observe", "clue": "kappa_bows_back", "where": "S08b, il kappa risponde al saluto di un passante"},
            {"type": "deduce", "notes": ["bow_first_post", "worn_flat_stone"], "where": "palo più vecchio del villaggio + sasso piatto consumato"}
          ],
          "reveals": ["prompt:tale_action:bow"]
        },
        {
          "id": "cucumbers", "category": "habit", "kind": "heard",
          "text": "It loves cucumbers and wrestling.",
          "routes": [
            {"type": "listen", "source": "village_children", "where": "i bambini del villaggio che portano cetrioli al fiume"},
            {"type": "fight", "event": "wrestle_accepted", "detail": "accettare la lotta sulla barra di ghiaia"}
          ],
          "reveals": ["prompt:tale_action:leave_cucumber"]
        }
      ],
      "notes": [
        {"id": "bow_first_post", "hint": true, "text": "An old post at the Ford says BOW FIRST. It's older than the village.", "where": "S08b, palo BOW FIRST"},
        {"id": "worn_flat_stone", "hint": true, "text": "There's a flat stone on the north bank, worn smooth. People stand there. I think I should too.", "where": "S08b, sasso piatto della sponda nord"},
        {"id": "hoof_furrows", "hint": true, "text": "Hoof marks run into the Ford and stop. None come out. I'm not wading in without saying hello.", "where": "S08b, solchi di zoccoli nel fango"},
        {"id": "kappa_on_gravel", "hint": false, "text": "Something small sits on the gravel bar at dusk. It has a shell."},
        {"id": "kappa_bows_back", "hint": false, "text": "A traveller bowed at the Ford. Something in the water bowed back."}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "A spirit of rivers, ponds and fords. Once it was a killer: it drowned people and dragged horses and oxen under. Now it is more mischief than malice. A farmer saw one hauling his horse into the river. The horse hauled the kappa to the stable instead, and the farmer tore off its arm. The kappa wept and begged for it. In return it swore to do no more harm and gave him the recipe for a medicine. People still leave cucumbers in the stream."}
      ]
    },
    {
      "id": "hodag",
      "display_name": "Hodag",
      "page_as_found": "Horned. Stinks.",
      "lines": [
        {
          "id": "tracks", "category": "appearance", "kind": "seen",
          "text": "Horned, with a row of spines.",
          "routes": [
            {"type": "observe", "clue": "stump_gouges", "where": "S06b Gouged Stumps, due solchi alla stessa altezza"},
            {"type": "fight", "event": "spines_raised", "detail": "vederlo da vicino quando drizza le spine"}
          ],
          "reveals": ["highlight_part:spines", "highlight_part:horns"]
        },
        {
          "id": "smell", "category": "place", "kind": "seen",
          "text": "A sickening smell goes before it.",
          "routes": [
            {"type": "deduce", "notes": ["reek_vent_cloud", "woodcutters_cover_noses"], "where": "S06c nube gialla bassa + boscaioli che si coprono il naso"},
            {"type": "observe", "clue": "smell_thickens", "where": "l'odore giallo che si addensa prima della carica"}
          ],
          "reveals": ["sense:smell_ring_15m"]
        },
        {
          "id": "bellow", "category": "habit", "kind": "heard",
          "text": "Hides in marsh and cut woods. Frightens woodcutters, but keeps away from them.",
          "routes": [
            {"type": "listen", "source": "bellow_heard", "where": "S06d Woodcutters' Lookout, il verso dalla tana"},
            {"type": "listen", "source": "woodcutters_fire", "where": "S06f, i boscaioli al fuoco: sentito ma mai visto colpire"}
          ],
          "reveals": ["map_hint:lair_S06g"]
        },
        {
          "id": "fair", "category": "tale", "kind": "heard",
          "text": "A merchant caught one and showed it at a fair. Later he said it was a trick.",
          "routes": [
            {"type": "deduce", "notes": ["fair_crate", "fair_ticket"], "where": "S06g cassa di legno e filo + S06h biglietto nel carro marcio"},
            {"type": "fight", "event": "trap_capture", "detail": "catturarlo con la trappola M-01"}
          ],
          "reveals": ["prompt:tale_action:trap"]
        }
      ],
      "notes": [
        {"id": "woodcutters_cover_noses", "hint": true, "text": "The woodcutters cover their noses near the Reek Vent. Whatever it is, I'll smell it first.", "where": "S06c Reek Vent"},
        {"id": "fair_crate", "hint": true, "text": "Its lair is an old fair crate. Wood and wire. Someone caught it once. The lever on the Lookout might do it again.", "where": "S06g Hodag Lair"},
        {"id": "false_charge", "hint": true, "text": "It charged with its head down and stopped two steps away. I didn't run. It didn't hit me.", "where": "S06e, dopo la prima finta carica"},
        {"id": "stump_gouges", "hint": false, "text": "Two gouges on each stump, at the same height."},
        {"id": "smell_thickens", "hint": false, "text": "The yellow smell got thicker. Then it charged."},
        {"id": "reek_vent_cloud", "hint": false, "text": "A low yellow cloud sits over the Reek Vent.", "where": "S06c"},
        {"id": "fair_ticket", "hint": false, "text": "An old fair ticket in the rotten wagon.", "where": "S06h Fair Wagon Wreck"}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "A beast of the wooded marsh, horned and spined, foul-smelling and loud. It hides near the cut woods and frightens the woodcutters without ever coming close. A timber merchant swore he had caught one and showed it at a fair, behind a curtain, where it moved and bellowed and many paid to look. Later he owned that it was a trick. By then nobody cared. The hodag had been told too many times to stop being true."}
      ]
    },
    {
      "id": "anguana",
      "display_name": "Anguana",
      "page_as_found": "Sings. Hides.",
      "lines": [
        {
          "id": "seen", "category": "appearance", "kind": "seen",
          "text": "A young woman with long loose hair. Under her dress, goat's feet.",
          "routes": [
            {"type": "observe", "clue": "anguana_washing", "where": "F08 Washers' Brook, da lontano mentre lava"},
            {"type": "deduce", "notes": ["hoof_prints_bank", "bare_prints_bank"], "where": "impronte di zoccolo accanto a piedi nudi sulla riva"}
          ],
          "reveals": []
        },
        {
          "id": "washing", "category": "place", "kind": "heard",
          "text": "At night she washes clothes in the brook and sings.",
          "routes": [
            {"type": "listen", "source": "night_song", "where": "F08, il canto vicino all'acqua dopo il tramonto"},
            {"type": "deduce", "notes": ["linen_at_dawn", "bare_prints_bank"], "where": "panni stesi all'alba senza nessuno + impronte nude"}
          ],
          "reveals": ["map_hint:washers_brook_night"]
        },
        {
          "id": "gifts", "category": "habit", "kind": "heard",
          "text": "She is generous to those who respect her. She teaches useful work.",
          "routes": [
            {"type": "listen", "source": "shepherdess", "where": "S07e Herders' High Pasture, la pastora che ha imparato il formaggio"},
            {"type": "observe", "clue": "anguana_gift", "where": "F08, il dono dopo un gesto rispettoso"}
          ],
          "reveals": ["prompt:tale_action:hang_linen"]
        },
        {
          "id": "name", "category": "fear_respect", "kind": "heard",
          "text": "Her name must never be spoken. Say it, and she goes back to the water.",
          "routes": [
            {"type": "listen", "source": "husband_tale", "where": "la storia del marito che disse il nome"},
            {"type": "deduce", "notes": ["empty_house_brook", "cradle_no_mother"], "where": "casa vuota vicino al ruscello + culla senza madre nei racconti"}
          ],
          "reveals": ["prompt:tale_action:keep_secret"]
        }
      ],
      "notes": [
        {"id": "linen_at_dawn", "hint": true, "text": "Clean linen on the stones of Washers' Brook at dawn. Nobody around. I'll come back after sunset.", "where": "F08 all'alba"},
        {"id": "hoof_prints_bank", "hint": true, "text": "Small hoof prints on the bank, next to bare feet. I won't stare. Whoever she is, she hides them.", "where": "F08, riva"},
        {"id": "empty_house_brook", "hint": true, "text": "An empty house by the brook. Nobody in the village says her name. Neither will I.", "where": "vicino a F08"},
        {"id": "anguana_washing", "hint": false, "text": "Someone is washing in the brook at night. She sings."},
        {"id": "bare_prints_bank", "hint": false, "text": "Bare footprints on the bank. Only one pair.", "where": "F08, riva"},
        {"id": "anguana_gift", "hint": false, "text": "She left something on the stone for me."},
        {"id": "cradle_no_mother", "hint": false, "text": "The village tells of a cradle with no mother to rock it."}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "A woman of the springs and brooks, neither kind nor cruel. One loved a man of the village and agreed to marry him, on one condition: he must never tell what she was. For years they lived well, and the house was rich. One day, in anger, he spoke her secret name. She went back to the water and never came again."}
      ]
    },
    {
      "id": "cuero",
      "display_name": "Cuero",
      "page_as_found": "A skin that drowns.",
      "lines": [
        {
          "id": "seen", "category": "appearance", "kind": "seen",
          "text": "It looks like a cow's hide floating on the water. Claws line its edges.",
          "routes": [
            {"type": "observe", "clue": "still_hide", "where": "dal molo S04a, una pelle ferma dove la corrente non la porta"},
            {"type": "fight", "event": "edge_lifted", "detail": "vedere gli artigli quando si alza"}
          ],
          "reveals": ["highlight_part:edge_claws"]
        },
        {
          "id": "wraps", "category": "habit", "kind": "heard",
          "text": "It wraps whoever enters the water and drags them to the bottom.",
          "routes": [
            {"type": "listen", "source": "fishers", "where": "S04b Boatmen's Hall, chi non ripesca mai una pelle"},
            {"type": "fight", "event": "wrap_escaped", "detail": "liberarsi dall'avvolgimento"}
          ],
          "reveals": []
        },
        {
          "id": "seizes", "category": "habit", "kind": "seen",
          "text": "It seizes anything that falls into the water.",
          "routes": [
            {"type": "observe", "clue": "branch_vanishes", "where": "lago aperto, un ramo che cade e sparisce"},
            {"type": "deduce", "notes": ["torn_nets", "missing_oars"], "where": "reti strappate + remi spariti dove il lago è più calmo"}
          ],
          "reveals": []
        },
        {
          "id": "thorns", "category": "fear_respect", "kind": "heard",
          "text": "Throw it a thorny branch. It grabs it like prey and wounds itself.",
          "routes": [
            {"type": "listen", "source": "healer_tale", "where": "la storia della guaritrice che salvò un villaggio"},
            {"type": "deduce", "notes": ["cut_brambles_boats", "branch_vanishes"], "where": "rovi nelle barche dei vecchi pescatori + il ramo che sparisce"}
          ],
          "reveals": ["prompt:tale_action:throw_thorns"]
        }
      ],
      "notes": [
        {"id": "torn_nets", "hint": true, "text": "Torn nets, always where the lake is calmest.", "where": "lago aperto, lato calmo"},
        {"id": "cut_brambles_boats", "hint": true, "text": "The old fishers keep cut brambles in their boats. Why thorns?", "where": "S04a molo, le barche dei vecchi"},
        {"id": "branch_vanishes", "hint": true, "text": "A branch fell in next to the floating skin. It never came up. I'm holding my oar tight."},
        {"id": "still_hide", "hint": false, "text": "A hide floats off the pier. The current doesn't move it."},
        {"id": "missing_oars", "hint": false, "text": "Oars go missing on the calm side of the lake."}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "The fishers say it is a wicked spirit with a body made of skin. It lies still on the water. Whoever goes in, it wraps and drags down. To stop it, throw a thorny branch into the water. It seizes the branch like prey and wounds itself. They say a healer saved a whole village this way."}
      ]
    }
  ],
  "partial_examples": {
    "kappa":   {"lines": ["seen", "bow"],      "heard": ["cucumbers"]},
    "hodag":   {"lines": ["tracks", "smell"],  "heard": ["bellow"]},
    "anguana": {"lines": ["seen", "washing"],  "heard": ["gifts"]},
    "cuero":   {"lines": ["seen", "seizes"],   "heard": ["wraps"]}
  }
}
```

`partial_examples` riproduce le pagine parziali delle sezioni 2-5 nel formato del salvataggio di `Bestiary` (`lines` e `heard` per creatura), da usare come stato di prova o in un test di `BestiaryPageText`.
