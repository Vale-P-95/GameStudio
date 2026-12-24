# Retargeting: dalla cattura al personaggio del gioco

Solo numpy e scipy, niente Blender. Entra un Motion `capture` (`../motion.py`, per esempio da `../from_gem.py`),
esce un Motion `rig` con i nomi delle ossa dello scheletro di arrivo. Dalla radice del repository:

```sh
python -m tools.mocap.studio.retarget presa.npz personaggio.glb rig.npz [--profile p.json] [--constraints c.json] [--in-place]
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
| Braccia | stesse direzioni dell'attore; gomito a cerniera, polso e torsione limitati, dita rilassate |
| Code, gonne, barbe, occhi, accessori | restano rigidi sul genitore (`rigid_bones` nel JSON) |

## Prese e contatti (`--constraints`)

Fotogrammi inclusivi, punti in metri nello spazio della clip (Y in alto, faccia +Z), ingresso e uscita `blend` (6).

```json
{"constraints": [
  {"type": "grip", "hand": "hand_r", "bone": "DEF-spine.003", "offset": [-0.12, -0.12, 0.28], "frames": [30, 80]},
  {"type": "two_hands", "hand": "hand_r", "other": "hand_l", "distance": 0.3, "axis": [1, 0, 0], "frames": [30, 80]},
  {"type": "surface", "hand": "hand_l", "point": [0, 0.9, 0.4], "normal": [0, 0, -1], "pin": true, "frames": [95, 110]}
]}
```

`grip` accetta `point`, `track` (un punto per fotogramma) o `bone` + `offset`. In `two_hands` `axis` è dato a riposo
e ruota con la mano che guida. L'errore del palmo è in `grips` (`ok` entro 2 cm): un bersaglio fuori portata
viene segnalato, il braccio non si allunga.

## Profili (`rigs/*.json`)

`wren.json` (ossa `DEF-*`) e `studio_creature.json` (ossa `hips`, `thigh.L`, `fingers.L`...) si scelgono da soli
con `match`. Gli altri scheletri vengono mappati per nome (anche Mixamo) e gerarchia. Un profilo può dare
`map` (ruolo -> osso, con `knuckle`, `index`, `pinky` per le mani), `spine`, `neck`, `fingers` (gradi per falange) e
`limits`: `wrist_swing`, `wrist_twist`, `forearm_twist`, `elbow_flex`, `knee_in` (metri), `arm_out` (gradi in più
di apertura delle braccia per i busti larghi).

## Cosa non fa

- **Quadrupedi** (hodag, kelpie...): rifiutati con un errore. Un attore umano non può guidarli.
- **Code, ali, zampe in più, mascelle, capelli**: nessun movimento ricavato dal video; vanno animati dopo.
- **Corpi accucciati** (kappa): piedi piantati e accovacciata conservata, ma le direzioni delle gambe non somigliano
  al video (errore di decine di gradi nelle metriche). Braccia corte dietro un carapace possono compenetrarlo.
- Nessun controllo di compenetrazione tra braccia, busto, abiti o armi.
- Le clip in gioco usano i nomi e la divisione in fasi dell'animator: qui esce la presa intera.
- `conf` è quella della cattura (GEM dice sempre 1): le parti non viste dal video non sono riconoscibili.
- Solo i piedi sono tenuti sopra il terreno: capriole, cadute e sedute possono far entrare corpo e mani nel suolo.
- Nessun taglio in fasi, chiusura del ciclo o cambio di ritmo. Per camminata e corsa serve un profilo con
  `wrist_swing` circa 6: il controllo di Wren chiede il polso entro 8° nelle andature.
