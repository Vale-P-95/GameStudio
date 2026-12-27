# Misura in QHD di acqua viva e meteo vivo (PROTOTIPO)

Sul PC (GTX 1660 Super), senza Blender aperto, dalla cartella del repository:

```
godot --path prototypes/atmosfera-viva --import
godot --path prototypes/atmosfera-viva --rendering-method forward_plus --resolution 2560x1440 res://misura/bench.tscn -- <percorso>\atmosfera.json
```

Lo script si chiude da solo. Accende e spegne ogni prototipo sulla stessa vista, tre giri, e
scrive medie, 95° percentile e fotogramma peggiore. Il costo è `frame_ms` di "on" meno "off".

- Controllare che `image_size` sia 2560x1440 e che `gpu` sia la 1660 Super.
- Nel caso `weather_storm`, `rain_at_camera` deve essere maggiore di zero.
- Il meteo "off" usa un cielo semplice, più leggero di quello dipinto del gioco: la differenza è
  un limite superiore.
- Sono scene di prova, non le terre del gioco: dicono quanto costa la tecnica, non quanto costa
  una vista di Cedar Deep.
