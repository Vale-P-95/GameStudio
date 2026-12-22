# Testa di Wren dalla base Higgsfield (21/12/2026)

Regola "Volto dalla base" (REGOLE §3.10, skill `fedelta-riferimento`): sul volto niente bake, proiezione o ridipintura. Questi script rimettono sui quattro outfit la testa della base Hunyuan grezza, con la sua geometria e la sua texture 4K originali.

Perché: il bake della pipeline (alta → bassa, texture 4K nuova) sbagliava i texel ai bordi delle ciocche e li riempiva col colore della pelle; gli occhi modellati, messi sopra quelli dipinti, non coincidevano e si vedeva un occhio doppio. Le basi grezze, guardate da vicino, erano pulite (`production/qa/evidence/wren-volto/05-basi-higgsfield-grezze.jpg`).

| Script | Cosa fa |
| --- | --- |
| `align.py` | Trova scala e traslazione tra la base grezza e il corpo vestito (ICP, esclusi accessori e occhi). Scrive un json. |
| `graft.py` | Toglie dal corpo vestito tutto quello sopra la quota di taglio (accessori `M_Acc*` esclusi) e gli occhi modellati; ci mette la testa grezza senza decimarla (20-28 mila triangoli), metallico spento, pesi trasferiti dal corpo originale, materiale `M_Wren<Look>_Head`. Esporta con lo scheletro, senza animazioni. |
| `brow_colour.py` | Solo cedar, narrows, scriven: colora il rilievo di sopracciglia e ciocche lungo il suo contorno (`brow_outlines.json`) con un materiale a parte. La texture della base non cambia. |
| `seal_collar.py` | Chiude le microfessure tra isole UV e dà gli stessi pesi ai due lati del taglio: il collo sfuma da busto a testa, baveri e cappucci restano col busto. |
| `head_views.py` | Primi piani di controllo (fronte, 3/4, fianco) in posa di riposo; con `EMIS=1` solo texture. |

```
blender -b --python align.py -- base_grezza.glb wren_outfit_default.glb xf.json
blender -b --python graft.py -- base_grezza.glb wren_outfit_default.glb xf.json out.glb Default 1.38 40000
```

Ordine completo per un outfit (22/12/2026): `graft.py` (ultimo argomento `0.02`: due centimetri di testa grezza sotto il taglio, appena sotto la superficie, per non lasciare buchi), poi `../fix_arm_weights.py`, `brow_colour.py` dove serve, `seal_collar.py`, `../clean_hidden_paint.py`. `graft.py` si può rilanciare su un outfit già innestato: toglie da solo la testa vecchia.

| Outfit | Opzioni di `fix_arm_weights.py` | Opzioni di `clean_hidden_paint.py` |
| --- | --- | --- |
| default | `--bag-x 0.27` | `--bag 0.13,0.40,-0.2,0.2,0.6,0.93` |
| water | | `--bag 0.13,0.40,-0.2,0.2,0.6,0.93` |
| cold | | `--sleeves cold --bag 0.13,0.40,-0.2,0.2,0.6,0.93` |
| narrows | | `--sleeves narrows` |
| fever, cedar, scriven | | |

Quote di taglio usate: 1,38 m (default, cold), 1,27 m (water: sotto il cappuccio il corpo della pipeline era nero), 1,32 m (fever, per tenere intera la maschera), 1,28 m (cedar, narrows, scriven: basi a 500.000 facce, testa decimata a 45.000 tris con UV e texture originali).

Mascella: sopra un piano dal mento (trovato dal profilo del volto) alla nuca, la testa segue solo `DEF-head`, con 2 cm di raccordo; senza, il mento si stirava girando la testa. I frammenti staccati della base grezza sotto il 3% delle facce si tolgono (dopo aver unito i vertici coincidenti, perché la base non è saldata). Basi grezze: URL in `assets/ai-generated/AI_ASSET_LOG.md` (righe degli outfit). Primo piano in gioco: `tools/godot/capture_face.gd`.

Limiti: gli occhi ora sono quelli dipinti della base (gli occhi modellati non coincidevano); sotto la tesa del cappello Water restano alcuni puntini chiari che sono già nella base grezza.
