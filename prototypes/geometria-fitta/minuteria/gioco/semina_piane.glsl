#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION
// Second pass (semina_corpo.glslinc) with the rules of the Hollow Plains.

#define TUFT -1
#define STRAW 9
#define PILE 10
#define MOUND 11
#define STALK 12
#define SKIRT 0.12
#include "../calcolo/comune.glslinc"
// Colour of the ground; alpha: how deep the painted hollow is there, 0-0.49 on slabs, 0.51-1 on earth.
layout(set = 0, binding = 5) uniform sampler2D ground_colour;
layout(set = 0, binding = 6) uniform sampler2D heaps_map; // letti_piane.glsl
#include "../calcolo/semina_corpo.glslinc"
#include "regole_piane.glslinc"
