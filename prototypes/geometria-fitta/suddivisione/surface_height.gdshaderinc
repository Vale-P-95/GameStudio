// PROTOTYPE - NOT FOR PRODUCTION
// THE HOOK. Metres to push the surface out at a point: replace this file's function with the
// height of the material. Called by the vertex shader only.
//   uv  : UV of the material. Along a seam both triangles receive the SAME uv (the owner's).
//   pos : point of the smooth surface in object space, before the push. Same on both sides.
//   lod : log2 of the metres between two vertices here. Same on both sides. For a texture that
//         has D texels a metre the mip is lod + log2(D).
// Rules, or the surface cracks: depend on nothing else (no NORMAL, no VERTEX_ID, no triangle),
// use textureLod and never texture. Set `relief_metres` of SurfaceRefiner to the largest value.
float surface_height(vec2 uv, vec3 pos, float lod) {
	return 0.0;
}
