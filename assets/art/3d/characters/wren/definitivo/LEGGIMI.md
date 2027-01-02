# Wren definitivo per Godot (28/12/2026)

> **Dal 2/1/2027** `wren_intero.glb` è il corpo nuovo vestito (`tools/blender/wren/gioco/`): 90 ossa, forme correttive `cor_*` guidate da `wren_correttive.json`, triangoli 276 mila da vicino e 30 mila da lontano, ombra 30 mila. Capi, corpo e mani non hanno la versione `_l1`. I fogli `W_*`, `A_*`, `mano_sx_*`, `luce_wren_*` non servono più. Dove il testo sotto dice altro, vale questa nota.

Volto e corpo approvati da Valerio il 28/12/2026, con le tre correzioni chieste (polsini, bordo del colletto, ciocche dietro l'orecchio).

- `wren_intero.glb`: corpo intero, 102 ossa con nomi e posa di riposo identici a `corpo/definitivo/wren_intero.glb`; 52 espressioni; ogni pezzo in tre versioni (`nome`, `nome_l1`, `nome_l2`). Triangoli 302 mila, 133 mila, 28 mila.
- `shader/`, `texture/`: materiali e mappe. `LICENSE-HumanShaders` va tenuto insieme a `wren_pelle_viva.gdshader`.
- `wren_materiali.gd`: veste il modello e lo tiene al passo.

```gdscript
var wren: Node = load("res://assets/art/3d/characters/wren/definitivo/wren_intero.glb").instantiate()
add_child(wren)
var materiali := WrenMateriali.new("res://assets/art/3d/characters/wren/definitivo")
materiali.vesti(wren)
# a ogni fotogramma, DOPO aver aggiornato ossa ed espressioni:
materiali.segui(camera.global_position.distance_to(testa_nel_mondo))
```

`segui` fa quattro cose: sceglie la versione del modello (da 4 m la prima leggera, da 14 m la seconda), scambia la pelle con quella senza diffusione oltre 3 m (la diffusione sfuma da sola fra 1,8 e 3 m, quindi lo scambio non si vede), passa agli occhi quanto sono chiuse le palpebre, dice a capelli e occhi dov'e' e come e' girata la testa. Senza `segui` i capelli prendono la luce sbagliata quando la testa si sposta.

## Ombra leggera per le lanterne
`OmbraWren` e' un pezzo solo, 27 mila triangoli invece di 302 mila: corpo, vestiti e capelli insieme, stesso scheletro e stessi pesi, 2 mm dentro la superficie vera. Sostituisce nell'ombra tutti gli altri pezzi. `vesti` la tiene spenta; per usarla:

```gdscript
materiali.ombra_leggera()  # corpo vero sullo strato 19, OmbraWren sul 20, solo ombre, materiale visto dai due lati
sole.shadow_caster_mask = WrenMateriali.MASCHERA_SOLE  # il sole continua a usare il corpo vero
lanterna.shadow_caster_mask = WrenMateriali.MASCHERA_LANTERNE
```

Il materiale a due lati serve: con quello normale nell'ombra si aprono dei buchi. Una luce con `light_cull_mask` ristretta deve comprendere lo strato 19, o non illumina Wren. Non segue le espressioni del volto.

## Impostazioni della scena
- Diffusione della pelle: in `project.godot` `environment/subsurface_scattering/subsurface_scattering_quality=2`, e `RenderingServer.sub_surface_scattering_set_scale(0.010, 0.01)`.
- Ombre in primo piano: una fascia dedicata al volto. Con ombre fino a 190 m: 4 fasce, `directional_shadow_split_1 = 2.2 / 190`, `shadow_blur 1.2` con `light_angular_distance 0` (con un angolo l'ombra dei capelli trema sul viso, E-267), `shadow_bias 0.012`, `shadow_normal_bias 0.5`. Con le ombre di gioco normali spariscono quelle dei capelli sul viso.
- Ombre direzionali a 4096, filtro qualita' 4. SMAA acceso, MSAA 4X nelle prove.
- Texture: i file `.import` le comprimono in BC7 con mipmap a risoluzione piena; il primo import e' lento (piu' di un minuto per ogni mappa 4K su 4 processori). `stoffe_*.png` sono fogli di otto stoffe, importati come Texture2DArray. Se non sono importate lo script le legge dal PNG senza comprimerle; `WrenMateriali.new(cartella, true)` le comprime in BC7 al caricamento (primo avvio lento).

## Cosa e' stato provato
In Godot 4.7.2 senza scheda video: riposo, testa girata, occhi chiusi, colpo pesante, colpo leggero e corsa con le animazioni vere, le tre versioni a figura intera. L'ombra leggera da una lanterna, su un muro. **Non provato:** costo e memoria sul PC, la capriola in Godot (i polsini si', in Blender).

Costo e memoria si misurano con `tools/godot/wren_closeup_cost.tscn`. Gli strumenti che costruiscono il modello sono in `tools/blender/wren/primi_piani/`.

## Spada
`wren_spada.glb` (clip `Estrae` e `Rinfodera`) e `wren_spada.json` (posa del fodero e uscita della lama a ogni fotogramma): li legge `src/gameplay/player/real_wren.gd`. Li costruiscono `estrae.py` e `al_gioco_nuovo.py` in `tools/blender/wren/anima/`.

## Presa e manovella
`wren_presa.glb` (clip `Raccogli`, `Raccogli_Spada`, `Prendi`, `Prendi_Spada`, `Manovella`) e `wren_presa.json` (tempi della presa, mano, prese sulla barra): li legge `real_wren.gd`. Li costruiscono `raccogli.py`, `manovella.py` e `al_gioco_nuovo.py` in `tools/blender/wren/anima/`.

## Pose da fermo con la spada
`wren_attesa.glb` (clip `Calma`, `Allerta`, `Allerta_Calma`, `Calma_Allerta`, `Fermo_Calma`, `Calma_Fermo`) e `wren_attesa.json` (durate, posto dei piedi, fodero in allerta): li legge `src/gameplay/player/sword_stance.gd`. Li costruisce `tools/blender/wren/gioco/attesa.py`.

## Passo furtivo
`wren_furtivo.glb` (clip `Furtivo`, `Furtivo_Fermo`, `Furtivo_Scende`, `Furtivo_Sale`) e `wren_furtivo.json` (durate): li legge `real_wren.gd`. Li costruiscono `furtivo.py`, `furtivo_fermo.py` e `al_gioco_nuovo.py` in `tools/blender/wren/anima/`.
