# Vasche dell'acqua

Otto vasche grigie affiancate con la stessa acqua del porto sotto otto luci vere. Servono a giudicare e correggere lo shader dell'acqua senza toccare il gioco. Chieste da Valerio il 28/12/2026.

**Come funziona.** Ogni vasca è un mondo a parte: la luce di una non sporca le altre. Il cielo è una foto a 360 gradi scattata sull'acqua (Poly Haven, CC0): illumina la vasca, le fa da sfondo e, ritagliata, è anche il riferimento. Acqua vera e acqua del gioco hanno quindi la stessa luce e la stessa resa dei colori. Lo shader è quello del gioco, letto da `assets/art/shaders/harbour_sea.gdshader`: se cambia lì, cambia qui.

**Dentro ogni vasca:** rampa, gradini, cinque pali, un blocco, un barile che galleggia, due sagome da 1,80 m, due lampioni e quattro piastre bianche sotto 0,5, 1, 1,5 e 2 m d'acqua, per leggere trasparenza e colore.

| Vasca | Cielo | Vasca | Cielo |
|---|---|---|---|
| Mezzogiorno | witsand_private_harbor | Pioggia | gray_pier |
| Mattino | small_harbour_morning | Tramonto | venice_sunset |
| Controluce | simons_town_harbour | Luna | ivy_beach_moonrise |
| Coperto | ouchy_pier | Lanterne | golden_bay |

## Uso

```bash
python3 tools/godot/water_tanks/prepara.py      # una volta: scarica i cieli (48 MB, fuori da git)
godot --path . res://tools/godot/water_tanks/water_tanks.tscn
```

Tasti: 1-8 una vasca, 0 tutte, V cambia vista, spazio ferma il tempo, trascina e rotella muovono la vista.

Riprese e prove di altri valori, senza cambiare lo shader:

```bash
godot --path . res://tools/godot/water_tanks/water_tanks.tscn -- CARTELLA pali,riva 4 25 960 720 Coperto,Luna \
  '{"murk": 0.75, "body_color": [0.10, 0.16, 0.14]}'
python3 tools/godot/water_tanks/riferimento.py CARTELLA    # ritagli di acqua vera dalle stesse foto
```

Viste: `largo`, `radente`, `alto`, `riva`, `pali`, `fila` (da unire con `montage.py`).

## Limiti

- Le foto a 360 gradi fondono più scatti: onde e luccichii veri sono un po' ammorbiditi. Per il movimento valgono i video.
- La vasca Pioggia ha la luce di un giorno grigio e piatto: nella foto non piove.
- Il fondo è grigio neutro, non la sabbia del porto: il colore si ricontrolla nella scena del porto.
- Nelle riprese l'MSAA è spento (E-207). Il costo sul PC non si misura qui.
