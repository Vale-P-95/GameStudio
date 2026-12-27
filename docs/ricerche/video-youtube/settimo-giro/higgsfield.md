# Ricerca: Higgsfield e flussi immagine-verso-3D, multivista, coerenza, animazione (26/12/2026)

Solo lettura. Nessuna generazione, nessun credito speso, nessun file scaricato, repository non modificato.

**Conteggi:** 17 ricerche diverse su YouTube + 1 ricerca web (più 2 pagine lette: Hugging Face e GitHub di MoCapAnything, copie in cache);
8 video aperti (trascrizione automatica, intera o a brani); 5 di questi anche con fotogrammi.
Non contati i tentativi falliti (un gruppo di richieste andato in errore). I titoli di YouTube arrivavano tradotti in italiano.

## Ricerche fatte

1. higgsfield 3d game asset workflow
2. higgsfield MCP game assets claude
3. consistent art style game assets AI style bible 2026
4. AI concept art to 3D model multiview turnaround Hunyuan game ready
5. 画像から3Dモデル ゲーム素材 AI 三面図 2026
6. AI生成3D 游戏资产 三视图 混元3D 流程
7. AI video reference animation for 3D game characters mocap from AI video
8. generate creature animation reference AI video to Blender quadruped
9. stylized environment concept to 3D scene AI workflow hand painted 2026
10. project concept art onto 3D model texture Blender AI stylized
11. AI 3D 모델 생성 게임 에셋 텍스처 2026
12. flujo de trabajo IA imagen a 3D para videojuegos 2026
13. нейросеть 3D модель из картинки для игры пайплайн 2026
14. workflow IA image vers 3D jeu vidéo cohérence style 2026
15. image to 3D modular parts segmentation P3-SAM game asset
16. Claude Blender judge concept art compare screenshots 3D agent loop
17. turnaround sheet image model orthographic consistency trick 3D modeling
18. (web) MoCapAnything V2 github, licenza e requisiti

## Video visti

Minuti approssimativi. Le date sono quelle di pubblicazione.

| Video | Canale, data | Che cosa insegna (minuti) | Fotogrammi |
|---|---|---|---|
| [Animate any 3D character from video](https://www.youtube.com/watch?v=D-n-zdb59lo) | PixelArtistry, 28/10/2026, 9 min | Mocap-Anything V2: da un video a un'animazione BVH su qualsiasi scheletro, animali compresi (0:00-2:30); demo (3:00-3:45); le ossa a volte si capovolgono (3:45) | 1:40 pagina GitHub; 3:08-3:42 demo raptor → fenicottero con scheletro previsto; 4:25 importazione in Blender; 4:45 fenicottero animato con texture |
| [Hy3D 3.6, personaggi game-ready](https://www.youtube.com/watch?v=WcJBCMwj6yk) | Stefan 3D AI, 07/12/2026, 26 min (sponsorizzato da Higgsfield) | Hunyuan 3.6 contro 3.1 e Tripo 3.5 (2:30-6:00); low poly Polygen 3.0 con topologia ancora strana (7:40-10:00); **personaggio a pezzi**: ogni parte isolata con un modello di immagini, generata da sola e rimontata in Blender (11:15-16:50) | 12:10 spallaccio isolato su fondo neutro; 15:00 pezzi in Blender; 16:30 adattamento con pennello elastico; 16:45 panda rosso montato |
| [Claude Code da concept a modello](https://www.youtube.com/watch?v=-XbKxHisEVw) | Grant Engberson, 08/11/2026, 26 min | Senza confronto affiancato il risultato è brutto (1:00-2:00); **non adattare la geometria ai pixel di un concept generato**: angoli e proporzioni sono inventati (5:40-6:20); note disegnate sui render (8:00); manuale degli attrezzi di Blender, pagina per annotare i render, un revisore separato che aggiorna il manuale (9:50-14:00) | 1:00 primo modello; 6:00 viste per parte (spada); 8:20 concept e render del volto affiancati. Gli altri tre fotogrammi chiesti sono usciti neri |
| [2D illustration to 3D](https://www.youtube.com/watch?v=W-cfOtAjFNI) | Higgsfield Animation, 29/09/2026, 15 min (canale ufficiale) | Vista posteriore generata dalla frontale (3:40); T-pose a mani vuote e oggetti su immagini separate (7:10-8:00); rig al primo colpo ma in circa 2 ore (9:00); video di Blender dato a Seedance come riferimento: senza riferimento il movimento non ha peso (11:40-14:00) | 6:15 illustrazione e mesh; 9:20 T-pose; 10:10 rig; 11:20 la tazza contro il viso |
| [Foresta stilizzata con AI](https://www.youtube.com/watch?v=z4qnsmBlxLc) | Building Aeon, 27/12/2025, 20 min | Da un'immagine-bersaglio si isola l'albero; **tavola a griglia con tanti piccoli oggetti** e una sola generazione 3D, poi separati in Blender (1:00-3:10); decimazione a gradini e LOD (3:40-7:00) | 1:20 albero isolato; 2:15 griglia di piante; 5:00 albero decimato in Blender |
| [AI video to mocap](https://www.youtube.com/watch?v=yQzjKRp9t0o) | CGDive, 22/07/2026, 12 min (sponsorizzato da Neural4D) | Manichini di colori diversi su fondo bianco, telecamera ferma dichiarata nel prompt, mocap di Unreal 5.8, tre fotogrammi chiave da correggere (1:00-6:00); viste multiple per il 3D (8:00-9:00) | no |
| [How I actually use AI as a 3D artist](https://www.youtube.com/watch?v=MVgBZsoResQ) | On Mars 3D, 03/11/2026, 14 min | Farsi intervistare prima di scrivere uno strumento (2:30); controllo automatico di n-gon e nomi (3:40). Letto solo l'inizio | no |
| [Higgsfield + Blender](https://www.youtube.com/watch?v=GHxiyxLaTFc) | Smart Poly, circa 09/2026, 11 min | Plugin Higgsfield in Blender, palazzo fotorealistico, previs poi Seedance. Letti i primi 5 minuti | no |

## Le 3 tecniche più promettenti

Su Higgsfield in sé (prompt, tavole, coerenza di stile) non ho trovato niente di nuovo rispetto a `guida-prompt-higgsfield.md` e `fedelta-riferimento`.
Il guadagno possibile è nei passaggi attorno.

### 1. Mocap-Anything V2: animazioni per i quadrupedi da un video

- **Che cosa è:** video monoculare → rotazioni sullo scheletro che gli dai (FBX riggato). Pagina [GitHub](https://github.com/phongdaot/MocapAnything) e [pesi](https://huggingface.co/kehong/MoCapAnythingV2-weights): codice e pesi dichiarati MIT, checkpoint di circa 464 MB.
- **Riserve da chiarire prima di usarlo nel gioco:** i pesi sono addestrati anche sui movimenti Truebones Zoo, che hanno termini propri (il repo non li ridistribuisce); lo scontornatore incluso (RMBG-1.4, BRIA) ha licenza a parte e va escluso o controllato. CPU e memoria richieste non sono dichiarate.
- **Prova in cloud, senza crediti:** (serve l'ok al download di codice e pesi)
  1. In Blender headless, rendere il cammino che abbiamo già di una creatura a quattro zampe (es. bonnacon) con camera ferma di lato e fondo liscio. Video nostro, nessun problema di diritti.
  2. Esportare in FBX lo scheletro di un'altra (es. kelpie) e passarlo a `examples/custom_rig/run.sh`.
  3. Portare il BVH sul rig, controllare con `keyframe-coach` (piedi che scivolano, scatti) e con un filmato accanto all'originale.
- **Che cosa aspettarsi:** un andamento riconoscibile ma da ripulire; il video stesso mostra ossa che si capovolgono. Su CPU (4 core, 15 GB) può essere lento o non partire: la prima cosa da misurare. Il valore vero arriva dopo, con video di animali veri (servono video con diritti chiari) per andature, impennate e scarti che oggi scriviamo a mano.

### 2. Creature e personaggi generati a pezzi

- **Che cosa è:** dalla tavola approvata si isolano le parti (corazza, cintura, arma, coda, corna) su fondo neutro, ciascuna diventa un modello a sé e si rimonta in Blender. Ogni parte ha tutta la risoluzione di texture e geometria per sé, e le armi non escono fuse alla mano (ci è successo con l'homo salvadego).
- **Prova in cloud, senza crediti:** su una creatura già fatta con un accessorio debole, misurare la densità di texture (px/m) dell'accessorio rispetto al corpo; rifare quell'accessorio come pezzo separato in Blender (D-055), agganciarlo a un osso e confrontare i primi piani con il concept, prima e dopo.
- **Prova con crediti (da approvare a parte):** un solo pezzo di una sola creatura (Muse 0,25 per isolarlo più la generazione 3D, circa 17 con una vista secondo la skill).
- **Che cosa aspettarsi:** dettagli molto più netti sul pezzo; lavoro di montaggio (nel video 34 minuti a mano) e giunte da nascondere. Il volto resta quello della base (E-22). Sensato per boss e creature di punta, non per tutte: il costo cresce con il numero di pezzi.

### 3. Confronto per parte con note sul render, e niente misure sul concept

- **Che cosa è:** si lavora una parte alla volta; ogni giro produce concept e render della sola parte, affiancati; le correzioni si scrivono (o si disegnano) sull'immagine; un revisore separato decide quali correzioni diventano regola del manuale. Avvertimento utile: un concept generato non è una proiezione esatta, quindi non si piega la geometria per farla combaciare ai pixel.
- **Che cosa abbiamo già:** il giudice alla cieca (luogo intero) e `ERRORI.md`. Manca il confronto per singola parte.
- **Prova in cloud, costo zero:** il ponte di Scrivenhold che il giudice ha trovato troppo squadrato. Script che ritaglia concept e render di spalletta, arco e selciato in tre coppie, un giro di note per parte, poi di nuovo il giudice alla cieca sull'insieme (un agente nuovo). Se nel frattempo il ponte è già stato corretto, usare un altro luogo segnalato.
- **Che cosa aspettarsi:** correzioni più mirate e meno giri a vuoto; spende token, non crediti. È un metodo, non dà da solo un salto di resa.

## Fuori dal podio

- **Tavola a griglia di piccoli oggetti → una sola generazione 3D** (Building Aeon): interessante per piante e detriti organici con pochi crediti. Contro: tutti gli oggetti si dividono le facce e la texture di un solo modello, quindi ognuno esce più povero; per gli oggetti semplici vale D-055 (Blender). Da provare solo se serve varietà di sottobosco.
- **Video di Blender come riferimento per Seedance:** il risultato è un filmato, non un'animazione modificabile; costa crediti. Potrebbe servire solo come ingresso al punto 1.

## Scartato, e perché

- **Hunyuan 3.6 / Tripo 3.5 al posto di 3.1:** nel video la 3.6 sta solo sul sito cinese e l'autore la aspetta sugli aggregatori; il nostro connettore va ricontrollato prima (non l'ho fatto). La topologia low poly Polygen 3.0 resta irregolare. Da segnare: quando la 3.6 compare su Higgsfield, un solo confronto con la 3.1 su una tavola già usata.
- **Aggirare i limiti giornalieri di Hunyuan con più account** (accennato nel video): contro le condizioni del servizio.
- **Plugin Higgsfield per Blender e scene generate con modelli GPT:** servono plugin installato e crediti; il risultato mostrato è fotorealistico e non è il nostro stile.
- **Mocap di Unreal, Neural4D, mocap da video generati:** legati a Unreal o a un servizio a pagamento, e solo per umani; per Wren abbiamo GEM-X (`tools/mocap/`).
- **Vista posteriore generata dalla frontale:** la tavola multivista che usiamo è più coerente.
- **Separazione automatica in parti (P3-SAM, Bang to Parts, SAM 3D):** trovate solo nelle ricerche, video non aperti; `tripo_segment` è già citato nella skill.
- **Strumenti di utilità di On Mars 3D:** niente che cambi la resa.
