# Movimento da video per le animazioni di Wren (22/12/2026)

Richiesta: portare le animazioni di Wren al livello del video Higgsfield (`wren-higgsfield-tre-colpi.mp4`). Il gioco sarà venduto, quindi contano le licenze di codice, pesi e modello del corpo. Non è un parere legale.

## Candidati

| Strumento | Licenza (codice / pesi / corpo) | Si può usare in un gioco venduto | Hardware | Disco | Scheletro |
| --- | --- | --- | --- | --- | --- |
| **MediaPipe Pose** (provato) | Apache 2.0 / Apache 2.0 (model card) | sì | CPU, qui 121 fotogrammi in pochi secondi | 30 MB di modello, circa 620 MB di ambiente Python | solo punti 3D: rotazioni e torsioni da ricostruire in Blender |
| **SAM 3D Body** con [SAM3DBody-cpp](https://github.com/AmmarkoV/SAM3DBody-cpp) | MIT / SAM License / MHR Apache 2.0 | la SAM License concede uso e distribuzione senza royalty, vieta usi militari, armi e paesi sanzionati | NVIDIA 6 GB (misurati dall'autore 170-270 ms a fotogramma) o CPU (5-15 s a fotogramma, dato dell'autore); su Windows solo senza finestra | 2-6 GB di modelli | esporta BVH |
| [sam-to-bvh](https://github.com/nlarion/sam-to-bvh) | MIT / SAM License / MHR Apache 2.0 | come sopra | Linux e NVIDIA, sviluppato su 24 GB | non dichiarato | BVH con nomi Mixamo e movimento della radice |
| [GEM-X](https://github.com/NVlabs/GEM-X), anche dentro [video2mocap](https://github.com/freddysae0/video2mocap) | Apache 2.0 / NVIDIA Open Model License / SOMA Apache 2.0 | sì ("commercial or non-commercial use"); la fase immagine usa pesi SAM 3D Body | NVIDIA 8 GB o più (video2mocap): **non entra nei nostri 6 GB** nella versione completa | non dichiarato | 77 giunti, mani comprese |
| [BlendCap](https://github.com/Arcomade/BlendCap) | GPL-3.0, include YOLO11 AGPL-3.0; altri componenti non controllati | **non chiarito**: non usarlo per ora | NVIDIA 6 GB consigliati | non dichiarato | addon Blender |
| WHAM, GVHMR, TRAM, PromptHMR | basati sul corpo SMPL | **no**: licenze di ricerca, uso commerciale vietato | — | — | — |

## Prova con MediaPipe sul video dei tre colpi

- Persona trovata in 121 fotogrammi su 121; lo scheletro 2D segue bene braccia e gambe.
- La profondità è debole: la lunghezza apparente delle ossa varia del 10-18%. Il file contiene anche una versione con lunghezze fisse e una lieve lisciatura (`world_fixed_m`).
- Possibili scambi destra/sinistra quando il corpo è di profilo; nessuna torsione di avambracci e busto; la spada non è tracciata; il personaggio non ha movimento della radice (origine tra le anche).
- **Uso consigliato:** riferimento per tempi e pose chiave, non animazione pronta.

File (cartella di progetto `qa/mocap/`): `wren-tre-colpi-pose.json`, `wren-tre-colpi-scheletro.mp4`, `estrai_posa.py`.

## Passaggio allo scheletro di Wren in Blender

1. Un empty per punto, con le posizioni di `world_fixed_m` (assi: y verso il basso, da girare).
2. Sulle ossa del rig un vincolo Damped Track verso il punto figlio, IK sui piedi, busto orientato su spalle e anche.
3. Cuocere l'azione, correggere a mano polsi, spada e piedi.

## Prossimo passo consigliato

SAM 3D Body darebbe rotazioni vere, mani e scheletro completo. I pesi stanno su huggingface.co, che in questo ambiente è bloccato: serve consentire il sito, oppure provarlo sul PC (6 GB, con Linux o Windows senza finestra).

## Pesi di SAM 3D Body: da dove prenderli

La copia convertita [AmmarkoV/SAM3DBody-cpp-onnx-models](https://huggingface.co/AmmarkoV/SAM3DBody-cpp-onnx-models) è pubblica ma **non la usiamo**: si dichiara MIT e non allega la SAM License, che la ridistribuzione richiede. Si usa la fonte ufficiale [facebook/sam-3d-body-dinov3](https://huggingface.co/facebook/sam-3d-body-dinov3): account, accettazione della licenza, approvazione manuale e token di lettura (come segreto dell'ambiente, mai in chat). `model.ckpt` 2,1 GB più `mhr_model.pt` 0,7 GB (misurati il 22/12/2026).

## Verifica delle fonti (22/12/2026)

| Affermazione | Esito | Fonte (titolo e indirizzo) | Nota o correzione |
| --- | --- | --- | --- |
| MediaPipe: codice e modello Apache 2.0 | confermato | [LICENSE](https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE), [model card BlazePose GHUM 3D](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20BlazePose%20GHUM%203D.pdf) | la card dice che non è adatto dove serve profondità metrica |
| SAM License: uso e distribuzione royalty-free, divieti | confermato | [LICENSE](https://github.com/facebookresearch/sam-3d-body/blob/main/LICENSE) | |
| MHR e SOMA-X Apache 2.0 | confermato | [MHR](https://github.com/facebookresearch/MHR), [SOMA-X](https://github.com/NVlabs/SOMA-X) | |
| SAM3DBody-cpp: tempi, dimensioni, BVH, Windows | confermato | [README](https://github.com/AmmarkoV/SAM3DBody-cpp) | dati dell'autore, non misurati da noi |
| sam-to-bvh: MIT, BVH Mixamo | confermato | [README](https://github.com/nlarion/sam-to-bvh) | |
| GEM-X: pesi NVIDIA Open Model License, uso commerciale | confermato | [scheda del modello](https://huggingface.co/nvidia/GEM-X) | |
| GEM-X richiede 8 GB | variante | [video2mocap](https://github.com/freddysae0/video2mocap) | fonte terza; NVIDIA non dichiara un minimo |
| SMPL e derivati vietano l'uso commerciale | confermato | [video2mocap](https://github.com/freddysae0/video2mocap) | fonte terza, coerente con la licenza SMPL nota |

Non verificato: i diritti sul video prodotto da Higgsfield secondo i loro termini.

Skill usate: `verifica-fonti`.

## Aggiornamento del 23/12/2026: GEM-X provato e adottato come percorso candidato

La prova nel cloud ha superato i due limiti scritti sopra: la versione "Body Motion" di GEM-X non richiede una GPU
(4 core, circa 8 minuti per 4 s di video, sotto i 15 GB di RAM) e i pesi si scaricano senza account. Script e passi in
`tools/mocap/`. Dà movimento continuo di corpo e radice; le dita restano quelle della clip di riposo di Wren.

| Componente | Licenza | Fonte |
| --- | --- | --- |
| Codice GEM-X | Apache 2.0 | https://github.com/NVlabs/GEM-X |
| Pesi GEM-X | NVIDIA Open Model License, "ready for commercial or non-commercial use"; dati propri o con licenze compatibili | https://huggingface.co/nvidia/GEM-X |
| Corpo SOMA-X | Apache 2.0 | https://github.com/NVlabs/SOMA-X |
| Rilevatore YOLOX HumanArt | non usato (dati Human-Art non adatti all'uso commerciale, da verificare) | — |

Da confermare prima del rilascio: la scheda di GEM-X non cita la licenza del backbone DINOv3 contenuto nel checkpoint
di posa. I pesi non vengono ridistribuiti: nel gioco entrano solo le animazioni.

