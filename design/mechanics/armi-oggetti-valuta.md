# Armi modulari, consumabili e valuta: specifica implementabile

21 dicembre 2026 · Specifica di design per il codice in Godot · Estende la sezione 3 (Armi) e la sezione 6 (Equipaggiamento, crafting, economia) di [meccaniche-di-gioco.md](meccaniche-di-gioco.md)

Questo documento trasforma le regole delle armi già approvate da Valerio in dati e classi che il codice può usare subito. I numeri stanno in un solo catalogo, [data/armi-oggetti.json](data/armi-oggetti.json), e lo script [tools/balance/check_weapons.py](../../tools/balance/check_weapons.py) li controlla. Le tabelle qui sotto sono generate da quel catalogo: se cambia un numero, si cambia il catalogo e si rilancia lo script.

Skill usate: `rpg` (pila dei modificatori, formula a rapporto, obiettivi di colpi), `survival-crafting` (crafting atomico, raggiungibilità, ricarica alla sosta), `godot-resources` (dati statici condivisi, stato di gioco separato).

**In sospeso, perché dipende dalla Cancelleria** (Valerio la sta ripensando da zero): il nome della moneta, la paga per pagina catalogata, la "balestra della Cancelleria" tra gli esempi di armi e gli archivi della Cancelleria come luogo dove trovare armi. Tutto il resto funziona anche senza.

## 1. Cosa esiste già nel codice

Il prototipo ha già la base, in `src/data/weapons/`, e questa specifica la estende senza rompere nulla:

| Classe | Cosa fa oggi | Cosa aggiunge questa specifica |
| --- | --- | --- |
| `WeaponFamily` | Mosse leggere e pesante, stamina base | `land`, `light_cycle_s`, tratto di famiglia (`family_trait`), mossa speciale |
| `WeaponPart` | Slot, famiglie, grado, valori per slot | `tags`, `source`, `land`, `ammo` per le teste a distanza |
| `Graft` | Percentuali per statistica | `tags`, `source`, `land` |
| `Weapon` | Assembla, valida, calcola le statistiche | Grado applicato, strato delle regole di tag, tetti |
| `WeaponBench` | Costruisce in modo atomico, smonta | Inventario per istanza di pezzo, crafting dei pezzi dai materiali |
| `ItemData` | Segnaposto | Diventa la base di `MaterialData` e `ConsumableData` |

## 2. Modello dei dati

La regola della skill `godot-resources`: **i dati statici sono Resource condivise e non cambiano mai durante il gioco; lo stato del giocatore sta in oggetti separati che puntano ai dati per id.** Così un `.tres` caricato da più nodi non si sporca, e il salvataggio scrive solo id e contatori.

### Dati statici (file `.tres` in `src/resources/`)

| Classe | Campi | Note |
| --- | --- | --- |
| `WeaponFamily` | `id`, `display_name`, `ranged`, `land`, `light_moves`, `heavy_move`, `special_move`, `base_stamina_cost`, `light_cycle_s`, `family_trait: StringName` | Il tratto è un id che il codice di combattimento legge (`keep_away`, `long_combo`, `part_breaker`, `stagger`, `arc`, `hook`, `mark`, `heavy_bolt`) |
| `WeaponPart` | `id`, `display_name`, `description`, `slot`, `families`, `grade`, `tags: Array[StringName]`, `source`, `land`, valori di slot, `ammo` (`NONE`, `INFINITE`, `CONSUMABLE`) | `description` è la riga di storia del pezzo, scritta come le pagine |
| `Graft` | `id`, `display_name`, `description`, `tags`, `source`, `land`, `damage_pct`, `posture_pct`, `speed_pct`, `stamina_pct`, `guard_pct` | Invariato salvo i campi nuovi |
| `TagRule` (nuova) | `id`, `display_name`, `tag_a`, `tag_b`, le cinque percentuali, `flag: StringName` | Se `tag_a == tag_b` servono due componenti con quel tag |
| `GradeTable` (nuova, una sola) | `head_damage: PackedFloat32Array`, `binding_posture`, `binding_guard_add`, `haft_weight`, `upgrade_costs: Array[Recipe]` | Quattro valori, uno per grado |
| `ModifierCaps` (nuova, una sola) | `damage`, `posture`, `speed`, `guard`, `stamina_min`, `stamina_max` | Tetti in percentuale |
| `MaterialData` (nuova, estende `ItemData`) | `land`, `how` (`GATHER`, `BUY`), `price` | Materiali del mondo: mai parti di creature |
| `Recipe` (nuova) | `output: Resource`, `inputs: Dictionary[StringName, int]`, `coins`, `station` (`BENCH`, `ARTISAN`), `artisan_id` | Fa pezzi, innesti, consumabili e borse del kit |
| `ConsumableData` (nuova, estende `ItemData`) | `kit_base`, `kit_max`, `refill` (`FREE_AT_REST`, `CRAFT`, `BUY`), `effect_id`, `land` | L'effetto è un id letto dal codice, i numeri stanno nel `.tres` |
| `ArtisanData` (nuova) | `id`, `display_name`, `land`, `recipes`, `major_items: Array[Recipe]` | Un artigiano principale per terra con 2-3 oggetti maggiori (I-59) |

### Stato del giocatore (salvato, mai dentro i `.tres`)

| Classe | Campi | Note |
| --- | --- | --- |
| `PartInstance` (RefCounted) | `uid`, `part_id`, `grade`, `wear_in: int`, `traits: Array[StringName]`, `note: String` | Un pezzo che il giocatore possiede. Il grado vive qui, non nel `.tres`: alzare il grado di un pezzo non tocca gli altri pezzi uguali |
| `WeaponInstance` (RefCounted) | `uid`, `custom_name`, `family_id`, `head_uid`, `haft_uid`, `binding_uid`, `graft_ids` | Un'arma costruita. `to_weapon()` crea al volo il `Weapon` statico per il calcolo |
| `Loadout` | `melee: [uid, uid]`, `ranged: uid`, `kit: Dictionary[StringName, int]` | Due armi da mischia, una a distanza, il kit |
| `Stores` | `materials`, `consumables`, `grafts`, `parts: Array[PartInstance]`, `coins` | La rastrelliera e le scorte del rifugio |
| `HuntKit` | `creature_id`, `loadout` | Kit di caccia salvati per creatura (I-60) |

`WeaponBench` passa da un inventario per id a un inventario di `PartInstance`: due puntali di ferro di gradi diversi sono due pezzi diversi.

## 3. Formule

Tutto il calcolo sta in `Weapon.compute_stats()`, con un unico strato additivo per i modificatori, come chiede la skill `rpg`.

```text
pct[s]     = somma(innesti[s]) + somma(regole di tag attive[s])          # uno strato solo, mai a cascata
pct[s]     = clamp(pct[s], tetto)                                          # tetti: danno +60, postura +80, velocità +30, guardia +30, stamina tra -40 e +50
danno      = testa.danno  × grado.head_damage[g]  × (1 + pct.danno/100)
velocità   = manico.velocità × (1 + pct.velocità/100)
stamina    = famiglia.stamina_base × manico.peso × grado.haft_weight[g] × (1 + pct.stamina/100)
postura    = legatura.postura × grado.binding_posture[g] × (1 + pct.postura/100)
guardia    = clamp(legatura.guardia + grado.binding_guard_add[g] + pct.guardia/100, 0, 0,95)
colpo      = danno × mossa.moltiplicatore × tipo[colpo][pelle] × K / (K + difesa)   # K = 50, tipi 0,5 / 1 / 2
```

- **Gradi**: 1,0 / 1,2 / 1,4 / 1,6 sul danno della testa e sulla postura della legatura, così il danno cresce del 60% in tutto il gioco, come dice il documento delle meccaniche. Il manico guadagna leggerezza (peso ×0,95 per grado) e la legatura un po' di guardia.
- **Regole di tag**: si raccolgono i tag di testa, manico, legatura e innesti; ogni regola vale una volta sola. È lo stesso strato degli innesti, quindi i numeri non esplodono.
- **Tratto di famiglia**: si applica dopo, come moltiplicatore fisso della famiglia (per esempio ×1,5 alla postura per il Maul). È uno strato separato voluto, perché distingue le famiglie (I-07).
- **Arrotondamento**: una volta sola, sul colpo finale, e la UI mostra lo stesso numero arrotondato.
- **Pezzi rodati** (I-58): ogni `PartInstance` conta gli scontri vinti in cui ha colpito (`wear_in`). A 10, 25 e 50 guadagna un tratto fisico scelto dalla sua famiglia di slot (testa: "filo tenuto", +4% danno; manico: "presa salda", -5% stamina; legatura: "nodo assestato", +0,03 guardia) e Wren scrive una nota in inchiostro comune. I tratti entrano nello stesso strato additivo e seguono il pezzo anche se l'arma si smonta.

## 4. Le otto famiglie

| Famiglia | Da | Stamina base | Ciclo leggero | Catena | Tratto di famiglia | Mossa speciale |
| --- | --- | --- | --- | --- | --- | --- |
| Pole (asta) | Stillmere | 10 | 0.5 s | 3 | keep_away: il colpo pesante respinge di 2 m; parata +0.1 di guardia | Vault strike: salto sull'asta e colpo dall'alto |
| Blade (lama) | Stillmere | 8 | 0.4 s | 4 | long_combo: il 4o colpo della catena fa +20% danno | Sweep: fendente circolare che colpisce due parti vicine |
| Twin tools (attrezzi doppi) | Stillmere | 6 | 0.28 s | 5 | part_breaker: x1.5 danno alle parti rompibili | Stitch: serie di colpi sulla stessa parte, la postura non si rigenera per 2 s |
| Maul (maglio) | Cedar Deep | 16 | 0.85 s | 2 | stagger: x1.5 danno alla postura | Drop: colpo caricato che atterra le creature grandi se la postura e' sotto il 30% |
| Flail (correggiato) | Hollow Plains | 13 | 0.7 s | 3 | arc: ogni colpo puo' toccare fino a 2 parti; aggira la guardia delle creature | Whirl: rotazione che tiene lontano chi carica e chi arriva in gruppo |
| Hook and line (uncino e corda) | Narrows | 9 | 0.5 s | 3 | hook: aggancio a 8 m, tira a se' una parte o una creatura piccola | Reel: aggancia e trascina a terra una creatura che fugge o vola |
| Sling (fionda) | Stillmere | 4 | 0.6 s | 1 | mark: le munizioni da marcatura lasciano una traccia seguibile per 3 minuti | Charged shot: tenuto premuto, interrompe un attacco caricato |
| Crossbow (balestra) | Eight Vales | 0 | 2.0 s | 1 | heavy_bolt: ignora 20 punti di difesa sulle parti | Pin: inchioda una parte al terreno per 3 s |
| Shortbow (arco) | Cedar Deep | 7 | 1.7 s | 1 | recover: le frecce piantate nel terreno, nei muri e negli alberi si riprendono | nessuna per ora |

Le armi a distanza leggono gli slot in modo diverso: la testa è la munizione, il manico è il telaio (la portata diventa la gittata), la legatura è la tensione (postura e, per la balestra, ricarica più rapida con legature leggere). La fionda ha sempre i sassi di fiume, infiniti; argilla e colori sono consumabili. La balestra ha i dardi da caccia infiniti e quelli uncinati come consumabili.

### Arco e fionda a confronto (22/12/2026)

L'arco è stato chiesto e il suo aspetto approvato da Valerio il 22/12/2026; ruolo e numeri sono una proposta, da provare con le animazioni. Valori in `src/resources/weapons/families/shortbow.tres` e `src/resources/ammo/`.

| | Fionda | Arco, freccia da caccia | Arco, freccia smussata |
| --- | --- | --- | --- |
| Danno, senza carica e a piena carica | 6 → 9,6 | 9 → 18 | 5 → 10, postura ×2,5 |
| Velocità, m/s | 28 → 42 | 36 → 58 | 36 → 58 |
| Tensione | 1,0 s | 1,2 s | 1,2 s |
| Colpi | sassi infiniti | 8 | 4 |
| Posto | sempre con sé | uno dei due posti delle armi principali | come l'altra |

Le frecce che colpiscono una creatura si perdono, le altre restano dove si piantano per 90 secondi e si riprendono passandoci accanto. L'arco si trova a Cedar Deep, nel rifugio dei cacciatori (Hunter's Hollow): il punto esatto resta da mettere nel livello. Dal 23/12/2026, su richiesta di Valerio, Wren parte con pertica e arco (`player_stats.tres`), così l'arco si prova subito; il roncone resta tra le armi montabili. L'identificativo è `shortbow`, perché `bow` nel codice è l'inchino. La famiglia non è ancora in `data/armi-oggetti.json`.

## 5. Catalogo dei pezzi

Fonti: `world` si trova nel mondo, `story` viene dalla storia, `recipe` si fabbrica, `trace` resta a terra dopo uno scontro o seguendo le tracce, `gift` viene solo dalle vie pacifiche. Le legature vanno su tutte le famiglie.

| Pezzo | Id | Slot | Famiglie | Terra | Fonte | Tag | Valori |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Puntale di ferro | `head_iron_cap` | head | pole | Stillmere | recipe | pesante | danno 12, blunt |
| Lama di roncola | `head_billhook` | head | pole | Stillmere | world | affilato, uncinato | danno 11, slash |
| Rebbi di forcone | `head_pitchfork` | head | pole | Stillmere | recipe | spinato | danno 11, pierce |
| Coltellaccio da canne | `head_reed_knife` | head | blade | Stillmere | world | affilato, leggero | danno 9.5, slash |
| Falcetto | `head_sickle` | head | blade | Stillmere | recipe | affilato, uncinato | danno 9, slash |
| Lama dalla coda del serpente | `head_serpent_blade` | head | blade | Eight Vales | story | affilato, pesante | danno 12, slash |
| Punteruolo e coltello da rilegatore | `head_binder_awl` | head | twin | Stillmere | story | affilato, leggero | danno 6, pierce |
| Ago e tranciafilo | `head_needle_cutter` | head | twin | Cedar Deep | recipe | affilato, spinato | danno 6.5, slash |
| Testa di maglio da rilegatore | `head_binder_mallet` | head | maul | Cedar Deep | world | pesante | danno 20, blunt |
| Pestello da cartiera | `head_paper_pestle` | head | maul | Cedar Deep | recipe | pesante, impermeabile | danno 21, blunt |
| Battitoio da trebbiatura | `head_threshing_bar` | head | flail | Hollow Plains | world | pesante | danno 16, blunt |
| Peso con punte | `head_chain_weight` | head | flail | Hollow Plains | recipe | pesante, spinato | danno 15.5, pierce |
| Arpione da pescatore | `head_harpoon` | head | hook | Narrows | world | uncinato, spinato | danno 10, pierce |
| Rampino | `head_grapnel` | head | hook | Narrows | recipe | uncinato, pesante | danno 10.5, blunt |
| Sassi di fiume | `head_river_stone` | head | sling | Stillmere | world | pesante | danno 6, blunt, munizioni infinite |
| Pallottole d'argilla | `head_clay_shot` | head | sling | Stillmere | recipe | leggero | danno 4, blunt, munizioni consumable |
| Dardi da caccia | `head_hunting_bolt` | head | crossbow | Eight Vales | recipe | affilato | danno 24, pierce, munizioni infinite |
| Dardi uncinati | `head_barbed_bolt` | head | crossbow | Eight Vales | recipe | spinato, uncinato | danno 22, pierce, munizioni consumable |
| Pertica di frassino | `haft_ash_pole` | haft | pole | Stillmere | world | flessibile | portata 1.0, velocità 1.0, peso 1.0 |
| Asta di quercia | `haft_oak_pole` | haft | pole, maul | Stillmere | recipe | pesante | portata 1.05, velocità 0.92, peso 1.15 |
| Fascio di canne legate | `haft_reed_bundle` | haft | pole, blade | Stillmere | recipe | leggero, flessibile | portata 0.95, velocità 1.1, peso 0.85 |
| Manico corto di quercia | `haft_short_oak` | haft | blade, twin, maul | Stillmere | recipe | pesante | portata 1.0, velocità 0.95, peso 1.05 |
| Impugnatura d'osso di bue | `haft_bone_grip` | haft | blade, twin | Cedar Deep | recipe | leggero | portata 0.95, velocità 1.08, peso 0.9 |
| Catena di ferro | `haft_iron_chain` | haft | flail, hook | Hollow Plains | recipe | pesante, flessibile | portata 1.1, velocità 0.95, peso 1.1 |
| Corda di canapa | `haft_hemp_rope` | haft | flail, hook | Hollow Plains | world | flessibile, leggero | portata 1.2, velocità 1.0, peso 0.95 |
| Cinghia di cuoio | `haft_leather_strap` | haft | sling | Stillmere | world | flessibile | portata 1.0, velocità 1.0, peso 1.0 |
| Fionda a bastone | `haft_forked_stick` | haft | sling | Cedar Deep | recipe | leggero | portata 1.2, velocità 0.9, peso 1.0 |
| Calcio da caccia | `haft_hunting_stock` | haft | crossbow | Eight Vales | world | pesante | portata 1.0, velocità 1.0, peso 1.0 |
| Calcio leggero di tiglio | `haft_light_stock` | haft | crossbow | Narrows | recipe | leggero | portata 0.9, velocità 1.15, peso 0.9 |
| Filo cerato | `binding_waxed_cord` | binding | tutte | Stillmere | world | flessibile, impermeabile | postura 12, guardia 0.7 |
| Fascia di cuoio | `binding_leather_wrap` | binding | tutte | Stillmere | recipe | flessibile | postura 11, guardia 0.75 |
| Colla e corda | `binding_glue_rope` | binding | tutte | Stillmere | recipe | pesante | postura 14, guardia 0.65 |
| Fascette di ferro | `binding_iron_bands` | binding | tutte | Cedar Deep | recipe | pesante | postura 15, guardia 0.8 |
| Canapa catramata | `binding_tarred_hemp` | binding | tutte | Hollow Plains | recipe | impermeabile, pesante | postura 14, guardia 0.78 |
| Tendine ritorto | `binding_sinew_twist` | binding | tutte | Eight Vales | recipe | flessibile, spinato | postura 13, guardia 0.72 |

### Innesti

Gli innesti dei Warden dopo Stillmere sono segnaposto: i nomi e i tag si fissano con la sessione del bestiario quando le loro schede saranno pronte.

| Innesto | Id | Terra | Fonte | Tag | Modificatori |
| --- | --- | --- | --- | --- | --- |
| Spina dell'hodag | `graft_hodag_spine` | Stillmere | trace | spinato | damage +5%, posture +20% |
| Dono del kappa: tazza d'acqua di fiume | `graft_kappa_gift` | Stillmere | gift | impermeabile | guard +15%, stamina -10% |
| Scaglia di Tarantasio | `graft_tarantasio_scale` | Stillmere | trace | pesante, impermeabile | damage +8%, guard +10% |
| Contrappeso di piombo | `graft_lead_weight` | Stillmere | recipe | pesante | damage +8%, stamina +10% |
| Penna d'airone | `graft_heron_feather` | Stillmere | recipe | leggero | speed +8% |
| Cera d'api | `graft_beeswax` | Stillmere | recipe | impermeabile | guard +5% |
| Pece | `graft_pitch` | Cedar Deep | recipe | pesante | posture +10% |
| Dente di luccio | `graft_pike_tooth` | Stillmere | world | spinato | damage +6% |
| Resina di cedro | `graft_cedar_resin` | Cedar Deep | recipe | impermeabile, flessibile | speed +5%, guard +5% |
| Traccia del Warden di Cedar Deep (da definire) | `graft_cedar_trace` | Cedar Deep | gift | flessibile | posture +15%, speed +5% |
| Traccia del Warden delle Hollow Plains (da definire) | `graft_plains_trace` | Hollow Plains | trace | pesante | damage +10%, posture +10% |
| Traccia del Warden delle Eight Vales (da definire) | `graft_vales_trace` | Eight Vales | trace | affilato | damage +12% |
| Traccia del Warden dei Narrows (da definire) | `graft_narrows_trace` | Narrows | gift | impermeabile | guard +15%, stamina -10% |
| Traccia del Warden del Floe (da definire) | `graft_floe_trace` | Floe | trace | leggero, affilato | speed +10%, damage +5% |
| Filo di rame avvolto | `graft_copper_wire` | Hollow Plains | recipe | flessibile | stamina -8% |
| Corno di bue inciso | `graft_ox_horn` | Cedar Deep | recipe | pesante, spinato | posture +15%, stamina +5% |

### Tag e regole

Sette tag fisici: affilato, flessibile, pesante, spinato, impermeabile, leggero, uncinato. Le regole nascono dai tag e non chiedono asset nuovi (I-05).

| Regola | Tag | Effetto |
| --- | --- | --- |
| Taglio che segue | affilato + flessibile | damage +10% |
| Punte che schiacciano | pesante + spinato | posture +25% |
| Frusta | leggero + flessibile | speed +10% |
| Doppio peso | pesante + pesante | damage +15%, stamina +20% |
| Galleggia | impermeabile + leggero | `water_ok` |
| Lenza lunga | uncinato + flessibile | `hook_range_plus_2m` |
| Strappo | affilato + spinato | `part_damage_plus_15` |
| Presa nella tempesta | impermeabile + pesante | `rain_posture_plus_10` |
| Leggerissima | leggero + leggero | stamina -20%, guard -10% |
| Arpionare | spinato + uncinato | `hooked_part_posture_plus_20` |

I flag sono effetti che il codice di combattimento legge per nome: `water_ok` toglie il malus d'acqua dell'Inkweight per quell'arma, `part_damage_plus_15` dà +15% alle parti rompibili, e così via.

## 6. Crafting

Le regole sono quelle della skill `survival-crafting`, già nel documento delle meccaniche:

1. **Costruire un'arma è atomico.** Prima si controlla tutto (famiglia, slot, compatibilità, pezzi posseduti, massimo tre innesti), poi si consumano i pezzi e si crea l'arma in un solo passo. Se qualcosa manca non cambia niente e la UI dice cosa manca.
2. **Smontare restituisce tutto**, con i contatori dei pezzi rodati intatti.
3. **Fabbricare un pezzo** segue la stessa regola: controllo di materiali, monete e stazione, poi consumo e creazione. Un pezzo nuovo nasce sempre di grado 1.
4. **Alzare il grado** costa materiali e monete dall'artigiano, da una certa terra in poi: grado 2 dalla seconda terra (ferro ×2, 30 monete), grado 3 dalla quarta (ferro ×2 e rame, 70), grado 4 dalla sesta (acciaio ×2, 100).
5. **Ogni pezzo è raggiungibile**: lo script controlla che ogni ricetta usi materiali che esistono già nella terra del pezzo, e che ogni famiglia abbia almeno una testa e un manico quando arriva.
6. **Mai parti di creature.** Gli unici oggetti legati alle creature sono tracce (perse dalla creatura, poche per creatura) e doni.

### Materiali

| Materiale | Id | Terra | Come |
| --- | --- | --- | --- |
| Legno di frassino | `ash_wood` | Stillmere | raccolta |
| Legno di quercia | `oak_wood` | Stillmere | raccolta |
| Canne | `reed` | Stillmere | raccolta |
| Giunchi | `rush` | Stillmere | raccolta |
| Cuoio | `leather` | Stillmere | acquisto |
| Ferro | `iron` | Stillmere | acquisto |
| Filo cerato | `waxed_thread` | Stillmere | acquisto |
| Colla di pelle | `hide_glue` | Stillmere | acquisto |
| Corda | `rope` | Stillmere | acquisto |
| Cera d'api | `beeswax` | Stillmere | raccolta |
| Piombo | `lead` | Stillmere | acquisto |
| Penna d'airone | `heron_feather` | Stillmere | raccolta |
| Argilla | `clay` | Stillmere | raccolta |
| Sassi di fiume | `river_stone` | Stillmere | raccolta |
| Lino per bende | `linen` | Stillmere | acquisto |
| Erbe medicinali | `herbs` | Stillmere | raccolta |
| Inchiostro comune | `common_ink` | Stillmere | acquisto |
| Carta | `paper` | Stillmere | acquisto |
| Pece | `pitch` | Cedar Deep | raccolta |
| Resina di cedro | `cedar_resin` | Cedar Deep | raccolta |
| Osso di bue | `ox_bone` | Cedar Deep | acquisto |
| Corno di bue | `ox_horn` | Cedar Deep | acquisto |
| Canapa | `hemp` | Hollow Plains | acquisto |
| Rame | `copper` | Hollow Plains | acquisto |
| Catrame | `tar` | Hollow Plains | acquisto |
| Tendine | `sinew` | Eight Vales | acquisto |
| Acciaio | `steel` | Eight Vales | acquisto |
| Legno di tiglio | `linden_wood` | Narrows | raccolta |

### Ricette

| Pezzo o innesto | Materiali | Monete | Dove |
| --- | --- | --- | --- |
| `head_iron_cap` | iron ×2 | 10 | banco del rifugio |
| `head_pitchfork` | iron ×2, oak_wood ×1 | 15 | artigiano |
| `head_sickle` | iron ×2, leather ×1 | 15 | artigiano |
| `head_needle_cutter` | iron ×1, waxed_thread ×1 | 20 | artigiano |
| `head_paper_pestle` | oak_wood ×2, iron ×1, beeswax ×1 | 30 | artigiano |
| `head_chain_weight` | iron ×3 | 35 | artigiano |
| `head_grapnel` | iron ×3, rope ×1 | 45 | artigiano |
| `head_clay_shot` | clay ×1 | 0 | banco del rifugio |
| `head_hunting_bolt` | ash_wood ×1, iron ×1, heron_feather ×1 | 0 | banco del rifugio |
| `head_barbed_bolt` | ash_wood ×1, iron ×2 | 0 | banco del rifugio |
| `haft_oak_pole` | oak_wood ×2 | 5 | banco del rifugio |
| `haft_reed_bundle` | reed ×3, rush ×2 | 0 | banco del rifugio |
| `haft_short_oak` | oak_wood ×1 | 0 | banco del rifugio |
| `haft_bone_grip` | ox_bone ×2, leather ×1 | 20 | artigiano |
| `haft_iron_chain` | iron ×4 | 40 | artigiano |
| `haft_forked_stick` | ash_wood ×1, leather ×1 | 0 | banco del rifugio |
| `haft_light_stock` | linden_wood ×2, iron ×1 | 50 | artigiano |
| `binding_leather_wrap` | leather ×1 | 0 | banco del rifugio |
| `binding_glue_rope` | hide_glue ×1, rope ×1 | 0 | banco del rifugio |
| `binding_iron_bands` | iron ×2 | 20 | artigiano |
| `binding_tarred_hemp` | hemp ×2, tar ×1 | 25 | artigiano |
| `binding_sinew_twist` | sinew ×2 | 30 | artigiano |
| `graft_lead_weight` | lead ×1 | 0 | banco del rifugio |
| `graft_heron_feather` | heron_feather ×2 | 0 | banco del rifugio |
| `graft_beeswax` | beeswax ×2 | 0 | banco del rifugio |
| `graft_pitch` | pitch ×2 | 0 | banco del rifugio |
| `graft_cedar_resin` | cedar_resin ×2 | 0 | banco del rifugio |
| `graft_copper_wire` | copper ×2 | 15 | artigiano |
| `graft_ox_horn` | ox_horn ×1 | 10 | artigiano |

## 7. Consumabili e kit del rilegatore

Il kit ha un limite per oggetto. Le cure sono poche e impegnate (I-74): bendarsi è un gesto di 1 s che si interrompe se Wren viene colpito. Bende e fumo si ricaricano gratis alla sosta fino al limite, come le fiaschette dei giochi d'azione: il giocatore non deve fare la spesa per curarsi. Tutto il resto si fabbrica al banco o si compra. Il limite sale con le borse cucite dall'artigiano (+1 per borsa, fino al massimo).

| Consumabile | Limite nel kit (base, massimo) | Come si ricarica | Effetto | Ricetta | Da |
| --- | --- | --- | --- | --- | --- |
| Bende | 3, 6 | gratis alla sosta fino al limite | ripristina 30% di Ink in 1 s; interrompibile | — | Stillmere |
| Rimedio d'erbe | 2, 4 | crafting | ripristina 40% di Ink in 8 s e toglie la febbre | herbs ×2 | Stillmere |
| Sacchetto di fumo | 2, 4 | gratis alla sosta fino al limite | nube di 4 m per 6 s: la creatura perde di vista Wren e rompe l'aggancio | — | Stillmere |
| Pallottole d'argilla | 10, 20 | crafting | munizione della fionda: marca la creatura per 3 minuti | clay ×1 | Stillmere |
| Palline di colore | 5, 10 | crafting | munizione della fionda: marca a vista per 10 minuti, si vede sulla mappa | clay ×1, common_ink ×1 | Stillmere |
| Esca | 2, 4 | crafting | attira una creatura secondo la sua abitudine scritta sulla pagina; senza la riga di abitudine non funziona | herbs ×1, rush ×1 | Stillmere |
| Offerta del racconto | 1, 1 | crafting dalla ricetta del dono | oggetto del mito per la via del patto (il cetriolo per il kappa); una per creatura | per creatura | Stillmere |
| Laccio da trappola | 1, 3 | crafting | trappola a terra: blocca 3 s una creatura piccola o una zampa di una grande | rope ×1, iron ×1 | Cedar Deep |
| Brodo caldo | 2, 4 | acquisto | per 5 minuti niente malus del freddo (Floe) | — | Floe |
| Dardi uncinati | 6, 12 | crafting | munizione della balestra: inchioda la parte per 3 s | ash_wood ×1, iron ×2 | Eight Vales |
| Tidewort (erba di marea) | 2, 2 | raccolta negli orti | masticata: la stamina si ricarica il 25% più in fretta per 4 minuti | — | Narrows |
| Limpetwort (erba patella) | 2, 2 | raccolta negli orti | masticata: presa in arrampicata +50% (5 → 7,5 s) e salita gratis +40% (2,5 → 3,5 s) per 5 minuti | — | Narrows |
| Harbour holly (agrifoglio del porto) | 2, 2 | raccolta negli orti | masticata: danni subiti −10% per 4 minuti | — | Narrows |

**I tonici degli orti** (approvati da Valerio il 29/12): se ne tiene uno alla volta, il nuovo prende il posto del vecchio; nessun bonus resta. Un tocco raccoglie, il tasto tenuto mastica subito; quelli nella borsa si possono mettere nella cintura dal banco. Le erbe curative restano materiale del *Rimedio d'erbe*.

Le borse del kit: borsa per bende (cuoio ×2, 30 monete) e borsa per il fumo (cuoio e filo cerato, 25 monete), comprabili fino al massimo della tabella.

**Le esche usano la pagina.** Un'esca funziona solo se la riga di abitudine della creatura è scritta: è un modo diretto per far valere *Know before you hunt*.

## 8. Valuta

Una moneta sola, poca, con il nome ancora da decidere: il nome provvisorio *chancery marks* dipende dalla Cancelleria ed è in sospeso.

| Entrate per terra | Monete | Stato |
| --- | --- | --- |
| Vendita di materiali trovati (al 25% del prezzo) | 60 | Pronto |
| Missioni secondarie | 120 | Pronto |
| Borse trovate nel mondo | 40 | Pronto |
| Gratitudine per pagina catalogata (10 per pagina, circa 5 pagine per terra) | 50 | Pronto: la paga viene da chi vive con la creatura, non dalla Cancelleria (§14) |

Entrate e prezzo degli oggetti maggiori crescono del 25% per terra; i materiali comuni costano sempre uguale.

| Uscite | Prezzo |
| --- | --- |
| Viaggio con il barcaiolo | 5 |
| Pasto | 3 |
| Pedaggio | 10 |
| Ferro, cuoio, filo cerato, colla, corda | 6, 4, 3, 3, 2 |
| Piombo, lino, inchiostro comune, carta | 5, 2, 4, 2 |
| Osso e corno di bue | 4, 8 |
| Canapa, rame, catrame, tendine, acciaio | 4, 8, 5, 6, 15 |
| Gradi dei pezzi | 30, 70, 100 |
| Oggetti maggiori dell'artigiano principale | 150-250, ×1,25 per terra |

Il risultato dello script: in ogni terra, dopo i gradi e i viaggi, restano monete per circa un oggetto maggiore su due o tre. Il giocatore sceglie, come vuole I-59.

## 9. Verifica

Lo script stampa, per ogni famiglia e ogni terra, i colpi leggeri e i secondi per azzerare la Resolve di una creatura minore con la build migliore attesa (pelle neutra). Gli obiettivi sono in secondi, perché i colpi cambiano per famiglia: da 3 a 9 secondi per una creatura minore e da 15 a 40 per un Warden, con attacchi continui. Nel gioco vero, con schivate e vie del racconto, il tempo reale è più lungo.

```text
Catalogo: 8 famiglie, 35 pezzi, 16 innesti, 10 regole di tag, 10 consumabili

Colpi leggeri per azzerare la Resolve (pelle coriacea, neutra), build migliore attesa per terra
famiglia              T1            T2            T3            T4            T5            T6            T7
pole         9.8c  4.0s    11.2c  4.6s    10.3c  4.3s     9.5c  3.9s    11.1c  4.6s    11.1c  4.6s    12.7c  5.2s  
blade       11.4c  3.8s    13.1c  4.3s    12.2c  4.0s     9.5c  3.1s    11.1c  3.7s    11.1c  3.7s    12.7c  4.2s  
twin        19.5c  5.8s    20.6c  5.3s    19.1c  5.0s    18.8c  4.9s    21.8c  5.7s    22.0c  5.7s    25.1c  6.5s  
maul                   -   6.4c  5.7s     5.9c  5.3s     5.8c  5.2s     6.8c  6.0s     6.8c  6.1s     7.8c  6.9s  
flail                  -             -   7.8c  4.9s     7.1c  4.5s     8.3c  5.3s     8.4c  5.3s     9.5c  6.1s  
hook                   -             -             -             -  12.6c  5.7s    12.7c  5.8s    14.5c  6.6s  
sling       19.5c 11.7s    22.3c 13.4s    20.7c 12.4s    19.0c 11.4s    22.1c 13.3s    22.3c 13.4s    25.4c 15.2s  
crossbow               -             -             -   5.1c 10.2s     5.9c 10.3s     6.0c 10.4s     6.8c 11.8s  
(c = colpi, s = secondi di attacchi leggeri continui; gli obiettivi sono in secondi, per tutte le famiglie da mischia)

tetto damage: massimo teorico +55% (innesti 30, regole 25), tetto +60%
tetto posture : massimo teorico +75% (innesti 50, regole 25), tetto +80%
tetto speed   : massimo teorico +33% (innesti 23, regole 10), tetto +30%
tetto guard   : massimo teorico +40% (innesti 40, regole 0), tetto +30%

Monete per terra (5 pagine catalogate, 3 complete: sconto 15% dall'artigiano)
  T1: entrate 270, gradi 0, viaggi 50, resta 220 = 1.1 oggetti maggiori, 1.3 con lo sconto, 2.3 a terra completa
  T2: entrate 338, gradi 90, viaggi 50, resta 198 = 0.8 oggetti maggiori, 0.9 con lo sconto, 1.9 a terra completa
  T3: entrate 405, gradi 0, viaggi 50, resta 355 = 1.2 oggetti maggiori, 1.4 con lo sconto, 2.4 a terra completa
  T4: entrate 472, gradi 210, viaggi 50, resta 212 = 0.6 oggetti maggiori, 0.7 con lo sconto, 1.7 a terra completa
  T5: entrate 540, gradi 0, viaggi 50, resta 490 = 1.2 oggetti maggiori, 1.4 con lo sconto, 2.4 a terra completa
  T6: entrate 608, gradi 300, viaggi 50, resta 258 = 0.6 oggetti maggiori, 0.7 con lo sconto, 1.7 a terra completa
  T7: entrate 675, gradi 0, viaggi 50, resta 625 = 1.2 oggetti maggiori, 1.5 con lo sconto, 2.5 a terra completa

Osservazioni fuori range:
  - blade terra 4: 15 s su un Warden (obiettivo 15-40 s)
```

L'unica osservazione è la lama del serpente nella quarta terra: con 15 secondi su un Warden sta proprio sul limite. È un'arma unica della storia, quindi va bene che sia forte.

## 10. Test di accettazione per il codice

Da scrivere in `tests/unit/weapons/` con GdUnit4:

1. Costruire con un pezzo mancante o incompatibile non cambia l'inventario e riempie `last_error`.
2. Costruire e poi smontare riporta l'inventario esattamente com'era, con gli stessi `PartInstance` e gli stessi contatori `wear_in`.
3. Due innesti uguali sommano le percentuali e non le moltiplicano.
4. Le statistiche non superano mai i tetti, anche con tre innesti e tutte le regole attive.
5. Una regola con lo stesso tag due volte (pesante + pesante) scatta solo con due componenti pesanti.
6. `CombatTypes.compute_damage` non arriva mai a zero con qualsiasi difesa.
7. Alzare il grado di un `PartInstance` non cambia il `.tres` né gli altri pezzi con lo stesso `part_id`.
8. Il kit si ricarica alla sosta solo per gli oggetti `FREE_AT_REST` e mai oltre il limite.
9. Un'esca senza la riga di abitudine scritta non attira la creatura.
10. Fabbricare un pezzo con materiali insufficienti non consuma nulla.

## 11. Cosa resta da fare

- **Sessione della trama**: la Cancelleria. Quando è decisa, si fissano il nome della moneta, la paga per pagina e le armi legate ad archivi e balestre.
- **Sessione del bestiario**: gli innesti dei Warden dalla seconda terra in poi e le offerte del racconto per ogni creatura con la via del patto.
- **Sessione di Wren**: la resa visiva della personalizzazione. Ogni arma ha quattro punti di aggancio (testa, manico, legatura, fino a tre innesti) e ogni pezzo è un modello separato che si monta su quei punti.
- **Prototipo**: le classi nuove e i test della sezione 10, partendo da `WeaponBench` e `PartInstance`.

### Domande aperte dal codice (22/12/2026)

Rimedio d'erbe, Laccio e Sweep sono in gioco. Dove il testo non basta il codice sceglie la lettura più prudente e la domanda resta qui: nessuna regola sopra è cambiata.

| Tema | Cosa manca | Cosa fa il codice adesso |
| --- | --- | --- |
| Sweep, due parti | La seconda parte toglie anche Resolve e postura? | No: perde forza solo la parte; Resolve e postura calano una volta |
| Sweep, sblocco | Lo sblocco con la prima pagina completa (§12) non è nel codice | Lo Sweep è subito disponibile, come colpo pesante |
| Laccio, creature grandi | Che cosa comporta avere una zampa bloccata, e che cosa succede alle creature medie? | Tiene solo le creature piccole; le altre ci passano sopra e il laccio resta teso |
| Laccio, durata e presa | Quanto resta a terra se nessuno ci cade? La creatura presa può attaccare? | Resta finché scatta; la creatura presa non si muove e non attacca, ma la postura non è rotta |
| Rimedio, febbre | La febbre è solo la nebbia che toglie stamina, non uno stato di Wren: che cosa toglie il rimedio? | Ridà il 40% di Ink in 8 s e basta |
| Munizioni della fionda | Scelta fatta (D-060): un tasto passa da una all'altra. Restano due domande: quanto danno fanno le palline di colore? Il segno sulla mappa vale solo per il colore? | Il colore fa 4 di danno come l'argilla, perché è fatto di argilla. L'argilla macchia il corpo e lascia impronte a terra per 3 minuti, senza segno sulla mappa; il colore macchia il corpo e mostra la creatura a vista, sulla minimappa e sulla mappa per 10 minuti. Un nuovo colpo fa ripartire il tempo. I segni non si salvano |
| Dardi della balestra | La balestra non ha ancora le mosse | I dardi restano solo modelli |
| Brodo caldo | Il malus del freddo di Floe non è ancora definito | Resta solo un modello |
| Bende, fumo ed esca | Il prototipo ha numeri diversi dal §7: bende 35 Ink in 3 s (qui 30% in 1 s), fumo 5 m per 8 s (qui 4 m per 6 s), esca senza la riga di abitudine | Invariati: da decidere quali numeri valgono |

Finché crafting e inventario non ci sono, rimedio e laccio si ricaricano alla sosta fino al limite base del kit.

### Scorte nel codice (22/12/2026)

La fase 1 del [piano dell'inventario](piano-inventario-abilita-collezionabili.md) è in `src/data/inventory/` (`Stores`, `PartInstance`, `WeaponInstance`, `MaterialData`, `ConsumableData`), salvata da `GameSession` sotto `stores`. I `.tres` di materiali e consumabili si rigenerano con `tools/balance/gen_inventory_resources.py`. Dei test del §10 sono coperti 1, 2, 3, 7, 8 e 10; restano tetti e regole di tag (4, 5), che cambiano il calcolo delle armi, e l'esca (9). Il grado di un pezzo si salva ma non cambia ancora le statistiche.

## 12. Progressione di Wren: il banco legge la pagina

Valuta e integra la proposta di Ispirazioni [proposte-progressione-wren.md](proposte-progressione-wren.md). L'idea regge ed è coerente con *Know before you hunt*: Wren non diventa più forte con le ore, diventa più informato, e l'informazione apre cose da fare. Non aggiunge livelli, punti, costi d'inchiostro o parti staccate (D-020, D-022, D-046).

### Cosa entra, cosa cambia, cosa no

| Punto della proposta | Esito | Perché |
| --- | --- | --- |
| Gli slot si aprono con le pagine **complete**, non catalogate | **Entra, con le soglie mie** | Base 3 slot (Technique, Stride, Sense) come oggi; gli slot di margine si aprono a **4, 12 e 24 pagine complete** invece di 8, 20 e 35 pagine riportate. La formula `1 + floor(pagine/4)` toglierebbe i tre slot tipizzati che danno forma alle build |
| La forma del Passage dipende dalla via usata | **Entra come variante** | Lo stato della pagina decide ancora la forza della forma (Catalogued, Annotated, Rewritten); la via usata (caccia, prova, patto, inseguimento) decide quale delle due varianti. È già così per Ḫumbaba (*Keeper's ward*: protegge nel patto, spaventa nella forza) e per il kappa (inchino o lotta) |
| Le righe come moneta di sblocco, una cosa per campo | **Entra, già nei dati** | Le categorie della pagina sono i campi della proposta: place = dove sta (`map_hint`), fear_respect = cosa teme (`prompt:tale_action`), appearance = punto debole (`highlight_part`), habit = abitudine, tale = racconto. "Una cosa per campo" vale per gli sblocchi di progressione (innesti, mosse, slot), non per gli aiuti che una riga dà in combattimento |
| Regola 1: un innesto da creatura si monta solo con la riga giusta | **Entra** | Solo per gli innesti da traccia (`needs_line`) e da dono (`needs_outcome`); teste, manici e legature restano liberi (D-023). Nella personalizzazione un innesto bloccato si vede in grigio con la categoria della riga mancante |
| Regola 2: la nota del pezzo rodato scrive una riga di battaglia | **Non entra** | Le righe vengono dal mondo, con almeno due vie pensate per ognuna. Una riga che si scrive usando un'arma abbastanza a lungo premia il grind, contro D-022. Il pezzo rodato tiene la sua nota sul pezzo, che nomina la creatura |
| Regola 3: la mossa speciale di una famiglia arriva con una pagina | **Entra** | Pole e Sling hanno la mossa dall'inizio; le altre la sbloccano con la prima pagina completa di una creatura che la "chiede" (tabella sotto). Se la pagina c'è già quando si trova la famiglia, la mossa c'è subito |
| Ritmo per atto, una novità di sblocco per terra | **Entra come regola di contenuto** | Da verificare terra per terra quando le schede saranno pronte |
| Danno con `bonus_tratti ≤ 0,15` | **Entra come tetto** | I tratti dei pezzi rodati arrivano al massimo a +12% sul danno (`worn_trait_damage_cap_pct`), dentro lo strato additivo con tetto +60% |
| Nessun costo nuovo di inchiostro | **Confermato** | Il bilancio dell'inchiostro dipende dalla Cancelleria (P-07) |
| Personalizzazione di Wren estetica | **Confermato** | Vestiti e accessori senza statistiche; contano solo i gradi e le tre varianti di resistenza del mantello |

Una **pagina completa** ha tutte le righe scritte, viste e udite. La riga dello squonk, che si scrive solo per scelta, conta se il giocatore l'ha scritta.

### Mossa speciale per famiglia

| Famiglia | Si sblocca con |
| --- | --- |
| Pole, Sling | dall'inizio |
| Blade | prima pagina completa di una creatura con almeno due parti rompibili |
| Twin tools | prima pagina completa di una creatura con una parte rompibile |
| Maul | prima pagina completa di una creatura grande con pelle coriacea |
| Flail | prima pagina completa di una creatura che carica |
| Hook and line | prima pagina completa di una creatura che nuota o vola |
| Crossbow | prima pagina completa di un Warden con difesa 20 o più |

### Verifica

`check_weapons.py` legge ora anche i file degli incontri: controlla che ogni `needs_line` e `needs_outcome` esista e trova la prima creatura che sblocca ogni mossa.

```text
Il banco legge la pagina (innesti da creatura)
  graft_hodag_spine        needs_line    hodag.tracks           ok
  graft_kappa_gift         needs_outcome kappa.bowed            ok
  graft_tarantasio_scale   needs_line    tarantasio.seen        ok
  graft_cedar_trace        needs_outcome humbaba.pact           ok

Mossa speciale di famiglia: prima pagina completa che la sblocca
  pole      dall'inizio
  blade     parts>=2                 tarantasio (terra 1)
  twin      parts>=1                 hodag (terra 1)
  maul      skin=tough,size=large    hodag (terra 1)
  flail     trait=charger            karkadann (terra 3)
  hook      trait=swims|trait=flies  kappa (terra 1)
  sling     dall'inizio
  crossbow  boss,defense>=20         humbaba (terra 2)

Slot di margine a 4, 12, 24 pagine complete (base 3)
```

Il Flail chiedeva uno sciame, ma le schede delle Hollow Plains non ne hanno (21/12/2026). La regola diventa **una creatura che carica** (tratto `charger`): nella sua terra è il karkadann, e la Whirl serve proprio a tenere lontano chi carica. Se il Bestiario aggiunge uno sciame, la regola può tornare com'era.

### Cosa deve fare il codice

- `Graft.needs_line` e `Graft.needs_outcome` (sessione di Wren, che li legge già dalle risorse degli innesti): `WeaponBench` rifiuta il montaggio se manca la riga, con il motivo `needs_line:<categoria>`.
- `Bestiary.is_complete(catalog, id)` e il conteggio delle pagine complete per gli slot di margine: da aggiungere quando arriva la schermata dei Passage.

## 13. Il mantello rilegato

Il mantello è l'unica armatura (meccaniche-di-gioco.md §6): cuoio, carta oleata e cuciture. Ha **4 gradi** che riducono il danno e **una fodera alla volta**, che si cambia alla sosta. L'aspetto di ogni fodera è già un vestito di Wren (`src/resources/equipment/outfits/`: default, fever, water, cold); qui ci sono i numeri. Dati in `armi-oggetti.json`, blocco `coat`.

```text
danno_subito = round(danno × (1 - riduzione_grado/100) × (1 - resistenza_fodera/100))
```

| Grado | Riduzione | Da | Materiali |
| --- | --- | --- | --- |
| 1 | 0% | Stillmere | il mantello dell'Archivio |
| 2 | 6% | Cedar Deep | 2 cuoio, 2 carta |
| 3 | 12% | quarta terra | 3 cuoio, 2 filo cerato |
| 4 | 18% | sesta terra | 3 cuoio, 2 tendine, 1 colla |

| Fodera | Vestito | Da | Materiali | Effetto |
| --- | --- | --- | --- | --- |
| Semplice | `default` | Stillmere | — | La stamina si ricarica il 10% più in fretta |
| Corteccia della febbre | `fever` | Stillmere | 2 erbe, 1 lino | Metà danno dal fiato di febbre; la nebbia toglie 4 di stamina al secondo invece di 8 |
| Cera d'api | `water` | Cedar Deep | 2 cera, 1 carta | Pioggia forte e acqua profonda pesano la metà sull'Inkweight (la pioggia forte arriva con l'indizio 7) |
| Pesante | `cold` | sesta terra | 2 cuoio, 2 canapa | Il freddo del Floe consuma la metà |

Regole:

- **La fodera è una scelta, non un accumulo.** Scegliere una fodera speciale significa rinunciare al +10% di ricarica della fodera semplice.
- **Il grado è un oggetto maggiore.** Ogni grado si compra dalla conciatrice della terra ed è uno dei suoi 2-3 oggetti maggiori (prezzo nella fascia di §8). Non aggiunge spese fuori dalla scelta, quindi il bilancio delle monete resta quello di §9.
- **Riduzione massima 18%.** Il mantello non rende mai Wren insensibile. I limiti del bilancio (un colpo non toglie più del 30% dell'Ink, ne servono almeno 4 per sbiadire) valgono anche senza mantello.
- **Niente statistiche dai vestiti.** Gli altri vestiti e accessori restano estetici (§12).

`check_weapons.py` controlla che ogni grado e ogni fodera si possano fabbricare nella loro terra. `check_boss_budget.py` mostra il danno subito con il mantello atteso contro Tarantasio e Ḫumbaba ([boss-non-letali.md](boss-non-letali.md) §4).

## 14. Ricompense delle pagine

Le pagine del Bestiario sono la cosa che Wren fa meglio di chiunque, quindi la ricompensa segue le pagine. La paga per pagina della §8 era in sospeso perché la pagava la Cancelleria. Qui la paga **chi vive con la creatura**: il villaggio, i barcaioli, i pastori. Così non dipende dal ruolo della Cancelleria (P-07). Il nome della moneta resta da decidere. I numeri stanno nel blocco `page_rewards` di [data/armi-oggetti.json](data/armi-oggetti.json).

### Tre gradini

| Quando | Ricompensa | Da chi | Perché |
| --- | --- | --- | --- |
| **Pagina catalogata**: l'incontro è risolto, con qualunque via | 10 monete, ×1,25 per terra giocata | la comunità che vive con la creatura | È la stessa cifra della vecchia paga: il bilancio della §9 non cambia |
| **Pagina completa**: tutte le righe scritte, viste e udite | un fascio di materiali comuni della terra (circa 12 monete) e il 5% di sconto sugli oggetti maggiori dell'artigiano di quella terra, fino a 4 pagine (20%) | chi ha raccontato la creatura a Wren, poi l'artigiano | Chi conosce le creature conosce anche chi lavora lì. Lo sconto rende la conoscenza utile senza dare forza in più |
| **Terra completa**: tutte le pagine della terra complete, Warden compreso | l'artigiano principale fa un oggetto maggiore a scelta senza monete, solo con i materiali | l'artigiano principale | Un premio per chi ha ascoltato tutti, una volta per terra |

Le ricompense di progressione già decise restano dove sono, nella §12: gli slot di margine a 4, 12 e 24 pagine complete, la mossa speciale di famiglia con la prima pagina completa che la chiede, e gli innesti da creatura che chiedono una riga o un esito.

### Regole

1. **Una volta sola.** Ogni ricompensa si prende una volta per pagina e non si ripete. Ricombattere una creatura non paga di nuovo (D-022).
2. **Nessuna parte del corpo.** Doni e materiali sono cose della gente del posto, mai pezzi della creatura (D-020).
3. **La via non conta.** Caccia, prova, patto o inseguimento pagano uguale. Le vie cambiano la variante del Passage, non le monete.
4. **Quello che si è preso resta.** Se una pagina perde righe dopo essere stata completata, le ricompense già date restano.
5. **La scala segue le terre giocate**, non il nome della terra: nell'atto II la seconda terra può essere Cedar Deep, le Hollow Plains o le Eight Vales.
6. **Lo sconto vale solo nella terra della pagina**, sugli oggetti maggiori del suo artigiano. Non si somma tra terre.

### Verifica

`check_weapons.py` usa ora `page_rewards`. Il modello di prova ha 5 pagine per terra, di cui 3 complete, e controlla che a terra completa non si possano comprare più oggetti maggiori di quanti l'artigiano ne abbia (al massimo 3).

```text
Monete per terra (5 pagine catalogate, 3 complete: sconto 15% dall'artigiano)
  T1: entrate 270, gradi 0, viaggi 50, resta 220 = 1.1 oggetti maggiori, 1.3 con lo sconto, 2.3 a terra completa
  T2: entrate 338, gradi 90, viaggi 50, resta 198 = 0.8 oggetti maggiori, 0.9 con lo sconto, 1.9 a terra completa
  T3: entrate 405, gradi 0, viaggi 50, resta 355 = 1.2 oggetti maggiori, 1.4 con lo sconto, 2.4 a terra completa
  T4: entrate 472, gradi 210, viaggi 50, resta 212 = 0.6 oggetti maggiori, 0.7 con lo sconto, 1.7 a terra completa
  T5: entrate 540, gradi 0, viaggi 50, resta 490 = 1.2 oggetti maggiori, 1.4 con lo sconto, 2.4 a terra completa
  T6: entrate 608, gradi 300, viaggi 50, resta 258 = 0.6 oggetti maggiori, 0.7 con lo sconto, 1.7 a terra completa
  T7: entrate 675, gradi 0, viaggi 50, resta 625 = 1.2 oggetti maggiori, 1.5 con lo sconto, 2.5 a terra completa
```

Con le pagine complete si compra in media un oggetto maggiore in più ogni tre terre. Con la terra completa se ne aggiunge uno, ma non si arriva mai a tutti e tre: la scelta della §8 resta.

### Cosa deve fare il codice

- `Bestiary.is_complete(catalog, id)`: già richiesto dalla §12.
- Un registro delle ricompense prese, per pagina, nel salvataggio del giocatore (`page_rewards_claimed`), così nessuna si prende due volte.
- Il prezzo degli oggetti maggiori dell'artigiano legge il numero di pagine complete della sua terra.

**Nel codice (24/12/2026):** `src/gameplay/items/page_rewards.gd` paga la pagina catalogata, dà il fascio di materiali della pagina completa alla bottega, applica lo sconto e il pezzo in dono a terra completa. Il registro è nell'`Arsenal`, salvato sotto `arsenal`. Vale per le terre con creature nella tabella `weapon_finds.json`: oggi Stillmere.

## 15. Dove si trovano le armi delle terre

Le armi delle tavole 49-81 hanno tre finiture: Stillmere, Eight Vales e Floe. Ognuna si trova **solo nella sua terra**, così la finitura racconta il posto. La tabella con luoghi, prezzi e contenuti è `src/resources/weapons/regional/weapon_finds.json`; ogni arma ha una fonte sola.

| Fonte | Per terra | Come | Regola di progetto |
| --- | --- | --- | --- |
| Lasciata nel mondo | 16 o 17 | Piantata a terra, in un ceppo, su uno zaino o una borsa, con le cose di chi l'ha lasciata; pulviscolo dorato, nessun segno sulla mappa | fonte `world` della §5 |
| Cassa lunga | 3 o 4 | Il coperchio si apre e resta aperto; ognuna tiene due armi, una lunga e una corta; le 40 monete di borse per terra stanno in 4 [fagotti](scrigni-e-ricompense.md) | fonte `world` della §5 |
| Nascondiglio | 1 | Un segno lo tradisce ([scrigni](scrigni-e-ricompense.md)); a Stillmere il rampino a mulinello, in Eight Vales il mazzafrusto a campana, al Floe il piccone del relitto, a Cedar Deep il maglio marchiatore, in Hollow Plains la lama di coltro, ai Narrows il lanciasagole, a Scrivenhold il compasso diviso | pezzo unico |
| Bottega | 23 o 24 pezzi comuni, divisi per famiglia | Da 35 a 65 monete | fonte `recipe` della §5 |
| Bottega, pezzi maggiori | 3 | 150, 200 e 250 monete, con sconto e dono della §14 | §8 e I-59 |

- **Prezzi**: crescono del 25% per terra **giocata** (§14, regola 5): l'ordine delle terre visitate è salvato.
- **Pezzi unici**: la lancia del Warden (tavola 80) è nella cassa della tana dell'hodag, il piccone del relitto (tavola 81) nel blocco di ghiaccio presso il relitto.
- **Pezzi unici delle altre quattro terre (27/12/2026)**: ognuno è un attrezzo di chi viveva lì, con la mossa della sua famiglia.

| Terra | Arma | Famiglia | Cos'era |
| --- | --- | --- | --- |
| Cedar Deep | maglio marchiatore | magli | martello dei tagliaboschi: un cuneo spacca, l'altra faccia stampa l'ascia sui tronchi |
| Hollow Plains | lama di coltro | lame | il coltello dell'aratro, consumato a mezzaluna dalla terra |
| Narrows | lanciasagole | balestre | due remi e una barra del timone: tirava una fune dalla barca alla rupe |
| Scrivenhold | compasso diviso | gemelle | compasso da mappe aperto in due: una metà ha l'arco graduato, l'altra la vite |

- **Il gancio da barca** al fuoco dei boscaioli (S06f) è la pertica con roncola prevista dal livello di Stillmere.
- **Scegliere le armi**: al banco di un rifugio, voce "Scegli le armi", con due posti per le mani e uno per la fionda. Un posto vuoto porta l'arma di partenza. I pezzi del calzolaio restano sulle armi di partenza.
- **Cinque famiglie nuove (24/12/2026)**: magli, mazzafrusti, ganci, gemelle e balestre, 30 per terra. In ogni terra 10 sono nel mondo, 3 o 4 nelle casse, le altre in bottega da 35 a 65 monete. Le mosse sono quelle della §4.
- **Come si portano**: un'arma riposta sta sulla schiena in una cinghia di cuoio della sua terra. Il mazzafrusto pende a testa in giù, le gemelle si incrociano. La posa di ogni famiglia è nella tabella `CARRIED` di `make_regional_resources.py`.
- **Balestre**: il dardo e la corda tesa si vedono solo quando l'arma è carica, e la corda torna indietro durante la ricarica.
- **Erba alta**: intorno a ogni arma lasciata nel mondo c'è un cerchio libero di 2,6 m, così si vede dal sentiero.
- **Mancano**: le finiture di Cedar Deep, Hollow Plains, Narrows e Scrivenhold per le armi comuni; di ognuna c'è solo il pezzo unico.
- **Economia**: con le missioni secondarie e la vendita dei materiali non ancora in gioco, in Stillmere si guadagnano 70 monete (tre pagine e quattro fagotti) delle 270 previste. Bastano per un pezzo comune o due; i maggiori restano lontani finché quelle entrate non arrivano, tranne quello in dono a terra completa.
