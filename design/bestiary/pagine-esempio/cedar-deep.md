# Pagine d'esempio del Bestiario: Cedar Deep

Stato: Draft, esempio per l'interfaccia. Otto pagine di Cedar Deep da usare come dati di prova per il Bestiario in Godot (`BestiaryPanel`, `BestiaryPageText`). Stesso formato di [stillmere.md](stillmere.md).

Fonti: sezioni **Pagina.**, **Comportamento nel mondo.** e **Combattimento o prova.** di `design/bestiary/schede-dettaglio/cedar-deep.md`; sezione **Storia.** di `design/bestiary/bestiario.md` (`### Ḫumbaba`, `### Leshy`, `### Curupira`, `### Squonk`, `### Basajaun`, `### Mapinguari`, `### Volpe a nove code`, `### Sasabonsam`); testi di gioco già scritti in `src/resources/bestiary/page_*.tres`, `tools/scripts/gen_bestiary_pages.py` (`TEXTS`), `design/mechanics/data/incontri-cedar-deep.json`, `design/mechanics/data/incontri-comuni.json`, `design/narrative/act2-cedar-deep-script.md` (sezione Bestiary pages) e `design/narrative/pagine-bestiario-stillmere-cedar-deep.md`; luoghi da `design/levels/cedar-deep/cedar-deep-level-design.md`; Ḫumbaba come boss non letale da `design/mechanics/boss-non-letali.md`.

Creature: tutte e otto. **Ḫumbaba** (Warden, prova e patto, boss non letale), **Leshy** (patto), **Curupira** (caccia chiusa dall'offerta di tabacco, C-13), **Squonk** (una pagina di una riga sola), **Basajaun** (prova), **Mapinguari** (caccia), **Volpe a nove code** (patto con lotta possibile), **Sasabonsam** (caccia). Così l'interfaccia si prova anche su tre casi che Stillmere non ha: la pagina Warden con i collegamenti in attesa, la pagina con il solo nome (`as_found` vuoto) e la riga scritta solo per scelta (`by_choice`).

Regole rispettate:
- D-004: le spiegazioni sono in italiano, tutto ciò che legge il giocatore è in inglese.
- D-046: ogni creatura ha una sola forma. Le righe aiutano Wren (`reveals`), non cambiano la creatura. Nessuno stato della pagina è legato alla forma. La riga della volpe "She often takes the shape of a beautiful woman." è un fatto del mito che Wren impara, non uno stato della pagina né un secondo modello.
- D-020: nessuna riga e nessun appunto suggerisce di prendere parti dai corpi. Le parti rompibili (bocca ventrale del mapinguari, perla della volpe, piedi a uncino del sasabonsam) compaiono solo come eventi FIGHT già nei dati, e gli appunti di Wren non le nominano.
- C-13 (21/12/2026): leshy "Misleads.", curupira "Leads astray.", Ḫumbaba "Terrible. Kills those who enter the forest."; il curupira è Hunt chiuso dall'offerta di tabacco.
- Ḫumbaba è un boss non letale: gli appunti di Wren portano verso la via del patto (restare sul sentiero, niente ascia, leggere la pagina). Il racconto del mito, già scritto nel codice, resta com'è.
- Nel testo per il giocatore non compaiono popoli, paesi o religioni reali, né la Cancelleria. La `curator_note` (mito reale e fonte) qui resta vuota, come in `stillmere.md`.
- Niente fatti del mito oltre quelli delle schede. Gli appunti di Wren sono nuovi (lo chiede il compito) e dicono solo dove cercare e come comportarsi.

Quale testo esistente ho usato, quando le fonti non coincidono:
1. **Righe, As found e racconti già nel codice** (`page_*.tres`, generati da `incontri-cedar-deep.json` e da `TEXTS`) per Ḫumbaba, leshy, squonk, curupira e basajaun: riusati identici. Sono anche i testi dello script dell'atto II, che C-13 indica come riferimento.
2. **Righe della scheda di dettaglio** dove i dati non coprono un fatto: una riga nuova per il leshy (`circles`) e una per il basajaun (`hair`), e tutte le righe del sasabonsam, che non ha dati.
3. **Mapinguari e volpe**: righe e As found di `incontri-comuni.json`, già identici alla scheda. Racconto da `pagine-bestiario-stillmere-cedar-deep.md`.
4. **As found del basajaun**: "Watches." della scheda (il bestiario è la sorgente per la creatura, COORDINATION §3) e non "Howls in the hills." dei dati. **As found dello squonk**: vuoto, come script, dati e `.tres` (lo script dice che la pagina ha solo il nome). Le differenze sono in sezione 12.

---

## 1. Come il codice mostra una pagina

Classi lette: `BestiaryPage`, `PageLineData`, `DiscoveryRoute`, `NoteData`, `TaleVersion`, `BestiaryCatalog` (`src/data/`), `Bestiary` e `BestiaryDiscovery` (`src/gameplay/bestiary/`), `BestiaryPageText` e `BestiaryPanel` (`src/ui/bestiary/`).

### Campi usati

| Campo in questo documento | Campo GDScript | Note |
| --- | --- | --- |
| Id della creatura | `BestiaryPage.creature_id` (`StringName`) | Uguale a `CreatureData.id` |
| Nome | `BestiaryPage.display_name` | Titolo della pagina (`font_size=30`) e voce dell'indice |
| Warden | `BestiaryPage.warden` | `true` solo per Ḫumbaba: le deduzioni si confermano a blocchi di tre (I-32) |
| As found | `BestiaryPage.as_found` (e `CreatureData.page_as_found`) | Living ink, preceduto da "As found:". Se è vuoto la pagina mostra `Only the name.` in grafite corsivo |
| Riga | `PageLineData` in `BestiaryPage.lines` | L'ordine dell'array è l'ordine sulla pagina |
| Id della riga | `PageLineData.id` | |
| Testo della riga | `PageLineData.text` | |
| Tipo seen/heard | `PageLineData.kind` (`SEEN` = 0, `HEARD` = 1) | |
| Categoria | `PageLineData.category` (`APPEARANCE` 0, `PLACE` 1, `HABIT` 2, `FEAR_RESPECT` 3, `TALE` 4) | Unica cosa visibile di una riga mancante (I-38) |
| Solo per scelta | `PageLineData.by_choice` | `true` solo per la riga dello squonk: le vie rendono possibile la scelta, non scrivono la riga |
| Via di scoperta | `DiscoveryRoute` in `PageLineData.routes` | `kind`: `OBSERVE` 0, `DEDUCE` 1, `FIGHT` 2, `LISTEN` 3 |
| Chiave della via | `DiscoveryRoute.key` | Id dell'indizio (observe), della fonte (listen), dell'evento (fight, con `:parte` o `:fase` come fa il generatore) |
| Appunti da collegare | `DiscoveryRoute.note_a`, `note_b` | Solo per `DEDUCE` |
| Dove (per il level design) | `DiscoveryRoute.where` | Nota interna in italiano, mai mostrata al giocatore |
| Cosa aiuta | `PageLineData.reveals` | Id letti da UI, lock-on e incontri |
| Appunto del taccuino | `NoteData` in `BestiaryPage.notes` (`id`, `text`) | |
| Racconto intero | `TaleVersion` in `BestiaryPage.tale_versions` (`id`, `teller`, `text`) | Mostrato solo da `CATALOGUED` in su |
| Stato della pagina | `Bestiary.state_of(id)` | `UNKNOWN`, `SIGHTED`, `STUDIED`, `CATALOGUED`, `REDACTED`; `UNKNOWN` non va nell'indice |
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
- Una via **observe, fight o listen** scrive subito una riga seen. Una riga heard resta "udita, non scritta" finché Wren non la scrive: a Cedar Deep, atto II, la scrive con **Annotate**, che costa inchiostro vivo (script dell'atto II). Una riga udita e non scritta, quindi, qui vuol dire "Wren non ha ancora speso l'inchiostro".
- Una via **deduce** (due appunti collegati) scrive la riga subito sulle pagine comuni, anche se è heard: appare in corsivo. Sulla pagina **Warden** il collegamento resta in attesa finché non sono tre; poi il blocco si conferma e le righe giuste si scrivono insieme.
- Ogni via **observe** aggiunge anche l'appunto con lo stesso id della chiave (I-16).

Convenzione dei riquadri qui sotto: `[living ink]`, `[grafite]` e `[corsivo]` indicano colore e stile del BBCode; il resto è il testo esatto.

---

## 2. Ḫumbaba

| Campo | Valore |
| --- | --- |
| `creature_id` | `humbaba` |
| `display_name` | `Ḫumbaba` |
| `warden` | `true` |
| `as_found` | `Terrible. Kills those who enter the forest.` |
| Prova | Trial e Pact, Great Cedars (C09a, scene 5.6-5.9); via della forza sui sette fuochi. Boss non letale |

### Pagina completa (stato `CATALOGUED`, tutte le righe scritte)

Nella via del patto Ḫumbaba può restare di guardia e non entrare nel libro (lo decide l'atto III): allora la pagina resta `STUDIED` con le quattro righe e senza racconto. Questo è l'aspetto da `CATALOGUED`.

```text
Ḫumbaba
[living ink] As found: Terrible. Kills those who enter the forest.

[corsivo] Set there to keep the trees and to frighten people. He watches without rest.

[corsivo] It is felling a great cedar that calls him. Not walking. Cutting.

Seven splendours wrap him like armour. He lives with his seven sons.

[corsivo] A king and his companion came for fame and timber. They killed him and his sons. The companion was doomed to die for it.

The keeper of the great cedar forest, a man of the mountain with a strange and
dreadful face. “His voice is the flood, his word is fire, his breath is death.”
He was set there to guard the trees and to frighten people, and he watches
without rest. Seven splendours wrap him like armour, and he lives with his
seven sons. A king and his companion entered the forest for fame and for the
wood. They overcame him: the king struck his neck, the companion finished him,
and they killed the sons. Those who had set the keeper there were angry, and
the companion was doomed to die.
```

As found, righe e racconto sono quelli di `src/resources/bestiary/page_humbaba.tres` (e dello script, sezione Bestiary pages), copiati senza modifiche. Il racconto è il mito: nel gioco Ḫumbaba non muore, e la pagina non lo dice.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `set_to_guard` | HEARD | FEAR_RESPECT | Set there to keep the trees and to frighten people. He watches without rest. | LISTEN `old_cutters` (C06a Old Cutters' Camp, `c5_old_cutters`) · OBSERVE `keeper_stones` (pietre di confine all'inizio dei grandi cedri) | `map_hint:cedar_ring`, `prompt:tale_action:step_out_of_ring`, `dialogue:c5_humbaba_margin` |
| 2 | `felling_calls_him` | HEARD | HABIT | It is felling a great cedar that calls him. Not walking. Cutting. | LISTEN `old_cutters` (il secondo boscaiolo) · DEDUCE `stumps_at_great_cedars` + `edge_paths_unharmed` | `map_hint:felling_sites`, `prompt:tale_action:read_aloud` |
| 3 | `seven_splendours` | SEEN | APPEARANCE | Seven splendours wrap him like armour. He lives with his seven sons. | LISTEN `old_cutters` · OBSERVE `seven_fires_far` (C08b, i sette fuochi dal Hunter's Hollow) · FIGHT `splendour_out:1` (il primo fuoco spento nella via della forza) | `highlight_part:splendours`, `hud:fires_left` |
| 4 | `king_and_companion` | HEARD | TALE | A king and his companion came for fame and timber. They killed him and his sons. The companion was doomed to die for it. | LISTEN `old_cutters_ending` (la domanda "How does the tale end?") · OBSERVE `worn_relief` (bassorilievo vicino all'inkwell sotto le radici, C09b) | `highlight_part:neck`, `prompt:tale_action:neck_strike` |

Le righe 1 e 2 aprono la via del patto (`boss-non-letali.md` §3); le righe 3 e 4 accorciano la via della forza.

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `set_to_guard` | `Heard, not yet written: Set there to keep the trees and to frighten people. He watches without rest.` | `. . . . . . . . . . . .  (What it fears or respects)` |
| `felling_calls_him` | `Heard, not yet written: It is felling a great cedar that calls him. Not walking. Cutting.` | `. . . . . . . . . . . .  (What it does)` |
| `seven_splendours` | (non succede: è seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `king_and_companion` | `Heard, not yet written: A king and his companion came for fame and timber. They killed him and his sons. The companion was doomed to die for it.` | `. . . . . . . . . . . .  (Its tale)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `keeper_stones` | A giant is carved on the boundary stones, hands open over the trees. Guarding, not grabbing. I'll keep to the path and keep my hands off the cedars. | Come: la prova, restare sul sentiero e non toccare i cedri |
| `stumps_at_great_cedars` | Eleven fresh stumps at the Great Cedars, a wooden cross by each. I'm not carrying an axe up there. | Pericolo: l'ascia è una dichiarazione di guerra |
| `edge_paths_unharmed` | The mushroom pickers walk the edge paths every day. No crosses there. Walking doesn't wake him. | Dove: i sentieri del margine sono sicuri; insieme al precedente dà la riga 2 |

Appunti di servizio creati dalle vie observe (I-16): `seven_fires_far` "Seven fires between the trunks, far off. They don't flicker." · `worn_relief` "A worn carving under the roots. Two men and a giant. One strikes at its neck."

### Pagina parziale (2 righe scritte su 4, un collegamento in attesa)

Wren ha annotato `set_to_guard` dopo i vecchi boscaioli, ha visto i sette fuochi da lontano (`seven_splendours`), ha sentito la fine del racconto ma non ha speso l'inchiostro (`king_and_companion` udita). Ha collegato ceppi e sentieri del margine: su una pagina Warden il collegamento aspetta altri due. Stato `STUDIED`: niente racconto.

```text
Ḫumbaba
[living ink] As found: Terrible. Kills those who enter the forest.

[corsivo] Set there to keep the trees and to frighten people. He watches without rest.

[grafite] . . . . . . . . . . . .  (What it does)

Seven splendours wrap him like armour. He lives with his seven sons.

[grafite, corsivo] Heard, not yet written: A king and his companion came for fame and timber. They killed him and his sons. The companion was doomed to die for it.

[grafite] Links waiting: 1 of 3
```

Progresso: `lines_of(&"humbaba") = [&"set_to_guard", &"seven_splendours"]`, `heard_of(&"humbaba") = [&"king_and_companion"]`, `pending_links = {"humbaba": [["stumps_at_great_cedars", "edge_paths_unharmed"]]}`.

---

## 3. Leshy

| Campo | Valore |
| --- | --- |
| `creature_id` | `leshy` |
| `display_name` | `Leshy` |
| `warden` | `false` |
| `as_found` | `Misleads.` |
| Prova | Pact, Lower Forest (C04, scena 5.2), secondaria S-BO2 |

### Pagina completa (stato `CATALOGUED`)

```text
Leshy
[living ink] As found: Misleads.

Man-shaped, bearded with moss, his coat on backwards. He casts no shadow.

[corsivo] Protects hunters and herders who leave him an offering.

[corsivo] If he turns you round, wear your coat inside out and the path returns.

[corsivo] He walks travelers in circles.

Lord of the forest, keeper of trees and wild animals. Man-shaped, pale or
greenish, bearded with grass and moss, tall as the trees or small as a blade
of grass. He wears his clothes the wrong way round and casts no shadow.
He makes travellers walk in circles. In autumn he goes under the ground until
spring. A hunter who left no offering walked in circles all day, until he
remembered old advice, turned his clothes inside out, and saw the path again.
```

Righe 1-3 e racconto da `page_leshy.tres`, senza modifiche. La riga 4 (`circles`) è la riga della scheda "He walks travelers in circles.", copiata identica (anche nella grafia americana *travelers*: il resto dei testi usa *travellers*, da uniformare in una revisione dei testi). È messa in fondo per non cambiare l'ordine dei dati esistenti.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `no_shadow` | SEEN | APPEARANCE | Man-shaped, bearded with moss, his coat on backwards. He casts no shadow. | OBSERVE `shadowless_man` (5.2, dalla radura dove cade la luce, mai oltre 20 m) · DEDUCE `no_shadow_mark` + `moss_on_bark` | `highlight_part:coat`, `outline:leshy_in_trunks` |
| 2 | `offering` | HEARD | FEAR_RESPECT | Protects hunters and herders who leave him an offering. | LISTEN `woodcutter_wife` (C04b, `c5_leshy_wife`) · OBSERVE `old_offering_stump` (primo indizio del giro, 90 s) | `prompt:tale_action:bread_and_salt`, `map_hint:offering_stump` |
| 3 | `inside_out` | HEARD | FEAR_RESPECT | If he turns you round, wear your coat inside out and the path returns. | LISTEN `woodcutter_wife` · OBSERVE `coat_on_branch` (terzo indizio, 270 s) | `prompt:tale_action:coat_inside_out` |
| 4 | `circles` | HEARD | HABIT | He walks travelers in circles. | LISTEN `circling_hunter` (il cacciatore che girò tutto il giorno; nel livello uno dei tre boscaioli usciti dal giro) · DEDUCE `same_stump_thrice` + `path_without_prints` | — |

La riga 4, le sue vie e gli appunti `same_stump_thrice` e `path_without_prints` sono una proposta di questo documento dalla scheda: vanno aggiunti a `incontri-cedar-deep.json` se il Bestiario e le Meccaniche li accettano.

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `no_shadow` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `offering` | `Heard, not yet written: Protects hunters and herders who leave him an offering.` | `. . . . . . . . . . . .  (What it fears or respects)` |
| `inside_out` | `Heard, not yet written: If he turns you round, wear your coat inside out and the path returns.` | `. . . . . . . . . . . .  (What it fears or respects)` |
| `circles` | `Heard, not yet written: He walks travelers in circles.` | `. . . . . . . . . . . .  (What it does)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `old_offering_stump` | A stump in the Lower Forest with old crumbs and grains of salt on it. Someone asked first. I'll bring bread and salt. | Come: l'offerta sul ceppo (C04c) |
| `same_stump_thrice` | Third time past the same axe mark. I'm not lost. I'm being led round. | Pericolo: il giro in tondo; insieme a `path_without_prints` dà la riga 4 |
| `no_shadow_mark` | Flattened grass in full sun, and no shadow over it. I'll watch the ground, not the trees. | Dove: cercarlo dove la luce cade e l'ombra manca |

Appunti di servizio: `shadowless_man` "A man among the trunks. Moss for a beard. He never comes closer." · `coat_on_branch` "A coat hangs inside out on a branch, right where the path opens." · `moss_on_bark` "Moss torn from the bark at head height, like a rubbed beard." · `path_without_prints` "The path is soft, and there are no footprints on it. Not even mine."

### Pagina parziale (2 righe scritte su 4)

Wren l'ha visto tra i tronchi (`no_shadow`), ha annotato l'offerta dopo la moglie del boscaiolo (`offering`), ha sentito del cappotto ma non l'ha scritto (`inside_out` udita), non sa ancora del giro in tondo (`circles` mancante).

```text
Leshy
[living ink] As found: Misleads.

Man-shaped, bearded with moss, his coat on backwards. He casts no shadow.

[corsivo] Protects hunters and herders who leave him an offering.

[grafite, corsivo] Heard, not yet written: If he turns you round, wear your coat inside out and the path returns.

[grafite] . . . . . . . . . . . .  (What it does)
```

Progresso: `lines_of(&"leshy") = [&"no_shadow", &"offering"]`, `heard_of(&"leshy") = [&"inside_out"]`.

---

## 4. Curupira

| Campo | Valore |
| --- | --- |
| `creature_id` | `curupira` |
| `display_name` | `Curupira` |
| `warden` | `false` |
| `as_found` | `Leads astray.` |
| Prova | Hunt chiuso dall'offerta di tabacco (C-13), tana del curupira (C11c, ramo facoltativo) |

### Pagina completa (stato `CATALOGUED`)

```text
Curupira
[living ink] As found: Leads astray.

Small and red-haired, with feet turned backwards. Its tracks point the wrong way.

[corsivo] It whistles like a forest bird and speaks in borrowed voices, to draw hunters off the path.

[corsivo] Leave it tobacco and it lets you hunt. Take too much and you never find the way home.

A guardian spirit of the great forest, small and wild-haired, with feet turned
backwards so that its tracks lead the wrong way. It whistles like a forest bird
and calls in human voices to draw hunters off the path. The old ones feared it
and left feathers and arrows to calm it. Later hunters left tobacco and drink
for its favour. Who hunts with respect comes home. Who takes too much is lost
for good.
```

Righe e racconto da `page_curupira.tres`, senza modifiche. Tre righe sole: la scheda ne ha quattro, ma l'aspetto e i piedi rovesciati sono già uniti nella riga 1.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `backward_feet` | SEEN | APPEARANCE | Small and red-haired, with feet turned backwards. Its tracks point the wrong way. | OBSERVE `backward_tracks` (orme verso il campo dei cacciatori, rugiada rotta nell'altro senso) · FIGHT `posture_broken` (la prima volta che barcolla) | `outline:true_trail`, `map_hint:curupira_hollow` |
| 2 | `voices` | HEARD | HABIT | It whistles like a forest bird and speaks in borrowed voices, to draw hunters off the path. | LISTEN `cd_hunters` (campo dei cacciatori: il fratello che chiamava dal burrone) · OBSERVE `double_whistle` (un fischio da due punti insieme sopra la radura) | `sense:false_voice_marker`, `prompt:tale_action:answer_whistle` |
| 3 | `offering` | HEARD | FEAR_RESPECT | Leave it tobacco and it lets you hunt. Take too much and you never find the way home. | LISTEN `cd_hunters` (il più vecchio) · OBSERVE `hollow_tree_gifts` (tronco cavo con piume, punte di freccia e tabacco) | `prompt:tale_action:leave_tobacco`, `map_hint:hollow_tree` |

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `backward_feet` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `voices` | `Heard, not yet written: It whistles like a forest bird and speaks in borrowed voices, to draw hunters off the path.` | `. . . . . . . . . . . .  (What it does)` |
| `offering` | `Heard, not yet written: Leave it tobacco and it lets you hunt. Take too much and you never find the way home.` | `. . . . . . . . . . . .  (What it fears or respects)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `backward_tracks` | Small tracks in the mud, heading for the hunters' camp. But the dew is broken the other way. I'll follow the heels. | Dove: andare dove puntano i talloni, verso la tana |
| `double_whistle` | A bird whistled from two places at once above the clearing. If someone calls my name in there, I won't answer. | Come: non rispondere alle voci che chiamano |
| `hollow_tree_gifts` | A hollow tree near its den. Old feathers, arrowheads, a roll of tobacco. People paid their way here. So will I. | Come: l'offerta di tabacco chiude la caccia |

Tutti e tre sono anche appunti delle vie observe, quindi non servono appunti di servizio.

### Pagina parziale (1 riga scritta su 3)

Wren ha seguito le orme (`backward_feet`), ha sentito i cacciatori parlare delle voci (`voices` udita), non sa ancora del tabacco (`offering` mancante).

```text
Curupira
[living ink] As found: Leads astray.

Small and red-haired, with feet turned backwards. Its tracks point the wrong way.

[grafite, corsivo] Heard, not yet written: It whistles like a forest bird and speaks in borrowed voices, to draw hunters off the path.

[grafite] . . . . . . . . . . . .  (What it fears or respects)
```

Progresso: `lines_of(&"curupira") = [&"backward_feet"]`, `heard_of(&"curupira") = [&"voices"]`.

---

## 5. Squonk

| Campo | Valore |
| --- | --- |
| `creature_id` | `squonk` |
| `display_name` | `Squonk` |
| `warden` | `false` |
| `as_found` | (vuoto: la pagina mostra `Only the name.`) |
| Prova | Trial, Squonk Glen (C05a-C05b, scena 5.3), secondaria S-BO1 |

Lo script dice: "The squonk never enters the book. Its page is complete with one line." La riga si scrive solo con la scelta di dialogo "Write: …" (`by_choice`). Se Wren sceglie "Write nothing", la pagina resta col solo nome, ed è anche quello un finale giusto.

### Pagina completa (stato `STUDIED`, l'unica riga scritta)

```text
Squonk
[grafite, corsivo] Only the name.

Cannot be caught. Dissolves into tears.
```

Riga da `page_squonk.tres`, senza modifiche. Il racconto c'è nei dati (`TaleVersion` `whole`) ma appare solo da `CATALOGUED`, che per lo squonk non arriva mai: resta per un'eventuale vista del curatore. Testo: "A small shy animal of the cold fir woods, always unhappy. Its skin fits badly and hangs loose, covered in warts. It goes out only at dusk so as not to be seen, and leaves a trail of tears. A hunter followed the trail, shut it in a sack and set off home. The sack grew light. Inside were only tears and bubbles."

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `tears` | SEEN | HABIT | Cannot be caught. Dissolves into tears. | OBSERVE `empty_sack` (5.3, il sacco con solo acqua e bolle) · LISTEN `squonk_hunter` (il cacciatore, `c5_squonk`) | `outline:tear_trail` |

`by_choice = true`: le due vie aprono la scelta, non scrivono la riga.

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `tears` | (seen) | `. . . . . . . . . . . .  (What it does)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `tears_on_moss` | A line of tears on the moss in Squonk Glen, still wet at dusk. I'll follow it quietly, from the side. | Dove e quando: la scia, al crepuscolo |
| `eyes_down` | The hunter says it cried the whole way. It hates being looked at. If I find it, I'll keep my eyes down. | Come: avvicinarsi senza fissarlo |

Due appunti sciolti (`notes` nel JSON), dati dalla scena 5.3. Appunto di servizio: `empty_sack` "The hunter's sack. Only water and a few bubbles inside."

### Pagina parziale (0 righe su 1)

È la pagina dopo "Write nothing" (`Story.squonk_left_blank = true`), o prima della scena. Stato `SIGHTED`.

```text
Squonk
[grafite, corsivo] Only the name.

[grafite] . . . . . . . . . . . .  (What it does)
```

Progresso: `lines_of(&"squonk") = []`, `heard_of(&"squonk") = []`.

---

## 6. Basajaun

| Campo | Valore |
| --- | --- |
| `creature_id` | `basajaun` |
| `display_name` | `Basajaun` |
| `warden` | `false` |
| `as_found` | `Watches.` |
| Prova | Trial, rifugio del basajaun e pascoli alti (C11b, ramo facoltativo a est) |

### Pagina completa (stato `CATALOGUED`)

```text
Basajaun
[living ink] As found: Watches.

When he is near, the sheep shake their bells.

He cries out before the storm and the wolf, to warn the herders.

[corsivo] Once only the basajaun knew how to sow wheat and work iron. A man tricked them and carried the secrets away.

Very tall and very strong, covered in hair that falls nearly to his feet.

The lord of the wood: a giant covered in long hair, who lives in the mountain
forests and caves and moves unseen. He watches over the flocks, and cries out
to warn the herders before a storm or a wolf, and the sheep shake their bells
when he is near. Once only the basajaunak knew how to sow wheat and work iron.
A clever man went to their cave, tricked them, and ran off with the seeds and
the secrets of the crafts. Since then people know how to work the land.
```

Righe 1-3 e racconto da `page_basajaun.tres`, senza modifiche. La riga 4 (`hair`) è la riga d'aspetto della scheda, copiata identica e messa in fondo per non cambiare l'ordine dei dati. As found dalla scheda (vedi sezione 12).

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `bells` | SEEN | HABIT | When he is near, the sheep shake their bells. | OBSERVE `bells_without_wind` (pascoli alti, il gregge suona senza vento) · LISTEN `cd_shepherd` (il pastore dei pascoli alti) | `sense:bell_direction` |
| 2 | `storm_cry` | SEEN | HABIT | He cries out before the storm and the wolf, to warn the herders. | OBSERVE `cry_before_rain` (sul pendio, il grido e mezzo minuto dopo la pioggia) · LISTEN `cd_shepherd` | `sense:storm_warning_30s`, `map_hint:shelters` |
| 3 | `crafts` | HEARD | TALE | Once only the basajaun knew how to sow wheat and work iron. A man tricked them and carried the secrets away. | LISTEN `cd_shepherd_tale` (il pastore, la sera) · OBSERVE `cave_tools` (in fondo alla grotta, attrezzi antichissimi e semi) | `prompt:trial:ask_not_take` |
| 4 | `hair` | SEEN | APPEARANCE | Very tall and very strong, covered in hair that falls nearly to his feet. | OBSERVE `basajaun_at_dusk` (tra i tronchi, di sera) · DEDUCE `hair_on_branches` + `trunks_bent_3m` | — |

Riga 4, vie e appunti `basajaun_at_dusk`, `hair_on_branches`, `trunks_bent_3m`: proposta dalla scheda, da aggiungere ai dati se accettata.

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `bells` | (seen) | `. . . . . . . . . . . .  (What it does)` |
| `storm_cry` | (seen) | `. . . . . . . . . . . .  (What it does)` |
| `crafts` | `Heard, not yet written: Once only the basajaun knew how to sow wheat and work iron. A man tricked them and carried the secrets away.` | `. . . . . . . . . . . .  (Its tale)` |
| `hair` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `bells_without_wind` | On the high pastures the whole flock rang at once. No wind. Something big is close, and the sheep aren't afraid. | Dove: i pascoli alti; seguire i campanacci |
| `hair_on_branches` | Long brown hair caught on branches, higher than my head. He passes here at dusk. I'll wait and not follow too close. | Come: seguirlo senza farsi vedere |
| `cave_tools` | At the back of the cave: very old tools and a sack of seed. I could take them. I'll ask instead. | Come: la prova, chiedere e non prendere |

Appunti di servizio: `cry_before_rain` "A huge cry on the slope. Half a minute later, rain." · `basajaun_at_dusk` "Something tall and hairy between the trunks at dusk. Then nothing." · `trunks_bent_3m` "Young trunks bent at three metres, as if something leaned on them."

### Pagina parziale (2 righe scritte su 4)

Wren ha sentito i campanacci (`bells`) e il grido prima della pioggia (`storm_cry`), ha sentito il racconto del pastore senza scriverlo (`crafts` udita), non l'ha ancora visto (`hair` mancante).

```text
Basajaun
[living ink] As found: Watches.

When he is near, the sheep shake their bells.

He cries out before the storm and the wolf, to warn the herders.

[grafite, corsivo] Heard, not yet written: Once only the basajaun knew how to sow wheat and work iron. A man tricked them and carried the secrets away.

[grafite] . . . . . . . . . . . .  (What it looks like)
```

Progresso: `lines_of(&"basajaun") = [&"bells", &"storm_cry"]`, `heard_of(&"basajaun") = [&"crafts"]`.

---

## 7. Mapinguari

| Campo | Valore |
| --- | --- |
| `creature_id` | `mapinguari` |
| `display_name` | `Mapinguari` |
| `warden` | `false` |
| `as_found` | `Devours.` |
| Prova | Hunt, bosco umido lungo il Cedar Run (F01, riservato), nel giorno di festa |

### Pagina completa (stato `CATALOGUED`)

```text
Mapinguari
[living ink] As found: Devours.

An ape-faced giant with long dense fur, one eye, and a mouth from nose to belly.

He walks upright on donkey hooves turned backward.

[corsivo] Bullets bounce off his fur. His navel is his only weakness.

[corsivo] He bends palm trees to eat their fruit.

A huge hairy creature of the forest, feared as an eater of men. Its roars carry
through the trees. The hunters say that whoever goes into the forest on a feast
day may not come back. Some wise people think it comes down from a very old
beast, now gone.
```

Righe da `incontri-comuni.json` (identiche alla scheda). Racconto da `pagine-bestiario-stillmere-cedar-deep.md`, senza modifiche. Nessuna pagina `.tres` esiste ancora.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `one_eye` | SEEN | APPEARANCE | An ape-faced giant with long dense fur, one eye, and a mouth from nose to belly. | OBSERVE `mapinguari_far` (da lontano, nel giorno di festa) · FIGHT `part_broken:belly_mouth` (rompergli la bocca ventrale) | `highlight_part:belly_mouth` |
| 2 | `backward_hooves` | SEEN | APPEARANCE | He walks upright on donkey hooves turned backward. | DEDUCE `backward_prints` + `barrel_sized_prints` · OBSERVE `hoof_prints_mud` (le orme nel fango) | `sense:true_heading` |
| 3 | `navel` | HEARD | FEAR_RESPECT | Bullets bounce off his fur. His navel is his only weakness. | LISTEN `cd_hunters` (il cacciatore al campo) · FIGHT `navel_struck` (colpire l'ombelico) | `highlight_part:navel`, `prompt:tale_action:navel_strike` |
| 4 | `bends_palms` | HEARD | HABIT | He bends palm trees to eat their fruit. | OBSERVE `bent_palms` (palme piegate lungo il fiume) · DEDUCE `fallen_fruit` + `strong_smell` | `map_hint:bent_palms` |

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `one_eye` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `backward_hooves` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `navel` | `Heard, not yet written: Bullets bounce off his fur. His navel is his only weakness.` | `. . . . . . . . . . . .  (What it fears or respects)` |
| `bends_palms` | `Heard, not yet written: He bends palm trees to eat their fruit.` | `. . . . . . . . . . . .  (What it does)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `strong_smell` | A strong smell by the river, and the ferns ahead are bent. I'll stop here and let it come out first. | Pericolo: il salto dall'agguato (fronde piegate e odore, 1,5 s) |
| `backward_prints` | Hoof prints along Cedar Run, pointing back the way I came. I won't trust which way it seems to go. | Come: gli zoccoli rovesciati ingannano sulla direzione |
| `roar_opening` | When it roars, it stands tall. The fur doesn't cover its navel. That's where I'll aim. | Come: l'azione del racconto, colpo all'ombelico durante l'urlo |

`roar_opening` è un appunto sciolto, dato dopo il primo urlo. Appunti di servizio: `mapinguari_far` "Far off, on the feast day: something huge, with one eye." · `hoof_prints_mud` "Hoof prints in the mud, deep and wide." · `barrel_sized_prints` "Prints as wide as the bottom of a barrel." · `fallen_fruit` "Fallen fruit under the palms." · `bent_palms` "Palms by the river, bent low to the ground."

### Pagina parziale (2 righe scritte su 4)

Wren l'ha visto da lontano (`one_eye`) e ha letto le orme (`backward_hooves`), ha sentito il cacciatore senza scrivere (`navel` udita), non ha trovato le palme (`bends_palms` mancante).

```text
Mapinguari
[living ink] As found: Devours.

An ape-faced giant with long dense fur, one eye, and a mouth from nose to belly.

He walks upright on donkey hooves turned backward.

[grafite, corsivo] Heard, not yet written: Bullets bounce off his fur. His navel is his only weakness.

[grafite] . . . . . . . . . . . .  (What it does)
```

Progresso: `lines_of(&"mapinguari") = [&"one_eye", &"backward_hooves"]`, `heard_of(&"mapinguari") = [&"navel"]`.

---

## 8. Volpe a nove code

| Campo | Valore |
| --- | --- |
| `creature_id` | `nine_tailed_fox` |
| `display_name` | `Nine-tailed fox` |
| `warden` | `false` |
| `as_found` | `Deceives.` |
| Prova | Pact (lotta possibile), altare della volpe (C11a) e corte in rovina (F02), secondaria S-BO3 |

### Pagina completa (stato `CATALOGUED`)

```text
Nine-tailed fox
[living ink] As found: Deceives.

A fox with nine bushy tails, white for the old and gold for the new.

She often takes the shape of a beautiful woman.

[corsivo] Her power lives in a small pearl.

[corsivo] She tests men with tricks, and some she ruins.

A very old fox spirit, wise and hard to understand. Each tail marks centuries
of life. One took the shape of a woman and entered the court of a king. He was
held by her beauty and forgot his kingdom, and it fell into ruin. Other tales
tell of foxes who long to become human. Often the dream ends with one mistake.
```

Righe da `incontri-comuni.json` (identiche alla scheda). Racconto e nome inglese da `pagine-bestiario-stillmere-cedar-deep.md` (`nomi.md` non ha ancora il nome della volpe).

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `nine_tails` | SEEN | APPEARANCE | A fox with nine bushy tails, white for the old and gold for the new. | OBSERVE `fox_tails_from_behind` (vederla di spalle mentre scuote le code) · DEDUCE `white_hairs_on_path` + `gold_hairs_on_branch` | `highlight_part:tails` |
| 2 | `woman_shape` | SEEN | HABIT | She often takes the shape of a beautiful woman. | OBSERVE `tail_under_cloak` (la dama con l'ombra di una coda sotto il mantello) · FIGHT `scared_shape` (spaventarla e vedere la coda) | `outline:true_form`, `prompt:trial:name_the_fox` |
| 3 | `pearl` | HEARD | FEAR_RESPECT | Her power lives in a small pearl. | LISTEN `storyteller` (il cantastorie al rifugio) · FIGHT `part_broken:pearl` (la perla rotta nella lotta) | `highlight_part:pearl` |
| 4 | `tests_men` | HEARD | TALE | She tests men with tricks, and some she ruins. | LISTEN `fallen_court_tale` (la storia della corte caduta) · DEDUCE `king_without_realm` + `woman_without_name` | `prompt:tale_action:show_the_flaw` |

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `nine_tails` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `woman_shape` | (seen) | `. . . . . . . . . . . .  (What it does)` |
| `pearl` | `Heard, not yet written: Her power lives in a small pearl.` | `. . . . . . . . . . . .  (What it fears or respects)` |
| `tests_men` | `Heard, not yet written: She tests men with tricks, and some she ruins.` | `. . . . . . . . . . . .  (Its tale)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `white_hairs_on_path` | White hairs on the path to the ruined court, and gold ones on a branch above. Not from one animal. Or from one very old one. | Dove: la pista verso ovest e la corte |
| `woman_without_name` | Nobody at the court knows the lady's name. I'll watch her shadow, not her face. | Come: riconoscere la volpe dalla coda che non sparisce |
| `king_without_realm` | An old king with no kingdom begs at the court gate. He trusted her. I'll answer her slowly, and honestly. | Come: l'indovinello e il servizio onesto |

Appunti di servizio: `fox_tails_from_behind` "From behind, I counted nine tails." · `gold_hairs_on_branch` "Gold hairs on a branch, above my head." · `tail_under_cloak` "The lady's cloak. Under it, the shadow of a tail."

### Pagina parziale (2 righe scritte su 4)

Wren l'ha vista di spalle (`nine_tails`) e ha notato l'ombra della coda (`woman_shape`), ha sentito il cantastorie senza scrivere (`pearl` udita), non conosce la storia della corte (`tests_men` mancante).

```text
Nine-tailed fox
[living ink] As found: Deceives.

A fox with nine bushy tails, white for the old and gold for the new.

She often takes the shape of a beautiful woman.

[grafite, corsivo] Heard, not yet written: Her power lives in a small pearl.

[grafite] . . . . . . . . . . . .  (Its tale)
```

Progresso: `lines_of(&"nine_tailed_fox") = [&"nine_tails", &"woman_shape"]`, `heard_of(&"nine_tailed_fox") = [&"pearl"]`.

---

## 9. Sasabonsam

| Campo | Valore |
| --- | --- |
| `creature_id` | `sasabonsam` |
| `display_name` | `Sasabonsam` |
| `warden` | `false` |
| `as_found` | `Strikes from above.` |
| Prova | Hunt, Watch Ridge (C07e, scena 5.5) |

### Pagina completa (stato `CATALOGUED`)

```text
Sasabonsam
[living ink] As found: Strikes from above.

Tall, thin and hairy, with very long legs and hooked feet.

He sits on high branches and lets his legs hang down.

[corsivo] He snatches hunters passing below.

[corsivo] He prefers a hunter who walks alone.

It waits without moving on the highest branches of the deep forest. When a man
passes below, two hairy legs come down and seize him with their hooks, and he
is lifted into the leaves and not seen again. Some say it has iron teeth and
red eyes. So whoever enters the deep forest looks up, and nobody walks the
thickest paths alone.
```

As found e righe dalla scheda, copiati identici. Racconto dalla sezione Bestiary pages dello script dell'atto II, senza modifiche. Lo stato "redatto" dello script (barre nere, "Takes those who stand in the way.") non c'è: dipende dalla Cancelleria, che il testo di gioco non cita e il cui ruolo è in revisione. Nessun dato e nessuna pagina `.tres` esistono ancora.

### Righe

| # | `id` | `kind` | `category` | `text` | Vie (`routes`) | `reveals` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `seen` | SEEN | APPEARANCE | Tall, thin and hairy, with very long legs and hooked feet. | OBSERVE `canopy_look` (guardare le chiome da un punto aperto di Watch Ridge) · FIGHT `part_broken:hook_foot` (rompere un piede a uncino) | `highlight_part:hook_feet` |
| 2 | `high_branches` | SEEN | PLACE | He sits on high branches and lets his legs hang down. | DEDUCE `broken_branches` + `empty_path_below` · OBSERVE `legs_swaying` (le gambe che dondolano tra le fronde) | `outline:hanging_legs` |
| 3 | `snatches` | HEARD | HABIT | He snatches hunters passing below. | LISTEN `young_cutter` (C07c, `c5_sasabonsam_warning`: il compagno sparito) · FIGHT `grab_dodged` (schivare la presa e leggere il tell) | `sense:grab_warning` |
| 4 | `alone` | HEARD | FEAR_RESPECT | He prefers a hunter who walks alone. | LISTEN `never_alone_warning` (l'avvertimento "mai da soli"; la scheda dice alla locanda, nel livello Refuge o Timber Yard, da decidere) · DEDUCE `deserted_paths` + `missing_hunters` | — |

Ids di righe, vie, eventi e `reveals` sono proposte di questo documento: il sasabonsam non ha ancora dati (`incontri-comuni.md` §1 lo rimanda).

| `id` | Udita, non scritta | Non scoperta |
| --- | --- | --- |
| `seen` | (seen) | `. . . . . . . . . . . .  (What it looks like)` |
| `high_branches` | (seen) | `. . . . . . . . . . . .  (Where it lives)` |
| `snatches` | `Heard, not yet written: He snatches hunters passing below.` | `. . . . . . . . . . . .  (What it does)` |
| `alone` | `Heard, not yet written: He prefers a hunter who walks alone.` | `. . . . . . . . . . . .  (What it fears or respects)` |

### Taccuino di Wren

| `NoteData.id` | `text` | Cosa suggerisce |
| --- | --- | --- |
| `broken_branches` | Broken branches high over the Watchman's Path, and nothing on the ground below. I'll walk it looking up. | Dove: le chiome sopra il sentiero; guardare in alto |
| `missing_hunters` | Men went up the ridge alone and never came down. I won't stand still under the tall cedars. | Pericolo: la presa dall'alto su chi sta fermo sotto |
| `still_on_branch` | It doesn't move until it strikes. If I find the branch it sits on, I could break it. | Come: l'azione del racconto, spezzare il ramo |

`still_on_branch` è un appunto sciolto, dato dopo la prima presa schivata. Appunti di servizio: `canopy_look` "From the open ridge, something long and thin in the cedar tops." · `legs_swaying` "Two long legs swaying among the leaves. There is no wind." · `empty_path_below` "Nobody stops on the path under the tallest cedar." · `deserted_paths` "The hunting paths up here are empty."

### Pagina parziale (2 righe scritte su 4)

Wren l'ha visto dalla cresta (`seen`) e ha visto le gambe tra le fronde (`high_branches`), ha sentito il giovane boscaiolo senza scrivere (`snatches` udita), non ha collegato i sentieri deserti (`alone` mancante).

```text
Sasabonsam
[living ink] As found: Strikes from above.

Tall, thin and hairy, with very long legs and hooked feet.

He sits on high branches and lets his legs hang down.

[grafite, corsivo] Heard, not yet written: He snatches hunters passing below.

[grafite] . . . . . . . . . . . .  (What it fears or respects)
```

Progresso: `lines_of(&"sasabonsam") = [&"seen", &"high_branches"]`, `heard_of(&"sasabonsam") = [&"snatches"]`.

---

## 10. Il taccuino come appare (`BestiaryPageText.notebook_bbcode`)

Con gli appunti di Wren di ogni creatura nel taccuino:

```text
Notebook

Ḫumbaba
- A giant is carved on the boundary stones, hands open over the trees. Guarding, not grabbing. I'll keep to the path and keep my hands off the cedars.
- Eleven fresh stumps at the Great Cedars, a wooden cross by each. I'm not carrying an axe up there.
- The mushroom pickers walk the edge paths every day. No crosses there. Walking doesn't wake him.

Leshy
- A stump in the Lower Forest with old crumbs and grains of salt on it. Someone asked first. I'll bring bread and salt.
- Third time past the same axe mark. I'm not lost. I'm being led round.
- Flattened grass in full sun, and no shadow over it. I'll watch the ground, not the trees.

Curupira
- Small tracks in the mud, heading for the hunters' camp. But the dew is broken the other way. I'll follow the heels.
- A bird whistled from two places at once above the clearing. If someone calls my name in there, I won't answer.
- A hollow tree near its den. Old feathers, arrowheads, a roll of tobacco. People paid their way here. So will I.

Squonk
- A line of tears on the moss in Squonk Glen, still wet at dusk. I'll follow it quietly, from the side.
- The hunter says it cried the whole way. It hates being looked at. If I find it, I'll keep my eyes down.

Basajaun
- On the high pastures the whole flock rang at once. No wind. Something big is close, and the sheep aren't afraid.
- Long brown hair caught on branches, higher than my head. He passes here at dusk. I'll wait and not follow too close.
- At the back of the cave: very old tools and a sack of seed. I could take them. I'll ask instead.

Mapinguari
- A strong smell by the river, and the ferns ahead are bent. I'll stop here and let it come out first.
- Hoof prints along Cedar Run, pointing back the way I came. I won't trust which way it seems to go.
- When it roars, it stands tall. The fur doesn't cover its navel. That's where I'll aim.

Nine-tailed fox
- White hairs on the path to the ruined court, and gold ones on a branch above. Not from one animal. Or from one very old one.
- Nobody at the court knows the lady's name. I'll watch her shadow, not her face.
- An old king with no kingdom begs at the court gate. He trusted her. I'll answer her slowly, and honestly.

Sasabonsam
- Broken branches high over the Watchman's Path, and nothing on the ground below. I'll walk it looking up.
- Men went up the ridge alone and never came down. I won't stand still under the tall cedars.
- It doesn't move until it strikes. If I find the branch it sits on, I could break it.
```

Il codice elenca gli appunti nell'ordine di `BestiaryPage.notes`, raggruppati per pagina, e salta le pagine senza appunti posseduti. Oggi mostra anche gli appunti di servizio: il campo `hint` proposto in `stillmere.md` §7 li separerebbe.

---

## 11. Campi proposti per il codice

Valgono tutte le proposte di `stillmere.md` §7 (`NoteData.place`, `NoteData.hint`, `NoteData.creature_id`, `BestiaryPage.land`, `BestiaryPage.portrait`, il generatore che legge `notes[].text`). Qui sotto solo ciò che è **nuovo rispetto a `stillmere.md`**.

| Dove | Proposta | Perché |
| --- | --- | --- |
| JSON degli incontri | `warden: true` sull'incontro | Oggi il generatore decide con l'insieme fisso `WARDENS` nel codice. Con la chiave nel JSON il dato sta con la pagina |
| JSON degli incontri | `land: "cedar_deep"` usato davvero nei dati d'esempio | `stillmere.md` propone `BestiaryPage.land` ma non lo mette nel JSON; `incontri-comuni.json` ha già la chiave `land` |
| JSON degli incontri | `by_choice: true` sulla riga | Il campo esiste già in `PageLineData` e il generatore lo legge; `stillmere.md` non lo usava |
| `partial_examples` | `state` (nome dello stato di `Bestiary.State`) e `pending_links` | Per provare la pagina Warden (`Links waiting: n of 3`) e la pagina `SIGHTED` dello squonk. `pending_links` ha la forma di `Bestiary.save_state()` |
| `tools/scripts/gen_bestiary_pages.py` | `SETS` con `incontri-comuni.json`; `NAMES` e `TEXTS` per `mapinguari`, `nine_tailed_fox`, `sasabonsam` | Oggi le pagine di mapinguari e volpe non si generano, e il sasabonsam non ha dati |
| `BestiaryPageText` | nessuna | `Only the name.` e `Links waiting` ci sono già |

Nuovi id usati qui, da aggiungere dove UI e incontri li leggono, se accettati:
- `reveals`: `highlight_part:hook_feet`, `outline:hanging_legs`, `sense:grab_warning`.
- Eventi FIGHT: `part_broken:hook_foot`, `grab_dodged`.
- Fonti LISTEN: `circling_hunter`, `young_cutter`, `never_alone_warning`.
- Righe: `leshy.circles`, `basajaun.hair`, le quattro del sasabonsam.
- Appunti: tutti quelli con testo inglese di questo file. Quelli che esistono già nei dati (`keeper_stones`, `stumps_at_great_cedars`, `edge_paths_unharmed`, `no_shadow_mark`, `moss_on_bark`, `backward_prints`, `white_hairs_on_path`, ecc.) cambiano solo il testo, dall'italiano all'inglese.

---

## 12. Differenze con i dati esistenti

| Creatura | Cosa | Nei dati esistenti | In questo file | Perché |
| --- | --- | --- | --- | --- |
| Basajaun | As found | `Howls in the hills.` (`incontri-cedar-deep.json`, `page_basajaun.tres`, `incontri-cedar-deep.md` §5) | `Watches.` (scheda e `pagine-bestiario-stillmere-cedar-deep.md`) | Il bestiario è la sorgente per la creatura (COORDINATION §3). Da registrare in DECISIONS.md se resta il conflitto |
| Squonk | As found | Vuoto in script, JSON e `.tres`; `Unseen.` nella scheda e in `pagine-bestiario` | Vuoto (`Only the name.`) | Lo script fa dire a Wren "The page has the name and nothing else": è il ruolo nella storia |
| Ḫumbaba | As found | `Terrible.` nella tabella di `pagine-bestiario` | `Terrible. Kills those who enter the forest.` | C-13. DECISIONS dice che `pagine-bestiario` è allineato, ma la sua tabella mostra ancora `Terrible.` |
| Curupira | As found | `Leads astray. Punishes.` in `pagine-bestiario` | `Leads astray.` | C-13 |
| Ḫumbaba | Righe | Scheda: 5 righe diverse ("A mountain-man with a face like coiled gut…", "Seven splendors…", "The gods set him here…", "He lives with seven sons.", "Whoever fells a cedar draws his wrath.") | Le 4 righe di dati, `.tres` e script | Le righe sono legate ai dialoghi (`Story.add_note`) e al bilancio del boss. "The gods" contrasta con la regola sulle divinità; "splendors" ha la grafia americana |
| Ḫumbaba | Warden | `warden = true` nel `.tres` | `true` | Uguale. In `stillmere.md` tutte le pagine erano `false` |
| Leshy | Righe | 3 nei dati; la scheda ne ha 4 | 3 dei dati + `circles` dalla scheda | La scheda ha un fatto che i dati non hanno (il giro in tondo). Le due righe d'aspetto della scheda sono già unite in `no_shadow` |
| Leshy | Grafia | "travellers" nel racconto | "travelers" nella riga `circles` | Copiata identica dalla scheda; da uniformare |
| Squonk | Righe | 1 nei dati e nello script; la scheda ne ha 4 | 1 | Lo script: "Its page is complete with one line." |
| Curupira | Righe | 3 nei dati; la scheda ne ha 4 ("Small, bald or shaggy… blue or green teeth", "Give him tobacco and spirits…") | 3 dei dati | Aspetto e piedi sono già uniti; i dati dicono solo tabacco, senza liquore |
| Basajaun | Righe | 3 nei dati; la scheda ne ha 4 | 3 dei dati + `hair` dalla scheda | Manca una riga d'aspetto. La scheda dice "grow grain and craft", i dati "sow wheat and work iron": tenuti i dati |
| Mapinguari, volpe | Righe | `incontri-comuni.json` | Uguali | Nessuna differenza con la scheda |
| Sasabonsam | Righe | Nessun dato. Lo script ha uno stato redatto ("Takes those who stand in the way.") e un testo dopo la redazione | Le 4 righe della scheda | Lo stato redatto dipende dalla Cancelleria |
| Ḫumbaba, leshy, squonk, curupira, basajaun | Racconto | `.tres` e `TEXTS` (per Ḫumbaba, leshy e squonk uguali allo script) | Uguali | `pagine-bestiario` ha altre versioni: Ḫumbaba "the terror of the people" senza la citazione; curupira "tobacco and strong drink"; basajaun con "basandere" e senza "basajaunak" |
| Mapinguari, volpe | Racconto | Solo in `pagine-bestiario` | Da `pagine-bestiario`, uguale | Non ci sono altre versioni |
| Sasabonsam | Racconto | Script e `pagine-bestiario`, diversi | Dallo script | Stessa fonte delle altre pagine già nel codice. `pagine-bestiario` non ha "iron teeth and red eyes" |
| Tutte | Testo degli appunti | Nota `where` in italiano (`.tres`) | Inglese, voce di Wren | Come in `stillmere.md` |
| Tutte | `curator_note` | I `.tres` hanno note sul mito reale che nominano popoli e paesi | Vuota | Regola del testo per il giocatore; va scritta a parte, se la regola lo permette sul retro della pagina |
| Volpe | Nome inglese | Assente in `nomi.md` | `Nine-tailed fox` (da `pagine-bestiario`) | Da confermare in `nomi.md` |

Da segnalare anche, senza cambiare niente: "Bullets bounce off his fur." (mapinguari) parla di proiettili, e "tobacco and drink" (racconto del curupira) è già segnalato in `pagine-bestiario` per l'età del pubblico. "basajaunak" nel racconto del basajaun è una parola di una lingua reale, ma non nomina un popolo.

Chi possiede i dati degli incontri decide quale versione vale; questo file non cambia nulla in `src/` né nei JSON.

---

## 13. Dati pronti da copiare

Formato del file degli incontri letto da `tools/scripts/gen_bestiary_pages.py` (`encounters[]` con `id`, `page_as_found`, `lines`, `notes`). Le chiavi `display_name`, `warden`, `land`, `tales`, `notes[].text` e `notes[].hint` sono **proposte** (sezione 11 e `stillmere.md` §7): il generatore di oggi le ignora. Per le vie observe, `where` resta la nota interna in italiano; il testo per il giocatore dell'appunto con lo stesso id sta in `notes`.

```json
{
  "version": 1,
  "source": "design/bestiary/pagine-esempio/cedar-deep.md",
  "encounters": [
    {
      "id": "humbaba",
      "display_name": "Ḫumbaba",
      "warden": true,
      "land": "cedar_deep",
      "page_as_found": "Terrible. Kills those who enter the forest.",
      "lines": [
        {
          "id": "set_to_guard", "category": "fear_respect", "kind": "heard",
          "text": "Set there to keep the trees and to frighten people. He watches without rest.",
          "routes": [
            {"type": "listen", "source": "old_cutters", "where": "5.4, la capanna dei vecchi boscaioli (c5_old_cutters)"},
            {"type": "observe", "clue": "keeper_stones", "where": "le pietre di confine all'inizio dei grandi cedri: un gigante scolpito con le mani aperte sopra gli alberi"}
          ],
          "reveals": ["map_hint:cedar_ring", "prompt:tale_action:step_out_of_ring", "dialogue:c5_humbaba_margin"]
        },
        {
          "id": "felling_calls_him", "category": "habit", "kind": "heard",
          "text": "It is felling a great cedar that calls him. Not walking. Cutting.",
          "routes": [
            {"type": "listen", "source": "old_cutters", "where": "5.4, il secondo boscaiolo (c5_old_cutters)"},
            {"type": "deduce", "notes": ["stumps_at_great_cedars", "edge_paths_unharmed"], "where": "appunti: undici ceppi con le croci ai grandi cedri + nessuna croce sui sentieri del margine"}
          ],
          "reveals": ["map_hint:felling_sites", "prompt:tale_action:read_aloud"]
        },
        {
          "id": "seven_splendours", "category": "appearance", "kind": "seen",
          "text": "Seven splendours wrap him like armour. He lives with his seven sons.",
          "routes": [
            {"type": "listen", "source": "old_cutters", "where": "5.4, il vecchio boscaiolo"},
            {"type": "observe", "clue": "seven_fires_far", "where": "nell'avvicinamento a 5.6, i sette fuochi visti da lontano tra i tronchi"},
            {"type": "fight", "event": "splendour_out", "phase": 1, "detail": "il primo fuoco spento nella via della forza"}
          ],
          "reveals": ["highlight_part:splendours", "hud:fires_left"]
        },
        {
          "id": "king_and_companion", "category": "tale", "kind": "heard",
          "text": "A king and his companion came for fame and timber. They killed him and his sons. The companion was doomed to die for it.",
          "routes": [
            {"type": "listen", "source": "old_cutters_ending", "where": "5.4, la domanda 'How does the tale end?'"},
            {"type": "observe", "clue": "worn_relief", "where": "un bassorilievo consumato vicino all'inkwell sotto le radici: due uomini e un gigante, uno lo colpisce al collo"}
          ],
          "reveals": ["highlight_part:neck", "prompt:tale_action:neck_strike"]
        }
      ],
      "notes": [
        {"id": "keeper_stones", "hint": true, "text": "A giant is carved on the boundary stones, hands open over the trees. Guarding, not grabbing. I'll keep to the path and keep my hands off the cedars.", "where": "pietre di confine all'inizio dei grandi cedri"},
        {"id": "stumps_at_great_cedars", "hint": true, "text": "Eleven fresh stumps at the Great Cedars, a wooden cross by each. I'm not carrying an axe up there.", "where": "undici ceppi freschi ai grandi cedri, ognuno vicino a una croce di legno"},
        {"id": "edge_paths_unharmed", "hint": true, "text": "The mushroom pickers walk the edge paths every day. No crosses there. Walking doesn't wake him.", "where": "i sentieri del margine, battuti da chi raccoglie funghi: nessuna croce"},
        {"id": "seven_fires_far", "hint": false, "text": "Seven fires between the trunks, far off. They don't flicker.", "where": "C08b, vista dal Hunter's Hollow"},
        {"id": "worn_relief", "hint": false, "text": "A worn carving under the roots. Two men and a giant. One strikes at its neck.", "where": "C09b, vicino all'inkwell sotto le radici"}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "The keeper of the great cedar forest, a man of the mountain with a strange and dreadful face. “His voice is the flood, his word is fire, his breath is death.” He was set there to guard the trees and to frighten people, and he watches without rest. Seven splendours wrap him like armour, and he lives with his seven sons. A king and his companion entered the forest for fame and for the wood. They overcame him: the king struck his neck, the companion finished him, and they killed the sons. Those who had set the keeper there were angry, and the companion was doomed to die."}
      ]
    },
    {
      "id": "leshy",
      "display_name": "Leshy",
      "land": "cedar_deep",
      "page_as_found": "Misleads.",
      "lines": [
        {
          "id": "no_shadow", "category": "appearance", "kind": "seen",
          "text": "Man-shaped, bearded with moss, his coat on backwards. He casts no shadow.",
          "routes": [
            {"type": "observe", "clue": "shadowless_man", "where": "5.2: un uomo tra i tronchi al margine del giro, visto dalla radura dove cade la luce; non si avvicina mai oltre i 20 m"},
            {"type": "deduce", "notes": ["no_shadow_mark", "moss_on_bark"], "where": "appunti: erba schiacciata in pieno sole senza ombra + muschio strappato a altezza d'uomo"}
          ],
          "reveals": ["highlight_part:coat", "outline:leshy_in_trunks"]
        },
        {
          "id": "offering", "category": "fear_respect", "kind": "heard",
          "text": "Protects hunters and herders who leave him an offering.",
          "routes": [
            {"type": "listen", "source": "woodcutter_wife", "where": "5.2, la moglie del boscaiolo (c5_leshy_wife)"},
            {"type": "observe", "clue": "old_offering_stump", "where": "primo indizio del giro (90 s): un ceppo con briciole vecchie e cristalli di sale"}
          ],
          "reveals": ["prompt:tale_action:bread_and_salt", "map_hint:offering_stump"]
        },
        {
          "id": "inside_out", "category": "fear_respect", "kind": "heard",
          "text": "If he turns you round, wear your coat inside out and the path returns.",
          "routes": [
            {"type": "listen", "source": "woodcutter_wife", "where": "5.2, la moglie del boscaiolo (c5_leshy_wife)"},
            {"type": "observe", "clue": "coat_on_branch", "where": "terzo indizio del giro (270 s): una giacca appesa al rovescio su un ramo, proprio dove il sentiero si apre"}
          ],
          "reveals": ["prompt:tale_action:coat_inside_out"]
        },
        {
          "id": "circles", "category": "habit", "kind": "heard",
          "text": "He walks travelers in circles.",
          "routes": [
            {"type": "listen", "source": "circling_hunter", "where": "PROPOSTA: il cacciatore che girò tutto il giorno; nel livello uno dei tre boscaioli usciti dal giro"},
            {"type": "deduce", "notes": ["same_stump_thrice", "path_without_prints"], "where": "PROPOSTA: tre volte lo stesso segno d'ascia + sentiero morbido senza orme"}
          ],
          "reveals": []
        }
      ],
      "notes": [
        {"id": "old_offering_stump", "hint": true, "text": "A stump in the Lower Forest with old crumbs and grains of salt on it. Someone asked first. I'll bring bread and salt.", "where": "C04, primo indizio del giro"},
        {"id": "same_stump_thrice", "hint": true, "text": "Third time past the same axe mark. I'm not lost. I'm being led round.", "where": "C04, il segno d'ascia dell'anello"},
        {"id": "no_shadow_mark", "hint": true, "text": "Flattened grass in full sun, and no shadow over it. I'll watch the ground, not the trees.", "where": "secondo indizio del giro (180 s): erba schiacciata in pieno sole, e nessuna ombra sopra"},
        {"id": "shadowless_man", "hint": false, "text": "A man among the trunks. Moss for a beard. He never comes closer."},
        {"id": "coat_on_branch", "hint": false, "text": "A coat hangs inside out on a branch, right where the path opens."},
        {"id": "moss_on_bark", "hint": false, "text": "Moss torn from the bark at head height, like a rubbed beard.", "where": "quarto indizio del giro (360 s): muschio strappato dalla corteccia ad altezza d'uomo, come una barba strofinata"},
        {"id": "path_without_prints", "hint": false, "text": "The path is soft, and there are no footprints on it. Not even mine.", "where": "C04, un tratto dell'anello"}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "Lord of the forest, keeper of trees and wild animals. Man-shaped, pale or greenish, bearded with grass and moss, tall as the trees or small as a blade of grass. He wears his clothes the wrong way round and casts no shadow. He makes travellers walk in circles. In autumn he goes under the ground until spring. A hunter who left no offering walked in circles all day, until he remembered old advice, turned his clothes inside out, and saw the path again."}
      ]
    },
    {
      "id": "curupira",
      "display_name": "Curupira",
      "land": "cedar_deep",
      "page_as_found": "Leads astray.",
      "lines": [
        {
          "id": "backward_feet", "category": "appearance", "kind": "seen",
          "text": "Small and red-haired, with feet turned backwards. Its tracks point the wrong way.",
          "routes": [
            {"type": "observe", "clue": "backward_tracks", "where": "orme nel fango che sembrano andare verso il campo dei cacciatori, ma la rugiada è rotta nell'altro senso"},
            {"type": "fight", "event": "posture_broken", "detail": "la prima volta che barcolla, i piedi si vedono da vicino"}
          ],
          "reveals": ["outline:true_trail", "map_hint:curupira_hollow"]
        },
        {
          "id": "voices", "category": "habit", "kind": "heard",
          "text": "It whistles like a forest bird and speaks in borrowed voices, to draw hunters off the path.",
          "routes": [
            {"type": "listen", "source": "cd_hunters", "where": "campo dei cacciatori: 'Ho sentito mio fratello chiamare dal burrone. Mio fratello era a casa.'"},
            {"type": "observe", "clue": "double_whistle", "where": "un fischio che risponde da due punti insieme, sopra la radura"}
          ],
          "reveals": ["sense:false_voice_marker", "prompt:tale_action:answer_whistle"]
        },
        {
          "id": "offering", "category": "fear_respect", "kind": "heard",
          "text": "Leave it tobacco and it lets you hunt. Take too much and you never find the way home.",
          "routes": [
            {"type": "listen", "source": "cd_hunters", "where": "campo dei cacciatori, il più vecchio"},
            {"type": "observe", "clue": "hollow_tree_gifts", "where": "un tronco cavo con piume vecchie, punte di freccia e un rotolo di tabacco"}
          ],
          "reveals": ["prompt:tale_action:leave_tobacco", "map_hint:hollow_tree"]
        }
      ],
      "notes": [
        {"id": "backward_tracks", "hint": true, "text": "Small tracks in the mud, heading for the hunters' camp. But the dew is broken the other way. I'll follow the heels.", "where": "vicino al campo dei cacciatori"},
        {"id": "double_whistle", "hint": true, "text": "A bird whistled from two places at once above the clearing. If someone calls my name in there, I won't answer.", "where": "sopra la radura del curupira"},
        {"id": "hollow_tree_gifts", "hint": true, "text": "A hollow tree near its den. Old feathers, arrowheads, a roll of tobacco. People paid their way here. So will I.", "where": "C11c, vicino alla tana"}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "A guardian spirit of the great forest, small and wild-haired, with feet turned backwards so that its tracks lead the wrong way. It whistles like a forest bird and calls in human voices to draw hunters off the path. The old ones feared it and left feathers and arrows to calm it. Later hunters left tobacco and drink for its favour. Who hunts with respect comes home. Who takes too much is lost for good."}
      ]
    },
    {
      "id": "squonk",
      "display_name": "Squonk",
      "land": "cedar_deep",
      "page_as_found": "",
      "lines": [
        {
          "id": "tears", "category": "habit", "kind": "seen", "by_choice": true,
          "text": "Cannot be caught. Dissolves into tears.",
          "routes": [
            {"type": "observe", "clue": "empty_sack", "where": "5.3: il sacco del cacciatore, dentro solo acqua e qualche bolla"},
            {"type": "listen", "source": "squonk_hunter", "where": "5.3, il cacciatore (c5_squonk)"}
          ],
          "reveals": ["outline:tear_trail"]
        }
      ],
      "notes": [
        {"id": "tears_on_moss", "hint": true, "text": "A line of tears on the moss in Squonk Glen, still wet at dusk. I'll follow it quietly, from the side.", "where": "C05a Squonk Glen, al crepuscolo"},
        {"id": "eyes_down", "hint": true, "text": "The hunter says it cried the whole way. It hates being looked at. If I find it, I'll keep my eyes down.", "where": "C05a, dopo il cacciatore"},
        {"id": "empty_sack", "hint": false, "text": "The hunter's sack. Only water and a few bubbles inside."}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "A small shy animal of the cold fir woods, always unhappy. Its skin fits badly and hangs loose, covered in warts. It goes out only at dusk so as not to be seen, and leaves a trail of tears. A hunter followed the trail, shut it in a sack and set off home. The sack grew light. Inside were only tears and bubbles."}
      ]
    },
    {
      "id": "basajaun",
      "display_name": "Basajaun",
      "land": "cedar_deep",
      "page_as_found": "Watches.",
      "lines": [
        {
          "id": "bells", "category": "habit", "kind": "seen",
          "text": "When he is near, the sheep shake their bells.",
          "routes": [
            {"type": "observe", "clue": "bells_without_wind", "where": "pascoli alti: tutto il gregge suona insieme e non c'è vento"},
            {"type": "listen", "source": "cd_shepherd", "where": "il pastore dei pascoli alti"}
          ],
          "reveals": ["sense:bell_direction"]
        },
        {
          "id": "storm_cry", "category": "habit", "kind": "seen",
          "text": "He cries out before the storm and the wolf, to warn the herders.",
          "routes": [
            {"type": "observe", "clue": "cry_before_rain", "where": "sul pendio: un grido enorme, e mezzo minuto dopo la pioggia"},
            {"type": "listen", "source": "cd_shepherd", "where": "il pastore dei pascoli alti"}
          ],
          "reveals": ["sense:storm_warning_30s", "map_hint:shelters"]
        },
        {
          "id": "crafts", "category": "tale", "kind": "heard",
          "text": "Once only the basajaun knew how to sow wheat and work iron. A man tricked them and carried the secrets away.",
          "routes": [
            {"type": "listen", "source": "cd_shepherd_tale", "where": "il pastore, la sera, se Wren chiede da dove viene il grano"},
            {"type": "observe", "clue": "cave_tools", "where": "in fondo alla grotta: attrezzi antichissimi e un sacco di semi"}
          ],
          "reveals": ["prompt:trial:ask_not_take"]
        },
        {
          "id": "hair", "category": "appearance", "kind": "seen",
          "text": "Very tall and very strong, covered in hair that falls nearly to his feet.",
          "routes": [
            {"type": "observe", "clue": "basajaun_at_dusk", "where": "PROPOSTA: vederlo tra i tronchi di sera, al margine dei pascoli"},
            {"type": "deduce", "notes": ["hair_on_branches", "trunks_bent_3m"], "where": "PROPOSTA: peli sui rami + tronchi piegati all'altezza di 3 m"}
          ],
          "reveals": []
        }
      ],
      "notes": [
        {"id": "bells_without_wind", "hint": true, "text": "On the high pastures the whole flock rang at once. No wind. Something big is close, and the sheep aren't afraid.", "where": "pascoli alti, vicino a C11b"},
        {"id": "hair_on_branches", "hint": true, "text": "Long brown hair caught on branches, higher than my head. He passes here at dusk. I'll wait and not follow too close.", "where": "margine dei cedri sopra i pascoli"},
        {"id": "cave_tools", "hint": true, "text": "At the back of the cave: very old tools and a sack of seed. I could take them. I'll ask instead.", "where": "C11b, in fondo alla grotta"},
        {"id": "cry_before_rain", "hint": false, "text": "A huge cry on the slope. Half a minute later, rain."},
        {"id": "basajaun_at_dusk", "hint": false, "text": "Something tall and hairy between the trunks at dusk. Then nothing."},
        {"id": "trunks_bent_3m", "hint": false, "text": "Young trunks bent at three metres, as if something leaned on them.", "where": "margine dei cedri sopra i pascoli"}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "The lord of the wood: a giant covered in long hair, who lives in the mountain forests and caves and moves unseen. He watches over the flocks, and cries out to warn the herders before a storm or a wolf, and the sheep shake their bells when he is near. Once only the basajaunak knew how to sow wheat and work iron. A clever man went to their cave, tricked them, and ran off with the seeds and the secrets of the crafts. Since then people know how to work the land."}
      ]
    },
    {
      "id": "mapinguari",
      "display_name": "Mapinguari",
      "land": "cedar_deep",
      "page_as_found": "Devours.",
      "lines": [
        {
          "id": "one_eye", "category": "appearance", "kind": "seen",
          "text": "An ape-faced giant with long dense fur, one eye, and a mouth from nose to belly.",
          "routes": [
            {"type": "observe", "clue": "mapinguari_far", "where": "da lontano, nel giorno di festa"},
            {"type": "fight", "event": "part_broken", "part": "belly_mouth", "detail": "rompergli la bocca ventrale"}
          ],
          "reveals": ["highlight_part:belly_mouth"]
        },
        {
          "id": "backward_hooves", "category": "appearance", "kind": "seen",
          "text": "He walks upright on donkey hooves turned backward.",
          "routes": [
            {"type": "deduce", "notes": ["backward_prints", "barrel_sized_prints"], "where": "orme all'indietro + grandi come un barile"},
            {"type": "observe", "clue": "hoof_prints_mud", "where": "le orme nel fango"}
          ],
          "reveals": ["sense:true_heading"]
        },
        {
          "id": "navel", "category": "fear_respect", "kind": "heard",
          "text": "Bullets bounce off his fur. His navel is his only weakness.",
          "routes": [
            {"type": "listen", "source": "cd_hunters", "where": "il cacciatore al campo"},
            {"type": "fight", "event": "navel_struck", "detail": "colpire l'ombelico, che il libro registra"}
          ],
          "reveals": ["highlight_part:navel", "prompt:tale_action:navel_strike"]
        },
        {
          "id": "bends_palms", "category": "habit", "kind": "heard",
          "text": "He bends palm trees to eat their fruit.",
          "routes": [
            {"type": "observe", "clue": "bent_palms", "where": "le palme piegate lungo il fiume"},
            {"type": "deduce", "notes": ["fallen_fruit", "strong_smell"], "where": "frutti caduti + odore forte"}
          ],
          "reveals": ["map_hint:bent_palms"]
        }
      ],
      "notes": [
        {"id": "strong_smell", "hint": true, "text": "A strong smell by the river, and the ferns ahead are bent. I'll stop here and let it come out first.", "where": "un odore forte nell'aria vicino al fiume"},
        {"id": "backward_prints", "hint": true, "text": "Hoof prints along Cedar Run, pointing back the way I came. I won't trust which way it seems to go.", "where": "orme che puntano all'indietro"},
        {"id": "roar_opening", "hint": true, "text": "When it roars, it stands tall. The fur doesn't cover its navel. That's where I'll aim.", "where": "F01, dopo il primo urlo"},
        {"id": "mapinguari_far", "hint": false, "text": "Far off, on the feast day: something huge, with one eye."},
        {"id": "hoof_prints_mud", "hint": false, "text": "Hoof prints in the mud, deep and wide."},
        {"id": "barrel_sized_prints", "hint": false, "text": "Prints as wide as the bottom of a barrel.", "where": "orme grandi come il fondo di un barile"},
        {"id": "fallen_fruit", "hint": false, "text": "Fallen fruit under the palms.", "where": "frutti caduti sotto le palme"},
        {"id": "bent_palms", "hint": false, "text": "Palms by the river, bent low to the ground."}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "A huge hairy creature of the forest, feared as an eater of men. Its roars carry through the trees. The hunters say that whoever goes into the forest on a feast day may not come back. Some wise people think it comes down from a very old beast, now gone."}
      ]
    },
    {
      "id": "nine_tailed_fox",
      "display_name": "Nine-tailed fox",
      "land": "cedar_deep",
      "page_as_found": "Deceives.",
      "lines": [
        {
          "id": "nine_tails", "category": "appearance", "kind": "seen",
          "text": "A fox with nine bushy tails, white for the old and gold for the new.",
          "routes": [
            {"type": "observe", "clue": "fox_tails_from_behind", "where": "vederla di spalle mentre scuote le code"},
            {"type": "deduce", "notes": ["white_hairs_on_path", "gold_hairs_on_branch"], "where": "peli bianchi + peli dorati"}
          ],
          "reveals": ["highlight_part:tails"]
        },
        {
          "id": "woman_shape", "category": "habit", "kind": "seen",
          "text": "She often takes the shape of a beautiful woman.",
          "routes": [
            {"type": "observe", "clue": "tail_under_cloak", "where": "la dama con l'ombra di una coda sotto il mantello"},
            {"type": "fight", "event": "scared_shape", "detail": "spaventarla e vedere la coda scoprirsi"}
          ],
          "reveals": ["outline:true_form", "prompt:trial:name_the_fox"]
        },
        {
          "id": "pearl", "category": "fear_respect", "kind": "heard",
          "text": "Her power lives in a small pearl.",
          "routes": [
            {"type": "listen", "source": "storyteller", "where": "il cantastorie al rifugio"},
            {"type": "fight", "event": "part_broken", "part": "pearl", "detail": "strapparle la perla"}
          ],
          "reveals": ["highlight_part:pearl"]
        },
        {
          "id": "tests_men", "category": "tale", "kind": "heard",
          "text": "She tests men with tricks, and some she ruins.",
          "routes": [
            {"type": "listen", "source": "fallen_court_tale", "where": "la storia della corte caduta in rovina"},
            {"type": "deduce", "notes": ["king_without_realm", "woman_without_name"], "where": "re senza regno + dama senza nome"}
          ],
          "reveals": ["prompt:tale_action:show_the_flaw"]
        }
      ],
      "notes": [
        {"id": "white_hairs_on_path", "hint": true, "text": "White hairs on the path to the ruined court, and gold ones on a branch above. Not from one animal. Or from one very old one.", "where": "peli bianchi sul sentiero"},
        {"id": "woman_without_name", "hint": true, "text": "Nobody at the court knows the lady's name. I'll watch her shadow, not her face.", "where": "nessuno alla corte sa il nome della dama"},
        {"id": "king_without_realm", "hint": true, "text": "An old king with no kingdom begs at the court gate. He trusted her. I'll answer her slowly, and honestly.", "where": "un vecchio re senza regno che mendica alla corte"},
        {"id": "fox_tails_from_behind", "hint": false, "text": "From behind, I counted nine tails."},
        {"id": "gold_hairs_on_branch", "hint": false, "text": "Gold hairs on a branch, above my head.", "where": "peli dorati su un ramo"},
        {"id": "tail_under_cloak", "hint": false, "text": "The lady's cloak. Under it, the shadow of a tail."}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "A very old fox spirit, wise and hard to understand. Each tail marks centuries of life. One took the shape of a woman and entered the court of a king. He was held by her beauty and forgot his kingdom, and it fell into ruin. Other tales tell of foxes who long to become human. Often the dream ends with one mistake."}
      ]
    },
    {
      "id": "sasabonsam",
      "display_name": "Sasabonsam",
      "land": "cedar_deep",
      "page_as_found": "Strikes from above.",
      "lines": [
        {
          "id": "seen", "category": "appearance", "kind": "seen",
          "text": "Tall, thin and hairy, with very long legs and hooked feet.",
          "routes": [
            {"type": "observe", "clue": "canopy_look", "where": "PROPOSTA: C07e Watch Ridge, guardare le chiome da un punto aperto"},
            {"type": "fight", "event": "part_broken", "part": "hook_foot", "detail": "PROPOSTA: rompere un piede a uncino"}
          ],
          "reveals": ["highlight_part:hook_feet"]
        },
        {
          "id": "high_branches", "category": "place", "kind": "seen",
          "text": "He sits on high branches and lets his legs hang down.",
          "routes": [
            {"type": "deduce", "notes": ["broken_branches", "empty_path_below"], "where": "PROPOSTA: rami spezzati in alto + sentiero vuoto sotto"},
            {"type": "observe", "clue": "legs_swaying", "where": "PROPOSTA: le gambe che dondolano tra le fronde senza vento"}
          ],
          "reveals": ["outline:hanging_legs"]
        },
        {
          "id": "snatches", "category": "habit", "kind": "heard",
          "text": "He snatches hunters passing below.",
          "routes": [
            {"type": "listen", "source": "young_cutter", "where": "PROPOSTA: C07c, il giovane boscaiolo (c5_sasabonsam_warning) che racconta del compagno sparito"},
            {"type": "fight", "event": "grab_dodged", "detail": "PROPOSTA: schivare la presa e leggere il tell (gambe come funi, 1 s)"}
          ],
          "reveals": ["sense:grab_warning"]
        },
        {
          "id": "alone", "category": "fear_respect", "kind": "heard",
          "text": "He prefers a hunter who walks alone.",
          "routes": [
            {"type": "listen", "source": "never_alone_warning", "where": "PROPOSTA: l'avvertimento 'mai da soli'; la scheda dice alla locanda, nel livello Refuge o Timber Yard, da decidere"},
            {"type": "deduce", "notes": ["deserted_paths", "missing_hunters"], "where": "PROPOSTA: sentieri deserti + cacciatori scomparsi"}
          ],
          "reveals": []
        }
      ],
      "notes": [
        {"id": "broken_branches", "hint": true, "text": "Broken branches high over the Watchman's Path, and nothing on the ground below. I'll walk it looking up.", "where": "Watchman's Path, sotto i cedri alti"},
        {"id": "missing_hunters", "hint": true, "text": "Men went up the ridge alone and never came down. I won't stand still under the tall cedars.", "where": "C07c, dopo il giovane boscaiolo"},
        {"id": "still_on_branch", "hint": true, "text": "It doesn't move until it strikes. If I find the branch it sits on, I could break it.", "where": "C07e, dopo la prima presa schivata"},
        {"id": "canopy_look", "hint": false, "text": "From the open ridge, something long and thin in the cedar tops."},
        {"id": "legs_swaying", "hint": false, "text": "Two long legs swaying among the leaves. There is no wind."},
        {"id": "empty_path_below", "hint": false, "text": "Nobody stops on the path under the tallest cedar.", "where": "Watchman's Path"},
        {"id": "deserted_paths", "hint": false, "text": "The hunting paths up here are empty.", "where": "Watch Ridge"}
      ],
      "tales": [
        {"id": "whole", "teller": "", "text": "It waits without moving on the highest branches of the deep forest. When a man passes below, two hairy legs come down and seize him with their hooks, and he is lifted into the leaves and not seen again. Some say it has iron teeth and red eyes. So whoever enters the deep forest looks up, and nobody walks the thickest paths alone."}
      ]
    }
  ],
  "partial_examples": {
    "humbaba":         {"state": "STUDIED", "lines": ["set_to_guard", "seven_splendours"], "heard": ["king_and_companion"], "pending_links": [["stumps_at_great_cedars", "edge_paths_unharmed"]]},
    "leshy":           {"state": "STUDIED", "lines": ["no_shadow", "offering"],           "heard": ["inside_out"]},
    "curupira":        {"state": "STUDIED", "lines": ["backward_feet"],                   "heard": ["voices"]},
    "squonk":          {"state": "SIGHTED", "lines": [],                                  "heard": []},
    "basajaun":        {"state": "STUDIED", "lines": ["bells", "storm_cry"],              "heard": ["crafts"]},
    "mapinguari":      {"state": "STUDIED", "lines": ["one_eye", "backward_hooves"],      "heard": ["navel"]},
    "nine_tailed_fox": {"state": "STUDIED", "lines": ["nine_tails", "woman_shape"],       "heard": ["pearl"]},
    "sasabonsam":      {"state": "STUDIED", "lines": ["seen", "high_branches"],           "heard": ["snatches"]}
  }
}
```

`partial_examples` riproduce le pagine parziali delle sezioni 2-9 nel formato del salvataggio di `Bestiary` (`lines` e `heard` per creatura; `pending_links` come in `Bestiary.save_state()`), da usare come stato di prova o in un test di `BestiaryPageText`. Nel `where` delle vie, "PROPOSTA" segna ciò che non esiste ancora nei dati degli incontri.
