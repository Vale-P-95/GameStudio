// ink_outline.gdshader
// Contorno a inchiostro con il metodo dello scafo rovesciato. Si usa come materiale di una seconda
// MeshInstance3D figlia con la stessa mesh, con cast_shadow = off. Costo: la geometria disegnata due volte.
// Il tratto è sottile e a spessore variabile come un'incisione (mai a pennello, idea I-19).
// Le mesh con spigoli duri devono avere normali smussate (o normali di contorno salvate nel colore dei vertici),
// altrimenti lo scafo si apre agli spigoli.
shader_type spatial;
render_mode cull_front, unshaded, fog_disabled;

#include "res://assets/art/shaders/ink_outline.gdshaderinc"
