# Animazioni di Wren da movimento catturato

Servono Blender 5.3 come modulo Python (`bpy`), `numpy` e, per i filmati, `WREN_TOOLS=tools/blender/wren`.

| Script | Cosa fa |
|---|---|
| `bvh.py` | legge una cattura BVH e calcola le posizioni delle ossa |
| `cammina.py` | porta la camminata sullo scheletro di Wren: `python3 cammina.py cattura.bvh 273 401 rig.blend uscita.blend` |
| `filma.py` | rende un ciclo su un pavimento a piastrelle che scorre alla velocità del passo: se il piede scivola, si vede |

La camminata viene dalla prova CMU 39_04, fotogrammi 273-401 ([credito](../../../../docs/third-party/art-assets.md)). La cattura non sta nel repository. Come funziona e cosa si è misurato: [TECNICHE](../../../../docs/TECNICHE.md#camminata-dal-movimento-catturato).

In `cammina.py` le correzioni fatte a mano (peso, ginocchio, polsi, ritardi di giacca e capelli) stanno tutte in `REGOLE`.
