# Studio animazione: pannello di revisione e correzione

Progetto Godot 4.7.2 autonomo, per confrontare un video (o una tavola di pose) con una clip 3D e correggerla.
Non è un plugin, non è abilitato nel `project.godot` del gioco e non entra nell'export: `tools/` ha un
`.gdignore` e questa cartella ha un proprio `project.godot`. `export_presets.cfg` oggi non è nel repository
(è in `.gitignore`): chi lo crea non deve togliere l'esclusione di `tools/`.

## Avvio

Dall'editor: Godot → *Importa* → `tools/godot/anim_studio/project.godot` → F5.
Da terminale, nella radice del repository (gli argomenti stanno dopo `--`, i percorsi vanno assoluti):

```sh
godot --path tools/godot/anim_studio -- --video=C:/lavoro/fotogrammi --clip=C:/lavoro/salto.glb --out=C:/lavoro/uscita
```

Il modo più rapido: **"Apri cartella risultato…"** (o `--result=cartella`), vedi sotto.

Altri argomenti: `--kp2d=punti.kp2d.npz`, `--take=presa.npz`, `--report=gate.json`, `--ab=0..3`, `--anim=nome`, `--clip-b=`, `--anim-b=`, `--char=personaggio.glb` (predefinito: Wren),
`--hints=file.hints.json`, `--video-fps=24`, `--video-offset=0.35` (o `--offset=`), `--view=video`, `--overlay=0.4`,
`--frame=50`, `--bone=DEF-hand.R`, `--shot=foto.jpg` (salva una schermata ed esce), `--demo`.

Godot non legge gli mp4. Estrarre i fotogrammi (poi "Video (cartella)…"):

```sh
ffmpeg -i video.mp4 -q:v 3 -start_number 0 fotogrammi/f%05d.jpg
```

Se `ffmpeg` è nel PATH, "Immagine / mp4…" lo fa da solo. Una singola immagine (tavola di pose) resta ferma.
**fps** del video e **scarto** (secondi di video al fotogramma 0 della clip) si leggono dalla presa
(`meta.video_offset_s`, `meta.source_fps`, oppure `pannello/sync.json`); le cartelle di fotogrammi `.frames` e
`pannello/frames` sono già numerate come la presa (30 fps, scarto 0). `--video-offset` e `--video-fps` prevalgono.

## Aprire un risultato (Windows)

La cartella risultato è quella creata da `tools.mocap.studio.pipeline` (dentro ci sono `report.md`,
il `.glb` e `pannello\`). Serve Godot 4.7.2.

1. Una volta sola, se `godot` non è nel PATH, in un terminale (col percorso vero del tuo Godot):
   `setx GODOT "C:\Godot\Godot_v4.7.2-stable_win64.exe"`
2. Trascina la cartella risultato su `tools\godot\anim_studio\apri_risultato.bat`.
   Da terminale: `tools\godot\anim_studio\apri_risultato.bat C:\lavoro\risultato`
3. Nel pannello: scheda **Qualità** per le voci fallite; correggi, poi **Salva correzioni** (Ctrl+S)
   o **Esporta GLB**. Tutto finisce in `risultato\pannello\correzioni`.

Con il pannello già aperto basta **Apri cartella risultato…**. Il file `apri_pannello.sh` dentro la
cartella è per Linux e macOS: su Windows non serve.

## Cartella risultato

Riconosce la cartella di `tools.mocap.studio.pipeline` (si può scegliere anche la sua `pannello/`): clip `<nome>.glb`
(usata anche come personaggio), `pannello/frames`, `kp2d.npz`, `hints.json`, `sync.json`, `gate.json`; le correzioni
vanno in `pannello/correzioni`. In alternativa una cartella con `*.glb`, `*.kp2d.npz`, `<presa>.frames/` (o un mp4),
`*.hints.json` e un report di `clean.gate --json`. Tra più candidati vince il più recente.

## Camera "come il video"

Con clip e punti 2D (`Punti 2D…`, o la cartella risultato) la camera si calcola da sola: posizione, imbardata,
beccheggio e fov che sovrappongono le articolazioni del personaggio ai punti visti (rollio nullo, camera fissa).
La riga di stato dà lo scarto mediano in pixel e avvisa se supera il 4% dell'altezza del video. Una regolazione a
mano (trascinamento o rotella) resta, anche nelle correzioni salvate, finché non si preme **Camera dal video**.
Il personaggio ha proporzioni diverse dall'attore: qualche decina di pixel di scarto è normale, e il fov calcolato
non è la lente vera.

## Report di qualità

Scheda **Qualità** (`Report qualità…`): voci fallite, non misurate e superate di `clean.gate`. Un clic su una voce
fallita porta al fotogramma indicato nel dettaglio (con l'intervallo I-O, e l'osso se è nominato); i numeri sono
quelli della clip originale e seguono i cambi di ritmo.

## Uso

- A sinistra il video, a destra il personaggio. "Come il video" è una camera fissa: si può ritoccare trascinando
  (sinistro ruota, destro sposta, rotella avvicina) con "video sopra il 3D" acceso; si salva con le correzioni.
  Le altre viste seguono il bacino. Senza punti 2D la vista di partenza è di lato (camera a -X).
- Clip B: confronto A/B (Tab), fantasma sovrapposto o affiancato.
- Linea del tempo: clic per scorrere; `I`/`O` definiscono l'intervallo (ripetizione, contatti, parti nascoste).
  Spazio, frecce, Inizio/Fine, velocità 0,1× - 1×.
- Pose chiave: `K` aggiunge, `Canc` elimina (con le sue rotazioni). **Trascinare un rombo cambia il ritmo**
  (le altre pose restano ferme; l'ultima può allungare la clip). Con Maiusc si sposta solo il segno.
  Giallo = posa ritemporizzata, azzurro = posa con rotazioni.
- Ossa: clic sul 3D o nell'elenco (Ctrl per più ossa), cursori X/Y/Z e sfumatura. Toccando un cursore fuori da
  una posa chiave ne viene creata una.
- Arancione: parti nascoste o inventate (segnate a mano, o `conf < 0.5` nei dati di ripresa). Azzurro: scelte.
- Ctrl+Z / Ctrl+Y annulla e ripete, Ctrl+S salva. "Esporta GLB" salva le correzioni e scrive
  `<glb>_corretta.glb` nella cartella di uscita. Mai dentro `assets/`, mai sopra la clip aperta.

## File delle correzioni

`<glb>.<clip>.corrections.json`, nella cartella di uscita; viene riaperto insieme alla clip.

```json
{
  "format": "anim_studio.corrections", "version": 1,
  "clip": "Jump_Run_Full", "source_file": "wren_salto_v4.glb",
  "fps": 30, "source_frames": 125,
  "keyposes": [0, 30, 56, 124],
  "warps": ["0:0", "30:30", "50:56", "124:124"],
  "offsets": [{"bone": "DEF-upper_arm.L", "frame": 50, "falloff": 6,
               "quat": [0.199, 0, 0, 0.980], "parent_rest": [0, 0, 0, 1]}],
  "contacts": [{"limb": "foot_l", "from": 10, "to": 24, "value": true}],
  "hidden": [{"bone": "DEF-forearm.L", "from": 30, "to": 60, "value": true}],
  "view": {"azimuth": -90, "elevation": 4, "fov": 30, "distance": 5, "target": [0, 1.1, 1.5]}
}
```

Fotogrammi a 30 fps. **Sorgente** = clip originale; **clip** = clip corretta.

- `warps`: ancore `"sorgente:clip"`, strettamente crescenti; tra un'ancora e l'altra il tempo è lineare.
  Vuoto = ritmo invariato. Se manca l'inizio vale `0:0`; se manca la fine, la coda dopo l'ultima ancora
  conserva la durata (la clip non si accorcia sotto l'originale se non è scritto).
- `keyposes`: fotogrammi della clip corretta.
- `offsets`, `contacts`, `hidden`: in fotogrammi **sorgente**, così seguono i cambi di ritmo.
- `offsets.quat` (x, y, z, w): rotazione relativa all'osso genitore, negli assi del genitore:
  `locale_nuovo = slerp(identità, quat, peso) * locale`. Peso `0.5·(1+cos(π·d/(falloff+1)))` con `d` distanza in
  fotogrammi (zero da `falloff+1`). Più voci si applicano nell'ordine. `parent_rest` è l'orientamento mondo a
  riposo del genitore nel GLB: serve ad applicare la stessa rotazione a un `Motion`.
- `contacts` (`foot_l`, `foot_r`, `hand_l`, `hand_r`) e `hidden`: le voci successive vincono.
- `view`: camera "come il video" (gradi e metri).

## Da riga di comando (Python, numpy)

```sh
python apply_corrections.py corr.json --motion presa.npz presa_corretta.npz
python apply_corrections.py corr.json --glb clip.glb clip_corretta.glb
python apply_corrections.py --hints presa.npz presa.hints.json
```

- `--motion` usa `tools/mocap/studio/motion.py` (senza cambiarlo). Le ossa `DEF-*` sono tradotte anche nei nomi
  della cattura (`LeftArm`, ...). Le rotazioni muovono il giunto e i discendenti; `hidden` porta `conf` a 0
  (1 se segnato "visto"). Il `Motion` deve avere la stessa numerazione di fotogrammi della clip: se è una
  ripresa più lunga o tagliata, le correzioni risultano sfasate. Ossa non trovate: in `meta.skipped_bones`.
- Il GLB riceve solo rotazioni e ritmo (contatti e parti nascoste non hanno posto in glTF). La clip viene
  riscritta a 30 fps lineare; le altre clip e il resto del file non cambiano. Interpolazione CUBICSPLINE:
  vengono usati solo i valori, senza tangenti.

## Test

```sh
python tests/test_apply.py [clip.glb nome_clip]     # con GODOT=/percorso/godot prova anche la parità col pannello
godot --headless --path . -s res://tests/smoke_auto.gd -- --result=CARTELLA_PIPELINE --out=CARTELLA_VUOTA
godot --headless --path . -s res://tests/smoke_ui.gd -- --video=CARTELLA --clip=CLIP.glb --out=CARTELLA_VUOTA
```
