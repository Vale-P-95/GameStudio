# Cielo e meteo del porto: vero e nostro

Il porto nuovo di Narrows in cinque tempi (giorno, tramonto, coperto, pioggia, foschia), una volta sotto un cielo vero e una volta sotto il nostro, dagli stessi punti. Serve a giudicare e correggere cielo e meteo senza toccare il gioco. Chiesto da Valerio il 28/12/2026.

**Come funziona.** Il cielo vero è una foto a 360 gradi di Poly Haven (CC0): fa da sfondo e illumina il porto, con un sole della stessa forza di quello fotografato, girato dalla parte del nostro. Il nostro è il gioco di oggi a quell'ora, con i suoi strumenti (`Showers`, `RainWeather`, nebbia). Esposizione e resa dei colori sono quelle del porto in entrambi. Le misure del sole sono quelle delle [vasche dell'acqua](../water_tanks/README.md).

**Limiti.** La foto porta solo cielo e luce: nel lato vero non piove e la pietra resta asciutta. Per pioggia e bagnato valgono i video in `ricerche/riferimenti-reali/cielo-mare/cielo-e-meteo/`, nei file del progetto. La foschia vera è calcolata: 90 m di visibilità, con il colore dell'aria della foto. La luminosità della foto (`chiaro` in `cieli.json`) è scelta a occhio: si confrontano colori, contrasto e ombre, non la luminosità assoluta.

## Uso

```bash
python3 tools/godot/harbour_sky/prepara.py      # una volta: scarica i cieli (circa 25 MB, fuori da git)
godot --path . res://tools/godot/harbour_sky/harbour_sky.tscn
```

Tasti: 1-5 il tempo, V vero o nostro, C cambia luogo, spazio ferma il tempo.

Immagini affiancate, e prove di altri valori dal nostro lato senza cambiare il gioco:

```bash
godot --path . res://tools/godot/harbour_sky/harbour_sky.tscn -- CARTELLA mare,cielo 0 1 960 540
python3 tools/godot/harbour_sky/confronto.py CARTELLA mare,cielo confronto.jpg
godot --path . res://tools/godot/harbour_sky/harbour_sky.tscn -- CARTELLA mare 0 1 960 540 Foschia nostro \
  '{"environment": {"fog_sky_affect": 1.0}}'
```

Le sagome restano le stesse e si leggono con ogni tempo? Le modifiche `{"sagome": true}` salvano anche la forma senza luce; il riquadro (parti dell'immagine da 0 a 1) sono gli archi della loggia:

```bash
godot --path . res://tools/godot/harbour_sky/harbour_sky.tscn -- CARTELLA pietra 0 1 960 540 Pioggia,Coperto nostro '{"sagome": true}'
python3 tools/godot/harbour_sky/sagome.py CARTELLA/pietra 0.18,0.14,0.5,0.35
```

`proposte.json` tiene i valori di tramonto e giorno in attesa del sì di Valerio: ogni voce è il testo da passare come modifiche. Il luogo `wren` mette Wren in posa ferma sulla banchina, `stanza` è la casa dei pescatori, `sole` guarda il tramonto sul mare.

## Misura sul PC

Un comando solo, con Wren e le armi in scena. Costo di ogni tempo e delle sue parti, con memoria video:

```bash
godot --path . --rendering-method forward_plus \
  res://tools/godot/harbour_sky/harbour_sky_bench.tscn -- CARTELLA --size=2560x1440
```

Da sola mette la scala 3D al 100%, spegne la grafica automatica e v-sync, e toglie la schermata del primo avvio. Se l'immagine non misura quanto chiesto si ferma con codice 1; se finisce bene esce con 0. Scrive `harbour_sky_bench.json` (con scheda, driver e misura dell'immagine) e un'immagine per vista e per tempo. Non servono le foto dei cieli. Con `--prova` in fondo controlla solo che ogni passo giri: i numeri non valgono.
