# Retargeting: dalla cattura al personaggio del gioco

Solo numpy e scipy, niente Blender. Entra un Motion `capture` (`../motion.py`, per esempio da `../from_gem.py`),
esce un Motion `rig` con i nomi delle ossa dello scheletro di arrivo. Dalla radice del repository:

```sh
python -m tools.mocap.studio.retarget presa.npz personaggio.glb rig.npz [--profile p.json] [--constraints c.json] [--in-place] [--gait] [--no-body]
python -m tools.mocap.studio.retarget phases rig.npz personaggio.glb cartella --kind jump|roll|brake|walk|jog|sprint
python -m tools.mocap.studio.retarget body rig.npz personaggio.glb corretta.npz
python -m tools.mocap.studio.retarget export rig.npz personaggio.glb clip.glb [--name Nome] [--keep]
python -m tools.mocap.studio.retarget import personaggio.glb rig.npz --clip Sprint_Loop
python -m unittest tools.mocap.studio.tests.test_retarget
```

- `export` scrive scheletro e mesh invariati con **una** animazione a 30 fps (`--keep` conserva le altre) e
  `clip.json`: durata, contatti e pose chiave in secondi. Non sovrascrive mai lo scheletro di partenza.
- `import` campiona una clip esistente a 30 fps (andata e ritorno senza perdite); i contatti sono stimati.
- `--in-place` toglie lo spostamento a terra (cicli di gioco); il percorso tolto resta in `root_path`.

## Cosa fa

| Parte | Come |
| --- | --- |
| Busto, testa, spalle | rotazioni dell'attore; colonne con un altro numero di ossa vengono ripartite |
| Gambe | IK verso bersagli in scala (passo sulla lunghezza della gamba, altezza su quella delle anche); ginocchio a cerniera |
| Piedi | nei contatti la punta resta ferma; pianta mai sotto terra; il bacino si abbassa se la gamba non arriva |
| Braccia | stesse direzioni dell'attore; gomito a cerniera, polso e torsione limitati; dita: flessione misurata dove la cattura ha visto la mano (`conf` ≥ 0,5), altrimenti rilassate (`fingers`), chiuse sull'impugnatura (`grip_fingers`) |
| Code, gonne, barbe, occhi, accessori | restano rigidi sul genitore (`rigid_bones` nel JSON) |

## Fasi del gioco (`phases`)

Entra la presa intera già passata sul personaggio; escono un `.npz` per clip e un solo `.glb` con `<glb>.json`
accanto (`--keep` conserva le altre animazioni dello scheletro). Nomi e lunghezze (30 fps):

| `--kind` | Clip | Fotogrammi | Come si taglia |
| --- | --- | --- | --- |
| `jump` | `Jump_Start`, `Jump_Loop`, `Jump_Land` | 9, 25, 22 | stacco e atterraggio dalle altezze di anche e piedi (`--takeoff`, `--landing`); il loop va e torna e si chiude; in atterraggio 0,27 s a ritmo vero, poi la risalita al doppio |
| `roll` | `Roll` | 27 | dal calo delle anche alla risalita |
| `brake` | `Sprint_Stop` | 12 | da poco prima del calo di velocità a fermo |
| `walk`, `jog`, `sprint` | `Gait_Walk`, `Gait_Jog`, `Gait_Sprint` | 21 | un ciclo in movimento (un passo per piede), chiuso, piede sinistro avanti al fotogramma 0, polsi entro 7° |

`--knots sorgente:clip,...` dà il ritmo a mano (`roll`, `brake`; per le andature conta solo inizio e fine),
`--frames` la lunghezza di `roll` e `brake`. Tutte le clip sono sul posto: il percorso tolto resta in
`root_path`; per le andature `meta["cycle"].speed_m_s` è la velocità a ritmo 1x (`NATURAL_SPEEDS` dell'animator).
La scelta automatica delle andature non distingue camminata, corsa e scatto: la presa deve contenere quella chiesta.

## Braccia nel corpo e terreno (`body`, attivo anche in retargeting e `phases`)

Capsule ellittiche misurate dalla mesh (60° percentile, per non contare le falde del cappotto). Avambracci e mani
vengono spinti fuori da busto, testa e gambe (oltre 1,5 cm, al massimo 12 cm di spostamento del polso; la correzione cambia di al più 12° a fotogramma per articolazione, quindi quello che non ci sta resta nel rapporto); una mano
che impugna resta ferma e ruota solo il gomito. Sotto terra: le mani risalgono col braccio, per tutto il resto si
alza il corpo (e i punti di presa con lui). `meta["body"]` riporta profondità prima e dopo. Non controlla braccio
contro braccio, gamba contro gamba, abiti, né l'arma contro il corpo.

## Prese e contatti (`--constraints`)

Fotogrammi inclusivi, punti in metri nello spazio della clip (Y in alto, faccia +Z), ingresso e uscita `blend` (6).

```json
{"constraints": [
  {"type": "grip", "weapon": "punt_pole", "hand": "hand_r", "bone": "DEF-spine.003", "offset": [-0.2, -0.24, 0.3], "axis": [0.72, 0.64, 0.24], "frames": [30, 80]},
  {"type": "two_hands", "weapon": "punt_pole", "hand": "hand_r", "other": "hand_l", "frames": [30, 80]},
  {"type": "surface", "hand": "hand_l", "point": [0, 0.9, 0.4], "normal": [0, 0, -1], "pin": true, "frames": [95, 110]}
]}
```

`grip` accetta `point`, `track` (un punto per fotogramma) o `bone` + `offset`. Con `weapon` sul punto va
l'attacco dell'arma del gioco (`PoleSocket`, copiato in `rigs/wren.json`; un test lo confronta con `player.tscn`)
e `axis` orienta l'asta; il polso può piegarsi fino a 60°. Armi: `punt_pole`, `pole_billhook`, `marsh_fork`
(seconda mano a 0,5 m, come `HaftCarry`), `serpent_blade`, `reed_sickle`, `hunting_bow`. Senza `weapon` si usa il
centro del palmo. In `two_hands` senza arma `axis` è dato a riposo e ruota con la mano che guida.

Nel risultato `meta["grips"]` = `{"r": [[x,y,z] | null, ...]}` è dove deve stare il palmo, per il controllo (voce 9);
`meta["grip_report"]` elenca le prese con errore (`ok` entro 2 cm), scarto dell'asta e, se il bersaglio è
fuori portata, `reachable: false` con `unreachable_frames` e `reach_short_cm_max` (il braccio si tende verso il punto).
Ingresso, uscita e correzione non superano 15° a fotogramma per articolazione: oltre, impiegano più fotogrammi. Sopravvivono a taglio in
fasi, `export` (nel `.json` accanto) e `import`. Nel gioco `HaftCarry` riposa comunque le braccia con le armi lunghe.

## Profili (`rigs/*.json`)

`wren.json` (ossa `DEF-*`) e `studio_creature.json` (ossa `hips`, `thigh.L`, `fingers.L`...) si scelgono da soli
con `match`. Gli altri scheletri vengono mappati per nome (anche Mixamo) e gerarchia. Un profilo può dare
`map` (ruolo -> osso, con `knuckle`, `index`, `pinky` per le mani), `spine`, `neck`, `fingers` (gradi per falange) e
`limits`: `wrist_swing`, `wrist_line` (andature), `grip_wrist_swing`, `wrist_twist`, `forearm_twist`, `elbow_flex`, `knee_in` (metri), `arm_out` (gradi in più
di apertura delle braccia per i busti larghi).

## Cosa non fa

- **Quadrupedi** (hodag, kelpie...): rifiutati con un errore. Un attore umano non può guidarli.
- **Code, ali, zampe in più, mascelle, capelli**: nessun movimento ricavato dal video; vanno animati dopo.
- **Corpi accucciati** (kappa): piedi piantati e accovacciata conservata, ma le direzioni delle gambe non somigliano
  al video (errore di decine di gradi nelle metriche). Braccia corte dietro un carapace possono compenetrarlo.
- La compenetrazione di abiti e armi non è controllata (per le armi: `tools/audit/wren_weapon_fit.gd`).
- `conf` è quella della cattura (GEM dice sempre 1): le parti non viste dal video non sono riconoscibili.
- Il limite di 8° al polso vale solo nelle andature (`--gait` o `phases`); l'allineamento non tocca le mani che impugnano.
