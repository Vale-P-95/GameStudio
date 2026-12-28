// come normalize(), ma una lunghezza nulla non diventa un punto non valido (macchia nera dopo la diffusione della pelle)
vec3 dritta(vec3 v) { return v / max(length(v), 1e-9); }
uniform sampler2D colore : source_color, filter_linear_mipmap, repeat_disable;
uniform vec3 centro_testa = vec3(0.0, 1.679, -0.021);
uniform float tondo : hint_range(0.0, 1.0) = 0.35;
uniform float cielo = 1.85;	// guadagno della luce del cielo
uniform float sole = 0.45;	// guadagno della luce diretta
uniform float filtra = 0.35;	// quanta luce diretta passa fra le ciocche in ombra, dove il mucchio e' aperto
uniform vec2 taglio = vec2(0.0, 0.06);
uniform float riflesso = 1.8;
varying vec3 fuori;
varying vec3 lungo;
varying vec3 tono;
varying float aperto;
uniform float ombra : hint_range(0.0, 2.0) = 1.3;
void vertex() { fuori = dritta(VERTEX - centro_testa); }
void fragment() {
	vec4 t = texture(colore, UV);
	aperto = COLOR.a * COLOR.a;
	tono = t.rgb * COLOR.rgb * 1.7;
	ALBEDO = tono;
	vec3 volume = dritta((VIEW_MATRIX * MODEL_MATRIX * vec4(fuori, 0.0)).xyz);
	NORMAL = dritta(mix(NORMAL * sign(dot(NORMAL, volume) + 1e-4), volume, tondo));
	lungo = dritta(BINORMAL);
	ROUGHNESS = 0.6;
	SPECULAR = 0.12;
	AO = clamp(aperto * cielo, 0.0, 1.0);
	AO_LIGHT_AFFECT = 0.0;
	float livello = max(0.0, textureQueryLod(colore, UV).x);
	float radice = smoothstep(0.0, 0.07, UV.y);
	float velo = clamp(t.a * (1.0 + livello * 0.18) * radice, 0.0, 1.0);
	if (!IN_SHADOW_PASS) {	// una striscia vista di taglio e' piu' sottile di un pixel e fa puntini: li' svanisce
		vec3 piatta = dritta(cross(dFdx(VERTEX), dFdy(VERTEX)));
		velo *= smoothstep(taglio.x, taglio.y, abs(dot(piatta, VIEW)));
	}
#ifdef BORDO
	if (velo > SOGLIA || velo < 0.02) { discard; }	// il pieno l'ha gia' disegnato l'altra passata
	ALPHA = velo;
#else
	ALPHA = velo;
	ALPHA_SCISSOR_THRESHOLD = SOGLIA;
#endif
#ifndef BORDO
	if (IN_SHADOW_PASS) {
		// l'ombra e' piena o vuota: una trama regolare la dirada quanto e' rada la ciocca, e il filtro delle ombre la sfuma
		float trama = fract(52.9829189 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))));
		ALPHA = step(trama, textureLod(colore, UV, 3.0).a * radice * ombra);
	}
#endif
}
float lobo(vec3 t, vec3 h, float p) { float a = dot(t, h); return pow(sqrt(max(1.0 - a * a, 0.0)), p); }
uniform float controluce = 0.17;
void light() {
	float nl = dot(NORMAL, LIGHT);
	float d = 0.65 * max(nl, 0.0) + 0.35 * 0.5 + 0.12 * (1.0 - abs(nl));
	// nel folto anche il sole arriva poco: e' quello che da' volume alla massa
	float folto = mix(0.30, 1.0, smoothstep(0.02, 0.42, aperto));
	float luce = mix(filtra * aperto, 1.0, ATTENUATION) * folto;
	// sole a picco: scende lungo le ciocche invece di prenderle di fianco, la chioma resta piu' scura
	luce *= mix(1.0, 0.62, smoothstep(0.70, 0.98, dot(LIGHT, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz)));
	DIFFUSE_LIGHT += d * sole * luce * LIGHT_COLOR / PI;
	vec3 h = dritta(LIGHT + VIEW);
	SPECULAR_LIGHT += riflesso * (vec3(0.75, 0.55, 0.42) * 0.010 * lobo(dritta(lungo - NORMAL * 0.08), h, 40.0) + tono * 0.10 * lobo(dritta(lungo + NORMAL * 0.12), h, 14.0)) * smoothstep(-0.2, 0.5, nl) * ATTENUATION * folto * LIGHT_COLOR;
	// controluce: la luce di taglio si specchia sulle ciocche esposte e disegna il profilo della chioma
	float contro = smoothstep(0.15, 0.85, -dot(LIGHT, VIEW));
	SPECULAR_LIGHT += riflesso * vec3(0.95, 0.90, 0.84) * controluce * contro * lobo(lungo, h, 6.0) * ATTENUATION * smoothstep(0.45, 0.95, aperto) * LIGHT_COLOR;
}
