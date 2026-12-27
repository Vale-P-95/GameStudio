# Suoli dalle tavole

Ogni cartella contiene i suoli di una terra, cuciti dai campioni dipinti della sua tavola `<terra>-1-rocce-terreni`
(o presi dalla libreria `library3d`). Prendono il posto dei vecchi strati di `../terrain/`, non si aggiungono.

- **File:** `<strato>_albedo_height.webp` (colore, altezza nell'alfa) e `<strato>_normal_rough.webp`, 2048 x 2048,
  compressi in BC7. `ground.json` dice quanti metri copre ogni strato.
- **Per rifarli:** `python3 tools/art/ground_from_plate.py <tavola> tools/art/ground_plates/<terra>.json <questa cartella>/<terra> [strati]`.
- **Nel gioco:** `ground_plate = "<terra>"` nel mondo della terra; `GroundPlates` (`src/levels/ground_plates.gd`) mette
  scala e tinta. Gli strati e il loro ordine sono in `_terrain_layers()`.
- **Regole:** al massimo sei strati a 2048 per terra (circa 64 MB di memoria video), tutti della stessa misura.
