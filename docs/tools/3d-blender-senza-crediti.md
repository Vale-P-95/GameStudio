# 3D in Blender senza crediti: prova, generatori locali, skill

Ricerca e prova del 22/12/2026 (thread "Ridurre i crediti 3D con Blender"). La regola al §4 è stata approvata
da Valerio lo stesso giorno (D-084, prima numerata D-055, in [DECISIONS.md](../DECISIONS.md)).

## 1. Prova: casa di Hollow Plains

Concept: `assets/art/concept/environments/hollow-plains-emptied-village-concept.jpg`. Kit di 22 pezzi su griglia di 2 m
(muri, timpano, tetto in zolle, camino, porta, gradini, panca, vasi, cesti, legnaia, pali, erba) generato da script Python
in Blender 5.3.1. Crediti Higgsfield spesi: 0. File di prova fuori dal repository, in
`/mnt/project-files/prove/casa-blender-hollow-plains/` (script, `.blend`, GLB, confronti).

| Misura | Valore |
|---|---|
| Triangoli della casa | LOD0 91.677, LOD1 37.068, LOD2 13.726 |
| GLB della casa | 17,1 MB, 5,3 MB, 1,5 MB (texture 4K, 2K, 1K) |
| Materiali | 2, un solo atlante 4K per tutto il kit |
| Tempo di generazione dei tre LOD | meno di 1 secondo a script pronto |

- **Atlante:** intonaco, zolle, travi e assi dalle superfici `surface_hp_*` della PR 323; pietre da `surface_stone_wall`,
  ferro da `surface_iron`. Legno, pietre e parte delle zolle sono ricolorati sul concept. Cotto, vimini, vetro e teste dei
  tronchi sono procedurali.
- **Godot 4.7.2:** aperta in un progetto isolato, Forward+ con rendering software. Il frame time su GTX 1660 Super **non è misurato**.
- **Differenze dal concept:** manca la tettoia a punta sopra la porta; pietre più regolari e tonde; tetto più uniforme;
  niente scarpe né tenda interna. Il LOD0 è pesante soprattutto per i fili d'erba del tetto (34 mila triangoli tra fili ed erbe).
- **Seguito (stesso giorno):** la casa ha la tettoia, le collisioni e cinque edifici compagni; misure e uso nel
  [README del kit](../../assets/art/3d/environments/hollow_plains/hp_house_kit/README.md).
- **Ancora da fare:** vento sull'erba dei tetti, controllo in scena e frame time sul PC.

## 2. Generatori image-to-3D in locale (GTX 1660 Super, 6 GB)

| Modello | VRAM dichiarata | Licenza | Verdetto |
|---|---|---|---|
| Hunyuan3D 2.0 e 2.1 (pesi aperti) | 10 GB forma, 29 GB con texture (fonte secondaria, 2.1) | La licenza [non si applica in UE](https://huggingface.co/tencent/Hunyuan3D-2/blob/main/LICENSE), Regno Unito e Corea del Sud, e vieta lì anche l'uso degli output | Escluso |
| [TRELLIS](https://github.com/microsoft/TRELLIS) | 16 GB | MIT, con sottomoduli a licenza propria | Troppo pesante |
| TRELLIS.2 | 24 GB (fonte secondaria); [una guida](https://trellis2.app/blog/trellis-2-low-vram) indica 6 GB a 512³ con modelli ridotti, senza prove misurate | MIT | Sconsigliato |
| [TripoSG](https://github.com/VAST-AI-Research/TripoSG) | 8 GB | MIT per il codice; licenza dei pesi non verificata | Sopra i 6 GB, solo forma |
| [Stable Fast 3D](https://huggingface.co/stabilityai/stable-fast-3d) | circa 6 GB (fonte secondaria) | Stability Community: uso commerciale sotto 1 milione di dollari l'anno, con registrazione | Al limite |
| [TripoSR](https://github.com/VAST-AI-Research/TripoSR) | circa 6 GB | MIT, codice e modelli | Al limite, modello del 2024 |

Fonte secondaria: [confronto di 2dto3d.app](https://2dto3d.app/open-source-image-to-3d), sito commerciale. Nessuno è stato
installato o provato. La clausola UE riguarda i **pesi aperti** fatti girare in proprio: il servizio Hunyuan dentro
Higgsfield ha condizioni sue, che qui non sono state verificate.

## 3. Skill per Blender, YouTube e Reddit

- **Blender:** la raccolta `blender-*` già installata copre modellazione, kit modulari, texture, LOD ed export. Non serve altro.
- **YouTube:** [claudetube](https://github.com/moazessam376-dev/claudetube) (commit 1c4c890, MIT) è la più adatta: script
  letti, usa solo `yt-dlp` e `ffmpeg`, nessun hook, cookie del browser solo se l'utente imposta `CLAUDETUBE_BROWSER`.
  [claude-video](https://github.com/bradautomates/claude-video) (MIT) aggiunge un hook a ogni avvio e consiglia di mandare i
  video a Gemini. **Nessuna delle due è installata.** Dalle sessioni cloud YouTube risponde con il controllo contro i bot, che non si aggira.
- **Decisione di Valerio (22/12/2026):** i tutorial YouTube si lasciano stare, nessuna skill da installare.
- **Reddit:** l'accesso ai dati richiede [l'approvazione di Reddit](https://www.sprites.ai/blog/reddit-mcp) (fonte secondaria).

## 4. Regola approvata (D-084)

| In Blender, zero crediti | Con base image-to-3D (Meshy per la forma, Tripo per la pelle, D-083) |
|---|---|
| Case, muri, torri, castelli, ponti, recinti, mobili, casse, attrezzi semplici | Creature, personaggi, volti, animali |
| Prop ripetuti in molte copie e pezzi modulari | Forme organiche uniche (alberi monumentali, statue) |

Restano validi concept Higgsfield, texture 4K, nessun contorno disegnato (D-078) e confronto con il concept prima di unire.
