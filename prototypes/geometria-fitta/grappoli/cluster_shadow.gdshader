// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;

// Only the shape, for the shadow maps: one texture fewer to read.
#include "res://cluster_fetch.gdshaderinc"

void vertex() {
	VERTEX = cluster_place(texelFetch(cluster_places, cluster_vertex(VERTEX_ID, INSTANCE_CUSTOM), 0));
}
