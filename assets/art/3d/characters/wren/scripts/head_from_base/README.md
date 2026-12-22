# Testa di Wren dalla base Higgsfield (21/12/2026)

Regola "Volto dalla base" (REGOLE §3.10, skill `fedelta-riferimento`): sul volto niente bake, proiezione o ridipintura. Questi script rimettono sui quattro outfit la testa della base Hunyuan grezza, con la sua geometria e la sua texture 4K originali.

Perché: il bake della pipeline (alta → bassa, texture 4K nuova) sbagliava i texel ai bordi delle ciocche e li riempiva col colore della pelle; gli occhi modellati, messi sopra quelli dipinti, non coincidevano e si vedeva un occhio doppio. Le basi grezze, guardate da vicino, erano pulite (`production/qa/evidence/wren-volto/05-basi-higgsfield-grezze.jpg`).

| Script | Cosa fa |
| --- | --- |
| `align.py` | Trova scala e traslazione tra la base grezza e il corpo vestito (ICP, esclusi accessori e occhi). Scrive un json. |
| `graft.py` | Toglie dal corpo vestito tutto quello sopra la quota di taglio (accessori `M_Acc*` esclusi) e gli occhi modellati; ci mette la testa grezza senza decimarla (20-28 mila triangoli), metallico spento, pesi trasferiti dal corpo originale, materiale `M_Wren<Look>_Head`. Esporta con lo scheletro, senza animazioni. |
| `head_views.py` | Primi piani di controllo (fronte, 3/4, fianco) in posa di riposo; con `EMIS=1` solo texture. |

```
blender -b --python align.py -- base_grezza.glb wren_outfit_default.glb xf.json
blender -b --python graft.py -- base_grezza.glb wren_outfit_default.glb xf.json out.glb Default 1.38 40000
```

Quote di taglio usate: 1,38 m (default, cold, water), 1,32 m (fever, per tenere intera la maschera), 1,28 m (cedar, narrows, scriven: basi a 500.000 facce, testa decimata a 45.000 tris con UV e texture originali).

Mascella: sopra un piano dal mento (trovato dal profilo del volto) alla nuca, la testa segue solo `DEF-head`, con 2 cm di raccordo; senza, il mento si stirava girando la testa. I frammenti staccati della base grezza sotto il 3% delle facce si tolgono (dopo aver unito i vertici coincidenti, perché la base non è saldata). Basi grezze: URL in `assets/ai-generated/AI_ASSET_LOG.md` (righe degli outfit). Primo piano in gioco: `tools/godot/capture_face.gd`.

Limiti: gli occhi ora sono quelli dipinti della base (gli occhi modellati non coincidevano); sotto la tesa del cappello Water restano alcuni puntini chiari che sono già nella base grezza.
