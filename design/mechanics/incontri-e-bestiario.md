# Incontri con le creature e sistema del Bestiario: specifica implementabile

21 dicembre 2026 · Specifica di design per il prototipo Godot · Estende le sezioni 3 e 4 di [meccaniche-di-gioco.md](meccaniche-di-gioco.md)

Questo documento trasforma gli incontri del vertical slice (hodag, kappa, Tarantasio, più la prova dell'uomo selvatico) e il Bestiario in dati e classi pronti per il codice. I numeri stanno in [data/incontri-slice.json](data/incontri-slice.json) e lo script [tools/balance/check_encounters.py](../../tools/balance/check_encounters.py) controlla le regole. Le tabelle degli incontri sono generate da quel file.

Fonti: la sceneggiatura e le pagine del Bestiario in `design/narrative/vertical-slice-script.md`, le arene in `design/levels/stillmere/stillmere-level-design.md` (sezione 4), le decisioni D-029, D-031, D-042 e D-046 in `docs/DECISIONS.md`, e il codice del prototipo (`CreatureData`, `AttackData`, `ResolveComponent`, `Bestiary`).

Skill usate: `game-bosses` (una riga per mossa con segnale, momento di impegno, difese, recupero e mosse successive; cambio di fase solo a fine azione).

**In sospeso, perché dipende dalla Cancelleria** (D-046, trama in revisione): la scena in cui il Redactor corregge l'hodag (4.4) e il passaggio del Redactor nella scelta sull'uomo selvatico (4.5). I dati qui sotto non li contengono.

## 1. Regole comuni a ogni incontro

1. **Tutte le vie portano alla Resolve a zero**, poi si tiene premuta la formula per 2 secondi. Se Wren viene colpito, la formula si interrompe.
2. **Le righe non cambiano la creatura** (D-046). Ogni riga scritta dà un aiuto: evidenzia una parte, mostra un luogo sulla mappa, fa comparire il prompt di un'azione del racconto, aggiunge un senso. **Le azioni del racconto funzionano anche senza la riga**: la riga dice solo che esistono e dove farle. Così *Know before you hunt* premia lo studio senza chiudere porte.
3. **Ogni riga ha almeno due vie** tra osservare, dedurre, combattere e ascoltare. Lo script lo controlla.
4. **Ogni attacco ha un segnale** con colore (bianco parabile, rosso da schivare), forma e suono. Gli attacchi da schivare hanno almeno 0,6 s di preparazione, ogni attacco lascia almeno 0,6 s di recupero per punire. Dopo `aim_cutoff` (60% della preparazione per i parabili, 45% per i rossi) la creatura non si gira più.
5. **Il cambio di fase** avviene solo alla fine dell'azione in corso.
6. **Perdere una caccia** (Wren sbiadisce o esce dal guinzaglio): la creatura torna alla tana e recupera metà della Resolve persa, e il taccuino scrive una riga su com'è andata (I-33). La riga nomina l'unico indizio che il giocatore non aveva trovato, senza rimprovero: per esempio "There was a lever on the overlook" (I-75).
7. **Gli esiti finiscono nel registro di fatti** con nomi stabili, gli stessi della sceneggiatura (`kappa_bowed`, `heard_gran`, `wild_man_choice`).

## 2. Hodag: la prima caccia

Arena S06e Cut Clearing, ellisse 76 × 60 m, 26 ceppi bassi, 6 tronchi, piste di carica di 12 m. Sosta R4 subito prima. Resolve 120, postura 80, pelle coriacea, difesa 10. È la creatura che insegna **la parata** (I-56).

### Righe della pagina

*As found*: "Savage."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `tracks` | appearance | seen | Horned, with a row of spines down its back. | **observe**: S06 Cut Woods, 3 ceppi con due solchi alla stessa altezza; **fight**:  | `highlight_part:spines`, `highlight_part:horns` |
| `smell` | place | seen | A sickening smell goes before it. | **observe**: scia d'odore sottovento alla tana, 15 m; **fight**: la prima volta che l'hodag arriva entro 4 m | `sense:smell_ring_15m` |
| `bellow` | habit | seen | Hides in marsh and cut woods. Bellows, but keeps away from those who fell the trees. | **observe**: radura S06e, il verso dalla tana; **listen**: Landing, taverna: il cartello della fiera; **deduce**: odore + solchi sui ceppi dove si taglia (appunti smell_zone + stump_gouges) | `map_hint:lair_S06g`, `prompt:tale_action:chop_stump` |

### Fasi

| Fase | Riga | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- | --- |
| 1 | *Savage.* | 100% di Resolve | Leggere il colpo di corna e pararlo | esce dalla tana, gira attorno ai ceppi, colpisce di corna | `hodag_gore`, `hodag_spine_sweep` |
| 2 | *Savage.* | 50% di Resolve | Leggere la carica da lontano e usare i tronchi | velocità ×1,3, carica dopo aver guardato la polla nera S06i | `hodag_gore`, `hodag_spine_sweep`, `hodag_charge`, `hodag_bellow` |

### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `hodag_gore` | Horn gore | 1 | bianco, parabile: abbassa la testa e raspa: bagliore bianco sulle corna, sbuffo | 0.7 s | 0.2 s | 0.8 s | 18 / 25 | parata, guardia, schivata | hodag_spine_sweep, pausa |
| `hodag_spine_sweep` | Spine sweep | 1 | bianco, parabile: si gira di fianco, le spine si alzano con un fruscio | 0.5 s | 0.25 s | 0.6 s | 12 / 15 | parata, guardia, schivata | hodag_gore, pausa |
| `hodag_charge` | Charge | 2 | rosso, da schivare: guarda la polla nera, poi bagliore rosso inchiostro e zoccoli che raspano due volte | 0.9 s | 0.75 s | 1.1 s | 24 / 40 | schivata, copertura piena | pausa 1,5 s (fianco scoperto) |
| `hodag_bellow` | Bellow | 2 | rosso, da schivare: si impenna e gonfia il petto: bagliore rosso; chi è entro 4 m barcolla | 0.8 s | 0.3 s | 0.9 s | 0 / 30 | schivata, copertura piena | hodag_charge |

### Azioni del racconto

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| La trappola dei boscaioli (M-01) | leva sul belvedere (-360,-168) mentre l'hodag è nel punto di caduta (-433,-184) | -40% | postura rotta per 3.5 s | `hodag_trapped` | riga bellow + missione M-01 |
| Il colpo d'ascia sul ceppo | colpo pesante su un ceppo entro 8 m dall'hodag | -10% | l'hodag indietreggia per 4 s e scopre il fianco (postura -30) | — | riga bellow: 'keeps away from those who fell the trees' |

### Esiti

| Esito | Condizione | Fatti |
| --- | --- | --- |
| catalogued | Resolve a zero e formula tenuta 2 s | `hodag_catalogued=true` |
| fled | Wren sbiadisce o esce dall'arena oltre il guinzaglio di 28 m — torna alla tana, recupera metà della Resolve persa, il taccuino scrive una riga su com'è andata (I-33) | `hodag_lost_hunt=true` |

## 3. Kappa: il patto

Arena S08b The Ford, raggio 16 m, barra di ghiaia 14 × 6 m (unico terreno piano, nessuna copertura), sasso dell'inchino a nord, sasso delle offerte. Sosta R2 prima. Resolve 90, postura 50, pelle morbida, difesa 5. È la creatura che insegna **a usare il racconto al momento giusto** (I-56): l'inchino vale solo mentre il kappa sfida.

### Righe della pagina

*As found*: "Drowns."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `seen` | appearance | seen | The size of a child. Green, beaked, web-handed, with a shell on its back and a dish of water on its head. | **observe**: dal sasso piatto della sponda nord, senza farsi vedere, al tramonto; **fight**: la prima presa nella lotta | `highlight_part:dish` |
| `bow` | fear_respect | seen | Bow to it and it must bow back. The dish empties and its strength goes. | **listen**: S08 guado, il mandriano (s2_ford); **observe**: palo BOW FIRST sulla sponda, più vecchio del villaggio | `prompt:tale_action:bow` |
| `cucumbers` | habit | seen | Fond of cucumbers, and of wrestling. | **listen**: S08 guado, il mandriano (s2_ford); **observe**: sasso delle offerte (0,332): bucce vecchie e un cesto rotto | `prompt:tale_action:leave_cucumber` |

### Fasi

| Fase | Riga | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- | --- |
| 1 | *Drowns.* | 100% di Resolve | Sfida o rispetto: inchinarsi o entrare in acqua | sta nel basso fondale e rotea le spalle come un lottatore (posa di sfida); se Wren entra nella barra di ghiaia la lotta comincia | `kappa_grab`, `kappa_shove`, `kappa_shell_spin` |

### Mosse (solo nella lotta)

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `kappa_grab` | Grab | 1 | rosso, da schivare: si accuccia e allarga le mani palmate: bagliore rosso; se prende, trascina verso la pozza profonda | 0.6 s | 0.3 s | 0.9 s | 10 / 20 | schivata, copertura piena | kappa_shove, pausa |
| `kappa_shove` | Shove | 1 | bianco, parabile: spinge il petto in fuori, bagliore bianco sulle mani | 0.45 s | 0.15 s | 0.6 s | 8 / 25 | parata, guardia, schivata | kappa_grab |
| `kappa_shell_spin` | Shell spin | 1 | rosso, da schivare: si butta sulla schiena con uno spruzzo: bagliore rosso, gira sul guscio | 0.7 s | 0.8 s | 1.0 s | 12 / 20 | schivata, copertura piena | pausa 1 s sulla schiena (piatto esposto) |

### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| L'inchino | gesto Inchino a 3-6 m dal kappa, di fronte, mentre è in posa di sfida e Wren non l'ha colpito negli ultimi 30 s | -100% | il kappa si irrigidisce e ricambia l'inchino; l'acqua esce dal piatto e si siede nel guado | `kappa_bowed` | riga bow: il gesto compare come prompt vicino al kappa |
| Il cetriolo sul sasso delle offerte | posare un cetriolo sul sasso delle offerte prima di entrare nella barra | -30% | il kappa lo mangia e batte le mani: la lotta parte con il 30% di Resolve in meno | `kappa_cucumber_left` | riga cucumbers |
| Il piatto che si rovescia | colpo pesante mentre il kappa barcolla (postura rotta): il piatto si inclina | -25% | parte dell'acqua esce; il kappa rallenta | — | riga seen: il piatto è evidenziato |
| Offesa: hit_after_bow | colpire il kappa dopo che ha ricambiato l'inchino | +50% | si rialza offeso: lotta per forza, l'inchino non funziona per 30 s | `kappa_offended` | — |

Il gesto **Inchino** è sempre nel menu dei gesti; con la riga `bow` scritta compare anche come prompt vicino al kappa. L'inchino non funziona se Wren l'ha colpito negli ultimi 30 secondi.

### Esiti

Due esiti veri (I-54): inchino o lotta. Entrambi riportano il kappa sulla pagina; solo l'inchino dà il dono (l'innesto `graft_kappa_gift` del catalogo armi) e la forma del Passage legata al patto.

| Esito | Condizione | Fatti |
| --- | --- | --- |
| bowed | via dell'inchino, Resolve a zero senza colpi | `kappa_bowed=true` |
| wrestled | Resolve a zero con la lotta — il kappa ride sul guscio e batte due colpi a terra (s2_kappa_after_fight) | `kappa_bowed=false`, `kappa_wrestled=true` |
| left | Wren esce dal guado senza finire — il kappa resta; la Resolve torna piena dopo 60 s | — |

## 4. Tarantasio: il grande scontro

Arena S10 The Sink, ellisse 340 × 280 m: bacino profondo, scarpata, piattaforma di acque basse, thin flats (110, 95), banco di approdo (150, 128), 7 isole di canne verdi, 5 di canne gialle, 4 relitti come coperture piene, 3 bracieri di fumo, 8 pali d'ormeggio. Sosta R3 al perch di Pim. Resolve 480, postura 200, pelle coriacea, difesa 15. Chiede **entrambi i verbi**: parare (fase 1) e usare il racconto (fase 3).

**Cambio di fase:** il cambio di fase scatta solo alla fine dell'azione in corso, con un'immersione di 3 s nel bacino profondo (finestra di respiro per il giocatore).

### Righe della pagina

*As found*: "Devours. Fouls the air. Kill."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `seen` | appearance | seen | A great water serpent. It lies in the shallows, among the reeds. | **observe**: dallo spit del santuario (150,190) con il cannocchiale, o dal barchino; **fight**: il primo affondo visto da vicino | `highlight_part:head` |
| `breath` | habit | seen | Its breath brings fever. The reeds yellow where it has breathed. | **observe**: canne gialle Y1-Y5 viste prima dello scontro; **listen**: Wild Man prima del lago (4.2): 'fever smell'; **fight**:  | `highlight_part:breath_sacs`, `outline:fever_zones` |
| `drain` | fear_respect | heard | It fears those who drain the marsh. Someone stopped it once, and afterwards the lake sank into the ground. | **listen**: rastrelliere, sera (4.1): il racconto di Gran; **listen**: Landing: il racconto dei barcaioli | `map_hint:thin_flats`, `prompt:tale_action:open_sluices` |

La riga `drain` è **udita**: nello slice Wren può ascoltarla ma non scriverla (l'unico gesto è Catalogue). Funziona già come indizio: mostra le thin flats sulla mappa e il prompt delle paratie.

### Fasi: tre domande

| Fase | Riga | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- | --- |
| 1 | *Devours* | 100% di Resolve | Leggere le increspature, schivare l'affondo, colpire la testa dopo | assalti dalle isole di canne verdi I1-I7; increspature 1,2 s prima dell'affondo | `t_reed_lunge`, `t_bite_pair`, `t_tail_slap` |
| 2 | *Fouls the air* | 66% di Resolve | Uscire dalla nebbia e usare fumo e fionda | soffia la nebbia di febbre dalle canne gialle (si allargano del 30%) e si sposta dentro; la nebbia toglie 8 stamina al secondo | `t_fever_breath`, `t_fog_lunge`, `t_bite_pair` |
| 3 | *Kill* | 33% di Resolve | Attirarlo nelle acque basse, dove si incaglia | si getta sulla riva del banco di approdo (150,128); se insegue Wren sulle thin flats si incaglia | `t_shore_slam`, `t_tail_sweep`, `t_beach_charge` |

### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `t_reed_lunge` | Reed lunge | 1 | bianco, parabile: increspatura sull'acqua 1,2 s prima, poi la testa esce dalle canne con bagliore bianco | 0.8 s | 0.25 s | 1.2 s | 22 / 35 | parata, guardia, schivata | t_bite_pair, immersione |
| `t_bite_pair` | Bite pair | 1 | bianco, parabile: apre le fauci due volte: due bagliori bianchi, ritmo lento-veloce | 0.55 s | 0.35 s | 0.9 s | 14 / 20 | parata, guardia, schivata | t_tail_slap, immersione |
| `t_tail_slap` | Tail slap | 1 | rosso, da schivare: la coda si solleva dall'acqua dietro di lui: bagliore rosso, spruzzo | 0.7 s | 0.3 s | 1.0 s | 18 / 30 | schivata, copertura piena | immersione |
| `t_fever_breath` | Fever breath | 2 | rosso, da schivare: gonfia le sacche del fiato (si illuminano di giallo), sibilo lungo: nube di 10 m che resta 20 s | 1.2 s | 2.0 s | 1.4 s | 6 / 0 | uscire dalla nube, fumo dei bracieri, rompere le sacche | t_fog_lunge |
| `t_fog_lunge` | Fog lunge | 2 | bianco, parabile: dentro la nebbia: solo il suono dell'acqua che si apre e un'ombra, poi bagliore bianco; sottotitolo 'Water parts' per l'accessibilità | 0.9 s | 0.25 s | 1.2 s | 20 / 35 | parata, guardia, schivata | t_bite_pair, immersione |
| `t_shore_slam` | Shore slam | 3 | rosso, da schivare: si alza fuori dall'acqua, ombra sulla riva: bagliore rosso | 1.0 s | 0.4 s | 1.4 s | 28 / 45 | schivata, copertura piena | t_tail_sweep |
| `t_tail_sweep` | Tail sweep | 3 | rosso, da schivare: la coda striscia sulla riva in un arco: bagliore rosso lungo tutta la coda | 0.85 s | 0.5 s | 1.1 s | 20 / 35 | schivata, copertura piena | t_beach_charge, pausa |
| `t_beach_charge` | Beach charge | 3 | rosso, da schivare: si ritira nel bacino, poi un'onda si alza verso Wren: bagliore rosso; se Wren è sulle thin flats l'onda si spegne e il drago si incaglia | 1.1 s | 0.9 s | 1.6 s | 30 / 60 | schivata, copertura piena | incaglio se thin flats, altrimenti immersione |

### Parti

| Parte | Rompibile | Effetto |
| --- | --- | --- |
| Testa | No | Punto debole dopo l'affondo |
| Sacche del fiato (2, 60 punti ciascuna) | Sì, con la fionda | La nebbia si dissolve per 20 s; Resolve -5% ciascuna; scrive la riga `breath` se manca |
| Coda (90 punti) | Sì | Niente più `t_tail_sweep` in fase 3 |

### Azioni del racconto

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| L'incaglio sulle thin flats | il drago entra nelle thin flats (110,95) inseguendo Wren o durante una beach charge | -10% | postura rotta per 8 s (danno doppio): chi lo sa salta quasi tutta la fase 3 | `tarantasio_stranded` | riga drain: le thin flats sulla mappa |
| Le paratie di drenaggio (D-029) | aprire le due paratie (60,195) e (-30,185) prima o durante lo scontro | +0% | l'acqua cala di 0,4 m e le thin flats si allargano del 40% | `sluices_opened` | riga drain |
| I bracieri di fumo di canna | accendere un braciere sulle isole I1, I3, I5 | +0% | disperde la nebbia in 12 m per 30 s | — | Pim dal perch: 'The yellow reeds!' |

### Esiti

| Esito | Condizione | Fatti |
| --- | --- | --- |
| catalogued | Resolve a zero sul banco di approdo e formula tenuta 2 s (s4_binding) | `tarantasio_catalogued=true` |
| fled | Wren sbiadisce — il drago torna nel bacino e recupera metà della Resolve persa; Wren riparte dalla sosta R3 | `tarantasio_lost_hunt=true` |

## 5. L'uomo selvatico: la prova

Niente combattimento. La prova ha tre passi: ascoltare senza parlare quando lo chiede, seguire il cervo come insegna (sblocca il tracciamento), poi nel 4.5 scegliere se catalogarlo leggendo la sua pagina con gentilezza o risparmiarlo. Il fatto `wild_man_choice` vale `"catalogue"` o `"spare"` e torna nel capitolo 9. Il passo 4.5 passa dal Redactor ed è in sospeso con la Cancelleria.

I primi passi sono costruiti (23/12/2026), con lo spavento per chi lo offende: [incontro-uomo-selvatico.md](incontro-uomo-selvatico.md).

## 6. Verifica dei dati

```text
hodag       via hunt  righe 3 attacchi 4 azioni del racconto 2 esiti 2
kappa       via pact  righe 3 attacchi 3 azioni del racconto 3 esiti 3
tarantasio  via hunt  righe 3 attacchi 8 azioni del racconto 3 esiti 2
wild_man    via trial righe 0 attacchi 0 azioni del racconto 0 esiti 2

Tempo per azzerare la Resolve (Resolve tolta al secondo in uno scontro vero)
  hodag          : senza racconto  1.4 min, con racconto  0.2 min, risparmio  89%
  kappa_wrestle  : senza racconto  1.2 min, con racconto  0.2 min, risparmio  80%
  tarantasio     : senza racconto  5.3 min, con racconto  1.1 min, risparmio  80%
  kappa (bow): Resolve a zero con un gesto, circa 0,1 min

Nessuna osservazione: tutte le regole rispettate.
```

Il tempo "in uno scontro vero" conta circa un colpo a segno ogni 6-8 secondi. Chi conosce il racconto risparmia dal 75 al 90% dello scontro: è la promessa di *Know before you hunt*. Il kappa con l'inchino si risolve in un gesto.

## 7. Classi Godot per gli incontri

Dati statici in `src/resources/encounters/`, codice in `src/gameplay/encounters/`. Le condizioni sono piccole Resource tipizzate, non stringhe da valutare, così si testano da sole.

| Classe | Campi | Note |
| --- | --- | --- |
| `EncounterData` (Resource) | `creature: CreatureData`, `way` (`HUNT`, `TRIAL`, `PACT`, `CHASE`), `arena_id`, `rest_before`, `phases: Array[EncounterPhase]`, `tale_actions: Array[TaleAction]`, `offences: Array[TaleAction]`, `outcomes: Array[EncounterOutcome]`, `leash_range` | Una per creatura |
| `EncounterPhase` | `index`, `page_line` (testo), `enter_at` (frazione di Resolve), `attacks: Array[AttackData]`, `question`, `speed_scale` | Sostituisce `phase_two_threshold` e `phase_two_speed_scale` di `CreatureData`, che restano come ripiego per le creature senza incontro |
| `TaleAction` | `id`, `display_name`, `condition: EncounterCondition`, `resolve_pct`, `stun_time`, `once`, `cooldown`, `effect_id`, `fact_id`, `signpost_line` | `resolve_pct` negativo abbassa, positivo è un'offesa |
| `EncounterOutcome` | `id`, `condition: EncounterCondition`, `facts: Dictionary`, `passage: PassageData`, `gift: Resource` | Il primo che si avvera vince |
| `EncounterCondition` (base astratta) | `func is_met(ctx: EncounterContext) -> bool` | Sottoclassi: `ZoneCondition` (creatura o Wren in un'area), `GestureCondition` (gesto, distanza, angolo), `CreatureStateCondition` (sfida, barcolla, incagliata), `RecentHitCondition`, `FactCondition`, `AllOf`, `AnyOf` |
| `AttackData` (esistente) | aggiungere `tell_id` (animazione e suono del segnale), `defenses` (flag), `next_moves: Array[StringName]` | `aim_cutoff`, `cooldown`, `min_phase`, `travel_speed` esistono già |
| `EncounterDirector` (Node, nell'arena) | `data`, `context`; ascolta `Events` e il `ResolveComponent` | Applica le azioni del racconto, cambia fase a fine azione, decide l'esito, scrive i fatti |
| `EncounterContext` (RefCounted) | Riferimenti a creatura, Wren, `Bestiary`, registro dei fatti, aree dell'arena, tempo dall'ultimo colpo | Passato alle condizioni: niente singleton, si testa con un contesto finto |

Il cervello LimboAI esistente (`CreatureBrain.build_hunter`) resta per la caccia. Il patto aggiunge un ramo in cima: `bt_is_challenging` (posa di sfida, ascolta il gesto) prima del combattimento.

## 8. Il Bestiario come Resource Godot

### Dati statici

| Classe | Campi | Note |
| --- | --- | --- |
| `CreatureData` (esistente) | aggiungere `land`, `curator_note` (mito reale e fonte), `whole_tale: Array[TaleVersion]`, `encounter: EncounterData` | `page_as_found` e `page_lines` esistono già |
| `PageLineData` (esistente) | aggiungere `category` (`APPEARANCE`, `PLACE`, `HABIT`, `FEAR_RESPECT`, `TALE`), `kind` (`SEEN`, `HEARD`), `routes: Array[DiscoveryRoute]`, `reveals: Array[StringName]` | `reveals` sono id che UI e incontri leggono: `highlight_part:spines`, `map_hint:lair_S06g`, `prompt:tale_action:bow`, `sense:smell_ring_15m` |
| `DiscoveryRoute` (base) | `kind` (`OBSERVE`, `DEDUCE`, `FIGHT`, `LISTEN`) | Sottoclassi: `ObserveRoute` (`clue_id`), `DeduceRoute` (`note_a`, `note_b`), `FightRoute` (`event`: `part_broken`, `parried`, `close_contact`, `grabbed`, `phase_reached`; `param`), `ListenRoute` (`source_id`: un dialogo, un cartello, un libro) |
| `NoteData` | `id`, `creature_id`, `text`, `source` | Un appunto del taccuino. Ogni osservazione produce un appunto, sempre un fatto diverso, mai un contatore (I-16) |
| `TaleVersion` | `id`, `teller`, `text` | Le versioni del racconto intero (barcaioli e Gran per Tarantasio) |
| `ClueSpot` (Node3D nel livello) | `clue_id`, `creature_id`, `radius`, `requires_unseen` | Un punto da osservare: tracce, scia d'odore, palo BOW FIRST |

### Stato del giocatore (salvato da `Bestiary.save_state`)

Il modello `Bestiary` esistente tiene già stato, righe e Passage. Si aggiunge:

| Campo | Contenuto |
| --- | --- |
| `notes: Array[StringName]` | Appunti trovati, in ordine |
| `heard: Dictionary[creature, Array[line]]` | Righe udite ma non ancora scritte (atto I) |
| `links: Array[[note_a, note_b]]` | Collegamenti tentati nel taccuino |
| `pending_links: Array` | Per i Warden: collegamenti in attesa del blocco di tre (I-32) |
| `facts` | Restano nel registro di fatti di `GameSession`, non nel Bestiario |

Metodi nuovi, tutti puri e testabili. Nel codice `route_completed` e `reveals_for` stanno nella classe statica `BestiaryDiscovery` (`src/gameplay/bestiary/bestiary_discovery.gd`), per tenere `Bestiary` sotto il limite di metodi pubblici di gdlint; le pagine sono `BestiaryPage` in `src/resources/bestiary/`, generate da `tools/scripts/gen_bestiary_pages.py`:

- `add_note(note_id)`: aggiunge un appunto; se completa una `DeduceRoute` di una creatura minore, scrive subito la riga.
- `try_link(note_a, note_b) -> LinkResult`: per le creature minori conferma subito (giusto o sbagliato); per i Warden mette in attesa e conferma solo quando ci sono tre collegamenti, dicendo quanti sono giusti.
- `hear_line(creature, line)`: segna una riga udita; dall'atto II si potrà annotare.
- `route_completed(route: DiscoveryRoute)`: chiamato da `ClueSpot`, dagli eventi di combattimento e dai dialoghi; trova la riga e la scrive con `add_line` (che esiste già ed emette `Events.page_line_unlocked`).
- `reveals_for(creature) -> Array[StringName]`: unione dei `reveals` delle righe scritte. UI, lock-on e `EncounterDirector` leggono solo questo.

### Come arrivano le vie al modello

| Via | Chi la segnala | Evento |
| --- | --- | --- |
| Osservare | `ClueSpot`, quando Wren resta nel raggio 1,5 s senza essere visto | `Events.clue_observed(clue_id)` |
| Dedurre | Il taccuino, quando il giocatore collega due appunti | `Bestiary.try_link` |
| Combattere | `ResolveComponent`, `BreakablePart`, `Guard` | `Events.part_broken`, `Events.parried`, `Events.phase_changed` |
| Ascoltare | Dialogue Manager, con una mutazione `do Bestiary.hear_line(...)` o `do Bestiary.route_completed(...)` | Gli hook `Slice.add_line` della sceneggiatura diventano queste chiamate |

### Interfaccia

Il Bestiario si apre come un libro (schermata della sosta e tasto dedicato in esplorazione). Alla sosta è la prima delle quattro schede del libro del rifugio: Pagine, Banco, Kit, Mappa (I-76). Una pagina per creatura, divisa per terra e ambiente.

| Zona della pagina | Contenuto | Regola |
| --- | --- | --- |
| In alto | Nome e disegno (abbozzo dove la pagina è tagliata, completo dove le righe ci sono) | Il disegno è solo sulla pagina: la creatura nel mondo non cambia (D-046) |
| Testo | *As found* in living ink, righe viste in inchiostro comune nella grafia di Wren, righe udite a margine e sbiadite | Ogni riga mancante è un segnaposto con la sola categoria (I-38) |
| Margine destro | Appunti del taccuino in attesa | Si trascinano uno sull'altro per collegarli; i Warden mostrano il contatore del blocco di tre |
| In basso | Passage con le tre forme (solo la prima attiva nell'atto I) | |
| Retro della pagina | Nota del curatore in un'altra grafia, versioni del racconto quando udite | |
| Sempre | Lettura ad alta voce della pagina | Anche funzione di accessibilità |

Accessibilità: ogni riga nuova si annuncia con un suono, una vibrazione leggera e una scritta "New line: [categoria]" per 3 s, mai a centro schermo durante il combattimento. Il collegamento degli appunti si fa anche con due pressioni, senza trascinare.

## 9. Test di accettazione

In `tests/unit/encounters/` e `tests/unit/bestiary/` con GdUnit4:

1. L'inchino abbassa la Resolve del kappa a zero solo in posa di sfida, a 3-6 m, di fronte, e non nei 30 s dopo un colpo di Wren.
2. Colpire il kappa dopo che ha ricambiato l'inchino alza la Resolve del 50% e scrive `kappa_offended`.
3. Il cambio di fase di Tarantasio non avviene mai durante un attacco: con la soglia superata a metà affondo, la fase cambia alla fine del recupero.
4. L'incaglio sulle thin flats rompe la postura per 8 s e non si ripete prima di 25 s.
5. Una `DeduceRoute` con i due appunti giusti scrive la riga subito per l'hodag; per un Warden la conferma arriva solo al terzo collegamento.
6. `reveals_for("hodag")` contiene `highlight_part:spines` solo dopo la riga `tracks`.
7. Le azioni del racconto funzionano anche senza la riga: la trappola M-01 abbassa la Resolve dell'hodag anche con la pagina vuota.
8. Perdere la caccia riporta l'hodag alla tana con metà della Resolve persa e aggiunge un appunto.
9. Il salvataggio e il caricamento del Bestiario conservano appunti, righe udite, collegamenti in attesa e righe scritte.
10. Lo script `check_encounters.py --strict` passa sui dati del slice.

## 10. Cosa resta da fare

- **Interfaccia del Bestiario**: la versione minima legge la Resource (`BestiaryPageText` in `src/ui/bestiary/`): righe scritte, righe udite non ancora scritte, segnaposto con la sola categoria (I-38), collegamenti in attesa dei Warden e taccuino. Screenshot in `production/qa/evidence/bestiary/` (04-06). Il testo degli appunti oggi è la nota di design in italiano (`where`): la Narrativa deve scrivere il testo in inglese che il giocatore legge.

- **Trama**: Redactor e Cancelleria nelle scene 4.4 e 4.5.
- **Prototipo**: le classi delle sezioni 7 e 8 e i test della sezione 9, partendo da `EncounterDirector` per il kappa (il più piccolo) e dall'estensione di `PageLineData`.
- **Audio**: i segnali delle mosse hanno bisogno di un suono ciascuno; l'elenco è nella colonna "Segnale".
- **Level design**: i `ClueSpot` di ogni riga sono già nei luoghi della sezione 3 del documento di Stillmere; vanno posati nel blockout.
