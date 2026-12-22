# Standard di qualità delle creature 3D

Regola generale di Valerio (21/12/2026, D-049). Vale per ogni creatura prodotta con Higgsfield e Blender da squonk e
basajaun in poi, e per le creature già fatte quando vengono aggiornate. Riscrive in forma analitica le sue indicazioni:

- "cerca di massimizzare i dettagli e renderli chiari e puliti, non solo viso e occhi, anche capelli, corpo, vestiti";
- "crea prompt specifici basati sulle descrizioni del bestiario";
- "non esagerare con il contorno nero, va bene come per le ultime due creature".

I numeri tecnici (triangoli, texture, bake) stanno in
[`docs/tools/creature-pipeline.md`](../../docs/tools/creature-pipeline.md) §2, "Standard di dettaglio". Il riferimento
visivo approvato è la coppia leshy e curupira della PR 226 (prima/dopo in `assets/art/concept/creatures/leshy/` e
`curupira/`).

## 1. Principio

Il dettaglio è **massimo, leggibile e pulito** su tutta la creatura. Massimo significa che ogni parte descritta dalla
scheda è modellata o dipinta, non suggerita. Leggibile significa che si capisce a distanza di gioco (silhouette) e in
primo piano (forma). Pulito significa niente rumore, macchie, sbavature o grana sporca: il dettaglio segue lo stile
"libro illustrato vivo" (D-026), con pennellate e gradienti, mai rumore fotografico.

## 2. Cosa controllare, parte per parte

| Parte | Requisito | Difetto da evitare |
| --- | --- | --- |
| **Volto** | Lineamenti netti (naso, bocca, sopracciglia, rughe) coerenti con l'indole della scheda | Volto piatto o a chiazze |
| **Occhi** | Mesh separate con iride, pupilla, riflesso e palpebra; colore dalla scheda | Occhi come macchie dipinte |
| **Capelli, pelo, piume** | Ciocche o ciuffi con direzione e volume, scolpiti nella mesh dove reggono la silhouette e nella normal per il resto; lunghezza e colore come da canone | Massa uniforme, "pappa" senza ciocche, peli rumorosi |
| **Corpo** | Muscoli, pieghe, squame, verruche, nei, cicatrici e altri tratti della scheda definiti e separati | Superfici lisce dove la scheda chiede rilievo; dettagli che si fondono |
| **Mani e piedi** | Dita separate, unghie, artigli, zoccoli o palmature; orientamento corretto secondo il mito | Dita fuse, piedi girati per errore |
| **Vestiti e accessori** | Cuciture, bottoni, trama del tessuto, nodi e trefoli di corde, metallo e cuoio distinguibili; lato dei bottoni e delle chiusure da canone | Abiti come pelle dipinta, accessori fusi al corpo |
| **Texture** | 4096 px, base color pulita, ridipinta dove la base Higgsfield è sgranata; roughness che distingue pelle, pelo, stoffa e metallo | Grana sporca, cuciture visibili tra isole UV, colori lavati |
| **Colore** | Vista frontale renderizzata con la vista colore `Khronos PBR Neutral` e confrontata con la vista della tavola (`color_check.py`): ΔE00 fino a 5 su volto, pelo o pelle e vestiti; oltre 8 si corregge prima della consegna | Colori lavati o più scuri del concept, velature, ombre del concept dipinte nella texture sotto la luce di Blender |
| **Contorno** | Filo seppia `#4A3021`, sottile come su leshy e curupira (circa 0,3% dell'altezza, sul volto 0,3 di quello del corpo) | Contorno nero o spesso che copre il dettaglio |

## 2b. Fedeltà al riferimento (metodo dal 21/12/2026)

Approvato da Valerio il 21/12/2026. Procedura completa nella skill `fedelta-riferimento`
(`.claude/skills/fedelta-riferimento/SKILL.md`), ricerca in [`docs/tools/strumenti-fedelta-3d.md`](../../docs/tools/strumenti-fedelta-3d.md).

1. **Tavola multivista** (fronte, fianchi, retro in una sola immagine Seedream) prima di ogni base 3D.
2. **Base Hunyuan 3.1 Pro** dalle viste ritagliate, 500k facce con PBR; Rodin Gen-2.5 HighPack solo per i boss.
3. **Concept proiettato sulla texture** in Blender, con la mappa di copertura per i ritocchi.
4. **Barbe, capelli, pelo, rametti in geometria** (hair card, shell fur, parti separate), mai solo dipinti.
5. **Resa colore neutra e luce ricavata dal concept** per i render di confronto; tabella dei colori nella consegna.

## 3. Prompt specifici per ogni creatura

Ogni prompt Higgsfield (riferimento per il 3D, concept, scena) è scritto **per quella creatura**, non adattato da un
altro. Si compila dal modello in [`art-direction.md`](art-direction.md) §5, con queste fonti in ordine:

1. scheda di dettaglio in `design/bestiary/schede-dettaglio/` e `design/bestiary/bestiario.md` (aspetto, taglia, indole);
2. note di canone in `design/bestiary/bestiario-note-interne.md` (correzioni verificate sul mito, che vincono);
3. prompt di produzione già scritti dal bestiario in `design/bestiary/prompt-produzione/`;
4. narrativa e terra di appartenenza (`design/narrative/`, palette della terra in `art-direction.md`).

Il prompt descrive **ogni parte della tabella §2**: volto e occhi, capelli o pelo, corpo, mani e piedi, vestiti e
accessori, ciascuno con materiale, colore e tratto distintivo. Il riferimento per il 3D è pulito (fondo grigio
neutro, nessun vapore, anello o particella, nessuna goccia sospesa): gli effetti si aggiungono in Blender o Godot.

## 4. Verifica prima della consegna

Per ogni creatura la consegna include, oltre ai render in stile c:

- primo piano del volto (fronte e 3/4);
- primo piano di capelli, pelo o piume;
- primo piano delle mani o delle zampe;
- primo piano di un vestito o accessorio, se la creatura ne ha;
- confronto con il riferimento Higgsfield e con la scheda, e la lista dei punti di canone verificati;
- tabella dei colori di `color_check.py` e mappa di copertura della proiezione.

**Blender e Godot devono coincidere (22/12/2026).** Prima di unire un modello 3D si esegue `tools/godot/model_lab/model_lab.py`, che confronta i due programmi e mostra il modello nelle tre luci del gioco. Le foto di Godot si fanno solo con il renderer del gioco (Forward+, `godot_forward.sh`), mai con Compatibility. Dopo ogni modifica alle texture si esegue `tools/blender/pad_textures.py`. Cause note e rimedi: README di `tools/godot/model_lab/`.

Per chi ha mani, si guarda anche il pugno chiuso: le dita devono seguire le loro ossa.

Se un tratto non riesce (per esempio una lunghezza di pelo che la base non regge), si segnala nel README della
creatura e a Valerio invece di forzarlo.
