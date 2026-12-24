# Superfici di città (Scrivenhold ed Eight Vales)

Stesse regole di [README.md](README.md): `surface_<nome>_albedo.png` e `surface_<nome>_normal.png`
(+Y), varianti solo albedo in `.jpg` con la stessa normale. "Misura" è quanti metri copre un tile.
Ripetibili senza giunture per costruzione (rumore e disposizione periodici), verificate affiancate 2x2.

| Nome | Misura | px | Varianti | Rugosità | Metallico | Per | Concept |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `marble` | 2 m | 4096 | | 0,45 | 0 | fontane, colonne, balaustre, soglie, scalinate del palazzo | 07, 08 |
| `glazed_tiles` (verde rame) | 2 m | 4096 | `blu` | 0,35 | 0 | tetti smaltati: torre ottagonale di Eight Vales, tetti blu di Scrivenhold | 06, 07, 08 |
| `brick` | 2 m | 4096 | | 1,0 | 0 | muri, comignoli, forni, archi | 06, 08 |
| `cobblestone` (giorno) | 3 m | 4096 | `notte` (bagnato) | 1,0 (notte: circa 0,5) | 0 | piazze, vicoli, viale di notte | 07, 08 |
| `gilded` | 1 m | 2048 | | 0,45 | 1 | quadranti d'orologio, pinnacoli, insegne, fregi, borchie | 07, 08 |

Le tegole hanno la punta tonda verso il basso: tieni la V delle UV lungo la pendenza del tetto.
Per i tetti a lastre scure esiste già `hp_slate`, per i muri a conci `stone_city`.
La rugosità e il metallico non sono in texture: impostali nel materiale.

## Rigenerare

```bash
python3 tools/art/material_maker/urban_materials.py <cartella_di_lavoro> [nomi]
python3 tools/art/material_maker/urban_materials.py --sheet <tavola.jpg>
```

Niente crediti immagine: la pittura è fatta dallo script, normale ed esportazione da Material Maker
(`MATERIAL_MAKER` e `GODOT` per i percorsi).
