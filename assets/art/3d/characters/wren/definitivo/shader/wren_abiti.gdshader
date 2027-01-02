/* Abiti di Wren: la texture del corpo piu' il dettaglio vero di cuoi, lane, lino e corde (tasselli ripetuti in scala reale).
   COLOR.r = strato del materiale / 8, COLOR.gb = coseno e seno della rotazione fra la UV del corpo e quella in metri,
   COLOR.a = luce del cielo che arriva al vertice, radice quadrata; 1 = pezzo senza fodera, basta la texture. */
shader_type spatial;
render_mode cull_disabled;
uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normale : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D orm : filter_linear_mipmap, repeat_disable;
uniform sampler2D luce : hint_default_white, filter_linear_mipmap, repeat_disable;	// luce del cielo che arriva, calcolata in Blender
uniform sampler2DArray dettaglio : filter_linear_mipmap_anisotropic, repeat_enable;	// R colore/128, G ruvidita', B occlusione
uniform sampler2DArray rilievo : filter_linear_mipmap_anisotropic, repeat_enable;
const float LATI[8] = {0.12, 0.12, 0.12, 0.08, 0.05, 0.08, 0.02, 0.02};
uniform float piena = 2.5;	// metri: fin qui il dettaglio e' intero
uniform float spenta = 5.0;	// da qui non si legge piu'
uniform float forza = 1.0;
uniform float peluria = 0.0;	// lana: i peli in controluce schiariscono il bordo
void fragment() {
	vec3 c = texture(colore, UV).rgb;
	vec3 o = texture(orm, UV).rgb;
	vec2 n = texture(normale, UV).xy * 2.0 - 1.0;
	float r = o.g;
	// la fodera ha le stesse UV del cuoio: nella texture le due luci si confondono, quella dei vertici (alfa, radice quadrata) le distingue
	float v = COLOR.a * COLOR.a;
	float cotta = texture(luce, UV).r;
	float occ = max(COLOR.a > 0.99 ? cotta : clamp(cotta, v * 0.75, v * 1.3 + 0.02), 0.03);
	float vicino = 1.0 - smoothstep(piena, spenta, length(VERTEX));
	if (vicino > 0.0) {
		int s = int(COLOR.r * 8.0 + 0.5);
		vec3 q = vec3(UV2 / LATI[s], float(s));
		vec3 d = texture(dettaglio, q).rgb;
		vec2 nd = (texture(rilievo, q).xy * 2.0 - 1.0) * forza * vicino;
		vec2 g = COLOR.gb * 2.0 - 1.0;
		// dalla UV in metri a quella del corpo: rotazione inversa
		n += vec2(nd.x * g.x + nd.y * g.y, nd.y * g.x - nd.x * g.y);
		c *= mix(1.0, d.r * 1.992 * d.b, vicino);
		r = mix(r, d.g, 0.6 * vicino);
	}
	ALBEDO = c;
	NORMAL_MAP = vec3(n * 0.5 + 0.5, 1.0);
	ROUGHNESS = r;
	// nelle pieghe strizzate dall'animazione la normale guarda dall'altra parte e la stoffa specchiava il cielo di taglio, in grigio
	float verso = dot(NORMAL, VIEW);
	if (verso < 0.05) { NORMAL = normalize(NORMAL + VIEW * (0.05 - verso)); }
	float bordo = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	ALBEDO += (c * 0.8 + 0.012) * peluria * bordo * bordo * bordo * occ;
	SPECULAR = 0.5 * smoothstep(0.0, 0.35, occ) * smoothstep(-0.10, 0.08, verso);	// dove il cielo non arriva non c'e' nemmeno il suo riflesso
	AO = occ;
	AO_LIGHT_AFFECT = 0.0;	// il sole lo ferma solo la mappa delle ombre: cio' che a riposo e' coperto, in movimento si scopre
}
