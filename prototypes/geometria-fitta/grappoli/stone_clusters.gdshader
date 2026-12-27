// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;

#include "res://cluster_fetch.gdshaderinc"
#include "res://stone_paint.gdshaderinc"

void vertex() {
	ivec2 at = cluster_vertex(VERTEX_ID, INSTANCE_CUSTOM);
	uvec4 place = texelFetch(cluster_places, at, 0);
	uvec4 frame = texelFetch(cluster_frames, at, 0);
	vec4 tangent;
	VERTEX = cluster_place(place);
	cluster_frame(frame, NORMAL, tangent);
	TANGENT = tangent.xyz;
	BINORMAL = cross(NORMAL, tangent.xyz) * tangent.w;
	UV = vec2(frame.zw) / 65535.0;
	COLOR = vec4(float(place.w & 255u), float(place.w >> 8u), 0.0, 255.0) / 255.0;
	COLOR.b = fract(INSTANCE_CUSTOM.y * 0.00137);
}

#include "res://stone_fragment.gdshaderinc"
