#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION
// Second pass (semina_corpo.glslinc) with the rules of the Hollow Plains.

#define TUFT -1
#include "../calcolo/comune.glslinc"
// Colour of the ground; alpha: how deep the painted hollow is there, 0-0.49 on slabs, 0.51-1 on earth.
layout(set = 0, binding = 5) uniform sampler2D ground_colour;
#include "../calcolo/semina_corpo.glslinc"
#include "regole_piane.glslinc"
