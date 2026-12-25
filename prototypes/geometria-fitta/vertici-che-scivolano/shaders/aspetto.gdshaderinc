// PROTOTIPO - NON PER LA PRODUZIONE (PROTOTYPE - NOT FOR PRODUCTION)
// Aspetto comune ai due shader (scivolante e normale): cosi il confronto riguarda solo la geometria.

uniform bool con_texture = false; // vero per i GLB del gioco
uniform sampler2D colore : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D normale : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D orm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D grana : repeat_enable, filter_linear_mipmap_anisotropic;
uniform float ripeti = 14.0;
uniform vec3 scuro : source_color = vec3(0.30, 0.29, 0.28);
uniform vec3 chiaro : source_color = vec3(0.62, 0.59, 0.54);
uniform float ruvido = 0.85;
