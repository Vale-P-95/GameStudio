// PROTOTYPE - NOT FOR PRODUCTION
// Normal in the frame of the surface (across, out, along) from the shape map, for an element as
// wide as `aspect` lengths, raised `lift` times and leaning by `tilt`. In w, how much the normals
// under the pixel disagree (0 = one normal): roughness makes up for it.
vec4 element_normal(vec3 colour, float aspect, float lift, float tilt) {
	vec3 n = colour * 2.0 - 1.0;
	float size = clamp(length(n), 0.05, 1.0);
	float up = max(n.y, 0.12);
	vec3 slope = vec3(n.x / up * lift / aspect, 1.0, n.z / up * lift - tilt);
	return vec4(normalize(slope), size);
}
