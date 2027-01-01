# Animazioni di Wren da movimento catturato

Servono Blender 5.3 come modulo Python (`bpy`), `numpy` e, per i filmati, `WREN_TOOLS=tools/blender/wren`.

| Script | Cosa fa |
|---|---|
| `bvh.py` | legge una cattura BVH e calcola le posizioni delle ossa |
| `cammina.py` | porta la camminata sullo scheletro di Wren: `python3 cammina.py cattura.bvh 273 401 rig.blend uscita.blend` |
| `furtivo.py` | passo furtivo da una presa GEM-X: `python3 furtivo.py presa.npz rig.blend uscita.blend`. Servono `/tmp/wren-corpo/giunte_mani.json` e `WREN_TOOLS`; `svelto` in fondo salta giacca, borsa e braccia nel corpo |
| `furtivo_fermo.py` | accovacciato fermo, discesa e risalita, dalla stessa presa: `python3 furtivo_fermo.py presa.npz rig.blend fermo.blend cartella`; `passaggi` in fondo rifà solo discesa e risalita |
| `mano_al_fodero.py` | mano sinistra che tiene il fodero durante una mossa; la usano `furtivo.py` e `furtivo_fermo.py` |
| `mani.py` | direzione del palmo e dita a riposo |
| `dita_vive.py` | rifà le sole dita di una mossa a mani vuote: `python3 dita_vive.py mossa.blend uscita.blend 0.45 ciclo` |
| `azione.py` | mosse singole (salto, capriola, colpi) da una scheda: `python3 azione.py schede/salta.json rig.blend uscita.blend` |
| `chiavi.py` | pose chiave di un colpo, costruite a mano da una scheda |
| `colpo_chiavi.py` | anima il colpo dalle pose: `python3 colpo_chiavi.py schede/pesante_tempi.json rig.blend uscita.blend` |
| `fermo.py` | posa viva e tre gesti: `python3 fermo.py rig.blend cartella` |
| `salti.py` | salto lungo e discesa: `python3 salti.py schede/salto_lungo.json rig.blend uscita.blend`. Accanto a `rig.blend` servono le mosse nominate in `mosse` |
| `scavalco_pose.py` | pose ferme dello scavalco con la mano sul muretto: `python3 scavalco_pose.py schede/scavalco.json rig.blend uscita.blend` |
| `parete_pose.py` | pose ferme di appiglio e arrampicata, mani agganciate e punte sulla pietra: `python3 parete_pose.py schede/arrampicata.json rig.blend uscita.blend` |
| `arrampicata.py` | ciclo di salita sulla parete dalle pose approvate: `python3 arrampicata.py schede/arrampicata.json rig.blend uscita.blend` |
| `appiglio.py` | da appeso al bordo a in piedi e in cammino: `python3 appiglio.py schede/appiglio.json rig.blend uscita.blend`. Accanto a `rig.blend` serve la camminata nominata nella scheda; scrive anche `uscita_moto.json` |
| `al_gioco.py` | porta scavalco, arrampicata e appiglio sul Wren che è oggi nel gioco: `python3 al_gioco.py <cartella mosse> char_wren_blade_combat.glb char_wren_moves.glb char_wren_moves.json` |
| `scavalco.py` | scavalco animato, da corsa a corsa: `python3 scavalco.py schede/scavalco.json rig.blend uscita.blend 0.9` (altezza della cima in metri). Accanto a `rig.blend` serve la corsa; scrive anche `uscita_moto.json` |
| `appoggia_giacca.py` | orlo della giacca posato sulla schiena a busto piegato: `python3 appoggia_giacca.py mossa.blend uscita.blend` (già dentro `scavalco.py`) |
| `appoggia_cintura.py` | borsa e linguette sopra la coscia che si alza: `python3 appoggia_cintura.py mossa.blend uscita.blend [ciclo]` |
| `angoli_gambe.py` | angoli di anca, ginocchio e caviglia accanto a quelli naturali: `python3 angoli_gambe.py mossa.blend` |
| `ombra_capelli.py` | forma liscia che fa l'ombra dei capelli nei primi piani |
| `tocca_corpo.py` | misura mani e avambracci dentro il corpo vestito e allarga le braccia: `python3 tocca_corpo.py mossa.blend` |
| `estrae.py` | estrazione e rinfodero della spada: `python3 estrae.py schede/spada_fodero.json rig.blend <cartella mosse> <cartella uscita>`; scrive anche `<mossa>_fodero.json`, che `al_gioco_nuovo.py` mette nel gioco |
| `raccogli.py` | presa di oggetti da terra e da un tavolo, con e senza spada, dalla scheda `schede/raccogli.json` |
| `manovella.py` | porta sul Wren realistico il giro di manovella letto da `tools/godot/estrai_manovella_wren.gd` |
| `esporta_colpo.py` | sorgente, GLB, fasi e traiettoria della lama di un colpo: `python3 esporta_colpo.py colpo.blend spada.glb cartella` |
| `schede/` | una scheda per mossa: cattura, tempi, appoggi, passi, piano del colpo |
| `filma.py` | rende un ciclo su un pavimento a piastrelle che scorre alla velocità del passo: se il piede scivola, si vede |

La camminata viene dalla prova CMU 39_04, fotogrammi 273-401 ([credito](../../../../docs/third-party/art-assets.md)). La cattura non sta nel repository. Come funziona e cosa si è misurato: [TECNICHE](../../../../docs/TECNICHE.md#camminata-dal-movimento-catturato).

In `cammina.py` le correzioni fatte a mano (peso, ginocchio, polsi, ritardi di giacca e capelli) stanno tutte in `REGOLE`.
