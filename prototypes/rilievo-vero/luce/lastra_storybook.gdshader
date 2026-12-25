// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
uniform vec3 ground_shadow : source_color = vec3(0.62, 0.57, 0.76);
uniform vec3 ground_mid : source_color = vec3(0.98, 0.95, 0.90);
uniform vec3 ground_light = vec3(1.30, 1.24, 1.12);
#include "light_storybook.gdshaderinc"
#include "lastra_common.gdshaderinc"
#include "lastra_fragment.gdshaderinc"
