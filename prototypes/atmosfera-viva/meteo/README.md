# Meteo vivo (PROTOTIPO, non per la produzione)

**Stato:** concluso come prova visiva (24/12/2026); resta aperta la misura del costo sulla GPU.
I risultati sono in "Cosa è stato verificato" e "Limiti".

## Ipotesi

Una sola mappa del tempo in coordinate del mondo, simulata sulla GPU, basta a rendere coerenti
nuvole, ombre, cortine di pioggia, pioggia attorno al giocatore, suolo bagnato e pozzanghere,
arcobaleno e fulmini, restando nello stile dipinto.

Esito: l'ipotesi regge sul piano visivo e della coerenza. Il costo sulla GPU di destinazione
(GTX 1660 Super) **non è misurato** e probabilmente supera gli 0,8 ms richiesti.

## Come si esegue

Dalla cartella `prototypes/atmosfera-viva/` (Godot 4.7.2, Forward+):

```
godot --path . res://meteo/demo.tscn                 # demo interattiva
godot --path . res://meteo/demo.tscn -- --shots      # salva le immagini
godot --path . res://meteo/demo.tscn -- --video      # 192 fotogrammi in /tmp/meteo_frames
godot --path . -s res://meteo/check.gd               # controlli automatici
ffmpeg -framerate 24 -i /tmp/meteo_frames/f%03d.png -c:v libx264 -pix_fmt yuv420p timelapse_8s.mp4
```

Senza schermo: anteporre `xvfb-run -a` e aggiungere `--rendering-method forward_plus`.
Immagini e video vanno in `/mnt/project-files/atmosfera-viva/meteo/`.

Tasti: T accelera il tempo (x20), F forza un temporale, C cielo sereno, R meteo libero,
L fulmine, frecce per girarsi.

## Come funziona

| File | Ruolo |
|---|---|
| `weather_sim.glsl` | Mappa 256x256 su 4096 m (16 m per texel). Cielo: umidità, acqua di nube, pioggia, carica. Suolo: bagnato, pozzanghere. Il vento trasporta l'aria; le nubi nascono dove l'aria sale, crescono, piovono, si esauriscono. |
| `weather_cloud_bake.glsl` | Scolpisce le nubi in una texture 1024x1024 (4 m per texel): spessore, pioggia, carica. Tutti gli shader leggono questa. |
| `weather_common.gdshaderinc` | Funzioni condivise: stessa nube per cielo, ombre, riflessi e pioggia. |
| `living_sky.gdshader` | Cielo dipinto (adattato da `storybook_sky`): cumuli a tre toni, ognuno sopra il proprio punto del terreno. A mezza risoluzione. |
| `weather_composite.gdshader` | Un passaggio a schermo intero: ombre, bagnato, pozzanghere con riflesso e cerchi, cortine di pioggia lontane, arcobaleno. |
| `rain_streaks.gdshader` | Ogni goccia legge la mappa nel punto in cui si trova: il bordo dell'acquazzone si attraversa. |
| `weather_field.gd` | Nodo `WeatherField`: compute, copia per la CPU, regia, fulmini. |

L'arcobaleno non è un effetto acceso a mano: compare a 42 gradi dal punto opposto al sole solo
dove il raggio di vista attraversa pioggia illuminata dal sole.

### Regia (per le scene di storia)

```gdscript
field.force_storm(Vector2(x, z), raggio_m, secondi)   # il temporale viaggia col vento
field.force_clear(Vector2(x, z), raggio_m, secondi)   # resta fermo sul punto
field.clear_sky(secondi)
field.release()
field.strike(Vector2(x, z))
field.rain_at(pos); field.cloud_at(pos); field.wetness_at(pos); field.puddle_at(pos)
```

Massimo 4 interventi contemporanei. Segnale: `lightning_struck(point)`.

## Cosa è stato verificato

Con llvmpipe (rendering via CPU, senza GPU), Godot 4.7.2:

- `check.gd`, 7 controlli superati: il temporale forzato piove, bagna il suolo e accumula carica;
  il sereno forzato ferma la pioggia e toglie le nubi; il suolo resta bagnato e poi asciuga.
- Meteo libero (senza regia), 10 minuti di tempo simulato: 41-45% della mappa nuvoloso, 9-13%
  sotto la pioggia.
- Sequenza avvicinamento, sotto la pioggia, dopo la pioggia con arcobaleno e pozzanghere, più
  time-lapse di 8 s. **Il temporale di questa sequenza è forzato dalla regia**, non nato da solo.
- `gdlint` e `gdformat --check` puliti. La demo interattiva si avvia senza errori di script
  (i tasti non sono stati provati, non c'è tastiera).

### Dimensioni e tempi

- Simulazione: 32x32 gruppi. Scultura nubi: 128x128 gruppi. Entrambe 4 volte al secondo.
- Memoria video: circa 8 MB (mappe di stato 3 MB, nubi 4 MB, rumori circa 1,3 MB).
- Cielo: fino a 48 passi più 4 dimezzamenti per pixel, a mezza risoluzione, solo dove c'è cielo.
- Passaggio a schermo: 16 passi per le cortine, saltati se non piove in nessun punto.
- Copia per la CPU: due letture asincrone da 512 KB a ogni aggiornamento.

Tempi **llvmpipe, solo relativi, non trasferibili alla 1660 Super** (1280x720, rumore fra le
prove di circa il 10%):

| Voce | ms |
|---|---|
| Fotogramma completo | 264-280 |
| Senza passaggio a schermo | 178 |
| Senza passaggio a schermo e con cielo piatto | 140 |
| Simulazione (per aggiornamento) | 2,1 |
| Scultura nubi (per aggiornamento) | 19,6 |

Il meteo pesa quasi quanto il resto della scena di prova, che però è molto semplice. Il passaggio
a schermo è la voce più cara. Da misurare sulla GPU vera prima di qualsiasi decisione.

## Limiti

- La mappa si ripete ogni 4 km: nel gioco servirebbe una finestra che segue la camera.
- I cumuli da vicino all'orizzonte hanno ancora bordi a gradini e forme a colonna; sono meno
  "disegnati" di quelli di `storybook_sky`, che ha sagome composte a mano. Manca lo strato di
  veli alti.
- Cortine di pioggia con trama a puntini o a righe, visibile ingrandendo.
- Un solo strato di nubi; la camera non può salirci dentro o sopra.
- Bagnato e pozzanghere agiscono su tutto ciò che è piatto (anche tetti), con normali ricavate
  dalla profondità. Acqua e superfici trasparenti non ricevono ombre né bagnato.
- La pioggia cade anche sotto tetti e portici.
- L'arcobaleno si ferma alla base delle nubi.
- Non provati: notte, alba, altri colori di luce, più camere, salvataggio dello stato,
  Compatibility (non supportata: niente compute).
- Nessun audio; nessun rispetto dell'opzione "riduci i lampi".
- Il dato per la CPU arriva con uno o due fotogrammi di ritardo.
- `texture_get_data_async` non è nella documentazione di riferimento del repo
  (`docs/engine-reference/godot/`): funziona eseguendolo su 4.7.2.

## Per portarlo nel gioco

1. Misurare sulla 1660 Super con il profiler; fissare il costo per voce.
2. Ridurre il costo: cortine e arcobaleno in un `CompositorEffect` a mezza risoluzione; meno
   passi nel cielo con un salto grossolano dello spazio vuoto; scultura nubi spalmata su più
   fotogrammi.
3. Finestra di mappa che segue il giocatore, con clima per regione letto dai preset.
4. Sostituire insieme `RainWeather`, `CloudShadows`, `storybook_wet` e la parte casuale di
   `Showers`, che diventerebbe regia sopra `WeatherField` (stesso giorno, stesso tempo).
5. Far passare a `DayNightCycle` i colori dell'ora a cielo e passaggio a schermo, il sole a
   `set_sun`, e usare `wind_field` come unico vento.
6. Collegare audio, tuoni, accessibilità, interni, salvataggi.
7. Decisione artistica sui cumuli: mappa per posizione e copertura, più le sagome composte a mano
   di `storybook_sky` per le nubi di scena.
