# Acqua viva (PROTOTIPO, non per la produzione)

**Stato:** prova visiva conclusa (24/12/2026); il costo sulla GPU di destinazione non è misurato.

## Ipotesi

Una simulazione delle onde sulla scheda grafica può dare acqua che reagisce davvero (scie,
pioggia, rimbalzi su rocce e rive, schiuma che resta) senza perdere lo stile dipinto. Oggi il
gioco ha tre onde calcolate con una formula e al massimo 12 cerchi disegnati.

## Come si esegue

Dalla cartella `prototypes/atmosfera-viva/` (Godot 4.7.2, Forward+):

```
godot --path . res://acqua/demo.tscn                                    # demo interattiva
godot --path . --fixed-fps 30 res://acqua/demo.tscn -- --shoot          # immagini e fotogrammi
godot --path . --fixed-fps 60 res://acqua/verify.tscn                   # controlli automatici
ffmpeg -framerate 30 -i /tmp/living_water_frames/f%04d.png -c:v libx264 -pix_fmt yuv420p living_water_6s.mp4
```

Senza schermo: anteporre `xvfb-run -a` e aggiungere `--rendering-method forward_plus`.
Immagini e video vanno in `/mnt/project-files/atmosfera-viva/acqua/`.

## Come funziona

Il nodo `LivingWater` (`living_water.gd`) tiene una finestra di 512x512 punti (7 cm l'uno, circa
36 m) che segue il giocatore, quindi il lago può essere grande a piacere. A 60 passi al secondo:

| Shader | Cosa fa |
|---|---|
| `lw_sim.glsl` | Onde; riva e ostacoli dalla mappa del fondo; rallentamento in acqua bassa; schiuma che nasce dall'agitazione, viene trasportata e svanisce. |
| `lw_stamp.glsl` | Corpi in movimento, barche, gocce e spruzzi. |
| `lw_derive.glsl` | Pendenze e curvatura per il disegno (le caustiche sul fondo vengono da qui). |
| `lw_probe.glsl` | Altezza dell'acqua in 32 punti per far galleggiare gli oggetti, letta senza fermare il gioco. |

Il risultato arriva ai materiali con `Texture2DRD`, senza passare dalla CPU.

## Cosa è stato verificato

Con llvmpipe (disegno fatto dal processore), Godot 4.7.2, `verify.tscn`, 5 controlli superati:
l'onda rimbalza sul muro; l'asciutto resta piatto; solo un corpo in movimento fa onde; la finestra
che scorre non sposta le onde; la schiuma resta e poi svanisce.

## Limiti

- Costo sulla GTX 1660 Super **non misurato**. Stima, non misura: 0,3-0,6 ms di calcolo. I tempi
  di llvmpipe non si possono trasferire.
- Un solo livello d'acqua per nodo: niente cascate né fiumi in pendenza.
- La mappa del fondo si fornisce a mano (nella demo è calcolata dal terreno di prova).
- Le onde più corte di circa 15 cm non si vedono.
- Lo stagno di prova è a forme semplici: la resa va giudicata sull'acqua, non sugli oggetti.

## Per portarlo nel gioco

1. Ricavare la mappa del fondo da ogni terra (cottura in Blender o dal terreno).
2. Aggiungere onde, schiuma e caustiche a una copia di `storybook_water` e confrontare in gioco.
3. Registrare Wren, creature e barche come corpi; sostituire `WaterRippleField` e `Buoyancy`.
4. Misurare sulla 1660 Super, soprattutto a Cedar Deep (viste sull'acqua già lente).
