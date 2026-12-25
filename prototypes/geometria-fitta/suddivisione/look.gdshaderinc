// PROTOTYPE - NOT FOR PRODUCTION
// The same surface for the source mesh, the refined one and the reference.
uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D albedo_map : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform float rough = 0.75;
uniform bool flat_look = false;
