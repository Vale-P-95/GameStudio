# Bisogno: quale livello serve a ogni texture

**Ipotesi:** il livello (mip) che la scheda leggerà si può calcolare sul processore dalla sola geometria, senza rileggere nulla dalla scheda, abbastanza bene da non chiedere mai troppo poco.
**Stato:** concluso. Regge: 0 richieste insufficienti su 402 pose (133 rifatte dopo le ultime correzioni: ancora 0). Resta da provare sulla GTX 1660 Super.

![confronto](confronto.jpg)

## File
| File | Che cosa fa |
|---|---|
| `needed_level.gd` | Le formule e le due funzioni del contratto. |
| `mesh_clusters.gd` | Divide una superficie in 32 gruppi al massimo: scatola, densità UV, cono delle normali, rettangolo UV (per `pagine/`). Si fa una volta per mesh. |
| `view_pose.gd` | Una posizione della camera e il limite per una superficie vista da lì. |
| `scene_need.gd` | Dalla scena a `{percorso: livello}`, in anticipo e con i conti su un altro thread. |
| `test_bound.gd`, `test_scene.gd`, `test_fixes.gd`, `bench.gd` | Prove e tempi, senza schermo. |
| `validate.tscn`, `picture.tscn` | Confronto con la scheda; tavola. |

## Avvio
```
godot --headless --path . --import            # la prima volta
godot --headless --path . -s test_bound.gd    # poi test_scene.gd, test_fixes.gd, bench.gd
SCREEN=960x540 ../../../tools/godot/model_lab/godot_forward.sh --path . validate.tscn -- poses=420 aniso=3
```

## API di `SceneNeed`
Le righe da copiare in una scena, insieme allo streamer, sono in `../livelli/README.md`. Tutto dal thread principale.

| Chiamata | Che cosa fa |
|---|---|
| `refresh(root)` | Legge tutto subito e dimentica il resto. Da fare durante il caricamento. |
| `add(nodo)`, `remove(nodo)` | Nuove. Un nodo solo, pensate per `node_added` e `node_removed` dell'albero: circa 1 e 5-10 µs. La lettura (40-50 µs) la fa `step` un po' per volta. Con `true` in più prendono tutto il ramo. |
| `begin(poses)`, `step(µs)` | Un giro. `step` copia le posizioni dei nodi, affida i conti a un thread del motore e torna `true` quando `levels` è nuovo. `step(0)` fa tutto subito, qui. |
| `paths()` | Tutti i percorsi noti, visti o no: da passare a `streamer.cover()`. |
| `forget(root)` | Nuova. Lascia andare una terra prima di scaricarla; senza argomento, tutto. Mesh e texture non sono mai trattenute, neppure se ci si dimentica di chiamarla. |
| `raw_level(path)`, `threaded` | Nuove. Livello non tagliato; `false` per rifare i conti a fette sul thread principale. |

`MeshClusters` tiene i gruppi finché vive la mesh. `forget(mesh)`, `prune()` e `kept()` sono nuove; `forget()` resta com'era.

**Se cambia un materiale, una mesh o la distanza di visibilità di un nodo già letto, va richiamata `add(nodo)`.** Un materiale messo in `_ready` invece viene visto.

## Formule
- `F = altezza / (2 tan(fov/2))`: pixel per metro a un metro.
- **Densità.** In un triangolo le UV cambiano in modo lineare: `J` = UV per metro. I suoi valori singolari `s1 >= s2` sono la direzione più fitta e la più rada. Con texture non quadrate o `uv1_scale` diversa sui due assi, le UV si pesano prima.
- **Scala.** `s1` e `s2` si dividono per lo stiramento massimo dell'istanza: vale anche per scale diverse sui tre assi e oblique.
- **Pixel.** A profondità `Z`, fuori centro di un angolo `a`, su una superficie inclinata di `t`, un pixel copre: lato corto `p2 >= Z cos(a)/F`, lato lungo `p1 >= max(Z, Z cos(a)/cos(t))/F`. Con la distanza in linea d'aria `D` vale `Z cos(a) = D cos²(a)`: negli angoli dello schermo (70 gradi, 16:9) la stessa distanza chiede 1,6 livelli in più di finezza.
- **Filtro normale:** `rho >= sqrt((s1² p2² + s2² p1²) / 2)`. Il `/2` serve perché non si sa come le UV sono girate rispetto allo schermo.
- **Anisotropo N:** decide il lato corto, `rho >= max(s2 p2, rho_normale / N)`.
- `livello = log2(texel × rho) + correzione dello schermo`. Correzioni misurate qui: TAA -0,5, e lo stesso FSR2 e MetalFX temporale (letto nel sorgente); FXAA -0,25; scala 3D `log2(scala)`.
- **Punto più vicino.** Una faccia a `g` metri con normale `n` non si incontra prima di `Z = g / (|nx| tx + |ny| ty ± nz)`, con `tx, ty` tangenti di mezzo campo visivo. Così un muro accanto conta da dove entra nell'inquadratura, non da dove tocca la spalla.

## Attenzione: il contratto va corretto
`mesh_density` è al **95° percentile** come scritto in PIANO.md, ma una densità alta dà un livello **più grossolano**: il 95% della superficie ne chiede uno più fine. Con la distanza dal centro dell'oggetto chiede troppo poco in 229 pose su 402, fino a 6 livelli. Per scegliere un livello si usa `safe_density` (la parte più rada) con la distanza del punto visibile più vicino per `edge_factor`, oppure direttamente `SceneNeed`.

## Misure
Verità: `textureQueryLod` letto dallo schermo (960x540, lavapipe), minimo per oggetto. Numeri in livelli; "in più" = più fine del necessario. 420 pose casuali, 402 con l'oggetto in vista, 6 richieste per oggetti che poi non si vedevano.

| Oggetto | Troppo poco | In più, mediana / media / massimo | Con anisotropo 8x |
|---|---|---|---|
| Muro a 0,15-2 m | 0 / 60 | 0,22 / 0,22 / 0,28 | 0,33 / 0,35 / 0,69 |
| Terreno radente | 0 / 60 | 0,97 / 1,08 / 2,27 | 0,45 / 0,49 / 0,75 |
| Sfera | 0 / 60 | 0,40 / 0,52 / 1,86 | 0,40 / 0,54 / 1,83 |
| Cassa, tre scale diverse | 0 / 60 | 1,07 / 1,16 / 2,73 | 0,94 / 1,01 / 2,39 |
| Anello obliquo | 0 / 60 | 0,79 / 0,87 / 2,90 | 1,13 / 1,22 / 2,58 |
| Roccia | 0 / 60 | 0,68 / 0,99 / 5,29 | 0,83 / 1,13 / 5,81 |
| UV stirate, 4096x1024 | 0 / 42 | 0,68 / 0,97 / 3,59 | 2,05 / 2,16 / 5,97 |
| **Tutti** | **0 / 402** | **0,64 / 0,82 / 5,29** | **0,69 / 0,93 / 5,97** |
| Una distanza sola, sicura | 0 / 402 | 3,85 / 4,93 / 11,56 | |

A 16x, su 283 pose: 0 insufficienti, media 1,01. In livelli interi si tengono in media 0,75 livelli di troppo. Ignorare il 2% più rado della superficie (`trim`) cambia poco: media 0,84 come senza.

**Tempi** (GDScript, macchina condivisa e carica, quindi indicativi), 2000 oggetti:

| | Totale | Per oggetto |
|---|---|---|
| Solo adesso | 15-26 ms | 8-13 µs |
| Adesso + 0,25 s + 0,5 s | 42-65 ms | 21-32 µs |
| MultiMesh da 20.000 | 2,3-2,8 ms | 0,14 µs |
| Lettura della scena (`refresh`) | 74-107 ms | una volta |
| Gruppi di una mesh da 4000 triangoli | 19-25 ms | una volta |

**Su più fotogrammi**, 2000 oggetti con previsione, fotogrammi da 1/60 s (macchina molto carica):

| Chiamata | Giro completo | Thread principale, in tutto il giro | Prima, senza thread |
|---|---|---|---|
| `step(300)` | 14-17 fotogrammi, 0,22-0,27 s | 3,8-4,8 ms | 173-220 fotogrammi |
| `step(500)` | 10-11 fotogrammi, 0,15-0,17 s | 3,5-4,1 ms | 91-102 fotogrammi, 1,5-1,7 s |
| `step(1000)` | 6-7 fotogrammi, 0,10 s | 3,4-3,5 ms | 47-51 fotogrammi |

Sta dentro un anticipo di mezzo secondo. Il thread principale copia solo le posizioni: quasi tutto il giro è quella copia a pezzetti, i conti durano 40-70 ms altrove. Ogni tanto una `step` è durata 2-9 ms, perché il sistema toglieva il processore al thread: da rimisurare sul PC.

**Una mesh mai vista** costa 14 ms (1900 triangoli) o 30-50 ms (4100) sul thread principale, e rilegge la mesh dalla scheda. Non si può spezzare: `refresh` di una terra, o `MeshClusters.of` delle sue mesh, va fatto durante il caricamento; in produzione, all'importazione.

**Previsione** (60 corse simulate, fino a 8 m/s e 2 rad/s, il giocatore devia dal previsto). Texture troppo grossolane o mancanti dopo mezzo secondo; memoria stimata per 400 mappe 4K in BC7, ne servivano 108 MB:

| Richiesta | In ritardo | Memoria |
|---|---|---|
| Senza anticipo | 26,9% | 113 MB |
| Con anticipo di 0,5 s | 2,4% | 170 MB |
| Anche ogni svolta di 20 gradi e passo di 1 m | 0,4% | 385 MB |

## Limiti
- Vulkan permette alle schede di approssimare `rho`: va rifatto `validate.tscn` sulla 1660. Fino ad allora tenere `margin` di 0,5 in `livelli/`.
- Il triplanare è una stima (proiezione dominante) ed è elencato in `triplanar`; ciò che non si capisce (shader con UV calcolate o lette in `vertex()`, scala che dipende dall'istanza, particelle, cartelloni, parallasse) resta a livello 0 ed è in `unresolved` con il motivo.
- Corpi con ossa: una scatola allargata di mezzo corpo, non verificata. Vertici mossi da uno shader: serve `extra_cull_margin`. Terrain3D, decal, proiettori delle luci, cielo e GridMap non sono letti: non compaiono in `paths()` e ci pensa `livelli/`, che li riporta a piena risoluzione. Riflessi e oggetti nascosti dietro altri non contano.
- Mesh del gioco non provate (qui ci sono solo i puntatori LFS). Un triangolo con UV tutte uguali porta il suo oggetto a livello 0.
