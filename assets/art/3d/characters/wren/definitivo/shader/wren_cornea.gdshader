/* Cornea: solo riflessi, sommati all'iride. Specchia il cielo vero della scena attraverso una maschera irregolare: in alto lo tagliano
   palpebra e ciglia, in basso resta il chiarore debole di cio' che sta davanti al volto. Colore e forza vengono dall'ora e dal luogo,
   il riflesso scorre sulla cornea con lo sguardo e con chi guarda. Nessuna luce in piu'. */
shader_type spatial;
render_mode blend_add, depth_draw_never, cull_back, shadows_disabled;
uniform float luce_occhi = 1.0;
uniform float palpebra = 0.0;
uniform float orlo_y = 0.315;

float caso(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
float rumore(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(caso(i), caso(i + vec2(1.0, 0.0)), f.x), mix(caso(i + vec2(0.0, 1.0)), caso(i + vec2(1.0)), f.x), f.y);
}
float cornea_qui(vec2 uv) { return 1.0 - smoothstep(0.19, 0.25, length(uv - 0.5)); }

void fragment() {
	vec3 r = reflect(-VIEW, NORMAL);
	float nubi = rumore(r.xy * 7.0 + 3.0) * 0.6 + rumore(r.xy * 17.0) * 0.4;
	// cielo in alto a sinistra: largo, con il bordo mosso da rami e nuvole
	vec2 q = (r.xy - vec2(-0.36, 0.17)) / vec2(0.27, 0.20);
	float alto = smoothstep(1.05, 0.45, length(q) + (nubi - 0.5) * 0.9) * (0.35 + 0.95 * nubi);
	// orizzonte basso, a destra: una falce debole
	vec2 g = r.xy - vec2(0.05, 0.10); float arco = length(g);
	float basso = smoothstep(0.10, 0.0, abs(arco - 0.56) - 0.03) * smoothstep(0.1, 0.8, dot(normalize(g), normalize(vec2(0.75, -0.65)))) * (0.2 + nubi);
	// palpebra e ciglia: ombre affusolate che scendono nel riflesso
	float x = (UV.x - 0.5) * 26.0;
	float giu = (UV.y - mix(orlo_y, 0.70, palpebra)) * 26.0 - x * x * 0.035;
	float ciglio = rumore(vec2(x * 3.4 + giu * 0.5, 2.0)) * 0.7 + rumore(vec2(x * 7.5 - giu * 0.4, 9.0)) * 0.3;
	float sopra = smoothstep(0.0, 0.45, giu - 0.25 - 1.9 * ciglio * ciglio);
	float s = (alto * 0.62 + basso * 0.045 + 0.006) * sopra * luce_occhi;
	ALBEDO = vec3(s);
	METALLIC = 1.0;
	AO = step(0.002, s);	// fuori dalla maschera nessun riflesso, nemmeno di taglio
	ROUGHNESS = 0.05;
	ALPHA = cornea_qui(UV);	// sul bianco la cornea non c'e': niente riflessi radenti negli angoli
}
void light() {	// il sole, o il fuoco, quando la palpebra non lo copre
	SPECULAR_LIGHT += LIGHT_COLOR / PI * smoothstep(0.9955, 0.9990, dot(reflect(-VIEW, NORMAL), LIGHT)) * 3.0 * ATTENUATION;
}
