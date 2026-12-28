/* Bulbo e iride di Wren. L'iride sta su un disco 4 mm dietro la cornea: qui si segue il raggio che la cornea piega, cosi' l'iride ha
   profondita' vera e si sposta con lo sguardo. Il sole la raggiunge piegato allo stesso modo: l'orlo del bianco le fa ombra dal lato
   della luce, il lato opposto la raccoglie, palpebra e ciglia tagliano la parte alta.
   Misure in millimetri sul piano dell'iride.  */
shader_type spatial;
uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D luce : hint_default_white, filter_linear_mipmap, repeat_disable;	// luce del cielo cotta in Blender, radice quadrata
uniform float raggio_iride = 0.256;
uniform float mm = 26.0;	// millimetri per unita' UV
uniform float cornea_raggio = 7.8;
uniform float cornea_alta = 4.0;
uniform mat3 volto = mat3(1.0);	// rotazione della testa rispetto al riposo: la passa wren_materiali.gd
uniform float palpebra = 0.0;	// chiusura dell'occhio, 0-1: la passa chi anima le espressioni
uniform float orlo_y = 0.315;	// altezza dell'orlo della palpebra superiore a riposo, in UV
uniform float raccolta : hint_range(0.0, 4.0) = 1.15;
uniform float rilievo : hint_range(0.0, 8.0) = 3.0;
uniform float forza : hint_range(0.0, 2.0) = 1.0;	// quanto si staccano luce e ombra dentro l'occhio: 0.5 misurata, 1 media, 1.6 forte
varying float iride;
varying float aperto;
varying vec3 ax;
varying vec3 ay;
varying vec3 az;
varying vec3 bx;
varying vec3 by;
varying vec3 bz;
varying vec2 punto;	// millimetri dal centro della pupilla, dopo la rifrazione

vec3 piega(vec2 p, vec3 v) {	// raggio dall'occhio di chi guarda: esce la posizione sul disco dell'iride
	vec3 q = vec3(p, 0.0); vec3 c = vec3(0.0, 0.0, cornea_alta - cornea_raggio);
	float b = dot(q - c, v); float d = b * b - dot(q - c, q - c) + cornea_raggio * cornea_raggio;
	if (d <= 0.0) { return vec3(p, 0.0); }
	q += v * (-b + sqrt(d));
	vec3 r = refract(-v, (q - c) / cornea_raggio, 1.0 / 1.336);
	return vec3(q.xy + r.xy * q.z / max(-r.z, 0.2), 1.0);
}
void vertex() {
	mat3 m = mat3(MODELVIEW_MATRIX) * volto;
	ax = m * vec3(1.0, 0.0, 0.0); ay = m * vec3(0.0, -1.0, 0.0); az = m * vec3(0.0, 0.0, 1.0);
}
void fragment() {
	// il disco dell'iride e' piano: i suoi assi si leggono dalla superficie e seguono lo sguardo; sul bianco bastano quelli del volto
	vec3 dx = dFdx(VERTEX); vec3 dy = dFdy(VERTEX); vec2 ux = dFdx(UV); vec2 uy = dFdy(UV);
	float segno = sign(ux.x * uy.y - ux.y * uy.x);
	bool disco = length(UV - 0.5) < raggio_iride * 1.03;
	vec3 fx = (dx * uy.y - dy * ux.y) * segno; vec3 fy = (dy * ux.x - dx * uy.x) * segno;
	// sull'orlo di un triangolo le derivate possono annullarsi: senza riparo nasce un punto non valido che la diffusione della pelle allarga in una macchia nera
	float lx = length(fx); float ly = length(fy);
	fx = lx > 1e-12 ? fx / lx : normalize(ax); fy = ly > 1e-12 ? fy / ly : normalize(ay);
	mat3 base = mat3(disco ? fx : normalize(ax), disco ? fy : normalize(ay), disco ? normalize(NORMAL) : normalize(az));
	bx = base[0]; by = base[1]; bz = base[2];
	// palpebra e ciglia le calcola light(): alla mappa delle ombre si chiede solo se il sole arriva davanti all'occhio
	LIGHT_VERTEX = VERTEX + base[2] * (disco ? 0.0070 : 0.0030);
	vec2 p = (UV - 0.5) * mm;
	float dentro = 1.0 - smoothstep(raggio_iride * 0.78, raggio_iride * 1.0, length(UV - 0.5));
	vec3 v = normalize(VIEW * base);
	punto = mix(p, piega(p, v).xy, dentro);
	vec2 uv = 0.5 + punto / mm;
	iride = 1.0 - smoothstep(raggio_iride * 0.90, raggio_iride * 1.07, length(uv - 0.5));
	vec3 c = texture(colore, uv).rgb;
	vec3 largo = textureLod(colore, uv, 4.5).rgb;
	vec3 fi = max(c + (c - largo) * 0.8 * forza, c * 0.3) * 0.70;
	fi = mix(vec3(dot(fi, vec3(0.3, 0.6, 0.1))), fi, 0.80);
	// bianco: venature leggibili, rosa caldo verso gli angoli
	vec3 lb = textureLod(colore, uv, 5.0).rgb;
	vec3 bi = max(c + (c - lb) * (0.4 + 0.7 * forza), c * 0.4);
	float ang = smoothstep(0.27, 0.46, length((UV - 0.5) * vec2(1.0, 0.8)));
	bi *= mix(vec3(1.0), vec3(0.98, 0.70, 0.62), ang * min(0.45 + 0.35 * forza, 1.0));
	// limbo: iride e bianco sfumano uno nell'altro in una fascia grigio bruna, senza anello
	float lim = length(uv - 0.5) / raggio_iride;
	ALBEDO = mix(bi, fi, iride) * (1.0 - 0.42 * exp(-(lim - 1.0) * (lim - 1.0) / 0.005625));
	// pupilla stretta dal sole, mai un cerchio perfetto
	float an = atan(uv.y - 0.5, uv.x - 0.5);
	float pr = 0.071 + 0.0011 * sin(an * 3.0 + 0.6) + 0.0008 * sin(an * 7.0) + 0.0005 * sin(an * 17.0 + 2.0);
	ALBEDO *= smoothstep(pr - 0.002, pr + 0.007, length(uv - 0.5));
	aperto = texture(luce, UV).r; aperto = max(aperto * aperto, 0.10);	// nell'angolo la luce rimbalza fra pelle e bulbo: mai nero
	// luce del cielo: sotto la palpebra cala, sul bianco gira come su una sfera, nell'iride arriva soprattutto in basso
	float giu = punto.y - (mix(orlo_y, 0.70, palpebra) - 0.5) * mm - punto.x * punto.x * 0.035;
	float tetto = smoothstep(-0.3, 5.5, giu);
	float sfera = mix(1.0, 0.42, min(forza, 1.4) * smoothstep(5.0, 11.0, length(UV - 0.5) * mm) * 0.8);
	float conca = mix(1.0, mix(0.30, 1.25, smoothstep(-0.6, 0.75, punto.y / (raggio_iride * mm))), min(forza * 0.8, 1.0));
	AO = aperto * mix(0.66 * sfera * mix(1.0, mix(0.30, 1.0, tetto), min(0.4 + 0.4 * forza, 1.0)), 0.60 * conca * mix(0.45, 1.0, tetto), iride);
	AO_LIGHT_AFFECT = 0.0;
	ROUGHNESS = 0.5;
	SPECULAR = 0.0;
}
void light() {
	mat3 base = mat3(normalize(bx), normalize(by), normalize(bz));
	vec3 l = normalize(LIGHT * base);
	float nl = dot(NORMAL, LIGHT);
	// palpebra e ciglia: un'ombra sola, netta all'orlo e poi sfumata; le singole ciglia sull'occhio non si distinguono
	float scende = max(-l.y, 0.0) / max(l.z, 0.15);
	float sotto = punto.y - (mix(orlo_y, 0.70, palpebra) - 0.5) * mm - punto.x * punto.x * 0.035;
	float lama = smoothstep(scende * 1.7 - 0.6, scende * 2.6 + 0.9, sotto);
	float ciglia = smoothstep(scende * 1.8, scende * 6.0 + 2.5, sotto);
	float passa = lama * mix(mix(0.62, 0.45, iride), 1.0, ciglia) * smoothstep(0.03, 0.35, aperto);
	// iride: il sole entra piegato dalla cornea
	vec3 lr = -refract(-l, vec3(0.0, 0.0, 1.0), 1.0 / 1.336);
	float ri = raggio_iride * mm;
	vec2 bordo = punto + lr.xy / max(lr.z, 0.3) * 2.6;	// da dove arriva la luce all'altezza dell'orlo del bianco
	float orlo = 1.0 - smoothstep(ri * 0.92, ri * 1.35, length(bordo)) * 0.75;
	float opposto = clamp(dot(punto / ri, -l.xy) * 0.75 + 0.35, 0.0, 1.0);
	// fibre in rilievo: quelle rivolte alla luce brillano, le altre restano in ombra
	vec2 uv = 0.5 + punto / mm; vec2 e = l.xy * 0.0022;
	float fibre = 1.0 + rilievo * (textureLod(colore, uv - e, 1.0).g - textureLod(colore, uv + e, 1.0).g) / 0.12 * 0.35;
	float di = max(lr.z, 0.0) * orlo * (0.24 + raccolta * (0.8 + 1.1 * forza) * pow(opposto, 2.0 + forza)) * mix(1.0, clamp(fibre, 0.3, 2.2), smoothstep(0.28, 0.36, length(punto) / ri) * smoothstep(0.92, 0.75, length(punto) / ri));
	DIFFUSE_LIGHT += mix(max(nl, 0.0) * 0.62, di, iride) * passa * ATTENUATION * LIGHT_COLOR / PI;
}
