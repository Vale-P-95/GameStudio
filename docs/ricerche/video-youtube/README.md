# Video di YouTube utili al gioco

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
