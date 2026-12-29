# Mappa del porto di The Narrows, disegno per la schermata di gioco (29/12/2026)

`gpt_image_2_6`, 16:9, 4K (3840x2160), qualità high, 3,25 crediti (saldo prima 264,42). Job `6ecfe59e-0c10-4efe-b8be-0b618001265b`. Una sola tavola, nessuna correzione. **Entra nel gioco** come `assets/ui/map/harbour_chart.webp`.

- **Allegato:** la pianta ricavata dalla geometria vera del gioco, `python3 tools/mappa_porto/pianta.py guida.png` (x da -62 a 98, z da -72 a 18, nord in alto).
- **Controllo:** `python3 tools/mappa_porto/pianta.py controllo.png assets/ui/map/harbour_chart.webp` mette contorni e luoghi veri sopra il disegno. Muri, tetti, scale, ponte e relitto cadono al loro posto.
- **Ritocco:** il tetto della vedetta era diventato una vasca; coperto con un tetto preso dallo stesso disegno.
- **Differenze lasciate:** ciuffi, sentieri, attrezzi e reti sono decorazione; le case dei pescatori hanno un tetto un po' confuso perché la pianta grigia lo è.
- **Se la pianta cambia:** rifare guida e controllo; se cambia l'inquadratura, aggiornare `rect` in `src/levels/narrows_porto/data/harbour_chart.json`.

## Prompt

```text
Repaint the attached top-down plan as the finished in-game map of a medieval fishing harbour for a realistic fantasy action RPG. The player opens this map to see where they are, choose a destination and pin notes, and the game places markers on it by coordinates, so THE GEOMETRY IS LOCKED: same framing, same scale, strict straight-down orthographic view, north at the top; every outline of coast, terrace, wall, stair, roof, bridge, pier, ship, rock and tree group stays at exactly the same position, size and angle as in the attached plan. Change only the rendering, never the layout. Fill the whole 16:9 picture edge to edge.

Look: a master cartographer's chart hand-painted in gouache and watercolour on aged vellum. Fine umber-brown and warm sepia pen lines (#6b4a2e), never black. Realistic, dignified, rich in small readable detail, not cartoonish. Soft light from the north-west, gentle warm-brown cast shadows to the south-east that make the height of cliffs and terraces readable.

What the shapes are, and how to paint them:
- Blue-green flat areas: the sea. Deep muted teal (#5f8c8f) washes, paler turquoise in the shallows along the shores, fine hand-drawn wave lines following the coast, thin foam around rocks, vellum texture showing through.
- Yellow area at the bottom centre: the sandy beach, pale ochre with stippled sand, tide lines, a few pebbles and shells, one beached rowing boat, a stone slipway with a boat on it.
- Blue-grey rectangles: roofs of buildings seen from above, slate and stone tiles in varied blue-grey, grey-green and brown tones, with ridge line, chimneys, moss; each roof slightly different. The octagon at the left end of the quay is the round stone light tower with its lantern roof and a spiral stair around it.
- Blue faceted circles at top right and top left: not roofs but maritime pine trees, dark olive-green rounded crowns seen from above, with small shadows.
- Beige strips: dry-stone terraces, parapets and stairs with every step drawn; the pale area at centre right is a slate quarry floor with cut blocks, spoil heaps and tool marks; the oblique channel below it is its stone ramp.
- Green strips: vegetable garden beds with rows of cabbages and herbs; around them short grass and beaten earth paths.
- Grey-brown masses: limestone sea cliffs and headlands, drawn with fine hachures, cracks, grass, heather and maquis shrubs on top; no flat empty areas, break the big plateaus with grass tufts, footpaths and outcrops.
- Brown bridge at upper left centre: a rope and plank footbridge. Brown shapes on the left islet: the broken wreck of a wooden merchant ship on a rocky reef, hull in two pieces, fallen mast, ribs, planks. Small brown platforms: raft and wooden pier.
- Small brown items on terraces: fishing nets on drying racks, benches, wool and rope frames.

Palette: vellum #ead9b5, ochre #c9a466, umber #6b4a2e, slate #6f7f88, olive #6e7a45, teal #5f8c8f, small accents of faded madder red on a few awnings. Even value range so that small coloured markers stay readable on top.

Constraints: no text, no letters, no numbers, no labels, no compass rose, no scale bar, no frame, no border, no torn edges, no legend, no icons, no people, no sea monsters, no black ink, no black outlines, no ink blots or splashes, no extra buildings, no extra islands, no perspective tilt, no vignette.
```
