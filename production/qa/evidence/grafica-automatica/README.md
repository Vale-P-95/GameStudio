# Grafica automatica (24/12/2026)

Menu Grafica, voci nuove "Grafica automatica" e "Ricostruzione immagine". **Spenta di default** finché Valerio non ha visto il confronto.

## Come sceglie
- Gradini (`src/core/settings/auto_graphics.gd`): 3D al 100, 90, 83, 77, 72, 67% con qualità Alta, poi Media e Bassa; sotto il 67% solo per ultimo. In 4K si scende fino al 50% prima di toccare la qualità.
- Il primo gradino è la grafica di oggi, senza nessuna ricostruzione.
- Primo tentativo: scheda separata, al più circa 1080p di 3D (in QHD 77%); integrata, Media; altro, Bassa.
- Poi segue il tempo della scheda video (80° percentile su 1,5 s), solo nelle terre, non nei menu o in pausa. Scende dopo 3 s lenti, risale dopo 6 s con margine; una salita annullata entro un minuto non si ritenta. Il gradino raggiunto si salva.
- Sotto il 100% l'immagine si ricostruisce con FSR 1 (nitida, senza scie); FSR 2.2 e bilineare restano a scelta.

## Misure sul PC (GTX 1660 Super, QHD)
    godot --path . --resolution 2560x1440 res://tools/godot/graphics_compare.tscn -- <cartella>

Da fare: tempi per configurazione, confronto di contorno seppia, erba e foglie in movimento, fotogramma peggiore al cambio di risoluzione.

## Fonti
Documentazione Godot 4.7, "Resolution scaling" e "3D antialiasing": https://github.com/godotengine/godot-docs/tree/4.7/tutorials/3d
