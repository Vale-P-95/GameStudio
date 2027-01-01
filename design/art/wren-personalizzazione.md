# Wren: personalizzazione e look di presentazione

> **Archiviato il 30/12/2026 (D-099).** Descrive la fase iniziale superata e non fa testo. Oggi vale la [pagina di Wren](../../docs/stato/wren.md).

> **In pausa dal 27/12/2026.** Wren ha un solo vestito e una sola spada (D-076), è un uomo di 20 anni (D-071) alto 1,80 m (D-080). Questo documento riguarda il modello precedente, ancora nel gioco.

21 dicembre 2026 · Autore: sessione "Personalizzare Wren con armi e vestiti" · Stato: **bozza, modelli dai concept in gioco**

Fonti: aspetto di default approvato in D-047 (variante H), `design/art/art-direction.md` (§3 Wren, palette, budget), catalogo armi in `design/mechanics/data/armi-oggetti.json`, sistema di montaggio in `src/gameplay/player/equipment/` (PR 132, 146, 158). Questo documento mostra cosa si può già combinare in gioco. Non decide statistiche: quelle restano della sessione Meccaniche.

## Cosa si può cambiare oggi

| Elemento | Dove vive | Quante varianti | Note |
| --- | --- | --- | --- |
| Arma, per famiglia | `src/resources/weapons/parts/`, modelli in `assets/art/3d/weapons/parts/` | 8 famiglie, 35 pezzi (testa, manico, legatura) | Il modello si costruisce dai tre pezzi; le armi gemelle vanno in entrambe le mani |
| Innesti | `src/resources/weapons/grafts/` | 16, fino a tre per arma | Gli innesti da tracce e doni restano bloccati (grigi nella schermata) finché Wren non scrive la riga (`needs_line`) o raggiunge l'esito (`needs_outcome`) |
| Animazioni per famiglia | clip `<Famiglia>_Idle` e `_Attack` nel GLB di Wren, `PlayerAnimator.FAMILY_IDLES` | 8 famiglie, 20 clip | Impugnatura a pugno: l'arma esce dal lato del pollice. Script: `assets/art/3d/characters/wren/scripts/wren_weapon_clips.py` |
| Mantello | `src/resources/equipment/outfits/` | 4: di default, acqua, febbre, freddo | Dal 21/12 ogni mantello è un corpo vestito intero (`body_scene`) fatto dal concept e legato alle ossa di Wren; le tre varianti portano la resistenza già nel catalogo |
| Usura per terra | `src/resources/equipment/wear/`, texture in `assets/art/3d/characters/wren/wear/` | 7, una per terra | Fango di Stillmere, resina di Cedar Deep, sole e polvere delle Hollow Plains, graniglia d'ardesia delle Eight Vales, sale dei Narrows, brina del Floe, inchiostro e fuliggine di Scrivenhold, con le palette di `art-direction.md`. Strato di dettaglio sopra qualunque mantello; solo estetica. Script: `wren_land_wear.py` |
| Accessori | `src/resources/equipment/accessories/` | 4: cappello cerato, berretto di pelliccia, maschera di corteccia, kit del rilegatore | Agganciati alle ossa; solo estetici |
| Armi riposte | `EquipmentRig.show_weapons()` | schiena e fianco | L'arma attiva in mano, le altre riposte sul corpo |

## Schermata di personalizzazione

`src/ui/customization/customization_screen.tscn`, "Binder's bench". A sinistra si scelgono famiglia, testa, manico, legatura, tre innesti e mantello, con le statistiche calcolate dall'arma montata. A destra Wren ruota su un piatto girevole; si trascina col mouse per girarlo. Per ora è solo anteprima: non scrive nell'equipaggiamento del giocatore. Le famiglie senza moveset sono marcate come non ancora giocabili.

![Schermata di personalizzazione](../../production/qa/evidence/wren-customization/01-schermata-personalizzazione.png)

## Sei look di presentazione

Render dal modello di gioco in Godot (`tools/godot/render_wren_looks.tscn`), stessa luce e sfondo carta per tutti. Nessun credito Higgsfield usato.

![Tavola dei sei look](../../assets/art/concept/characters/wren/looks/wren_looks_tavola.jpg)

| # | Look | Mantello | Arma (testa / manico / legatura) | Innesto | Immagine |
| --- | --- | --- | --- | --- | --- |
| 1 | Apprendista | di default | puntale di ferro / pertica di frassino / spago cerato | — | `looks/wren_look_1_apprentice.png` |
| 2 | Palude | acqua | roncola / pertica di quercia / canapa catramata | cera d'api | `looks/wren_look_2_marsh.png` |
| 3 | Febbre | febbre | lesina gemella / impugnatura d'osso / tendine | dente di luccio | `looks/wren_look_3_fever.png` |
| 4 | Freddo | freddo | mazzuolo / manico corto di quercia / fasce di ferro | corno di bue | `looks/wren_look_4_cold.png` |
| 5 | Cacciatore | di default | dardo da balestra / calcio da caccia / fascia di cuoio | penna d'airone | `looks/wren_look_5_hunter.png` |
| 6 | Barcaiolo | acqua | arpione a uncino / corda di canapa / spago cerato | scaglia del Tarantasio | `looks/wren_look_6_boatman.png` |

Le immagini sono in `assets/art/concept/characters/wren/looks/`.

## Direzione fantasy medievale (21/12/2026)

Valerio ha giudicato troppo basici armi, look e oggetti fatti finora (geometria primitiva in Blender). Si rifanno partendo da concept Higgsfield in stile fantasy medievale, nello stile del libro vivente, con il look H come riferimento. Le tre tavole sono la base dei modelli 3D dell'ondata 2.2 del piano consumi:

- Armi, una per famiglia: `assets/art/concept/characters/wren/fantasy/wren_armi_fantasy.jpg`. Glaive col roncolo per l'asta, falcione per la lama, coppia di pugnali da legatore, maglio di quercia cerchiata, correggiato da trebbia, arpione con rampino, fionda di cuoio, balestra da caccia in tiglio.
- Quattro outfit: `wren_outfit_fantasy.jpg`. Giacca rilegata con farsetto imbottito, cintura, bracciali e fasce alle gambe; Fever con mantellina a scaglie e maschera di panno e corteccia; Water in tela cerata con cappello a tesa larga e stivaloni; Cold in feltro con pelliccia, colbacco e lanterna.
- Oggetti rapidi e accessori: `wren_oggetti_fantasy.jpg`. Esca in garza, vaso di fumo in terracotta, cetriolo su vassoio di foglie, bende con vasetto di unguento; astuccio per pergamene, corno da inchiostro, lanterna di corno, bussola a meridiana.

Ogni arma ha una sola riga d'inchiostro d'oro vicino all'impugnatura: è l'unico tocco magico. Le teste e le impugnature restano quelle dei cataloghi: cambia la fattura, non la famiglia.

### Stato dei modelli (21/12/2026)

- Armi: i 35 pezzi rifatti con `assets/art/3d/weapons/scripts/build_weapon_parts_v2.py` (PR 221), e di nuovo il 23/12/2026 insieme ai 16 innesti con `build_weapon_parts_v3.py` (confronto in `production/qa/evidence/armi-v3/`).
- Oggetti rapidi: rifatti con `assets/art/3d/props/quick_tools/build_quick_tools_v2.py`.
- Outfit: `assets/art/3d/characters/wren/scripts/build_outfit_v2.py` aggiunge cintura da scrivano, bracciali allacciati, mantellina a scaglie, mantella cerata, parabracci di canne, corda e galleggiante, scialle di lana e lanterna di corno, e rifà cappello cerato, berretto di pelliccia e maschera. Ogni outfit li monta come accessori (`src/resources/equipment/outfits/`): giacca rilegata con cintura e bracciali; Fever con mantellina, maschera e bracciali; Water con mantella, cappello, parabracci, corda; Cold con scialle, berretto e lanterna.
- Corretto l'orientamento degli accessori: l'offset nei `.tres` era la rotazione di riposo dell'osso invece della sua inversa. Su testa e bacino lo scarto era piccolo (5 e 30 gradi), sugli avambracci era evidente. Ora lo script stampa l'offset giusto.
- Tessuti: mantellina a scaglie (Fever), mantella cerata (Water) e scialle di lana (Cold) hanno uno scheletro proprio con 8 catene radiali da 2 ossa (`CLOTH-root`, `CLOTH-k.1`, `CLOTH-k.2`), pesato da `build_outfit_v2.py`. In gioco `src/gameplay/player/equipment/cloth_rig.gd` (ClothRig) monta uno `SpringBoneSimulator3D` con una impostazione per catena e 4 capsule sulle braccia di Wren, aggiornate a ogni frame. Rigidità, attrito, gravità e raggio stanno nell'`Accessory` (`cloth_stiffness`, `cloth_drag`, `cloth_gravity`, `cloth_radius`). Costo pensato per la GTX 1660: 16 ossa per mantello, 4 collisori, nessuna simulazione di stoffa per vertice. Prova: `production/qa/evidence/wren-cloth/`.
- Import in ambiente pulito: `project.godot` disattiva l'import dei `.blend` (`filesystem/import/blender/enabled=false`). Senza Blender installato Godot interrompeva l'import di tutte le scene, `.glb` compresi, appena trovava un `.blend`. I `.glb.import` degli oggetti rapidi e dei nuovi accessori sono ora nel repo.
- Accessori del catalogo concept, rifatti dalle tavole multivista con Hunyuan 3.1 e texture 4K (metodo D-051): lanterna di corno sul fianco sinistro (`acc_horn_lantern`), corno da inchiostro sul fianco destro (`acc_ink_horn`), astuccio per pergamene di traverso sulla schiena (`acc_scroll_case`). Sono `.tres` in `src/resources/equipment/accessories/`, quindi il catalogo li carica da solo; nessun outfit li monta ancora. La cintura da scrivano ha già un suo corno piccolo, quindi i due insieme mostrano due corni. La bussola a meridiana è un oggetto del kit (`assets/art/3d/props/wren_kit/prop_compass.glb`, 8 cm, aperta), come astuccio e corno sciolti (`prop_scroll_case.glb`, `prop_ink_horn.glb`). Confronti: `production/qa/evidence/wren-oggetti/`.
- Pertica intera (`wpn_hero_punt_pole.glb`): la mostra la sessione del prototipo quando l'arma ha le parti di serie (PR 265).
- Volto (21/12/2026, regola Volto libero): sui quattro outfit i bordi delle ciocche che avevano preso il colore della pelle sono ricolorati come i capelli; sul modello base è levigata anche la pelle (cuneo accanto al naso, cucitura sulla guancia, macchie sulla fronte). Solo texture, mesh e clip invariate (`assets/art/3d/characters/wren/scripts/face_cleanup/`). Sugli outfit di base e del freddo la ciocca che scendeva sull'occhio destro è tolta dalla mesh (`strand_cut.py`). Prove: `production/qa/evidence/wren-volto/`.
- Testa dalla base (21/12/2026, regola Volto dalla base): sui quattro outfit la testa è di nuovo quella della base Higgsfield grezza, con geometria e texture originali, senza bake né ritocchi. Gli occhi sono quelli dipinti della base: quelli modellati non coincidevano e davano un occhio doppio. Sostituisce i ritocchi di texture della riga sopra sugli outfit (`assets/art/3d/characters/wren/scripts/head_from_base/`, prove `production/qa/evidence/wren-volto/05..07`).
- Mascella sulla testa (21/12/2026): la testa delle basi Hunyuan è più grande di quella di Wren, e la mascella cadeva nella zona dell'osso del collo, quindi il mento si stirava quando la testa girava. `graft.py` ora trova il mento dal profilo del volto e, sopra un piano dal mento alla nuca, lega la testa solo a `DEF-head` (2 cm di raccordo). Toglie anche i frammenti staccati della base grezza (sotto il 3% delle facce della testa). Rifatto su tutti e sette gli outfit; prova: `production/qa/evidence/wren-volto/08-mascella-sulla-testa-in-gioco.jpg`.
- Tre nuovi look (21/12/2026): `outfit_cedar` (Cedar forager's jacket: giacca di tela cerata rosso cedro, mantellina verde muschio, vasetti di resina), `outfit_narrows` (Narrows deck vest: gilet di tela oleata verde mare, camicia di lino, fascia corallo, cintura di corda, astuccio del cannocchiale), `outfit_scriven` (Scrivenhold clerk's coat: cappotto lungo blu inchiostro con filetti rosso ceralacca, bottoni d'ottone, sigillo e boccetta d'inchiostro). Tavole in `assets/art/concept/characters/wren/riferimenti-3d/ref_outfit_{cedar,narrows,scriven}.jpg`, prompt in `assets/ai-generated/prompts/wren-nuovi-look-2026-12-21.md`. Metodo D-051, pipeline 4K (60.000 tris per il corpo), rig_outfit_body.py, testa dalla base tagliata a 1,28 m (45.000 tris). Confronto con le tavole: `production/qa/evidence/wren-look-nuovi/`. Compaiono da soli nella schermata di personalizzazione, che legge la cartella degli outfit.
- Vestiti in movimento (22/12/2026, seconda versione): la prima correzione (PR 314) cancellava le facce che si stiravano e lasciava maniche strappate e la mano sinistra rovinata. Ora non si toglie nessuna faccia: `scripts/fix_arm_weights.py` separa braccia e busto misurando la distanza lungo la superficie e corregge solo i pesi (comprese le dita finite sul gomito); `scripts/head_from_base/seal_collar.py` lega baveri e cappucci al busto invece che alla testa, così non si strappano quando Wren si volta; `scripts/clean_hidden_paint.py` toglie le macchie nere sotto le maniche, il gilet dipinto sulla manica di Narrows e irrigidisce la borsa. Rifatto sui sette outfit. Prove: `production/qa/evidence/wren-movimento/05-maniche-borse-e-macchie-corrette.jpg`. Limite rimasto: sui cappotti lunghi il davanti passa tra le gambe in guardia bassa (servirebbero ossa dei lembi con SpringBone).
- Volto e luce (22/12/2026): il viso scuro nelle foto di prova dipendeva dalla scena, che illumina Wren da dietro con poca luce ambiente. La pelle della texture è chiara: sulle guance 171, 113, 95 nel look di base e 207, 136, 105 su Narrows, contro 209, 135, 103 del concept illuminato. Con il preset `morning_hodag` di Stillmere il viso è luminoso. I primi piani si fanno con `tools/godot/capture_face.gd ... day`. Prova: `production/qa/evidence/wren-volto/09-volti-luce-stillmere-e-concept.jpg`.
- Sopracciglia di Cedar Deep, Narrows e Scrivenhold (22/12/2026): nella base il disegno era spostato rispetto al rilievo e restava un bordo chiaro. `scripts/head_from_base/brow_colour.py` colora il rilievo lungo il suo spigolo, senza toccare la texture.
- Accessori dei nuovi look (22/12/2026): tre dei nove concept sono in 3D e montati sul loro outfit: cappuccio di Cedar Deep (`acc_cedar_cowl`), cappello cerato di Narrows (`acc_narrows_hat`), cartella di Scrivenhold (`acc_scriven_case`). Metodo D-051, texture 4K. Prova: `production/qa/evidence/wren-look-nuovi/04-tre-accessori-in-gioco.jpg`. Gli altri sei restano concept finchè Valerio non ha visto questi (`assets/art/concept/characters/wren/accessori/`).

## Nuovi vestiti di base (23/12/2026, approvati)

Il cappotto chiaro di base non convince Valerio, che chiede alternative che non falsino le proporzioni del corpo. Sei proposte aderenti, senza volumi su busto e spalle e con le gambe libere, in due tavole: `assets/art/concept/characters/wren/vestiti-base/`. 1 giacca corta ocra, 2 farsetto allacciato, 3 tunica incrociata, 4 maglione con imbracatura, 5 giacca con due code, 6 casacca da palude. Valerio le ha approvate entrambe (23/12) e vuole il 3D da zero: proporzioni e struttura in [wren-proporzioni-nuovo-3d.md](wren-proporzioni-nuovo-3d.md). Il cappotto attuale resta come provvisorio.

**In gioco dal 24/12/2026 (D-066).** Vestito 1 (`outfit_default`, giacca corta ocra) sostituisce il cappotto; vestito 2 (`outfit_laced`, farsetto allacciato di lana salvia) si sceglie dalla personalizzazione. Stesso corpo, stessa testa, stesse mani e accessori (borsa con libro, cintura, boccette) sullo scheletro H; lo sporco delle terre copre entrambi. Script: `assets/art/3d/characters/wren/scripts/outfits_h/`. Prove: `production/qa/evidence/wren-vestiti-base/`. I vestiti 3, 4, 5 e 6 sono fermi per scelta di Valerio.

## Modelli 3D dai concept (21/12/2026, sostituiscono quelli da script)

Valerio ha giudicato "orrendi" i pezzi costruiti via script. Armi, outfit e oggetti rapidi si rifanno con il metodo delle creature approvate (regola qualità 3D):

1. pezzo isolato dalla tavola concept approvata e riferimento pulito con Higgsfield (`assets/art/concept/characters/wren/riferimenti-3d/`);
2. base image-to-3D con Meshy per la forma e Tripo per la pelle (D-083);
3. rifinitura con `tools/creature_pipeline/`: decimazione con zone protette, UV, bake 4K, LOD, QA ed export;
4. preparazione per il gioco e confronto col concept a colori pieni, nessun contorno disegnato (D-078).

Prompt e job: `assets/ai-generated/prompts/wren-3d-dai-concept-2026-12-21.md`; registro in `AI_ASSET_LOG.md`.

- **Outfit**: `assets/art/3d/characters/wren/outfits/wren_outfit_{default,water,fever,cold}.glb`. Sono corpi vestiti interi in posa A. `scripts/rig_outfit_body.py` abbassa le braccia del rig di Wren fino alla posa del modello, trasferisce i pesi dal corpo di Wren e salva quella posa come riposo di una copia dello scheletro (stessi nomi e ordine delle ossa). In gioco `EquipmentRig._apply_body_scene()` monta la mesh sotto lo `Skeleton3D` di Wren come `OutfitBody` e nasconde il corpo base: la `Skin` del glTF porta le sue pose di bind, quindi le animazioni di Wren lo muovono senza ritocchi. `Outfit.body_scene` è il nuovo campo; gli accessori separati non servono più per questi quattro.
- **Armi**: `assets/art/3d/weapons/hero/wpn_hero_*.glb`, una per famiglia (alabarda, spada, coltello, lesina, maglio, correggiato, rampino, fionda, balestra). `scripts/prepare_hero_weapon.py` trova l'asse lungo, mette la testa su +Y e l'impugnatura all'origine, alla lunghezza reale. `Weapon.hero_scene` sostituisce il montaggio dai tre pezzi; oggi lo usano la roncola (`pole_billhook.tres`) e la fionda (`leather_sling.tres`). Le altre famiglie non sono ancora giocabili: i modelli sono pronti per quando avranno un'arma di catalogo.
- **Oggetti rapidi**: `assets/art/3d/props/quick_tools/tool_*.glb` sostituiti dai modelli nuovi (`prepare_quick_tool_v3.py`, stesse dimensioni di prima).
- **Primo lotto di nuove armi e oggetti** (21/12/2026, catalogo di `design/mechanics/armi-oggetti-valuta.md`): Lama del serpente, Forcone da palude, Pestello da cartiera e Ago e tagliafilo in `weapons/hero/`; Rimedio d'erbe, Laccio da trappola, Palline di colore e Brodo caldo in `props/quick_tools/`. Metodo D-051 con texture 4K. Il Forcone è già un'arma (`marsh_fork.tres`), non ancora nell'equipaggiamento di partenza; gli altri modelli aspettano la famiglia giocabile o il comportamento dell'oggetto. Prove: `production/qa/evidence/wren-armi-oggetti-lotto1/`.
- **Secondo lotto** (21/12/2026): Falcetto e Arpione da pescatore in `weapons/hero/`; Pallottole d'argilla e Dardi uncinati, come scorta da tenere in mano o alla cintura, in `props/quick_tools/`. Stesso metodo, base dalla sola vista di fronte. La famiglia `hook` non è ancora giocabile; per le munizioni manca il legame con `head_clay_shot` e `head_barbed_bolt`. Prove: `production/qa/evidence/wren-armi-oggetti-lotto2/`.
- **Lame giocabili** (22/12/2026): famiglia `blade` con catena di 4 colpi (quarto +20% di danno, resistenza 8, come in `design/mechanics/armi-oggetti-valuta.md` §4) e le armi `serpent_blade.tres` e `reed_sickle.tres`. Si provano in `src/levels/test_range/blade_range.tscn`; l'equipaggiamento iniziale resta di sole pertiche (D-023). Il colpo pesante è lo Sweep, circolare: colpisce ogni creatura intorno, fino a due parti ciascuna, e non è ancora legato alla prima pagina completa. Nei modelli interi l'orientamento è corretto (E-27). Prove: `production/qa/evidence/wren-lame-giocabili/`. **Filo (Valerio, 22/12/2026):** taglia il lato con i dentelli, sia nella Lama del serpente sia nel falcetto; il lato liscio è il dorso. In mano i dentelli guardano verso le nocche (`hero_roll_degrees = 90`).
- **Rimedio d'erbe e Laccio giocabili** (22/12/2026): `src/resources/tools/herbal_remedy.tres` e `snare_kit.tres`, da provare in `src/levels/test_range/tools_range.tscn`; la cintura iniziale non cambia. Domande aperte in `design/mechanics/armi-oggetti-valuta.md` §11. Prove: `production/qa/evidence/wren-rimedio-laccio/`.
- **Argilla e palline di colore giocabili** (22/12/2026): `src/resources/ammo/`, si provano in `src/levels/test_range/test_range.tscn` con il tasto V. Il blu del segno è uno dei tre colori del modello: rosso e oro nel gioco vogliono già dire pericolo e punto debole. Prove: `production/qa/evidence/fionda-munizioni/`.
- **Presa delle armi** (22/12/2026): fionda rifatta in due versioni (in mano, con corde che si piegano, e arrotolata sul fianco) e manici di pertica, forcone e roncola a misura di pugno. Regole su spessore e verso del filo nel README di `assets/art/3d/weapons/`. Prove: `production/qa/evidence/wren-prese/`.
- Prova: `production/qa/evidence/wren-3d-dai-concept/`.

Volto e accessori (seconda passata, 21/12/2026): ogni outfit ha ora occhi modellati a parte (bulbo, iride, pupilla, riflesso e palpebra, `tools/creature_pipeline/blender/face_eyes.py`), legati rigidi a `DEF-head`. Il modello base di Wren non ha una testa migliore di quelle degli outfit, quindi non è stata innestata: ogni outfit tiene la propria, che porta maschera e cappello senza compenetrazioni. Il Cold ha il colbacco e il Water la reticella al fianco destro, fatti con il metodo D-051 (tavola multivista Muse, Hunyuan 3.1 dalle quattro viste, pipeline 4K) e uniti al corpo vestito come parti rigide (`rig_outfit_body.py --rigid NOME=OSSO`, `--scale` per non rimpicciolire il corpo quando si aggiunge un cappello). Limiti: i lembi lunghi dei cappotti seguono le cosce con i pesi, senza SpringBone; la pelliccia del colbacco è un po' più grigia del concept; teste, manici e legature del catalogo cambiano le statistiche ma non il modello quando c'è un `hero_scene`.

**Un solo volto (richiesta di Valerio, 22/12/2026).** Tutti i vestiti, anche futuri, portano la stessa testa, modellata sul concept approvato: cambiano solo cappelli, colletti e maschere. Questo sostituisce il paragrafo precedente dove dice che ogni outfit tiene la propria testa. Nella stessa revisione le mani stanno sulle ossa e le dita si chiudono a pugno. Metodo: README del modello di Wren (`assets/art/3d/characters/wren/`).

## Limiti noti

- L'usura arriva fino al ginocchio e alle spalle: i pannelli lunghi del cappotto restano quasi puliti. È voluto leggera; si regola in `LANDS` dello script.

- I sei render qui sotto sono precedenti alle clip per famiglia: le armi pendono dalla mano. Da rifare con `render_wren_looks.tscn`, che ora usa l'idle della famiglia.
- Le clip sono pose chiave generate da script: leggibili, ma rigide (catena del correggiato e corda dell'uncino senza fisica).
- Cappello e berretto stanno sopra i capelli, che non si schiacciano.
- Le falde dei cappotti oscillano con le molle e nei colpi si appoggiano alla gamba. Accovacciandosi il ginocchio esce ancora dalle falde davanti.

## Prossimi passi

1. Collegare l'usura alla terra in cui si trova Wren (oggi si sceglie solo nella schermata) e farla crescere con i giorni di viaggio.
2. Collegare la schermata all'equipaggiamento reale del giocatore al rifugio ("Rest and read").
3. Segno d'inchiostro "rodato" sui pezzi usati, quando la sessione Meccaniche aggiunge lo stato.
4. Modelli finali degli innesti da tracce dei Warden.
