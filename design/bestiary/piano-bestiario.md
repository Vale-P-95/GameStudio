# Piano del bestiario – Fantasy RPG open world

20 dicembre 2026 · Copia del documento Claude "Piano del bestiario": https://claude.ai/artifact/KRmYDhb7XVmqaw9NvibbNL

## Obiettivo e principi

Il bestiario è il catalogo di tutte le creature del gioco: ogni creatura ha una scheda unica che serve a design, narrativa, concept art e dati di gioco. Si parte con **8 creature per la regione iniziale del vertical slice**, poi si cresce a regioni culturali successive fino a circa 100 creature.

Principi che valgono per ogni scheda:

1. **Fonte prima, design dopo.** Ogni creatura parte da un testo antico o da una raccolta di folklore citata, mai da un’illustrazione moderna o da un altro gioco.
2. **Il mito diventa meccanica.** Il dettaglio più memorabile della leggenda diventa il cuore dello scontro (il Bonnacon pericoloso da dietro, il Basilisco che teme la donnola, il Bulgasari che mangia il metallo).
3. **Rispetto prima della caccia.** Divinità e figure di culto vivo non sono prede: diventano spiriti, mentori o eventi da placare.
4. **Originalità visiva.** Silhouette, nomi e meccaniche non devono ricordare Monster Hunter, Fable, The Witcher, D&D, Pokémon o altre opere protette.
5. **Una scheda, tre usi.** Lo stesso file genera il testo del bestiario in gioco, la risorsa dati di Godot e il prompt per la concept art.

## Struttura della scheda creatura

Ogni scheda è un file Markdown con un blocco di dati in testa (frontmatter YAML) e sezioni di testo fisse. I campi del blocco dati diventano la risorsa Godot; le sezioni di testo diventano il bestiario in gioco e il prompt di concept art.

| Campo | Contenuto | Dove finisce |
| --- | --- | --- |
| `id`, `nome`, `nomi_alternativi` | Identificatore in snake\_case, nome italiano, nomi originali | Godot, localizzazione |
| `cultura`, `regione_storica`, `epoca` | Popolo e luogo d’origine del mito, secolo della prima attestazione | Bestiario in gioco |
| `fonti` | Elenco di fonti con titolo, autore, anno, link; tipo `primaria` o `secondaria`; stato `verificata` o `da verificare` | Crediti, revisione |
| `sensibilita` | `bassa`, `media` (serve revisione) o `alta` (serve consulente o esclusione), con nota | Gate di approvazione |
| `ruolo` | `fauna`, `piccolo`, `medio`, `grande`, `boss`, `spirito` | Godot (spawn, IA) |
| `taglia_m`, `peso_kg`, `minaccia` | Misure di riferimento e livello di minaccia da 1 a 10 | Godot, bilanciamento |
| `habitat`, `regioni_gioco`, `attivita` | Biomi, regioni del gioco, diurno o notturno | Godot (spawn) |
| `debolezze`, `resistenze`, `parti_rompibili` | Elementi e status; parti che si spezzano con il loro drop | Godot (combattimento) |
| `drop` | Materiale, probabilità, parte d’origine, uso nel crafting | Godot, tabella loot |
| `palette`, `silhouette`, `da_evitare` | Colori dominanti, forma riconoscibile in una parola, design esistenti da non imitare | Prompt di concept |

Sezioni di testo, in quest’ordine:

1. **Descrizione**: due o tre frasi che il giocatore legge nel bestiario.
2. **Storia e origine culturale**: cosa racconta il mito, chi lo racconta, cosa cambia nel gioco rispetto alla fonte.
3. **Aspetto**: descrizione fisica per la concept art, dalla silhouette ai dettagli (pelle, occhi, suoni, odore).
4. **Habitat e tracce**: dove vive e i segni che lascia, per il sistema di tracciamento.
5. **Comportamento**: routine, reazioni al giocatore e ad altre creature, stati di furia o fuga.
6. **Combattimento**: attacchi con il loro segnale d’avviso, punti deboli, la meccanica presa dal mito, fasi.
7. **Crafting**: cosa si costruisce con le sue parti e perché ha senso nel mito.
8. **Prompt di concept**: il testo pronto per Higgsfield (vedi la sezione sui dati).

## Criteri di selezione, fonti e rispetto culturale

Una creatura entra nel bestiario solo se supera tutti e quattro i controlli qui sotto. Chi scrive la scheda compila il campo `sensibilita`; le schede `media` e `alta` passano da una revisione prima di andare in produzione.

**1. Attestazione.** Serve almeno una fonte citabile. In ordine di preferenza:

- testi antichi e medievali in traduzioni di pubblico dominio: Plinio, Omero, Ovidio, il Bestiario di Aberdeen, il Kojiki (Chamberlain 1882), il Popol Vuh, il Libro dei morti (Budge 1895), le Mille e una notte (Burton), l’Epopea di Gilgamesh;
- raccolte di folklore del XIX e inizio XX secolo su Project Gutenberg, archive.org e sacred-texts.com (Werner per l’Africa bantu, Skeat per la Malesia, Cox 1910 per i “fearsome critters” americani, Wolff per i Ladini, Afanasyev per gli Slavi);
- stampe di pubblico dominio come i rotoli yokai di Toriyama Sekien (1776) e le miniature dello Shahnameh;
- enciclopedie e studi accademici, solo come fonte secondaria e segnata come tale.

Le fonti coloniali e missionarie (per esempio Melland 1923, i rapporti tedeschi sul Congo, Nelson 1900) si usano per i fatti, non per il tono, e si segnalano nella scheda.

**2. Gioco.** La creatura deve offrire almeno una meccanica nata dal mito. Se non ne ha, diventa fauna o una voce di lore, non un mostro da caccia.

**3. Rispetto culturale.** Tre livelli:

| Livello | Esempi | Come si tratta |
| --- | --- | --- |
| Bassa: folklore popolare, culti estinti, invenzioni moderne | Tatzelwurm, Bonnacon, Basilisco, Ammit, Mušḫuššu, Hodag, Squonk, Mapinguari, Curupira | Si caccia normalmente, senza caricature dei popoli |
| Media: credenze ancora vive, figure semidivine | Tengu, volpe a nove code, Anguana, Munaciello, Aswang, Amaru, Camazotz, creature inuit | Spiriti, sfidanti, mentori o boss già sconfitti nel mito; revisione di un lettore di sensibilità |
| Alta: sacro, tabù o legato a violenza reale | Wendigo, skinwalker, figure del Dreaming aborigeno, taniwha, orisha, vodun, jinn, naga, Garuda, Simurgh, tokoloshe, buda | Esclusi come prede. Al massimo voci tra i PNG, e solo con consulenti della comunità |

Regole concrete: nessuna meccanica “smaschera la strega” o “il vicino era il mostro”, nessun popolo reale disegnato come primitivo, nomi nelle lingue originali scritti correttamente, nessuna scritta o simbolo religioso reale come decorazione.

**4. Originalità.** L’idea di un mito è libera, l’aspetto creato da un’opera moderna no. Nella scheda il campo `da_evitare` elenca i design già noti: per esempio il basilisco gigante di Harry Potter, il Leshen di The Witcher 3, le viverne di Monster Hunter, il Balverine di Fable, il Nue e l’Orochi di Nioh, il Curupira di *Cidade Invisível*. Le reference visive si prendono solo dalle fonti antiche. Lo stemma visconteo del Biscione e la statua dell’Hodag di Rhinelander sono marchi registrati e non si riproducono.

## Copertura per aree culturali

L’obiettivo è un bestiario di circa 100 creature distribuito su otto aree, così nessuna cultura domina e ogni regione del mondo di gioco ha una sua identità. Le candidate qui sotto vengono dalla ricerca di oggi: sono un punto di partenza, non una lista chiusa.

| Area | Tradizioni | Candidate principali | Quota |
| --- | --- | --- | --- |
| Europa | Folklore italiano e alpino, Grecia e Roma, celtica, norrena, slava, iberica e basca, bestiari medievali | Tarantasio, Tatzelwurm, Basilisco, Bonnacon, Versipellis, Cinghiale calidonio, Scilla, Cuélebre, Each-uisge, Lindworm, Leshy, Homo salvadego, Anguana, Basajaun | 22 |
| Asia orientale | Giappone, Cina (Shanhaijing), Corea | Nue, Yamata no Orochi, Qiongqi, Bulgasari, Imugi, Bake-danuki, Tengu (spirito), volpe a nove code (spirito) | 16 |
| Asia meridionale e Sud-est | India, Thailandia, Malesia, Filippine | Krasue, Manananggal; Makara, Naga e Garuda solo come guardiani | 8 |
| Medio Oriente e Asia centrale | Persia, mondo arabo, Mesopotamia, Oghuz | Karkadann, Rukh, Ghūl, Anzû, Mušḫuššu, Ḫumbaba, Tepegöz, Div bianco; Simurgh come mentore | 12 |
| Africa settentrionale e antico Egitto | Egitto, Amazigh | Ammit, Apep (boss finale possibile), Teriel | 6 |
| Africa subsahariana e Madagascar | Mandinka, Akan, Ewe, Mongo, Swahili, Basotho, Zulu, Xhosa, Nama, malgasci | Ninki Nanka, Nunda, Mokele-mbembe, Khodumodumo, Grootslang, Eloko, Sasabonsam, Impundulu, Aigamuxa, Songomby, Kalanoro | 12 |
| Americhe | Mexica, Maya, Ande, Mapuche e Chiloé, Brasile, Caraibi, folklore nordamericano | Mapinguari, Boitatá, Camahueto, Ahuizotl, Cuero, Cadejo, Curupira (spirito), Hodag, Jersey Devil, Hidebehind, Squonk, Camazotz | 16 |
| Artico e Oceania | Inuit, Melanesia, Polinesia, Australia | Solo con consulenti: akhlut, qalupalik, spiriti marini delle Salomone | 4 |
| Totale |  |  | **96** |

L’area Artico e Oceania è volutamente piccola: molte delle sue figure sono sacre o legate a comunità precise, e senza consulenti è meglio non rappresentarle. I “fearsome critters” dei taglialegna americani (Hodag, Squonk, Hidebehind, Agropelter) sono invece invenzioni scherzose dell’Ottocento, di pubblico dominio e senza valenza sacra: ottimi per riempire la fauna.

## Fasi di lavoro e regione iniziale

La regione iniziale del vertical slice è **Valli del Gerundo**: un lago paludoso di pianura con boschi, pascoli, colline, una necropoli romana e pietraie alpine sullo sfondo. È ispirata al lago Gerundo, scomparso, tra Lodi, Cremona e Bergamo, dove la leggenda mette il drago Tarantasio. La scelta dà al gioco un’apertura originale e italiana, con fonti abbondanti.

| Creatura | Origine | Ruolo | Perché nella prima regione |
| --- | --- | --- | --- |
| Tarantasio | Lombardia, lago Gerundo | Boss | Drago poco conosciuto; il suo fiato porta la febbre, e le sue “ossa” erano esposte nelle chiese |
| Cinghiale calidonio | Grecia (Omero, Ovidio) | Grande | Primo mostro da caccia: cariche con un segnale chiaro, insegna le regole |
| Tatzelwurm | Alpi | Medio | Esce dalle fessure delle pietraie, fischia e avvelena; tono quasi comico |
| Bonnacon | Bestiario medievale | Medio | Le corna sono innocue, il pericolo è alle spalle: rovescia l’abitudine di girare attorno al mostro |
| Versipellis | Roma (Petronio) | Medio, notturno | Lupo mannaro romano con mini indagine: i vestiti diventati pietra |
| Basilisco | Plinio | Piccolo | Piccolo serpente letale che teme la donnola: insegna a usare le esche |
| Ercinia | Plinio | Fauna | Uccelli dalle piume luminose da catturare di notte: illuminano il bosco |
| Homo salvadego | Valtellina, affresco del 1464 | Spirito non ostile | Mentore della caccia; ostile solo se offeso |

Il Cinghiale calidonio e il Versipellis vengono da fuori Lombardia: nel mondo di gioco si spiegano come creature arrivate lungo le antiche strade romane.

Fasi di lavoro:

1. **Fase 0, impianto (1 settimana).** Template della scheda, cartella `design/bestiary/`, risorsa `CreatureData` in Godot, script di conversione, prompt base per Higgsfield.
2. **Fase 1, vertical slice (3-4 settimane).** Le 8 schede delle Valli del Gerundo complete, concept art approvata, Cinghiale e Tatzelwurm giocabili con IA LimboAI, Tarantasio come boss del vertical slice.
3. **Fase 2, prime regioni (circa 3 mesi).** Altre 3 regioni da 8-10 creature, scelte dalle aree con rischio culturale basso: per esempio Mediterraneo e Persia, Asia orientale, Africa occidentale e centrale.
4. **Fase 3, mondo completo.** Le restanti regioni fino a circa 96 creature, con consulenti culturali per le aree a sensibilità media e alta.
5. **Fase continua, revisione.** Ogni scheda passa le verifiche delle fonti, del rispetto culturale e dell’originalità prima di entrare nel gioco.

## Dalle schede ai dati Godot e ai prompt Higgsfield

La scheda Markdown è l’unica fonte: dati di gioco e prompt si generano da lì, così non si scrivono due volte e non vanno fuori sincrono.

**Percorsi nel repository**

| Cosa | Percorso |
| --- | --- |
| Schede creatura | `design/bestiary/creatures/<id>.md` |
| Template della scheda | `design/bestiary/_template.md` |
| Classe della risorsa | `src/systems/bestiary/creature_data.gd` |
| Risorse generate | `src/data/creatures/<id>.tres` |
| Tabelle drop | `src/data/creatures/drops.csv` |
| Script di conversione | `tools/bestiary/build_creatures.py` |
| Concept approvati | `assets/art/concept/creatures/<id>/` |

**In Godot.** Ogni creatura è una risorsa `CreatureData` (un file `.tres`), con i campi della scheda come proprietà esportate: ruolo, taglia, minaccia, habitat, debolezze, parti rompibili, drop, testo del bestiario. La scena del mostro legge la sua risorsa; l’albero di comportamento LimboAI legge soglie e tempi da lì, così il bilanciamento non tocca il codice (come chiedono gli standard del progetto).

```gdscript
## Dati di una creatura del bestiario, generati da design/bestiary/creatures/<id>.md
class_name CreatureData
extends Resource

@export var id: StringName
@export var display_name: String
@export_enum("fauna", "piccolo", "medio", "grande", "boss", "spirito") var role: String
@export_range(1, 10) var threat: int = 1
@export var habitats: Array[StringName] = []
@export var weaknesses: Dictionary = {}   # elemento -> moltiplicatore
@export var breakable_parts: Array[StringName] = []
@export var drop_table_id: StringName
@export_multiline var bestiary_text: String
```

Lo script `build_creatures.py` legge il blocco YAML di ogni scheda, controlla che i campi obbligatori ci siano, scrive il `.tres` e aggiorna `drops.csv`. Un test gdUnit4 carica tutte le risorse e verifica che ogni drop punti a un materiale esistente.

**Prompt per Higgsfield.** Il prompt si compone da tre parti fisse più i campi della scheda. Per le creature si usa il preset “/monsters” di Higgsfield, che è pensato proprio per mostri e chimere.

1. **Stile del gioco** (uguale per tutte, dall’art bible quando ci sarà): “stylized 3D fantasy creature concept, painterly textures, readable silhouette, soft rim light, neutral grey background, full body, three-quarter view”.
2. **Creatura**: silhouette, aspetto, palette, taglia rispetto a una figura umana, dalla sezione Aspetto.
3. **Vincoli**: “original design, not resembling” seguito dal campo `da_evitare`; niente testo, niente simboli religiosi.

Per ogni creatura si chiedono quattro immagini: vista intera, foglio di turnaround (fronte, lato, retro), primi piani di testa e parti rompibili, posa d’attacco. Le immagini approvate vanno in `assets/art/concept/creatures/<id>/` con prompt, modello e data in un file di testo accanto, per tracciare l’uso di IA (Steam chiede di dichiararlo).

## Schede di esempio

Quattro schede scritte con la struttura proposta: tre della regione iniziale e una di un’altra area, per mostrare come il formato regge culture diverse. Sono bozze: i valori numerici si fissano in fase di bilanciamento.

### Tarantasio, il drago del Gerundo

| Campo | Valore |
| --- | --- |
| Cultura | Lombardia, pianura tra Lodi, Cremona e Bergamo; leggenda medievale |
| Ruolo, minaccia | Boss, 8 su 10 |
| Taglia | 18 m dal muso alla coda |
| Habitat | Lago paludoso, canneti, isolotti; attivo all’alba e al tramonto |
| Fonti | [Lago Gerundo, Wikipedia](https://en.wikipedia.org/wiki/Gerundo_Lake), secondaria; [Il Giorno](https://www.ilgiorno.it/monza-brianza/cronaca/tarantasio-il-mitico-drago-del-lago-gerundo-la-leggenda-raccontata-dai-poeti-332c3a1a), secondaria; cronaca medievale citata dal giornale da verificare |
| Sensibilità | Bassa. Nelle leggende lo sconfigge un santo: nel gioco lo sostituisce un eroe inventato |
| Da evitare | Viverne di Monster Hunter, lo stemma visconteo del Biscione |

**Descrizione.** Un drago-serpente che dorme sotto il fango del Gerundo. Quando respira, sul lago sale una nebbia che porta la febbre.

**Storia e origine culturale.** I paesi attorno all’antico lago Gerundo raccontavano di un drago che divorava bambini e appestava l’aria. Si diceva che le sue ossa fossero conservate nelle chiese della zona, e la leggenda si collega al serpente dello stemma dei Visconti. Quando il lago fu bonificato, il drago sarebbe morto. Nel gioco il lago esiste ancora, e il drago si sta svegliando.

**Aspetto.** Corpo lungo da serpente con quattro zampe corte e palmate. Testa enorme e piatta, due corna ricurve all’indietro, mascella da luccio. Scaglie verde palude incrostate di alghe e conchiglie d’acqua dolce. Ghiandole gonfie sulla gola che pulsano di luce giallastra prima del fiato.

**Habitat e tracce.** Canneti abbattuti in solchi a serpentina, pesci morti a galla, nebbia bassa fuori stagione, bestiame scomparso dai pascoli vicini.

**Comportamento.** Resta immerso e sale solo per cacciare o quando le zattere invadono il suo territorio. Gli altri mostri abbandonano la zona quando la nebbia si alza.

**Combattimento.**

- *Fiato di miasma*: la gola si illumina per due secondi, poi una nube applica “febbre” (niente rigenerazione di vita).
- *Ribaltamento*: emerge sotto le zattere; un’increspatura dell’acqua lo annuncia.
- *Carica a serpentina*: nei canneti, segnalata dal rumore delle canne.
- Meccanica dal mito: bruciare i canneti (o prosciugare parti del lago con le chiuse) lo costringe sulla terraferma, dove è più lento e scopre il ventre.
- Parti rompibili: corna, ghiandole della gola (romperle riduce il miasma).

**Crafting.** Costole per armi pesanti; scaglie palmate per armature resistenti alle tossine; ghiandola di miasma per bombe di veleno; corno per un amuleto contro la febbre.

**Prompt di concept.** “stylized 3D fantasy creature concept, painterly textures, readable silhouette, soft rim light, neutral grey background, full body, three-quarter view. Giant swamp serpent-dragon, 18 meters long, four short webbed legs, huge flat pike-like head with two backward-curving horns, marsh-green scales encrusted with algae and freshwater shells, glowing yellow sacs on the throat, low fog around it, a human figure for scale. Original design, not resembling Monster Hunter wyverns or heraldic biscione; no text, no religious symbols.”

### Bonnacon

| Campo | Valore |
| --- | --- |
| Cultura | Bestiari medievali europei, da Plinio (*bonasus*) |
| Ruolo, minaccia | Medio, 4 su 10 |
| Habitat | Pascoli e radure; diurno, in piccoli branchi |
| Fonti | [Bestiario di Aberdeen, f. 12r](https://www.abdn.ac.uk/bestiary/ms24/f12r), primaria |
| Sensibilità | Bassa |
| Da evitare | La versione di D&D |

**Descrizione.** Un toro dalla criniera di cavallo che preferisce fuggire. Chi lo insegue capisce presto perché.

**Storia e origine culturale.** I bestiari medievali lo descrivono come un toro con le corna ricurve all’indietro, inutili per difendersi. Quando è inseguito, si difende spruzzando sterco che brucia tutto ciò che tocca, a grande distanza.

**Aspetto.** Bovino massiccio color fulvo, criniera lunga e bionda da cavallo, corna arrotolate all’indietro fino alle orecchie. Coda corta e grossa, posteriore annerito e fumante.

**Comportamento e combattimento.** Davanti, la criniera folta assorbe i colpi e le corna non fanno danno. Se minacciato si gira e fugge, lasciando una scia di sterco ardente che crea zone di fuoco. L’attacco frontale, di solito il più rischioso, qui è il più sicuro: è il mito che rovescia la regola.

**Crafting.** Sterco igneo per frecce incendiarie e concime alchemico; criniera per corde d’arco; cuoio per armature leggere.

### Basilisco

| Campo | Valore |
| --- | --- |
| Cultura | Roma antica, poi bestiari medievali |
| Ruolo, minaccia | Piccolo, 6 su 10 |
| Habitat | Rovine aride, pietraie |
| Fonti | [Plinio, *Storia naturale* VIII.33](https://peterburk.github.io/pliny/ChaptersHtml/8.%20Book%20VIII.%20The%20Nature%20Of%20The%20Terrestrial%20Animals./33.%20Chap.%2033.-The%20Serpents%20Called%20Basilisks..html), primaria |
| Sensibilità | Bassa |
| Da evitare | Il serpente gigante di Harry Potter, la lucertola a otto zampe di D&D |

**Descrizione.** Lungo appena una spanna, con una macchia bianca a forma di diadema. Dove passa, l’erba secca e le pietre si spaccano.

**Combattimento.** Un’aura avvizzisce la vegetazione e toglie vita a chi resta vicino. Il suo sibilo mette in fuga le altre creature. Come in Plinio, lo uccide l’odore della donnola: il giocatore può usare una donnola addomesticata o un’esca con il suo odore.

**Crafting.** Il diadema bianco è una gemma per incantare le armi; il veleno rende le armi capaci di spaccare le corazze.

### Bulgasari, il mangiaferro (esempio da un’altra area)

| Campo | Valore |
| --- | --- |
| Cultura | Corea, leggenda della fine dell’epoca Goryeo |
| Ruolo, minaccia | Grande, 7 su 10 |
| Habitat | Villaggi di fabbri, miniere, fucine abbandonate |
| Fonti | [Bulgasari, Wikipedia](<https://en.wikipedia.org/wiki/Bulgasari_(creature)>), secondaria; fonte primaria coreana da trovare |
| Sensibilità | Bassa |
| Da evitare | Il film *Pulgasari* (1985) |

**Descrizione.** Una bestia fatta di pezzi di altri animali che mangia ferro e cresce con ogni pasto.

**Aspetto.** Corpo d’orso, proboscide d’elefante, occhi di rinoceronte, artigli di tigre, coda di bue. Piastre di metallo digerito spuntano dalla pelle.

**Combattimento.** Ogni colpo di arma metallica lo nutre: un contatore di metallo lo rende più grande e corazzato. Il giocatore deve usare armi di legno o d’osso, trappole e acqua. Nella fase finale il fuoco surriscalda il metallo che ha ingerito, che diventa il suo punto debole.

**Crafting.** Piastre di ferro digerito, la cui rarità cresce con quanto metallo ha mangiato durante lo scontro; proboscide; artigli.

## Scelte fatte e domande aperte

Scelte prese senza poter chiedere, tutte modificabili:

- Regione iniziale: Valli del Gerundo, con folklore lombardo e alpino al centro.
- Bestiario finale di circa 96 creature su otto aree, con quote che evitano il predominio europeo.
- Wendigo, skinwalker, figure del Dreaming, taniwha, orisha, jinn, naga, Garuda e Simurgh esclusi come prede.
- Le schede vivono in `design/bestiary/` come Markdown con dati YAML, e diventano risorse `CreatureData` in Godot.

Domande aperte:

- [ ] Valerio approva le Valli del Gerundo come regione iniziale, o preferisce un’altra area?
- [ ] Verificare la cronaca medievale su Tarantasio citata da Il Giorno prima di metterla nel bestiario.
- [ ] Trovare fonti primarie di pubblico dominio per Leshy (Afanasyev), Cuélebre (Constantino Cabal), Anguana (Karl Felix Wolff) e per le creature dello Shanhaijing (traduzione di Strassberg).
- [ ] Decidere se coinvolgere consulenti culturali già dalla Fase 2 o solo per le aree a sensibilità media e alta.
- [ ] Scrivere l’art bible, da cui viene la parte fissa di stile dei prompt Higgsfield.

## Fonti principali

- Plinio, [Storia naturale VIII.33](https://peterburk.github.io/pliny/ChaptersHtml/8.%20Book%20VIII.%20The%20Nature%20Of%20The%20Terrestrial%20Animals./33.%20Chap.%2033.-The%20Serpents%20Called%20Basilisks..html), trad. Bostock
- [Bestiario di Aberdeen](https://www.abdn.ac.uk/bestiary/ms24/f12r), Università di Aberdeen
- Petronio, [Satyricon](https://www.poetryintranslation.com/PITBR/Latin/PetroniusSatyriconPartIII.php), trad. Kline
- [Theoi: Cinghiale calidonio](https://theoi.com/Ther/HusKalydonios.html)
- [Museo dell’Homo Salvadego](https://museionline.info/lombardia-musei-monumenti/museo-dell-homo-salvadego)
- Kojiki, [trad. Chamberlain 1882](https://neonvagabond.xyz/mirrors/sacred-texts/shi/kj/kj025.htm)
- [Toriyama Sekien, National Diet Library](https://www.ndl.go.jp/en/imagebank/column/sekienyokai)
- Mille e una notte, [trad. Burton](https://sacred-texts.com/neu/burt1k1/tale19.htm)
- [Mito di Anzû, Oracc](https://oracc.museum.upenn.edu/cams/gkab/scribalapprenticeship/literaryworks/anzu/)
- Libro dei morti, [trad. Budge](https://gutenberg.org/cache/epub/7145/pg7145-images.html)
- Werner, [Myths and Legends of the Bantu](https://sacred-texts.com/afr/mlb/mlb16.htm)
- Popol Vuh, [Spence 1913](https://sacred-texts.com/nam/mmp/mmp08.htm)
- [Codice Fiorentino, Ahuizotl](https://aztecglyphs.wired-humanities.org/content/ahuitzotl-fcbk11f71r)
- Cox, [Fearsome Creatures of the Lumberwoods](https://www.loyalbooks.com/book/fearsome-creatures-of-the-lumberwoods-by-william-t-cox) (1910)
- [Inuit Art Foundation, i mostri nell’arte inuit](https://inuitartfoundation.org/iaq-online/your-guide-to-the-monsters-in-inuit-art)
- [Te Ara: taniwha](https://www.TeAra.govt.nz/en/taniwha/page-1)
- Janke, [Writing Cultures](https://www.wipo.int/export/sites/www/tk/en/databases/creative_heritage/docs/atsia_writing_culture.pdf), protocolli per le culture aborigene (2002)
