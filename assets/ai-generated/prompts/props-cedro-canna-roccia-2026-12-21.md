# Prop base: cedro, canna, roccia (21 dicembre 2026)

Concept per i tre modelli base di `LandDressing`. Generato con Higgsfield seedream_5_5, 16:9, 1,5 crediti, job adc81cbe-712d-4532-a5f9-e08f0879cc66.
Fonti usate: palette e vegetazione di `design/art/stillmere-bibbia-visiva.md` (sezioni 2, 4, 5), Cedar Deep in `design/art/art-direction.md`.

## Prompt completo

Environment prop design sheet for a stylized 3D fantasy open-world game, hand-painted storybook diorama look: soft rounded materials, flat colour with a gentle brush-stroke variation, a three-tone shading ramp, subtle paper grain, thin sepia ink outline (#2B1D14) only on the large trees. Three props laid out left to right on a plain warm off-white paper background, each shown in a clean three-quarter view with a small orthographic side silhouette beneath it, no text, no logos, no labels, no existing franchise designs. LEFT: a giant western red cedar, 40 metres tall in game scale, very straight massive trunk with a slight flare at the base, shaggy vertical bark in dark red cedar brown (#7A3E2A) with deep grooves, a narrow drooping conical crown of three or four stacked layers of heavy drooping branches in near-black forest green (#1F3A2E) with lighter green highlights (#27453A), simple chunky silhouette that reads from far away, no individual leaves. CENTRE: a clump of marsh reeds, 1.6 metres tall, eight to ten long narrow blades that bend slightly outward with curved tips, base colour sage green (#6F8A4A) fading to pale yellow-green tips (#A9B56B), two or three blades crossing, very low-poly paper-cut quality, soft shading. RIGHT: a rounded boulder, 1.2 metres wide, faceted but with softened edges, grey-beige stone (#9A978C) with a few patches of moss green (#7A8A4F) on the top and cool blue-grey shadows, a hint of a lighter edge on the sunlit side. Soft even daylight from the upper left, cool bluish shadows, warm highlights, muted medium saturation (25 to 45 percent), the mood of a misty northern forest and marsh. Purpose: reference for low-poly 3D modelling of three instanced scatter props, under 300 triangles each.

## Modelli

I tre glb sono modellati a mano con `tools/blender/make_props.py` (bpy 5.3 da pip, senza Blender installato), non generati: cedro 88 triangoli, canna 27, roccia 20. Colori a vertice dalla palette; le istanze li moltiplicano con tinte quasi bianche.

## Aggiunta: albero del bosco e ceppo

Albero vivo (tronco diritto, tre masse tonde, `#5F7B47`/`#4F6B3F`, 72 triangoli) e ceppo tagliato (cima chiara `#C9A06A` su corteccia `#5A4A38`, 38 triangoli) da `design/art/stillmere-bibbia-visiva.md` sez. 5, modellati con lo stesso script. Nessuna nuova generazione Higgsfield. Le texture di terreno sono dipinte in modo procedurale da `tools/art/make_terrain_textures.py` (rumore periodico filtrato, pennellate e grana di carta): niente crediti.

## Aggiunta: prop dei POI principali

Casa su palafitte (6 x 8 m, colmo a 6,7 m dal suolo, un palo inclinato e una falda più lunga, finestra gialla `#F0B050`: 102 triangoli), catasta di tronchi (228) e rastrelliera con reti (60), modellati con `tools/blender/make_poi_props.py` dalla bibbia visiva (sez. 2 e 6). Nessuna nuova generazione Higgsfield, 0 crediti. Il contorno sepia (`ink_outline.gdshader`) è sugli alberi grandi (cedri e alberi del bosco).
