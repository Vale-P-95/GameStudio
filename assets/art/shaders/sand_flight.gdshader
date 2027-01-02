shader_type particles;
// Flight of the grains that SandSpray throws one by one: they keep the tone they were thrown with,
// the air slows them and they are gone where they fall. CUSTOM.x is the height of the ground there.

const float GRAVITY = 9.8;
const float AIR = 1.1;

void start() {
}

void process() {
	VELOCITY.y -= GRAVITY * DELTA;
	VELOCITY *= max(1.0 - AIR * DELTA, 0.0);
	if ((TRANSFORM[3].y < CUSTOM.x && VELOCITY.y < 0.0) || CUSTOM.y > LIFETIME) {
		ACTIVE = false;
	}
	CUSTOM.y += DELTA;
}
