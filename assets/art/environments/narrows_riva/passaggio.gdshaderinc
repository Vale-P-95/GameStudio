// Passaggio fra i livelli di una pianta bassa, senza che nessuno script la segua: nella fascia di distanza in cui due
// livelli sono disegnati insieme, ogni punto dello schermo ne mostra uno solo. Chi se ne va e chi arriva leggono la stessa
// fascia e lo stesso disegno di puntini, quindi non resta mai un buco. Le distanze le scrive ShorePlants nel materiale.
uniform vec2 arriva = vec2(0.0); // da dove comincia a dove e' intera (m); 0 = c'e' sempre
uniform vec2 parte = vec2(0.0); // da dove comincia ad andarsene a dove non c'e' piu' (m); 0 = resta
// 0 intera; sopra, la parte gia' arrivata; sotto, meno la parte gia' andata (come swap_phase in TwinCode)
varying flat float presenza;

// piede: l'origine della pianta; occhio: la telecamera del gioco, anche quando si disegnano le ombre
float passaggio(vec3 piede, vec3 occhio) {
	float d = distance(piede, occhio);
	if (arriva.y > 0.0 && d < arriva.y) {
		return max((d - arriva.x) / (arriva.y - arriva.x), 0.0001);
	}
	if (parte.y > 0.0 && d > parte.x) {
		return -min((d - parte.x) / (parte.y - parte.x), 1.0);
	}
	return 0.0;
}

bool manca(vec2 punto) {
	if (presenza == 0.0) {
		return false;
	}
	float giro = fract(52.9829189 * fract(dot(floor(punto), vec2(0.06711056, 0.00583715))));
	return presenza > 0.0 ? giro >= presenza : giro < -presenza;
}
