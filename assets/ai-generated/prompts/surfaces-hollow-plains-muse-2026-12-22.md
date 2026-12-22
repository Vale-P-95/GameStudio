# Materiali del villaggio di Hollow Plains, ondata 1 (22 dicembre 2026)

Otto materiali da `muse_image_2_0` (2k, 1:1; 10 generazioni con i due rifacimenti, 2,5 crediti) con il concept `assets/art/concept/environments/hollow-plains-emptied-village-concept.jpg` (media d63ec68d) come riferimento. Struttura secondo `design/art/guida-prompt-higgsfield.md`.

Sorgenti: `assets/art/environments/materials/painted/surface_hp_<nome>_muse.png`; rifinitura `tools/art/material_maker/surface_materials.py`; texture finite (albedo e normali) in `assets/art/environments/materials/surfaces/`.
I blocchi sotto riportano la parte comune del prompt e la parte specifica di ogni materiale.


## hp_plaster: intonaco a calce (secondo tentativo; il primo, job 38498326-e1d9-4a52-8c50-e2e70191cce9, scartato: macchie tonde che si ripetevano)

- Job: `f6518be2-eab6-4b94-a82c-9b48f1762fd0`

```text
Seamless tileable hand-painted surface material texture for village houses of a stylized 3D fantasy action RPG, one single square image, flat orthographic front view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo. Must match the attached concept (Hollow Plains emptied village) in palette and brushwork. Covering exactly a 2 by 2 metre patch. Material: old lime-washed earthen plaster house wall, mostly continuous and calm. Subject: hand-trowelled plaster with broad soft trowel strokes and gentle lumpy unevenness, many fine hairline cracks forming an irregular web, soft mottled tonal clouds of faded ochre and dusty rose, faint rain streaks, tiny grain of chopped straw. Absolutely NO round holes, NO dots, NO separate spots or chips, no repeated marks. Colours: #D9C39A, #EAD9B4, #B8955F, #8A7E88. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

## hp_fieldstone: pietra di campo a corsi (secondo tentativo, riferimento: campione di pietra ritagliato dal concept, media a45105ef; il primo, job 1370e5d6-ace7-42ed-a280-02ddfceccbe2, scartato: sassi troppo piccoli)

- Job: `5def0725-e985-4926-a74c-7d82fb619528`

```text
Seamless tileable hand-painted surface material texture for village houses of a stylized 3D fantasy action RPG, one single square image, flat orthographic front view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo. Must match the attached concept (Hollow Plains emptied village) in palette and brushwork. Covering exactly a 2 by 2 metre patch. Reproduce exactly the stone style of the attached swatch: dry-laid fieldstone of large flat-bedded stones, 30 to 60 cm wide and 15 to 30 cm tall, about eight irregular courses, small wedge stones, deep warm dark brown joints, two or three broad brush planes per stone, light top edge, warmer shadow below, soft sepia contour. Colours: #C2A57E, #DCC49C, #9A8670, joints #5A4636. No grass, no moss. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

## hp_planks: assi schiarite dal sole

- Job: `941ddce5-0abf-4514-9835-71be536c450c`

```text
Seamless tileable hand-painted surface material texture for village houses of a stylized 3D fantasy action RPG, one single square image, flat orthographic front view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo. Must match the attached concept (Hollow Plains emptied village) in palette and brushwork. Covering exactly a 2 by 2 metre patch. Material: sun-bleached weathered boards of shutters, fences, carts and sheds. Vertical planks 15 to 25 cm wide with uneven edges, deep grain, knots, split ends, square iron nails, dry dust in gaps. Colours: #9A7C5A, #BCA382, #6E5238, #46342A, #4D4A44. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

## hp_timber: travi squadrate a mano

- Job: `d0528f66-fe57-4b24-ab81-622cdc1895c7`

```text
Seamless tileable hand-painted surface material texture for village houses of a stylized 3D fantasy action RPG, one single square image, flat orthographic front view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo. Must match the attached concept (Hollow Plains emptied village) in palette and brushwork. Covering exactly a 1 by 1 metre patch. Material: hand-hewn structural timber, rough-squared dark wood with horizontal grain, adze facets, deep checks, wooden pegs, no plank gaps. Colours: #7A5636, #A07A4E, #54381F, #33231A, #8E6A44. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

## hp_turfroof: tetto in zolle

- Job: `918e175c-88c3-47ae-8b0f-3ed75fed6f44`

```text
Seamless tileable hand-painted surface material texture for village houses of a stylized 3D fantasy action RPG, one single square image, flat orthographic front view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo. Must match the attached concept (Hollow Plains emptied village) in palette and brushwork. Seen straight on, covering exactly a 2 by 2 metre patch of roof. Material: living turf sod roof with dense short meadow grass and dry tufts hanging downward along the slope, straw-coloured patches, small clumps of dark earth, a few tiny flowers. Colours: #8E8C3E, #B5A84E, #C9A24E, #4A3420, #E6D9B8. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

## hp_thatch: paglia secca

- Job: `44720fd2-8769-4e88-800d-52713e38a98f`

```text
Seamless tileable hand-painted surface material texture for village houses of a stylized 3D fantasy action RPG, one single square image, flat orthographic front view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo. Must match the attached concept (Hollow Plains emptied village) in palette and brushwork. Covering exactly a 1 by 1 metre patch. Material: dry golden straw thatch, thick bundled stems running vertically in overlapping layered rows, frayed lower edges, broken stems and seed heads. Colours: #C9A24E, #E0C070, #8A6A30, #54401F. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

## hp_door: porta di assi con fasce di ferro

- Job: `6712c28b-ff40-477d-83f0-889d4a21d8ad`

```text
Seamless tileable hand-painted surface material texture for village houses of a stylized 3D fantasy action RPG, one single square image, flat orthographic front view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo. Must match the attached concept (Hollow Plains emptied village) in palette and brushwork. Covering exactly a 1 by 1 metre patch. Material: heavy plank door with iron fittings: vertical boards 20 cm wide, two horizontal dark iron strap bands with round rivet heads at one third and two thirds of the height, scratches, worn patches, nail heads, no door handle. Colours: #7E5A38, #A88458, #3A281A, #4D4A44, #8A5030. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

## hp_trim: trim sheet di casa

- Job: `b659b6b0-58c2-4fdb-9a5d-25561d1f9f2c`

```text
Hand-painted architectural trim sheet texture for village houses, one single square image, flat orthographic front view, flat even lighting, must match the attached concept in palette and brushwork. Architectural trim sheet divided into exactly six full-width horizontal bands stacked with no gaps and no labels, each continuing seamlessly left to right: turf roof edge with soil layer and hanging grass; hand-hewn beam with wooden pegs; row of squared warm sandstone corner stones; carved plank door lintel with iron rivets; bundled straw roof ridge tied with cord; stone window sill. Colours: wood #7A5636, stone #C2AC8A, turf #8E8C3E, soil #4A3420, straw #C9A24E, iron #4D4A44. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

# Ondate 2 e 3: cortili, campi, oggetti, sala in pietra e casa-torre

Nove materiali da `muse_image_2_0` (2k, 1:1; 2,25 crediti). Il campo arato è uno strato del terreno: sorgente `painted/terrain_furrows_muse.png`, finito in `assets/art/environments/terrain/terrain_furrows_*` (`painted_terrain.py`).

## furrows (terreno)

- Job: `045b2c80-5551-4790-8ac5-b220ca4a3815`

```text
Seamless tileable hand-painted material texture for a stylized 3D fantasy action RPG, one single square image, flat orthographic view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo, no focal point. Must match the attached reference in palette and brushwork. Seen from straight above, 4 by 4 metres. Abandoned plowed field with six straight parallel furrows running exactly vertically, rounded earth ridges with crumbly clods, darker furrow bottoms, dry straw stubble, pale pebbles, some weeds. Colours #8A5A38, #B5683A, #5C3C2A, #D8B35A, #8E8C3E. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

## hp_ruts

- Job: `6f123b16-559c-4740-b114-116b4b5cc7fa`

```text
Seamless tileable hand-painted material texture for a stylized 3D fantasy action RPG, one single square image, flat orthographic view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo, no focal point. Must match the attached reference in palette and brushwork. Seen from straight above, 4 by 4 metres. Dusty packed earth road with two deep wheel ruts running vertically near the left and right thirds, a dry tuft strip between them, fine cracks, pebbles, faint hoof and foot prints. Colours #C08A5A, #B5683A, #7A4A34, #D8B35A, #B8A890. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

## hp_flagstones

- Job: `be8f7bdc-c815-4555-ba48-072830f70b22`

```text
Seamless tileable hand-painted material texture for a stylized 3D fantasy action RPG, one single square image, flat orthographic view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo, no focal point. Must match the attached reference in palette and brushwork. Seen from straight above, 3 by 3 metres. Irregular flat flagstones 40 to 70 cm wide with worn rounded edges, loosely set in dry packed earth with wide gaps, dry grass and pebbles in the gaps, hairline cracks, soft sepia contour. Colours #B8A890, #D6C7A8, #8A7A68, #A8683C, #D8B35A. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

## hp_terracotta

- Job: `a6bc8ecf-f2b3-4b0b-b2b7-7547938d6d2a`

```text
Seamless tileable hand-painted material texture for a stylized 3D fantasy action RPG, one single square image, flat orthographic view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo, no focal point. Must match the attached reference in palette and brushwork. 1 by 1 metre. Fired unglazed terracotta surface with horizontal wheel rings, mottled firing tones, small pits, pale lime bloom, fine scratches, no pot shape. Colours #B5683A, #CE8A58, #8A4A2C, #D9C39A. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

## hp_wicker

- Job: `2265f1a8-9dcc-45c0-b843-e441421c6047`

```text
Seamless tileable hand-painted material texture for a stylized 3D fantasy action RPG, one single square image, flat orthographic view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo, no focal point. Must match the attached reference in palette and brushwork. 0.5 by 0.5 metres. Tight hand-woven willow wicker, horizontal weavers over and under vertical stakes, slight irregularity, a few split fibres. Colours #B08A50, #D4AE6E, #7A5A32, #44301C. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

## hp_linen

- Job: `40f25eb4-d530-427d-a9d0-2f8c07b03712`

```text
Seamless tileable hand-painted material texture for a stylized 3D fantasy action RPG, one single square image, flat orthographic view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo, no focal point. Must match the attached reference in palette and brushwork. 1 by 1 metre. Coarse hand-woven undyed linen, perfectly flat, visible warp and weft, slubs, a few mended stitches, faint stains, sun-faded. Colours #D9CDB0, #EBE0C6, #B0A288, #A89070. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

## hp_ashlar

- Job: `a77e4f08-944a-4f7a-ab84-38a8ae134c53`

```text
Seamless tileable hand-painted material texture for a stylized 3D fantasy action RPG, one single square image, flat orthographic view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo, no focal point. Must match the attached reference in palette and brushwork. 3 by 3 metres, riferimento: campione di pietra (media a45105ef). Dressed masonry: squared ashlar blocks 50 to 80 cm long and 30 cm tall in staggered courses, chipped corners, thin lime mortar, a few cracked blocks, faint age staining, soft sepia contour. Colours #C2A57E, #DCC49C, #9A8670, #CDBB96, #5A4636. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

## hp_paving

- Job: `8fc33c75-e81a-466c-b09f-1875104836c4`

```text
Seamless tileable hand-painted material texture for a stylized 3D fantasy action RPG, one single square image, flat orthographic view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo, no focal point. Must match the attached reference in palette and brushwork. Seen from straight above, 3 by 3 metres. Tightly fitted large irregular polygonal flagstones 50 to 90 cm wide, narrow joints, worn centres, chipped edges, earth and tiny grass in some joints, soft sepia contour. Colours #B8A890, #D6C7A8, #8A7A68, #8A5A38, #D8B35A. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```

## hp_shingles

- Job: `dea227e4-01d3-4510-a465-a4d4934edd96`

```text
Seamless tileable hand-painted material texture for a stylized 3D fantasy action RPG, one single square image, flat orthographic view, the material fills the whole square edge to edge, flat even overcast lighting so colours read as pure albedo, no focal point. Must match the attached reference in palette and brushwork. 2 by 2 metres. Hand-split weathered wooden shingles in eight overlapping horizontal rows, 15 to 25 cm wide, irregular rounded lower edges, a few split or missing, patches of moss. Colours #8A7356, #A99478, #5A4632, #8E8C3E, #33261A. Painterly storybook look. No text, no logos, no frame, no perspective, no cast shadows, edges continue seamlessly.
```
