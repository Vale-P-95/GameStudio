// PROTOTYPE - NOT FOR PRODUCTION
// The textures of a surface of Wren, as the glTF gives them to StandardMaterial3D.
uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D base_tex : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relief_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float relief : hint_range(0.0, 4.0) = 1.0;
// G = roughness, B = metal.
uniform sampler2D orm_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D occlusion_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float roughness : hint_range(0.0, 1.0) = 1.0;
uniform float metallic : hint_range(0.0, 1.0) = 0.0;
uniform float shine : hint_range(0.0, 1.0) = 0.5;
