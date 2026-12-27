// Light parts of a building kit piece that move with the shared wind: banners, flags, awnings,
// hanging signs, chimes, lanterns, ropes. Each part is a box of the piece in its own metres and a
// way to move; the numbers come from KitSway (src/levels/kit/data/sway/<land>.json).
// Include wind.gdshaderinc first. Every offset is zero at the hinge, so nothing comes apart.

const int SWAY_PARTS = 10;
uniform int sway_count = 0;
// Lower corner of the box; w = way to move (0 hang, 1 flag, 2 swing, 3 wall, 4 span, 5 spin).
uniform vec4 sway_low[SWAY_PARTS];
// Upper corner; w = how much (metres of travel, radians for swing, radians a second for spin).
uniform vec4 sway_high[SWAY_PARTS];
// Point that stays still; w = heading of the axis or of the outward side (radians), 9 = free.
uniform vec4 sway_hinge[SWAY_PARTS];

// Motion of a banner simulated in Blender (tools/blender/cloth/): offset over width, height and
// time, in a light and in a strong wind. A whole number of its loops fits the shader clock.
uniform sampler3D breeze_field : filter_linear, repeat_enable;
uniform sampler3D gust_field : filter_linear, repeat_enable;
const vec2 BANNER_CELLS = vec2(12.0, 32.0);
const float BANNER_PERIOD = 8.0;
// Travel of the hem of that banner in a full gust (m): `how much` 1 would be this.
const float BANNER_TRAVEL = 0.5;

vec3 banner_at(vec2 at, float turn, float force) {
	vec2 cell = (clamp(at, 0.0, 1.0) * (BANNER_CELLS - 1.0) + 0.5) / BANNER_CELLS;
	vec3 soft = textureLod(breeze_field, vec3(cell, turn), 0.0).xyz;
	vec3 hard = textureLod(gust_field, vec3(cell, turn), 0.0).xyz;
	return (force < 0.5 ? soft * force * 2.0 : mix(soft, hard, force * 2.0 - 1.0)) / BANNER_TRAVEL;
}

vec3 sway_turn(vec3 v, vec3 axis, float angle) {
	float c = cos(angle);
	return v * c + cross(axis, v) * sin(angle) + axis * dot(axis, v) * (1.0 - c);
}

void kit_sway(inout vec3 vertex, inout vec3 normal, mat4 model, float time) {
	for (int i = 0; i < sway_count; i++) {
		vec3 low = sway_low[i].xyz;
		vec3 high = sway_high[i].xyz;
		if (any(lessThan(vertex, low)) || any(greaterThan(vertex, high))) {
			continue;
		}
		int way = int(sway_low[i].w + 0.5);
		float much = sway_high[i].w;
		vec3 hinge = sway_hinge[i].xyz;
		float heading = sway_hinge[i].w;
		vec3 from = vertex - hinge;
		vec3 at = (model * vec4(hinge, 1.0)).xyz;
		// The wind as the piece feels it, whatever way it is turned.
		vec3 blow = vec3(wind_field.x, 0.0, wind_field.y) * mat3(model);
		blow = normalize(blow + vec3(0.0001, 0.0, 0.0));
		float phase = wind_hash(floor(at.xz * 3.0) + float(i) * 7.0) * 6.283;
		// Gusts travel over the land and reach one piece after the other, as in the grass.
		float gust = sin(dot(at.xz, wind_field.xy) * 0.11 - time * 1.3) * 0.5 + 0.5;
		float force = wind_field.z * 0.75 + gust * wind_field.w;
		float fall = max(hinge.y - low.y, 0.05);
		// A long thing swings slowly, a small one quickly.
		float beat = clamp(sqrt(9.8 / fall), 1.4, 7.0);
		float sway = sin(time * beat + phase) * 0.6 + sin(time * beat * 0.61 + phase * 1.9) * 0.4;
		if (way == 1) {
			// Cloth on a pole: it streams downwind and waves more toward its free edge.
			float reach = max(max(abs(low.x - hinge.x), abs(high.x - hinge.x)),
					max(abs(low.z - hinge.z), abs(high.z - hinge.z)));
			float along = length(from.xz);
			float t = clamp(along / reach, 0.0, 1.0);
			if (heading > 8.0 && along > 0.001) {
				float rest = atan(-from.z, from.x);
				// All the cloth turns by the same angle: the one of its middle.
				vec2 mid = (low.xz + high.xz) * 0.5 - hinge.xz;
				float turn = atan(-blow.z, blow.x) - atan(-mid.y, mid.x) + sway * 0.12;
				float to = rest + turn;
				vertex.xz = hinge.xz + vec2(cos(to), -sin(to)) * along;
				normal = sway_turn(normal, vec3(0.0, 1.0, 0.0), turn);
			}
			vec2 out_way = normalize(vertex.xz - hinge.xz + vec2(0.0001, 0.0));
			vec3 side = vec3(-out_way.y, 0.0, out_way.x);
			float run = along * 5.5 / max(reach, 0.3) - time * 5.0 + from.y * 1.4 + phase;
			float size = much * t * force;
			vertex += side * (sin(run) * 0.7 + sin(run * 1.7 + 1.0) * 0.3) * size;
			vertex.y -= t * t * reach * 0.12 * clamp(1.3 - force, 0.0, 1.0);
			float slope = cos(run) * 0.7 * size * 5.5 / max(reach, 0.3);
			normal = normalize(normal - vec3(out_way.x, 0.0, out_way.y) * slope * dot(normal, side));
		} else if (way == 2) {
			// A stiff thing on a hook. With an axis it only turns around it, like a shop sign.
			vec3 axis = heading > 8.0 ? normalize(vec3(-blow.z, 0.0, blow.x) + blow * 0.35 * sin(time * beat * 0.5 + phase))
					: vec3(cos(heading), 0.0, -sin(heading));
			float push = heading > 8.0 ? 1.0 : dot(vec3(-blow.z, 0.0, blow.x), axis);
			float angle = -much * force * (0.35 * push + sway * 0.65);
			vertex = hinge + sway_turn(from, axis, angle);
			normal = sway_turn(normal, axis, angle);
		} else if (way == 4) {
			// A rope between two ends, along the longer side of its box.
			vec3 size = high - low;
			bool wide = size.x > size.z;
			float t = clamp(wide ? (vertex.x - low.x) / size.x : (vertex.z - low.z) / size.z, 0.0, 1.0);
			float free = 4.0 * t * (1.0 - t);
			vec3 side = wide ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
			float lean = dot(blow, side);
			vertex += side * much * force * free * (lean * 0.4 + sway * 0.6);
			vertex.y += much * force * free * 0.3 * sin(time * beat * 1.3 + t * 5.0 + phase);
		} else if (way == 5) {
			vec3 axis = heading > 8.0 ? vec3(0.0, 1.0, 0.0) : vec3(cos(heading), 0.0, -sin(heading));
			// Whole turns fit the hour after which the shader clock starts again.
			float turns = floor(much * 3600.0 / 6.28319) * 6.28319 / 3600.0;
			float angle = time * turns + phase + sway * 0.25;
			vertex = hinge + sway_turn(from, axis, angle);
			normal = sway_turn(normal, axis, angle);
		} else {
			// Cloth hanging from its upper edge, with the motion of the simulated banner. It moves
			// across its plane: the given heading, or the thin side of its box. Against a wall (3)
			// it only lifts away from it.
			vec3 size = high - low;
			vec3 out_way = heading < 8.0 ? vec3(cos(heading), 0.0, -sin(heading))
					: (size.x < size.z ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 0.0, 1.0));
			vec3 across = vec3(-out_way.z, 0.0, out_way.x);
			float wide = max(abs(dot(size, abs(across))), 0.05);
			vec2 on = vec2(dot(vertex - (low + high) * 0.5, across) / wide + 0.5, -from.y / fall);
			float push = dot(blow, out_way);
			float turn = time / BANNER_PERIOD + phase / 6.283;
			float strong = clamp(force * 0.55 * mix(0.5, 1.0, abs(push)), 0.0, 1.0);
			// The simulated wind blows toward minus z.
			float side = way == 3 || push > 0.0 ? -1.0 : 1.0;
			vec3 here = banner_at(on, turn, strong);
			const float STEP = 0.06;
			float slope = banner_at(on + vec2(0.0, STEP), turn, strong).z - here.z;
			float bend = banner_at(on + vec2(STEP, 0.0), turn, strong).z - here.z;
			vertex += (out_way * here.z * side + across * here.x + vec3(0.0, here.y, 0.0)) * much;
			vec3 lean = vec3(0.0, slope / (STEP * fall), 0.0) - across * bend / (STEP * wide);
			normal = normalize(normal + lean * much * side * dot(normal, out_way));
		}
		break;
	}
}
