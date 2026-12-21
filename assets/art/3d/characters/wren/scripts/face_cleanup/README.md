# Pulizia del volto di Wren (21/12/2026)

Strumenti usati per togliere i difetti di texture dal volto di Wren, senza toccare mesh, scheletro e clip.
Lavorano in `/tmp/w3d/` (cartella di lavoro fissa) e richiedono Blender, numpy e Pillow.

1. `hairedge.py <bc.png> <out.png> <mesh.npz>`: nelle isole UV dei capelli della testa ricolora come i capelli i
   texel color pelle sui bordi delle ciocche (regola Volto libero, skill `fedelta-riferimento` passo 3b). Esclude le
   isole di occhi e ciglia.
2. `run_face.sh <glb> <oggetto> <nome BC> <bc.png> <cartella> <passate>`: rende di fronte il solo colore della texture
   (`imp_any.py`, `swap_any.py`, `emis.py`, `headcam_any.py`), leviga la pelle nello spazio dello schermo
   (`clean2d.py`, variabili `SIG` e `NOSE_KEEP`) e riporta la correzione sui texel con un depth buffer
   (`backproj.py`). Lo spazio dello schermo è continuo, quindi le cuciture tra isole UV spariscono. Usato solo sul
   modello base, dove la UV spezzata lasciava un cuneo accanto al naso e una cucitura sulla guancia.
3. `glb_patch.py <glb> <nome immagine> <png> <out.glb>`: sostituisce una texture incorporata lasciando identico il
   resto del file (mesh, pesi, clip).

`dump_any.py` scrive posizioni, normali e UV della mesh in un `.npz` per gli script in Python puro.
Prove: `production/qa/evidence/wren-volto/`.
4. `strand_cut.py` (variabili `GLB`, `BCNAME`, `OUT`, `GAP`): toglie dalla mesh le facce dei capelli che stanno davanti
   all'angolo esterno degli occhi e staccate dalla pelle di almeno `GAP` metri (raggio verso l'interno della testa),
   più le facce collegate davanti al volto. Esporta come `rig_outfit_body.py` (pelle, niente clip). Usato su
   outfit di base e del freddo.
