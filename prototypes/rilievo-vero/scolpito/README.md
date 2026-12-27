# Muri, tetti e tronchi scolpiti

PROTOTYPE - NOT FOR PRODUCTION. Stato: concluso su Vulkan software; **mancano i millisecondi sulla 1660 Super**.

**Ipotesi.** Cuocere la mappa di altezza nella mesh, con triangoli solo dove servono, dà profondità, silhouette e ombre vere senza costo nuovo nel pixel shader. **Esito: sì.** Il guadagno è fortissimo su gronde, spigoli, tronchi e viste di taglio; più modesto su un muro visto di fronte, dove la normal map già inganna bene. Immagini: `../tavole/scolpito.jpg`.

## Tecnica e matematica
1. **Forma** = carte `(s, t) → 3D` in metri con contorni e fori (`pezzi.py`), oppure isole UV di un GLB/OBJ.
2. **Punto spostato** `S = P + n·A·(h − h₀)`. Dove due carte si toccano l'altezza è la media e la direzione è `m / max(min(m·nᵢ), 0,5)`: ogni faccia tiene il suo piano. Il raccordo dura 4,5 cm. Le due carte usano la stessa tabella di punti, quindi niente crepe.
3. **Spigoli dei muri**: raggio 8 cm con UV continue, la pietra gira l'angolo.
4. **Triangoli** (`triangola.py`): inserzione golosa di Garland e Heckbert in Delaunay vincolata. Errore = `|(S − piano)·n| / √(1+|∇h|²)`: distanza dalla superficie scolpita, non altezza, così un fianco ripido costa poco. Punteggio × (1 + 1,5·curvatura): i vertici cadono su creste e piedi delle pietre.
5. **Livelli** 4/8/16/32 mm annidati: stessi vertici, cambia solo l'indice.
6. **Bordi aperti**: risvolto; la gronda è ritagliata sulla fine vera di tegole, scandole e paglia; i coppi hanno la bocca cava (1,7 cm di spessore, 7 cm di profondità).
7. **Luce** (`carved.gdshader`): normali del vertice della superficie LISCIA, normal map applicata una volta sola, `min(ATTENUATION, V)` con l'orizzonte.
8. **Ombre**: mesh a 16 mm, rientrata di 6 mm, in un nodo `SHADOWS_ONLY` a parte.

## Uso
```
python3 scolpito/scolpisci.py casetta [pezzo...]          # -> cotto/*.bin, tutto in 34 s
python3 scolpito/scolpisci.py pezzo.glb --materiale old_brick --uv-m 1.0
<godot> --path . --headless -s res://scolpito/cuoci.gd    # -> .res e _ombra.res, con i pesi
SCREEN=1280x720 ./esegui.sh res://scolpito/casetta.tscn -- view=4 roof=thatch out=res://uscita/scolpito/x.png
python3 scolpito/prova.py [pezzo...]                      # errore, giunti, pixel per triangolo
```
Argomenti della scena in testa a `casetta.gd` (`flat=1`, `level=`, `clay=1`, `back=magenta`, `wire=1`...).

## Misure
| Pezzo (area scolpita) | triangoli 4 / 8 / 16 / 32 mm | scheda, tutti i livelli | mesh d'ombra | cottura |
|---|---|---|---|---|
| muro 30,6 m² | 46 793 / 29 195 / 14 478 / 3 461 | 1,04 MB | 0,18 MB | 9 s (con compilazione) |
| basamento 15,6 m² | 34 081 / 19 971 / 10 876 / 4 689 | 0,76 MB | 0,13 MB | 2 s |
| tronco 17,6 m² | 56 911 / 22 901 / 8 148 / 2 779 | 1,12 MB | 0,10 MB | 3 s |
| falda di coppi 21,3 m² | 32 426 / 18 921 / 11 384 / 6 500 | 0,75 MB | 0,14 MB | 2 s |
| falda di cedro 20,0 m² | 56 236 / 25 565 / 15 384 / 7 074 | 1,21 MB | 0,20 MB | 2 s |
| falda di paglia 25,2 m² | 88 114 / 40 672 / 17 757 / 9 114 | 1,84 MB | 0,23 MB | 3 s |

- **Scena intera** (coppi, 2 falde, tronco, 3 ciocchi), primitive visibili senza ombre: 98 619 a 4 m, 62 053 a 12 m, 27 883 a 30 m con ottica 65°. Versione piatta: 13 727.
- **Errore vero** (99° percentile): 5 / 7 / 13 / 26 mm sui quattro livelli, compreso circa 2 mm di rumore del metodo. Massimi isolati fino a 45 mm sul livello da 32, nei fianchi ripidi.
- **Pixel per triangolo in QHD** (area media di fronte): con la regola 1 px 1,6-13; con la **regola 2 px, adottata** (`PIXELS = 2`), 4 volte tanto: 22-52 a 4,5 m, 11-22 a 9 m, 6-16 a 18 m. Oltre 36 m tornano sotto 4: là serve la mesh piatta o un HLOD.
- **Cambio di livello** alla densità QHD, regola 2 px: 1,8% / 2,0% / 0,9% dei pixel cambia di oltre 24/255 (a 4,5 / 9 / 18 m); avvicinarsi di 2 cm ne cambia il 5,3%. Nessun salto evidente nelle immagini ferme; in movimento non è stato provato.
- **Crepe**: 0 tratti spaiati sui giunti in tutti i livelli e nei 6 pezzi della tabella; nessun magenta attraverso muri e tetto. Resta una riga sottile fra falda posteriore e tavolato, che è della scena.

## Trappole
- **Altezze capovolte**: in 11 materiali su 14 il bianco di `_h.png` è il FONDO (corretti solo `granite_setts`, `ploughed_furrows`, `straw_grass`). `scolpisci.py` lo capisce confrontando con la normal map. Gli orizzonti in `materiali/` erano sbagliati e risultano rifatti col segno giusto alle 01:28 del 25/12; i file `_h.png` sono ancora capovolti. Qui si usano orizzonti propri, in `cotto/`.
- **Non usare `ArrayMesh.shadow_mesh`** per una mesh più grossa: nei sorgenti 4.7.2 (`render_forward_clustered.cpp`, `PASS_MODE_DEPTH`) serve anche al pre-passaggio di profondità, e il colore si bucherebbe. La ricerca 2, §9, va corretta.
- Il livello si sceglie dalla distanza dal **box** del pezzo e vale per tutto il pezzo: lati oltre 6-8 m vanno divisi.
- Il rilievo non fa sottosquadri. La corteccia ha ombre dipinte nel colore: con ombre vere si sommano.
- Con GLB: trasformazioni dei nodi ignorate, isole UV in metri e non specchiate, bordi vivi fra isole diverse.

## Portarlo nel gioco
1. Correggere il segno delle altezze alla fonte, per tutti.
2. Kit di pezzi ripetuti (muro 4 m, angolo, finestra, falda, colmo), non case uniche: circa 1 MB a pezzo.
3. Riscrivere cottura e materiale secondo gli standard; collisioni semplici sul piano liscio.
4. Misurare sulla 1660 Super in QHD: piatto, scolpito in grigio, scolpito completo, con 10 pezzi in vista. Soglia: 1 ms.
