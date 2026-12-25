<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# Lontananza in cartolina

Stato: concluso nel cloud (24/12/2026). Da misurare in millisecondi su GPU vera.

## Problema (ipotesi)
Nelle vedute la maggior parte di oggetti e triangoli sta lontano e cambia pochissimo da un
fotogramma all'altro. Ipotesi: disegnandola di rado in una cache e ricomponendola, il
fotogramma costa molto meno e a occhio resta uguale.

## Come funziona
1. La camera principale ha il piano lontano a R (150 m nella prova).
2. Una seconda camera disegna un settore per volta (8 settori da 51 x 70 gradi, sovrapposti).
   Un `CompositorEffect` copia colore HDR lineare e distanza in due array (RGBA16F + R16F).
3. Un quadro a tutto schermo, nella passata trasparente, ricostruisce il raggio di ogni
   pixel, cerca nella cache il punto corrispondente (iterazione a punto fisso, due partenze)
   e legge il colore con Catmull-Rom. La parallasse è corretta con la distanza.
4. Cucitura: dissolvenza nella fascia R-15 m .. R, solo dove cache e scena vedono la stessa
   superficie.
5. Nebbia applicata solo nella cache, tonemapping solo dalla camera principale.
6. Un settore si ridisegna quando la parallasse accumulata supera `soglia_pixel` (6 px a R;
   quattro volte tanto alle spalle) o dopo `eta_massima` fotogrammi. Da fermi o ruotando
   non si ridisegna nulla.

Il cielo non entra nella cartolina: lo disegna la camera principale.

## Fonti
Tecniche note, scritte qui da zero: skybox 3D e impostori di ambiente, asynchronous
reprojection / timewarp posizionale (VR), ricerca iterativa su mappa di profondità
(image-based warping). Citate dalle conoscenze generali, non ricontrollate in rete.

## Come si rifà la prova
    . /opt/lavapipe/use-lavapipe.sh      # solo nel cloud
    godot --headless --path <cartella> --import
    xvfb-run -a godot --audio-driver Dummy --path <cartella> --rendering-method forward_plus \
      --resolution 960x540 -- --uscita=/tmp/out --passi=40
    python3 -I <cartella>/tools/tavola.py /tmp/out <cartella>/confronto.jpg

Parametri: `raggio`, `fascia`, `settori`, `margine_gradi`, `apertura_verticale`,
`sovracampionamento`, `iterazioni`, `soglia_pixel`, `pigrizia_alle_spalle`, `eta_massima`.

## Misure (960x540, lavapipe; 11.400 MeshInstance3D + 15.828 istanze MultiMesh)

Camera principale, scena ferma (tre pose), senza ombre:

| | nativo | cartolina |
|---|---|---|
| draw call | 382-524 | 99-109 |
| primitive | 0,80-1,15 M | 0,10-0,11 M |

Le ombre (circa 108 draw e 0,14 M primitive) restano uguali.

Un settore ridisegnato: 89-290 draw, 0,13-0,59 M primitive (media circa 200 e 0,37 M), più
22-60 draw di ombre, e 447 mila pixel di cache (86% dello schermo).

In moto, media su 40 fotogrammi, costo ammortizzato compreso (senza ombre):

| | ridisegni | draw | primitive | tempo cloud / nativo |
|---|---|---|---|---|
| fermo | 0/40 | circa 104 | circa 0,10 M | 0,40 |
| cammino 6 m/s | 3/40 | 124 contro 520 | 0,15 M contro 1,14 M | 0,48 |
| volo 30 m/s | 25/40 | 259 contro 515 | 0,41 M contro 1,12 M | 0,75 |
| fotogramma con ridisegno | - | - | - | 0,93 |

I tempi sono rapporti su CPU condivisa: non valgono per la GTX 1660.

Immagine (differenze medie su 255):

| | valore |
|---|---|
| cartolina - nativo, tutto lo schermo | 0,53-0,60 |
| cartolina - nativo, sola zona lontana (19,7% dei pixel) | 2,8 (p99 29, sui bordi) |
| zona lontana: nativo - riferimento 2x / cartolina - riferimento 2x | 2,36 / 2,40 |
| nitidezza zona lontana (gradiente): nativo / cartolina / riferimento 2x | 12,96 / 12,64 / 11,13 |
| sovracampionamento 1,0 / 1,5 / 2,0: nitidezza | 11,62 / 12,64 / 13,17 |
| cambio fra fotogrammi, cammino: cartolina / nativo | 5,10 / 5,15 |
| cache ferma da 2 / 8 / 25 m | 0,59 / 0,74 / 1,18 |

Lettura onesta: a occhio è uguale nelle pose ferme e nei fotogrammi in moto controllati.
La cartolina è un filo più morbida del nativo (-2,5%) e dista dal riferimento quanto il
nativo. I pali sottili lontani possono apparire un poco più tenui. Con cache vecchia di
25 m compaiono buchi chiari nelle disocclusioni (in fondo alla tavola): con la soglia
normale non ci si arriva. Il movimento è stato giudicato su fotogrammi, non su video.

Letture per pixel: vicino 1 (profondità, poi scarta); lontano da fermo 7 (1 profondità,
1 distanza, 5 colore); lontano in moto fino a 12.

Memoria video: +59 MB a 960x540 (35,8 di cache, il resto buffer della vista). Stima in QHD,
non misurata: circa 400 MB a 1,5 (254 di cache), circa 180 MB a 1,0.

## Quando conviene
- Sì: vedute con molti oggetti, scena limitata da draw call o geometria, camera ferma,
  in rotazione o a passo d'uomo.
- Poco: volo veloce. No: scena limitata dai pixel, interni, valli chiuse.
- Il fotogramma con ridisegno costa quasi quanto il nativo: migliora la media, non il
  fotogramma peggiore. Possibile rimedio (non fatto): mezzo settore per volta.

## Limiti
- **Dall'alto si rompe** (trovato dalla revisione): i settori coprono circa 35° sopra e sotto
  l'orizzonte e la camera si ferma a R. Con la camera alzata di 60 m compare una striscia vuota,
  a 140 m sparisce metà bassa della veduta. Vale solo da terra, fermi o a passo.
- Il confronto favorisce la cartolina: la scena nativa ha 11.400 oggetti separati senza livelli di
  dettaglio. In un gioco già ottimizzato il risparmio sarà più piccolo.
- Ciò che si muove lontano (vento, animali, porte) va a scatti; fra 94 e 150 m un oggetto
  mobile può lasciare un'ombra di sé nella cache.
- Luce del giorno: serve `eta_massima` o `invalida()` (provato solo il conteggio dei
  ridisegni, non l'effetto visivo).
- Ombre: la prova ha ombre fino a 90 m, meno di R. R deve superare la distanza delle ombre.
- Il quadro non scrive la profondità: contorno, occlusione, sfocatura e rifrazioni che la
  leggono vedono cielo nel lontano.
- I MultiMesh si scartano interi: vanno divisi in celle piccole rispetto a R.
- All'avvio e dopo un salto servono 8 fotogrammi a disegno pieno più il settore. Il
  teletrasporto richiede `invalida()` a mano.
- Una sola camera, niente split screen; MSAA e TAA non provati.

## Come si aggancerebbe al gioco (nulla è stato modificato)
- `src/gameplay/player/player.tscn:177` `MainCamera`: è la `camera` da passare a `Lontananza`.
- Nodo del mondo (per esempio `src/levels/stillmere/stillmere_world.gd`): `add_child`, poi
  `aggiorna()` dopo che Phantom Camera ha mosso la camera (`process_priority` alta).
  Alla riga 273 dello stesso file c'è MSAA 2x in qualità alta: da provare.
- `src/levels/atmosphere/day_night_cycle.gd:141-155`: cambi di luce, usare `eta_massima`.
  Riga 306: `shadow_distance` (120-190 m) obbliga a R di circa 200-250 m. A R=250 nella
  prova: 170 draw e 0,21 M primitive.
- `src/rendering/contact_shadows.gd:77`, `sky_shade.gd:98`, `adaptive_shading.gd:61`:
  effetti sull'`Environment`. La camera di cache ha un compositor proprio e li esclude; da
  verificare a confronto.
- `src/rendering/instance_sieve.gd:310-314`: azzera `layers` e disegna solo ciò che vede la
  camera principale. Oggi non risulta usato; se lo si attiva, va adattato prima, altrimenti
  la cache perde la vegetazione.
- Un sistema da aggiungere in `src/` richiede l'approvazione di lead-programmer e
  technical-director (decisione di architettura, ADR).

Skill usate: `godot-shaders`, `performance-optimization` (lette `shader-programming` e il
riferimento di rendering di Godot 4.7).
