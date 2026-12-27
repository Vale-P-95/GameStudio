# Luce del rilievo: ombre proprie e occlusione

PROTOTIPO, spento nel gioco. **Ipotesi**: due texture precalcolate bastano a far proiettare ombra ai
rilievi su se stessi, con ogni luce, senza geometria né raggi. **Stato**: concluso, funziona; manca il tempo su GPU vera.

## Che cosa c'è
- `../comune/orizzonte.py [nome...]`: scrive `materiali/<nome>_or0.png` e `_or1.png` (1024, 8 direzioni).
- `relief_light.gdshaderinc`: le funzioni comuni. `light_pbr` e `light_storybook.gdshaderinc`: due `light()` pronte.
  `light_setup.gdshaderinc`: ciò che `fragment()` consegna a `light()`.
- `lastra_fragment.gdshaderinc`: il `fragment()` completo più corto, da copiare.
- `maps.gd`: carica le mappe con l'altezza dal verso giusto. `lastra.tscn`: le prove. `verifica.py`, `assi.py`, `tavola.py`: numeri e tavole.

## Matematica
- Tangente dell'orizzonte `t_k = max (h(x + d) - h(x)) / d` in metri, con inviluppo convesso periodico: O(n) per linea.
  Direzione `k*45°` nell'immagine (U a destra, V in basso); valore salvato `sqrt(t/2)`, satura a 63°.
- Pulizia degli 8 bit: la superficie più liscia entro ±1 livello, altrimenti ogni scalino diventa un'ombra.
- Sole: `V = smoothstep(-w, w, sin(altezza del sole - orizzonte))`, `w` = penombra in radianti.
- Da lontano: `w + 0,1625 * min(mip, 8) * sqrt(tangente media)`. Un solo coefficiente per tutti i 14 materiali; con questo bastano i mip normali.
- Cielo: media di `1/(1+t²)`, poi rimbalzo colorato di Jimenez. Entra in ALBEDO, non in AO, e `light()` lo toglie dalla luce diretta.
- Sole `min(ATTENUATION, V)`; lampade `ATTENUATION * V`.

## Uso
    #include "res://luce/light_pbr.gdshaderinc"      // oppure light_storybook, dopo i tre ground_*
    // in fragment(), con uv già ruotate e dx, dy = dFdx/dFdy(uv):
    vec3 tx, ty;  relief_frame(VERTEX, uv, n_macro, tx, ty);     // vale anche per UV ruotate o specchiate
    vec4 lo, hi;  relief_horizon(or0, or1, uv, dx, dy, lo, hi);
    RELIEF_SETUP(lo, hi, tx, ty, n_macro, relief_softness(or0, lo, hi, dx, dy, 0.05))   // ultima riga
Con tangenti di Godot: `tx = TANGENT`, `ty = -BINORMAL` (verificato su PlaneMesh). Manopole: `RELIEF_SKY_LEAST` (0,45: i giunti non vanno a nero),
`relief_floor` (0,25, tre toni), penombra (0,03-0,08). Altre funzioni: `relief_scale` (rilievo più o meno profondo), `relief_raise` (punto non sul fondo).

    ./esegui.sh res://luce/lastra.tscn -- axes|sheet|turn|dolly|lamp|story|same <materiale...>

## Misure
- Inviluppo contro forza bruta (128 px): scarto massimo 5e-7 sulla tangente. 1,5-4 s per materiale.
- 8 direzioni + 8 bit contro marcia nell'azimut vero (512 px, 5 azimut), errore medio di V con sole a 15 / 30 / 45°:
  arenaria 0,059 / 0,026 / 0,012; muro a secco 0,042 / 0,048 / 0,037; ciottoli 0,069 / 0,035 / 0,014; lastre 0,024 / 0,006 / 0,002.
- **Assi**: contro geometria di 2 milioni di triangoli e shadow map, 8 casi (sole, UV ruotate, specchiate, parete verticale):
  correlazione 0,87-0,96 con i segni giusti, sempre la migliore; con entrambi i segni rovesciati 0,55-0,70 (`uscita/luce/assi_tavola.png`).
- **Carrello**, muro a secco, da 1 a 128 piastrelle nel quadro: sole a 15° luminosità +9% in tutto (passo massimo 4%);
  senza penombra per mip -72%; senza rilievo +105%. Sole a 30°: +30% (passo massimo 10%), contro +88% e +71%.
- Il nostro Burley + GGX contro il motore, rilievo spento: scarto medio 0,27 su 255 (massimo 41 su pochi pixel; manca la compensazione di energia di Godot).

## Limiti e trappole
- **11 dei 14 `_h.png` contengono profondità, non altezza** (giunti bianchi). `orizzonte.py` e `maps.gd` lo capiscono dalla normal map e li girano;
  chi usa `Banco.texture(nome, "h")` deve girarli da sé. Dritti solo `granite_setts`, `ploughed_furrows`, `straw_grass`.
- Le normal map della libreria sono 1,5-4 volte più ripide dell'altezza: con sole basso macchiano di scuro le facce, anche senza il nostro shader.
- Le mappe or0/or1 non vanno marcate `source_color`; se importate, togliere "fix alpha border" (l'alfa è un dato).
- Il carrello non sta nel 3% della ricetta: il resto viene dalle normali mediate nei mip, che schiariscono anche da sole.
- Nessuna parallasse né silhouette: quelle le dà la geometria. L'orizzonte vale su base quasi piana e non vede altri oggetti.
- Solo materiali non metallici. `relief_raise` assume un ostacolo alto 1 ed è senza misura. `LIGHT_IS_AREA` trattata come lampada puntiforme.
- Con telecamera ortogonale l'ombra del sole di Godot esce sfumata: le prove degli assi usano un obiettivo lontano.
- Costo previsto: 2 letture e 2 texture da 1024 per materiale. **Non misurato** su GPU.
