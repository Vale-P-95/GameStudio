# Studio di animazione: licenze, rischi e tecniche (24/12/2026)

Ambito: `tools/mocap/studio/`, `tools/mocap/*.py`, `tools/godot/anim_studio/`. Il gioco sarà venduto su Steam.
Non è un parere legale. "Verificato" significa letto il 24/12/2026 sulla fonte indicata (alcune pagine web
da copia in cache di pochi giorni o settimane) o controllato sui file.

## In breve

- Nessuna licenza trovata vieta di vendere un gioco con le animazioni prodotte dallo studio.
- **Nel gioco entrano solo le animazioni** (rotazioni e spostamenti sullo scheletro di Wren). Nessun codice,
  peso o modello del corpo di terzi viene distribuito. Gli obblighi di "allegare la licenza" scattano solo se si
  ridistribuisce il materiale.
- **DINOv3 c'è, ed è la questione rimasta aperta nel documento del 22-23/12**: sia `body_s240000.ckpt` sia
  `vitpose.pth` contengono un backbone DINOv3 ViT-H/16+, non solo il primo. La licenza DINOv3 consente l'uso
  commerciale; il punto aperto è che NVIDIA non la cita sulla scheda del modello.
- Il rilevatore YOLOX HumanArt non è usato.
- Da dichiarare nel questionario IA di Steam (vedi in fondo).

## Componenti

| Componente | Licenza | Cosa copre / a che serve | Nel gioco | Obblighi per noi |
| --- | --- | --- | --- | --- |
| [GEM-X, codice](https://github.com/NVlabs/GEM-X) (commit `4aef145`) | Apache 2.0; alcuni file di mani e smoothing sotto OpenMDW 1.1; parti MIT (guided-diffusion) e BSD-3 (PyTorch3D); `ATTRIBUTIONS.md` riporta anche la SAM License | programma che ricava il movimento | no | nessuno finché non lo ridistribuiamo |
| [GEM-X, pesi](https://huggingface.co/nvidia/GEM-X) (`body_s240000`, `vitpose`, `motion_native77`, statistiche) | [NVIDIA Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license) (rev. 24/10/2025) | commerciale sì; NVIDIA non rivendica diritti sugli output | no | ridistribuendo: copia della licenza e nota di attribuzione. Cade se si fa causa a NVIDIA per il modello |
| Backbone DINOv3 dentro i due checkpoint | [DINOv3 License](https://github.com/facebookresearch/dinov3/blob/main/LICENSE.md) (rev. 19/08/2025) | commerciale sì, senza royalty; vietati usi militari, spionaggio, nucleare, armi e paesi sanzionati | no | ridistribuendo i pesi: allegare la licenza |
| Osservatore 2D "ViTPose" (`vitpose.pth`) | NVIDIA Open Model License + DINOv3 (sopra) | punti 2D; il nome dichiarato è `vitpose77-dinov3-huge-metrosim-256x192-v1` | no | come sopra. Non è il ViTPose pubblico originale |
| [SAM 3D Body](https://github.com/facebookresearch/sam-3d-body/blob/main/LICENSE) | SAM License | **i suoi pesi non sono nello studio**. Il codice GEM-X sa inizializzarsi da essi. Usato a parte su Higgsfield (`sam_3_3d_body`, 22-23/12) solo come riferimento di posa | no | stessi divieti di DINOv3; ridistribuendo i pesi: allegare la licenza |
| [SOMA-X, codice e asset](https://huggingface.co/nvidia/SOMA-X) (`py-soma-x` 0.3.3) | Apache 2.0, "ready for commercial use" | scheletro e corpo usati da GEM; `read/rest_skeleton.json` ne contiene le posizioni a riposo | no | se si pubblica il repository: conservare la nota di origine (già nel file) |
| [MHR](https://github.com/facebookresearch/MHR) | Apache 2.0 | rig di Meta incluso in SOMA-X; in GEM serve alle mani, che non usiamo | no | nessuno |
| [MediaPipe, codice](https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE) | Apache 2.0 | lettura video | no | nessuno |
| Pesi [posa](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20BlazePose%20GHUM%203D.pdf) e [mani](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20Hand%20Tracking%20(Lite_Full)%20with%20Fairness%20Oct%202021.pdf) | Apache 2.0 (scritto nelle schede) | punti, dita, "onestà" | no | nessuno. La scheda posa mette fuori scopo la profondità accurata e la sorveglianza |
| [YOLOX](https://github.com/Megvii-BaseDetection/YOLOX/blob/main/LICENSE), pesi HumanArt | codice Apache 2.0; dati [Human-Art](https://github.com/IDEA-Research/HumanArt) solo non commerciali | rilevatore di persone previsto da GEM-X | no | **non scaricarlo e non usarlo** |
| NumPy, SciPy | BSD-3-Clause (i pacchetti includono parti con licenze permissive) | calcolo | no | nessuno |
| [OpenCV](https://github.com/opencv/opencv-python) | Apache 2.0 (la libreria); le ruote pip includono FFmpeg LGPL | video e immagini | no | nessuno; non copiarlo nel gioco |
| [`bpy` / Blender](https://www.blender.org/support/faq/) | GPL | `retarget.py`, `render.py`, `rename.py`, `studio/render` | no | i file prodotti sono nostri; **se distribuiamo gli script che importano `bpy`, vanno sotto GPL** |
| PyTorch, Transformers, ONNX Runtime, Pillow, trimesh, ffmpeg | permissive (ffmpeg LGPL/GPL secondo la build) | ambiente di lavoro | no | nessuno |
| Godot (pannello `anim_studio`) | MIT | strumento e motore | il motore sì | la nota MIT di Godot va nei crediti del gioco (a prescindere dallo studio) |

`tools/` ha il `.gdignore`, quindi lo studio non finisce nell'export Godot.

### YOLOX: controllo

`tools/mocap/run.py` sostituisce `detect_track` e `YOLOXONNX` con un riquadro ricavato dal fondo grigio, e
`studio/pipeline.py` lancia GEM solo tramite quello script. Sulla macchina di lavoro non c'è alcun file
`yolox*.onnx`. Attenzione: il comando originale `gem-infer` di GEM-X cerca invece `weights/yolox_humanart.onnx`.

## Rischi aperti, in parole semplici

1. **DINOv3 non dichiarato da NVIDIA.** Dentro i pesi ci sono le reti di Meta (controllati i nomi dei tensori e il
   codice `dinov3_vith16plus`); la scheda GEM-X offre tutto sotto licenza NVIDIA e non nomina DINOv3. Anche se
   valesse in pieno la licenza Meta, il nostro uso (interno, senza ridistribuire) è consentito. Rischio basso.
   La [pagina Meta](https://ai.meta.com/resources/models-and-libraries/dinov3-license) (versione 14/08/2025)
   chiede anche la scritta "Built with DINOv3" a chi distribuisce; il testo su GitHub (19/08/2025) non la
   contiene. Se mai distribuissimo pesi o un programma che li contiene, seguire la versione più severa.
2. **Possibile eredità da SAM 3D Body.** Il codice GEM-X ha un avvio "da checkpoint SAM 3D Body" e il repository
   allega la SAM License, ma NVIDIA non dice se i pesi pubblicati derivino da lì. **Non confermato**. Stesse
   conclusioni del punto 1. Il documento del 22/12 ("la fase immagine usa pesi SAM 3D Body") è da leggere così.
3. **Clausola armi.** DINOv3 e SAM vietano l'uso per "sviluppo o uso di armi". Si riferisce ad armi vere e
   controlli all'esportazione; animare spade in un gioco non ci sembra rientrarvi. È un'interpretazione nostra.
4. **File SMPL nel pacchetto SOMA-X.** Il repository si dichiara Apache 2.0 ma contiene cartelle `SMPL/`, `SMPLX/`,
   `MANO/`, legate a modelli con licenze proprie non commerciali o separate. Non le usiamo (il corpo è `soma`):
   quando si riscaricano gli asset, **escluderle**.
5. **Dati di addestramento.** Per GEM-X e SOMA-X abbiamo solo la dichiarazione di NVIDIA (dati propri o con
   licenze compatibili con il commercio); non è verificabile.
6. **Nessuna garanzia.** Tutte queste licenze forniscono il materiale "così com'è": non proteggono da pretese di
   terzi.
7. **Termini modificabili.** Meta e Higgsfield possono cambiarli. Rileggerli e salvarne copia prima del rilascio.

## Higgsfield: video generati usati come riferimento di movimento

Fonte: [Terms of Use](https://higgsfield.ai/terms-of-use-agreement), "Last updated: December 16, 2026";
[annuncio dell'aggiornamento](https://higgsfield.ai/blog/terms-of-use-privacy-policy-update).

- **Uso commerciale: sì.** §4.4: "Company does not claim ownership of any of your Inputs or Outputs, nor does it
  restrict your commercial use of Outputs."
- **Nessuna esclusiva né garanzia:** altri possono ottenere risultati simili (§4.4); niente garanzia di non
  violazione, i diritti vanno verificati da noi (§13); l'utente tiene indenne Higgsfield (§12).
- **Divieto di addestrare modelli** con gli output o dati derivati (§5.2(iv)). **Vale anche per le nostre clip**
  ricavate da quei video: non usarle per addestrare un modello di movimento senza permesso scritto.
- Vietato presentare un output come fatto da un essere umano (§5.2(xi)).
- Higgsfield può usare input e output per migliorare i suoi modelli (§4.4), salvo contratti Enterprise.
- I modelli di terzi (i nostri video: `seedance_2_0_mini`, di ByteDance) portano anche le regole d'uso del
  fornitore, e prevalgono le più severe (§8). **Non ho verificato il testo di ByteDance applicabile.**
- Incoerenza da segnalare: un [articolo del blog Higgsfield](https://higgsfield.ai/blog/ai-video-commercial-use)
  indica l'uso commerciale dai piani a pagamento, mentre termini e
  [centro assistenza](https://higgsfield.ai/creator-hub/help-center/account/who-owns-my-generations-and-can-i-use-them-commercially)
  non pongono il limite. Generare sempre con il piano a pagamento, come fatto finora.
- Ogni video va registrato in `assets/ai-generated/AI_ASSET_LOG.md`; non usare video di persone o di altri giochi
  come sorgente.

## Steam

Le animazioni derivano da video generati con IA e sono contenuto che il giocatore vede: dichiararle come
contenuto **pre-generato** nel [Content Survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey),
insieme agli altri asset IA. A gennaio 2026 Valve ha precisato che gli strumenti usati solo per lavorare meglio
non vanno dichiarati ([PC Gamer](https://www.pcgamer.com/software/ai/steam-updates-ai-disclosure-form-to-specify-that-its-focused-on-ai-generated-content-that-is-consumed-by-players-not-efficiency-tools-used-behind-the-scenes/),
fonte terza): questo non toglie l'obbligo per le clip. Ricontrollare il modulo al momento della pubblicazione.

## Tecniche imparate (da copiare nella raccolta Godot)

**Sorgente video**
- Camera fissa, una sola persona, fondo liscio, abiti aderenti, figura intera. Un cappotto lungo nasconde le gambe.
- La profondità da una sola camera è debole: nelle prove 2D e 3D differiscono (arti: mediana 8-26°). Il 2D che
  combacia non prova che il 3D sia giusto.
- Modello 3D temporale (GEM-X) per il corpo, MediaPipe per dita, punti 2D e per dire cosa si è visto davvero.

**Onestà del dato**
- Ogni articolazione porta una confidenza; sotto 0,5 è "non misurata" e va segnalata. Un tratto ricostruito non
  diventa "visto".
- Un controllo non misurabile non conta mai come superato (verdetto `INCOMPLETE`).

**Pulizia, in quest'ordine**
- Riempi i buchi, togli gli scatti di 1-2 fotogrammi, chiudi il ciclo, filtra a fase zero solo dove il moto è
  lento o incerto (mai su pose chiave, impatti, appoggi), poi limiti di articolazione, terreno, peso, piedi.
- Piedi: contatti da velocità e altezza di tallone e punta, poi IK a due ossa; bacino giù al massimo 5 cm, gamba
  mai oltre il 98,5% di estensione.
- Misurare il tremolio separando busto e braccia da gambe e piedi (quota sopra 8 Hz: 0,065 e 0,20): l'appoggio
  del piede è alta frequenza vera.
- Le frenate con scivolata vanno dichiarate, altrimenti il blocco piedi le cancella.

**Retargeting**
- Busto e testa per rotazioni, gambe con IK verso bersagli in scala sulla lunghezza della gamba, braccia per
  direzioni con gomito a cerniera e torsione limitata.
- Capsule misurate dalla mesh per tenere mani e avambracci fuori dal corpo (60° percentile, per ignorare le falde).
- Armi: punto di presa e asse presi dal socket del gioco, con un test che li confronta con la scena.

**Godot 4**
- Godot non legge mp4: estrarre i fotogrammi con `ffmpeg -i video.mp4 -q:v 3 -start_number 0 f%05d.jpg`.
- Tenere gli strumenti in un progetto Godot separato sotto `tools/` con `.gdignore`: non entrano nell'export.
- Pannello di confronto: camera calcolata dai punti 2D (posizione, imbardata, beccheggio, fov), A/B e fantasma,
  linea del tempo con pose chiave trascinabili, correzioni in JSON separato senza toccare il file originale.
- Clip esportate in glTF a 30 fps lineare; contatti e parti nascoste in un `.json` accanto (glTF non li ospita).
- Verificare il **GLB esportato**, non i dati intermedi, e poi guardare a occhio peso, anticipo e silhouette.

## Fonti (consultate il 24/12/2026)

- https://github.com/NVlabs/GEM-X e, nel clone, `ATTRIBUTIONS.md`, `docs/PRETRAINED_MODELS.md`, `docs/configs/body_video_native77.yaml`
- https://huggingface.co/nvidia/GEM-X
- https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license
- https://github.com/facebookresearch/dinov3/blob/main/LICENSE.md
- https://ai.meta.com/resources/models-and-libraries/dinov3-license
- https://github.com/facebookresearch/sam-3d-body/blob/main/LICENSE
- https://huggingface.co/nvidia/SOMA-X e https://github.com/NVlabs/SOMA-X/blob/main/LICENSE
- https://github.com/facebookresearch/MHR/blob/main/LICENSE
- https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE
- https://storage.googleapis.com/mediapipe-assets/Model%20Card%20BlazePose%20GHUM%203D.pdf
- https://storage.googleapis.com/mediapipe-assets/Model%20Card%20Hand%20Tracking%20(Lite_Full)%20with%20Fairness%20Oct%202021.pdf
- https://github.com/Megvii-BaseDetection/YOLOX/blob/main/LICENSE
- https://github.com/IDEA-Research/HumanArt
- https://github.com/opencv/opencv-python
- https://www.blender.org/support/faq/
- https://higgsfield.ai/terms-of-use-agreement
- https://higgsfield.ai/blog/terms-of-use-privacy-policy-update
- https://higgsfield.ai/blog/ai-video-commercial-use
- https://higgsfield.ai/creator-hub/help-center/account/who-owns-my-generations-and-can-i-use-them-commercially
- https://partner.steamgames.com/doc/gettingstarted/contentsurvey
- https://www.pcgamer.com/software/ai/steam-updates-ai-disclosure-form-to-specify-that-its-focused-on-ai-generated-content-that-is-consumed-by-players-not-efficiency-tools-used-behind-the-scenes/

Licenze di NumPy, SciPy, PyTorch, Transformers, ONNX Runtime e trimesh: lette dai metadati dei pacchetti
installati. Pillow, ffmpeg e Godot: licenze note, non ricontrollate oggi.

Skill usate: nessuna (verifica diretta sulle fonti, con il metodo di `verifica-fonti`).
