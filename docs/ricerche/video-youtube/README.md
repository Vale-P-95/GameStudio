# Video di YouTube utili al gioco

> Che cosa di questa ricerca è nel gioco, in prova o scartato: [indice delle tecniche](../../TECNICHE.md).

Ricerca del 25/12/2026, chiesta da Valerio. Sono riferimenti e idee: **niente è stato provato nel gioco**.

## Come leggere questa cartella

- **Fonti:** video di YouTube (conferenze GDC e tutorial di singoli sviluppatori), letti con il browser dell'app Claude sul PC.
- **Visto davvero:** titolo, descrizione (dove riportata) e la trascrizione automatica, intera o a brani scelti per parole chiave.
  Nel primo giro **non** ho guardato fotogrammi né commenti (per il secondo vedi sotto). Le trascrizioni automatiche sbagliano qualche parola.
- **Dedotto:** la colonna "dove nel gioco" e tutte le proposte sono mie, dal confronto con il codice e con `docs/TECNICHE.md`.
- I video non si copiano nel repo: si tiene il link e il minuto (approssimato).
- Le licenze del codice mostrato nei video non sono state controllate: si riprende l'idea e si scrive codice nostro.

## Selezione

| Video | Che cosa insegna | Minuto | Dove nel gioco |
|---|---|---|---|
| [On All Fours: Creating Realistic Quadruped Motion](https://www.youtube.com/watch?v=9Su5es3mL7c) (GDC, 29 min) | Un quadrupede sembra vero se il percorso è molto morbido, la spina si curva per tenere anche le zampe davanti sul percorso, e la testa guarda avanti di un **tempo** (quindi più lontano se corre). Poca spina su un cavallo, molta su un cane | percorso 3-12, spina 14-17, testa 16-18, fermata 19 | Cavallo d'acqua, bonnacon e le creature a quattro zampe quando girano |
| [An Indie Approach to Procedural Animation](https://www.youtube.com/watch?v=LNidsMesxSE) (GDC, D. Rosen) | Il corpo si inclina verso l'accelerazione; il ciclo avanza con la distanza percorsa, non col tempo; tra due pose chiave una molla smorzata dà attacco morbido e seguito | circa 2-8 | Peso di Wren e delle creature in partenza, frenata e curva |
| [Realistic Foot Placement & IK in Godot 4](https://www.youtube.com/watch?v=jha-C1IT-OY) (Emil J, 44 min) | Abbassare il bacino sul piede più basso; miscelare l'IK con una curva nella clip; prevedere la punta del piede e alzarlo se entrerebbe nel terreno; limitare la gamba al 97% per non far scattare il ginocchio | bacino 21, miscela 26, punta 34, 97% 39 | Zoccoli e piedi sotto terra trovati da keyframe-coach |
| [How I made grass better than 99% of games](https://www.youtube.com/watch?v=OxsuWDtjuGw) (Dylearn, 17 min) | Vento da due rumori nello spazio del mondo, a velocità e scale diverse, così non si ripete; macchie di colore uguali su erba e suolo; ciuffi "accento" più alti | vento 3-6, a scatti voluti 8, corpi 11 | Prati. È pixel art con camera ortografica: si riprende solo il vento |
| [How I Made Ocarina of Time-ish Ground Fog](https://www.youtube.com/watch?v=iYIrg6ML2a8) (Godot, 24 min) | La nebbia volumetrica di Godot **sfarfalla** se lo strato è sottile e la camera si muove; in alternativa uno strato proprio a passi lungo il raggio, con rumore per nascondere le fette | problema 1, metodo 3, spinta dei corpi 8-19 | Nebbia bassa di paludi e boschi, se la vorremo. La parte fluida costa molto |
| [A Living Painting: 11-11 Memories Retold](https://www.youtube.com/watch?v=Md8l_GK9Sfg) (GDC) | Pittura a pennellate vere; il problema più duro dopo il costo è lo sfarfallio, ridotto prendendo il colore da più punti attorno al tratto | 23 | Solo riferimento: per noi è un effetto troppo diverso e pesante |

## Cosa proverei, in ordine

1. **Testa che guida la curva, spina che si piega, corpo che si inclina** sulle creature a quattro zampe. Nel codice delle
   creature ho trovato l'inclinazione sul pendio e la velocità di rotazione che muove le zampe, non queste tre cose.
2. **Ginocchia e zoccoli.** `foot_planter.gd` lascia stendere la gamba di Wren fino al 99,5% e `creature_footing.gd` fino al 99,95%:
   provare 97-98% e guardare se i ginocchi smettono di scattare. Poi controllare se la punta di zoccoli e piedi resta sopra il
   terreno anche quando è la clip a scendere sotto (kelpie, bonnacon, Humbaba: 5-7 cm).
3. **Vento a due rumori** sull'erba, da confrontare con quello che abbiamo.

**Stato (25/12/2026):** i punti 1 e 2 sono nel gioco per le creature, vedi "Appoggio e peso delle creature" in `docs/TECNICHE.md`.

Ognuna va vista con un filmato prima e dopo, e misurata sul PC se aggiunge lavoro per fotogramma.

## Cercato senza un buon risultato

- **Erba e fogliame che tremolano in Godot:** solo vetrine brevi e tutorial di base.
- **Luce in stile dipinto in Godot 4:** video brevi senza spiegazione.
- **Acqua e scheda da 6 GB:** niente che superi ciò che è già in `TECNICHE.md` e in `docs/ricerche/`.
  [Where Every Millisecond Counts](https://www.youtube.com/watch?v=d8HF2WPcHqU) parla soprattutto di visori VR;
  di utile per noi c'è solo la prova del rendering su un filo separato (dal minuto 19), ancora sperimentale.

## Secondo giro (25/12/2026)

In più del primo giro: per due video ho guardato anche un fotogramma (indicati con *). Trascrizioni lette a brani.

| Video | Che cosa insegna | Minuto | Dove nel gioco |
|---|---|---|---|
| [Procedural Grass in Ghost of Tsushima](https://www.youtube.com/watch?v=Ibe1JBF5i5Y)* (GDC) | Contro lo sfarfallio lontano: allineare le normali dei fili a quella del ciuffo e togliere lucentezza. Contro i fili troppo sottili: allargarli un poco quando si vedono di taglio. Ciuffi (celle di Voronoi) per variare altezza, direzione e colore. Lontanissimo: una texture dipinta sul terreno | allargamento e sfarfallio 14, ciuffi 6, lontano 19 | `storybook_grass.gdshader`: la lucentezza è già a zero, l'allargamento di taglio non c'è |
| [Genshin Impact: Crafting an Anime-Style Open World](https://www.youtube.com/watch?v=-JFyAdI_rO8) (GDC) | Ombra del viso da una maschera dipinta che segue il sole; erba che prende il colore del terreno; rocce con texture diverse per vicino, medio e lontano; chiome con normali sferiche | viso 13, erba 20, rocce 21, alberi 23 | Volto di Wren e dei paesani, rocce e mesa |
| [How Wind Waker Builds Its Water Materials](https://www.youtube.com/watch?v=8NL9Cc05CYk)* | Acqua dipinta con pochi strati: schiuma a due scale unite tenendo il punto più chiaro, una texture che ne sposta un'altra, schiuma che sparisce in lontananza grazie alle mipmap scurite | tutto, 10 minuti circa | Acqua di Stillmere, rive e cascate: **scartata da Valerio il 25/12/2026**: l'acqua resta verosimile e realistica (D-068) |
| [A Guide to Good Combat Feel](https://www.youtube.com/watch?v=FpGgpUWEb_k) | Scaletta di un colpo: carica, reazione del nemico in circa 0,1 s, fermo di uno o pochi fotogrammi, scossa disattivabile, suono curato, recupero lungo | circa 1-5 | Controllo dei colpi: fermo e scosse li abbiamo già |
| [Taking an Axe to God of War](https://www.youtube.com/watch?v=kX8Jn3XPoWQ) (GDC) | Il peso viene anche dalle reazioni diverse del nemico (spostamento e durata) e dall'arma che resta infissa prima di essere strappata | ascia 9, reazioni 25 | Reazioni ai colpi delle creature |
| [Evolving Combat in God of War](https://www.youtube.com/watch?v=hE5tWF-Ou2k) (GDC) | Con la telecamera vicina: solo pochi nemici attaccano insieme (gettoni di aggressività, con precedenza a chi è inquadrato) e si dispongono per non coprirsi | circa 7-12 | Scontri con più nemici. L'indicatore fuori campo l'abbiamo già |
| [Bone Cloth Tutorial](https://www.youtube.com/watch?v=B8XE65gJaQk) | Addon MIT per capelli, gonne e maniche con capsule di collisione e catene collegate; richiede Godot 4.7 | tutto, 13 minuti | Capelli di Wren, che non hanno ossa a molla. [Scheda dell'addon](https://store.godotengine.org/asset/pulppixel/bone-cloth/) |
| [Godot 4.8: Texture Streaming](https://www.youtube.com/watch?v=wClWgdIr6Vo) | La 4.8 carica solo il livello di dettaglio di texture che serve, con un tetto di memoria; le texture vanno importate come "streamed" | 1-4 | Scheda da 6 GB. [Uscita l'11/12/2026](https://linuxiac.com/godot-4-8-game-engine-released-with-texture-streaming-native-3d-trails/), noi siamo alla 4.7.2 |

### Cosa proverei dal secondo giro, in ordine

1. **Texture streaming di Godot 4.8**, in un ramo di prova: è il rimedio più diretto alla memoria video. Da verificare prima
   se vale con i nostri shader e con Terrain3D (non l'ho potuto leggere nella documentazione) e se gli addon reggono la 4.8.
2. **Erba: fili allargati di taglio e normali unite in lontananza.** Poche righe di shader, filmato prima e dopo.
3. ~~Acqua a strati dipinti su una riva~~: **scartata da Valerio il 25/12/2026**. L'acqua resta verosimile e realistica e prosegue quella già in uso (D-068).
4. **Gettoni di aggressività** negli scontri di gruppo (nel codice non ne ho trovati).
5. **Capelli di Wren** con ossa a molla: prima il `SpringBoneSimulator3D` di Godot, che usiamo già per la fionda; l'addon solo se non basta.

### Dove la ricerca non porta altro

Ho smesso quando le ricerche nuove ridavano gli stessi video o solo dimostrazioni di pochi secondi. Senza un buon risultato:
luce e ombre **dipinte** in Godot 4, arrampicata e scavalcamenti, nebbia stilizzata (oltre al video del primo giro; per la
volumetria c'è un intervento su Enshrouded, [non letto](https://www.youtube.com/watch?v=OR8HbFnQdlk)), ambienti in Blender
(il solo utile è un racconto sui [trim sheet](https://www.youtube.com/watch?v=5CLE3yvyzgg): tante superfici su una sola texture,
con spazio libero per dopo).

Ricerche del secondo giro: erba di Ghost of Tsushima e antialiasing, rendering di Genshin e Guilty Gear, ombre dipinte, acqua
stilizzata e Wind Waker, hit stop e combattimento di God of War, telecamera, mantelli e capelli, Blender e trim sheet, VRAM e
scatti in Godot 4, movimento in terza persona, scavalcamenti, nebbia, arte di Breath of the Wild.

## Ricerche usate nel primo giro

Nella ricerca di YouTube, in inglese: "godot 4.6 IK foot placement", "foot sliding fix stride warping foot locking",
"GDC procedural quadruped animation", "godot 4 painterly stylized lighting shader", "godot 4 stylized grass shimmering",
"godot 4 cheap fog stylized atmosphere", "godot 4 optimization VRAM low end GPU", "godot 4.6 stylized water shader",
"GDC inertialization", "quadruped walk cycle weight blender", "GDC painterly rendering talk".

## Terzo giro (25/12/2026): Blender, AI per modellare, Claude Code con Godot

Trascrizioni lette a brani; un fotogramma guardato (confronto di topologie, indicato con *). Niente installato o provato.

| Video | Che cosa insegna | Minuto | Dove nel lavoro |
|---|---|---|---|
| [Personaggio in Blender con Claude Code](https://www.youtube.com/watch?v=F9fKaDhUS2I) (A. Santos) | Un corpo base fatto e approvato a mano, poi una skill che lo **copia e adatta** invece di partire da zero. Gli errori diventano regole: capelli a strati, toccare solo la parte richiesta, misurare le compenetrazioni prima di mostrare | 0-4 | Skill nostra per paesani e personaggi. Il link al suo plugin non l'ho trovato |
| [Un artista 3D prova Claude in Blender](https://www.youtube.com/watch?v=cvrT57Z8f1Q) | Con immagini di riferimento da tutti i lati la forma viene bene, la topologia no: anelli che girano a caso, maglia densa | 2-8 | Controllare sempre la maglia, non solo il render |
| [Claude che gioca e corregge un gioco Godot](https://www.youtube.com/watch?v=MY6c7ldhUTI) | Con un server MCP l'AI avvia il gioco, preme i tasti, fa screenshot e rifà la prova dopo ogni correzione. La sensazione di gioco resta da giudicare a mano | tutto, 4 minuti | [Godot MCP Runtime](https://raw.githubusercontent.com/Erodenn/godot-mcp-runtime/main/README.md): MIT, Godot 4.5+, Node 20+. Esegue codice con i permessi dell'utente |
| [12 giorni per un gioco con Claude](https://www.youtube.com/watch?v=gxeMisB4J9E) | Rifinire il combattimento con capsule prima della grafica; dare un'immagine da raggiungere; una modifica alla volta | 12 | Conferma il nostro metodo |
| [Workflow di gioco con Claude, Blender e Godot](https://www.youtube.com/watch?v=2k2rsxl7djM) (sponsorizzato da Higgsfield) | Video di riferimento in vista **divisa fronte e lato**, usati per animare i modelli | 0-2 | La profondità da una sola camera è il punto debole del nostro studio di animazione. Costa crediti |
| [Topologia con l'AI: confronto](https://www.youtube.com/watch?v=3hagi51IxeY)* (11 mesi fa) | Fra gli strumenti provati Hunyuan dà la maglia più pulita, Tripo più dettagli; tutti lasciano difetti da correggere (vertici doppi, bordi aperti) | 8-13 | Basi image-to-3D: sempre pulizia e controllo |
| [Personaggio dipinto a mano in Blender](https://www.youtube.com/watch?v=_w1Ya70diWU) | Cuocere nella texture solo una luce ambiente morbida (volume e incavi), senza ombre nette, poi dipingerci sopra; lo shader resta semplice | 6 e oltre | Volume dei paesani e degli oggetti senza costo nel gioco |
| [Personaggio in stile dipinto](https://www.youtube.com/watch?v=puKOeNHl2RI) | Prima i colori di base, poi le ombre; separare bene le zone del viso con il valore | 2 | Volti |

### Cosa proverei dal terzo giro, in ordine

1. **Luce ambiente morbida cotta nella texture** su un solo paesano, prima e dopo nel gioco. Non aggiunge memoria se sta nella texture che c'è già.
2. **Una skill "personaggio dal corpo base"** con le regole nate dagli errori (le nostre sono in `docs/ERRORI.md`).
3. **Godot MCP Runtime** su una copia del progetto, per vedere se aggiunge qualcosa al collaudatore che abbiamo.

### Visto e non proposto

- **Mesh2Motion** (rig e animazioni gratis, [video](https://www.youtube.com/watch?v=XlPhdoRq_Gg)): già proposto in `docs/tech/ricerca-tecniche-godot-2026-12.md`.
- **Buildify** (edifici con geometry nodes, [video](https://www.youtube.com/watch?v=PBWhl0lmBhc)): costruiamo già gli edifici con i nostri script; licenza non controllata.
- **Creature stilizzate scolpite** ([video](https://www.youtube.com/watch?v=U94tQHEdHOA)): il metodo è manuale e per noi vale la base image-to-3D.
- **Capelli con hair card:** non letti; c'è già HairMesh fra le proposte.

Ricerche: Claude con Blender e MCP, Claude Code e Godot, pulizia e retopologia di modelli generati, auto-rigging, texture
dipinte a mano, creature stilizzate, edifici con geometry nodes, capelli in Blender.

## Quarto giro (25/12/2026): luce, acqua, villaggi, natura, Claude con Blender e Godot

Trascrizioni lette a brani con il browser del PC; due fotogrammi guardati (indicati con *). Niente installato o provato.

| Video | Che cosa insegna | Minuto | Dove nel gioco |
|---|---|---|---|
| [Claude + Blender + Godot: paese completo](https://www.youtube.com/watch?v=VSldJBKMITI)* (Ted Makes, 30 min) | Prima una pagina di regole di stile e una tavolozza, poi una **scena di prova** con un pezzo di tutto, controllata a ogni ora del giorno. Ombre illuminate dal cielo (azzurre, mai grigie) e rimbalzo caldo dal terreno. Il disegno deve leggersi in bianco e nero. Confronto numerico di scuri, medi e chiari con il riferimento. Glow con soglia sopra il muro più chiaro. Una "ricetta" di casa con taglia, piani, tetto e seme; la casa intera si piega un poco. Oggetti a gruppetti che raccontano un'azione, fuori dai percorsi | regole 0-6, errori 8-9, casa 16-18, luce 23-25, impostazioni 26 | Tutte le terre. Nel nostro `day_night_cycle.gd:150` la luce d'ombra è un colore piatto |
| [Guida di Godot 4.6 alla luce](https://www.youtube.com/watch?v=X112OrjzWKQ) (SeasonalAsh, 19 min) | Sfumare le fasce delle ombre del sole; SSIL basso; lightmap cotte: nella sua prova rendono meglio e costano meno di SDFGI; sonde di riflesso utili con le lightmap, dannose con la GI in tempo reale | ombre 3-5, GI 9-13 | Interni e scorci fissi. Le lightmap non seguono il giorno e la notte: da pesare |
| [Geografo e mondi di gioco](https://www.youtube.com/watch?v=EVGonAUUQ8c) (GDC, Kate Edwards) | Un mondo convince per **coerenza delle regole**, non per realismo: un appiglio familiare, l'indizio di sistemi più grandi, poche tracce di cultura ma ciascuna con un perché; montagne, clima e acqua che si spiegano a vicenda | ricetta 8-10, coerenza 15, geografia 42 | Controllo delle mappe delle terre, con la "Regola spirito critico" |
| [Blockmesh e luce](https://www.youtube.com/watch?v=09r1B9cVEQY)* (GDC, level design) | Sagome a punta scoraggiano, forme stabili e tonde invitano e fanno da argine; sassi come briciole; punti di riferimento grandi, con sagome diverse e non sovrapposti; aperture calde in muri freddi | 8-14 | Composizione di borghi e sentieri |
| [Vegetazione di Horizon Zero Dawn](https://www.youtube.com/watch?v=wavnKZNSYqU) (GDC) | Vento a tre scale (tronco, rami, foglie) con i pesi nei colori dei vertici e l'occlusione nel canale alfa; lontano si spegne l'animazione | 11-17 | Alberi e cespugli di Cedar Deep |
| [Acqua: dalla pozza al mare in Godot](https://www.youtube.com/watch?v=aEq1zQuqZmw) (Emil J, 5 min) | Onde calcolate in coordinate del mondo; **schiuma che resta e svanisce**, calcolata solo vicino alla camera, con una seconda area più grande e grossolana; il dettaglio della schiuma si aggiunge nello shader dell'acqua | tutto | Rive e scie di Stillmere e Narrows, da confrontare con l'acqua viva in prova |
| [Scogliere che sembrano roccia](https://www.youtube.com/watch?v=E2CBQ3nKmKo) (Kalysteon, 22 min) | In un programma di terreni (non Blender): forma base, erosione, **detriti al piede e nei canali**, colore che segue lo scorrimento | 5-12 | Pareti di Narrows ed Eight Vales: rifare l'idea con i nostri script |

Guardati e non ripresi: [acqua per principianti](https://www.youtube.com/watch?v=Oj_tVt4PSxA) (profondità e schiuma di riva, che abbiamo già) e
[Environment Design as Visual Storytelling](https://www.youtube.com/watch?v=t7VkrExQwSo) (letti solo pochi brani: strati di storia e tracce di chi ci vive; da rivedere intero).

### Skill cercate su GitHub

Niente da aggiungere. Le raccolte più seguite per Godot e Blender risultano in gran parte già nel progetto.
`SaifMHAlrefay/environments-worldbuilding` (MIT, 0 stelle: terreni, spargimento, kit modulari) dalla descrizione tocca il nostro tema, ma non è stata letta.
`godot-extended-libraries/godot-realistic-water` (1000 stelle, licenza non riconosciuta da GitHub) non va usata prima di aver letto la licenza.

### Cosa proverei dal quarto giro, in ordine

1. **Luce d'ombra dal cielo e rimbalzo caldo** invece del colore piatto, a Stillmere all'alba e a mezzogiorno, con controllo in bianco e nero accanto alla tavola.
2. **Composizione di un borgo** (Cedar Deep): un punto dove cade l'occhio, un riferimento visibile da lontano, sagome che guidano, oggetti a gruppetti.
3. **Schiuma che resta e svanisce** su una riva di Narrows.
4. **Detriti al piede e colore a strati** su una parete di roccia di Eight Vales.
5. **Vento a tre scale con occlusione nei vertici** su un solo tipo di albero di Cedar Deep.

## Quinto giro (25/12/2026): cortecce, tetti, muri, pietre modulari e rocce

Chiesto da Valerio per le cortecce (superfici più tridimensionali, pulite e verosimili). Trascrizioni lette a brani, nessun fotogramma. Niente installato o provato.

### Come sono fatte oggi le cortecce (letto nel codice)

`tools/blender/trees/tree_textures.py`, funzione `bark`: righe ondulate calcolate con numpy, 1024×2048, normale ricavata dalla stessa altezza.
Ontano e quercia si leggono come strisce; la texture del cedro ha già placche. Il tronco è un tubo liscio con la base allargata a cinque lobi (`make_tree.py`, `tube`).

### Metodo consigliato

1. Una **sola altezza per specie** (Voronoi di tipo Chebyshev allungato in verticale e distorto per le placche, rumore fine per le fibre), da cui cuocere normale, occlusione, cavità e colore. Non ricavare l'altezza dalla luminosità di un'immagine.
2. **Rilievo nella mesh** sul piede del tronco (vedi [rilievo](../rilievo-superfici/2-geometria-spostata.md)) e radici vere che entrano nel terreno, con terra e muschio che salgono come già fa lo shader.
3. Per le conifere provare prima `assets/art/environments/library3d/conifer_bark` (ha già l'altezza).
4. Poly Haven (CC0) elenca 24 cortecce, fra cui `bark_brown_01`, `bark_willow`, `pine_bark`, `jolcham_oak_bark_01`: base da ridipingere. Non scaricate.
5. Higgsfield (Muse) al massimo come tavola del colore per specie, non per normali o altezza.

| Video | Che cosa insegna | Minuto |
|---|---|---|
| [Corteccia procedurale in Blender](https://www.youtube.com/watch?v=6ECeHoATa74) (Ryan King Art) | Voronoi Chebyshev allungato e spostamento vero in Cycles: per noi serve a cuocere le mappe | 1-8 |
| [Kit modulari di Fallout 4](https://www.youtube.com/watch?v=QBAM27YbKZg) (GDC) | L'ingombro della griglia è il **massimo** del pezzo, non il punto di partenza: serve margine per non avere muri sovrapposti che sfarfallano; punti di origine decisi subito; kit a senso unico solo sapendo cosa si perde | 4-7 |
| [Risorse modulari, artisti di Santa Monica e Naughty Dog](https://www.youtube.com/watch?v=gaUcEoh_-AQ) | Bordi agganciati al vertice, stessa densità di texture su tutti i pezzi così le trame continuano, angoli dedicati, fasce (trim) e decalcomanie per spezzare la ripetizione | 1-6 |

Tetti, muri e pietre restano sulle tecniche già annotate: file di tegole vere allineate a quelle dipinte e una "ricetta" di casa (quarto giro), trim sheet (secondo giro), pietre ritagliate una per una ([TECNICHE.md](../../TECNICHE.md)).
**Rocce scolpite:** non ho trovato un video nuovo solido (quasi solo clip di un minuto). Resta la prova di strati e detriti del quarto giro.

### Cosa proverei dal quinto giro, in ordine

1. **Corteccia con placche vere per la quercia di Stillmere**, da una sola altezza, confronto prima e dopo da vicino e a 10 m.
2. **Radici e rilievo al piede** su un solo cedro gigante di Cedar Deep, misurando i triangoli.
3. **`conifer_bark` della libreria** su un tronco di Cedar Deep.
4. **Controllo del kit** su muri e tetti di Scrivenhold: margine nella griglia, densità di texture uguale, angoli dedicati.
5. **Strati e detriti** sulle rocce di Eight Vales (già proposto).

## Sesto giro (26/12/2026): Blender con Claude, Higgsfield, Material Maker

Chiesto da Valerio. Trascrizioni lette a brani, minuti approssimativi. Nessuna installazione.

| Video o repository | Che cosa insegna | Utile per |
|---|---|---|
| [The Secret Workflow That Makes Claude a 3D Genius](https://www.youtube.com/watch?v=H5YzNSF2j0U) (Chase AI, 15 min) e [blender-to-web](https://github.com/cth9191/blender-to-web) (MIT) | Dal concept a una tavola delle parti e a un `parts.json` con misure, materiali e attacchi (min. 2-4); un agente controlla solo i conti; un agente per parte scrive il suo script (4-7); **giudici alla cieca** confrontano schermate e concept e dicono "quale è fatto da un professionista e quali tre cose lo tradiscono" (7-9) | Controllo di fedeltà di modelli e luoghi. Molti agenti, quindi molti token: per noi basta un solo giudice alla cieca |
| [Rocce stilizzate, parte 1](https://www.youtube.com/watch?v=VDVMxQiryKg) (Stylized Schools) | Cubo suddiviso, spostamento Voronoi, pennello di raschiatura per piani larghi, pochi dettagli fini così la roccia si può ingrandire; muschio con maschere dall'alto nella parte 2 | Rocce di Eight Vales |
| [Pietra dipinta in Substance Painter](https://www.youtube.com/watch?v=aYlAQYcp4s8) (Stylized Schools) | Variazione chiaro e scuro, **filo chiaro sugli spigoli** dalla curvatura (netto più sfumato), cavità scure, sfumatura scura alla base per appoggiare gli oggetti a terra | Materiali, pietre e prop |
| [Tutorial ufficiale di Higgsfield](https://www.youtube.com/watch?v=9OCjtX42iVs) (30 min) | Ruoli dei modelli: Soul 2 per personaggi realistici, Seedream 5.5 per ritocchi e fusioni, GPT Image per le scritte | Niente di nuovo per noi |
| [Piastrelle di pietra in Material Maker](https://www.youtube.com/watch?v=8GkZK29U-1A) (NoPoly) | Basi: forma, ripetizione, tiler avanzato | Niente di nuovo |

[Rocce a strati in Material Maker](https://www.youtube.com/watch?v=TEeRHkSKnO0) ha solo musica: la trascrizione non dice nulla.
Le ricerche su rive bagnate e raggi di luce hanno dato quasi solo brevi dimostrazioni in Unity e Unreal. Le causticità ci sono già in `storybook_water.gdshaderinc`.

### La prova fatta: filo chiaro sugli spigoli

[spigoli_dipinti.py](prove/spigoli_dipinti.py) legge la mappa delle normali di un materiale della libreria, trova gli spigoli sporgenti e li schiarisce (un filo netto più uno sfumato). Sola lettura sulla libreria.

```
python3 docs/ricerche/video-youtube/prove/spigoli_dipinti.py uscita.jpg hollow_fieldstone vales_terrace_wall
```

![Prima e dopo su quattro materiali](prove/spigoli_confronto.jpg)

**Risultato:** si vede, ma poco. Sul selciato di Hollow Plains e sul muro di Eight Vales gli spigoli si accendono un po'; sulle rocce muschiose e viste da lontano quasi nulla. Il motivo è che `lib3d/build.py` dipinge già cavità e creste larghe: mancava solo il filo stretto. Non costa memoria. Visto con la luce di anteprima, non nel gioco. **Messa da parte**: utile al massimo come ritocco quando si rifà un materiale di pietra squadrata.

### Cosa proverei dal sesto giro, in ordine

1. **Giudice alla cieca**: provato il 26/12 sulle sette terre, [funziona](prove/giudice_alla_cieca.md).
2. **Sfumatura scura alla base** di muri e rocce, per appoggiarli al terreno.
3. **Rocce a piani larghi** prima dei dettagli fini.

## Settimo giro (26/12/2026): ricerca approfondita e prove

Chiesto da Valerio perché il sesto era troppo breve. Quattro ricerche in parallelo, in più lingue.

| Tema | Ricerche | Video aperti | Con fotogrammi | Note complete |
|---|---|---|---|---|
| Blender con Claude | 30 (28 su YouTube, 2 sul web) | 7 | 6 | [blender-claude.md](settimo-giro/blender-claude.md) |
| Higgsfield | 18 (17 su YouTube, 1 sul web) | 8 | 5 | [higgsfield.md](settimo-giro/higgsfield.md) |
| Material Maker e superfici | 32 | 6 | 6 | [material-maker.md](settimo-giro/material-maker.md) |
| Ambienti dipinti a mano | 18 | 12 | 12 | [ambienti.md](settimo-giro/ambienti.md) |
| **Totale** | **98** | **33** | **29** | |

Su Higgsfield, prompt e tavole non ho trovato niente di nuovo rispetto a ciò che il progetto ha già. Per strade e ruscelli a nastro non ho trovato video utili.

### Prove

| Tecnica | Su che cosa | Esito |
|---|---|---|
| Controllo dei pezzi sospesi ([pezzi_sospesi.py](prove/pezzi_sospesi.py)) | 12 case di Narrows e Scrivenhold, 22 secondi | **Trova un difetto vero:** in cima ai camini di Narrows le pietre stanno staccate dalla canna ([immagine](prove/camino_narrows.jpg)). La stessa segnalazione compare in più case |
| Contatto col suolo per le rocce ([prova](prove/roccia_al_suolo.md)) | un masso, Godot | **Si vede**, effetto moderato. Da provare in una terra |
| Sfaccettature nella normale ([pennellate.py](prove/pennellate.py)) | masso muschioso, arenaria, assi | **Scartata:** sembra una mimetica, soprattutto sul legno ([confronto](prove/pennellate_confronto.jpg)) |
| Filtro Kuwahara sul colore (stesso script) | gli stessi | **Scartata:** quasi invisibile, i materiali sono già a campiture |

Già nel gioco, quindi non riprovate: sporco, colature e schizzi al piede dei muri (`kit_surface.gdshader`), strati e cenge delle rocce (`storybook_cliff.gdshader`). La luce morbida cotta del terzo giro era già stata provata e [scartata](../../TECNICHE.md#luce-morbida-cotta-nei-modelli).

Il controllo dei pezzi segnala molte cose anche sul tetto e sulla pergola di `hold_arch_scholar_b` (51): non le ho controllate, possono essere volute.
