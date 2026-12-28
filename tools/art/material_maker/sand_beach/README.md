# Spiaggia di prova

Progetto Godot a sé per giudicare le sabbie di `../sand_surfaces.py` prima di metterle nel porto: campioni
affiancati, un tratto di spiaggia con orme asciutte e bagnate e un'onda che le cancella. Non tocca il gioco.

1. `python ../sand_surfaces.py <cartella> --godot <bin> --mm <material-maker>`, poi copia `sabbia_*.png` e `orma_*.png` in `tex/`.
2. Metti in `sky/` i cieli `small_harbour_morning`, `venice_sunset`, `ouchy_pier` (Poly Haven, CC0, `.hdr` 2K).
3. `godot --path . -- stills` (oppure `samples`, `beach`, `video`): immagini in `out/`.

Il mare e il bagnato qui sono semplificati. Nel porto il bagnato è quello di `harbour_shore.gdshaderinc`.
