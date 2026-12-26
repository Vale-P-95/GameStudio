# Contatto col suolo per le rocce (prova del 26/12)

Scena di prova a parte, in Godot 4.7.2 con lavapipe: `boulder_b_LOD0.glb` tre volte, shader `storybook_cliff.gdshader` com'è oggi e con queste righe prima di `AO`.

```glsl
uniform vec3 soil_color : source_color = vec3(0.56, 0.41, 0.24);
uniform float foot_y = 0.0;
uniform float soil_height = 0.24;

	// la base prende la terra che ha sotto, con un bordo irregolare, e si scurisce dove tocca
	float up = v_world.y - foot_y + (patch_wash(v_world.xz * 2.2) - 0.5) * 0.22;
	float soil = 1.0 - smoothstep(0.08, soil_height, up);
	ALBEDO = mix(ALBEDO, ground_pigment(soil_color), soil * 0.7);
	ALBEDO *= mix(1.0, 0.62, 1.0 - smoothstep(0.0, 0.12, up));
```

![Prima e dopo](roccia_godot.jpg)

La base del masso grande passa nel terreno invece di finire di netto. I sassi piccoli si appoggiano meglio ma perdono un po' di stacco: l'altezza va legata alla scala.

Non provato: in un livello vero. Lì `foot_y` cambia per ogni pezzo (per esempio dall'origine dell'istanza) e il colore della terra va preso da quello della terra. Nessuna texture e nessuna memoria in più.
