# Suddivisione sulla GPU dei modelli normali

PROTOTYPE - NOT FOR PRODUCTION. Stato: concluso in questo contenitore, mai misurato sulla GTX 1660 Super.

**Ipotesi.** Un modello normale del gioco può perdere gli spigoli del contorno da vicino, senza rifarlo, senza ammorbidire ciò che è duro e tenendo il suo materiale. **Esito:** sì per le cose tonde con poche facce e normali morbide; per case, assi, pietre sfaccettate e personaggi non serve. Vedi `confronto.jpg`.

## Uso

```gdscript
var refiner := SurfaceRefiner.new()
add_child(refiner)
refiner.environment = world_environment   # per scartare ciò che è coperto
var perche := refiner.refine(mesh_instance)   # "" oppure il motivo del rifiuto
refiner.give_back(mesh_instance)              # senza argomento: tutti
```

Il materiale resta quello dell'oggetto: il codice di StandardMaterial3D, ORMMaterial3D o ShaderMaterial viene letto dal motore e gli si mette davanti la superficie suddivisa. Provato anche con il vero `kit_surface.gdshader` del gioco. Il rilievo si aggancia in `surface_height()` (`surface_height.gdshaderinc`, oggi piatto). `RefineRecord` è una Resource: si prepara una volta e si salva.

## Come funziona

1. `refine_source.gd` dà a ogni spigolo una curva cubica e la sua freccia (quanto si scosta dalla corda).
2. `refine.glsl` sceglie il livello di ogni spigolo, `log2 sqrt(freccia in pixel / tolleranza)`, scarta i triangoli fuori quadro, girati o coperti e riempie una lista per disegno indiretto. Il livello dipende solo dallo spigolo: niente crepe.
3. `refine_vertex.gdshaderinc` mette i vertici sulla curva; quelli nuovi partono dal punto medio dei genitori.
4. Le ombre hanno una lista propria, più grossa e senza scarti.

**Duro o tondo.** Resta duro lo spigolo con normali separate (oltre 8°), piega oltre 80° o bordo aperto. Una linea dura si curva solo se è un poligono regolare fitto (ottagono sì, esagono no). In uno smusso la curva spetta alla faccia piccola: la parete grande resta piana. `prova_spigoli.gd`: 11 prove su 11 (scatola, asse di 2 m, esagono, carte incrociate: spostamento 0,00 mm; cilindro e cerchio di ferro: errore del raggio 3,41% → 0,00%).

## Modelli provati

Pixel di contorno sbagliati rispetto alla stessa superficie suddivisa fitta (per i modelli grandi solo livello 2-3). Misura se la scelta dei triangoli basta, non se la forma piace: quello è il giudizio a occhio.

| modello | triangoli | prima → dopo | a occhio |
|---|---|---|---|
| barile di prova | 80 | 3,27% → 0,19% | migliora (contro la forma vera 3,33 → 0,25) |
| vaso di prova | 108 | 4,84% → 0,21% | migliora (contro la forma vera 5,01 → 0,52) |
| secchio | 264 | 1,56% → 0,20% | migliora; il manico no |
| sassi, LOD1 | 378 | 4,37% → 0,48% | migliorano |
| giara | 3466 | 1,31% → 0,39% | migliora; cuciture e toppa affondano in parte |
| giara, LOD1 | 1438 | 1,64% → 0,25% | migliora |
| roccia con palo | 4458 | 0,72% → 0,32% | palo e corda sì, la pietra resta sfaccettata |
| carretto | 6478 | 1,66% → 0,86% | poco: mozzo, asse; assi intatte |
| tronco | 6336 | 2,91% → 1,97% | poco |
| tronco, LOD1 | 2135 | 0,20% → 0,13% | uguale: normali separate quasi ovunque |
| ruota di mulino | 7076 | 0,12% → 0,09% | uguale, tranne il mozzo |
| casa | 23865 | 0,09% → 0,07% | uguale; i tronchi grezzi del tetto si incurvano appena |
| Wren, posa di riposo | 28000 | 0,19% → 0,18% | uguale, con una fessura di circa 1 px alla tasca: **danno** |

**Manico del secchio.** Sono sei tubi dritti separati, a quattro lati, che si toccano solo sull'asse: non c'è una curva da seguire. Va rifatto in un pezzo in Blender. Anche le punte delle fasce sono nel modello.

## Controlli

- **Crepe**, fondo magenta, rilievo non nullo, 12 viste: 0 buchi su barile, vaso, sasso, secchio, giara LOD1. Togliendo apposta la regola delle cuciture ne compaiono 55, 41, 223, 72 e 0: sulla giara LOD1 il controllo non dimostra nulla. Sassi e roccia: 1 buco ciascuno, vuoti già del modello. Ruota: non conclusivo (376 contro 360 nell'originale).
- **Carrellata**, 40 fotogrammi: nessun salto (cambio massimo/mediano da 1,05 a 1,09). A camera ferma, 90 passi di tolleranza, riquadro 16x16 peggiore su 255: barile 2,4, giara LOD1 3,1, **secchio 8,5** in un solo passo; senza passaggio graduale 22,7, 14,1, 24,7. Il gradino del secchio (circa 980 px di grana del legno) resta: non si vede a occhio nemmeno ingrandito, e la causa non è trovata.
- **Scambio** originale/suddivisa a livello 0: al massimo 1/255. Dietro un muro: 0 triangoli. Lo scarto non cambia pixel (oggetto girato, stirato, specchiato).
- **Ombre**, sole basso: nessuna acne vista. Pixel lontani dal riferimento, con ombra suddivisa e con quella del modello originale: sassi 300 e 973, vaso 221 e 368; sugli altri quasi pari.
- Secchio girato: circa 5000 px diversi dal riferimento fitto, non spiegati.

Triangoli disegnati per la camera, per distanza:

| | 0,6 m | 1 m | 2 m | 4 m | 8 m |
|---|---|---|---|---|---|
| barile (80) | 3520 | 2944 | 2464 | 736 | 632 |
| secchio (264) | 2141 | 1816 | 990 | 534 | 418 |
| giara (3466) | 13055 | 8270 | 6996 | 3998 | 2731 |
| roccia (4458) | 31425 | 28446 | 22809 | 11214 | 8223 |
| tronco (6336) | 14709 | 13691 | 11133 | 7890 | 6176 |

Le ombre ne aggiungono altri: giara 8968 a 0,6 m, casa 27918, Wren 28420. Più lontano si torna al modello originale.

**Memoria:** 172-248 byte per triangolo di partenza, più 64 per le due liste di ogni oggetto. Casa 4,7 MB, Wren 6,6 MB (senza liste).
**Preparazione** in GDScript, CPU di questo contenitore: giara 0,8 s, casa 3-5 s, Wren 5-7 s. Troppo per il caricamento: va preparata prima e salvata. Letta da disco: da 0,2 a 14 ms.

## Limiti

- Niente scheletri, blend shape, trasparenze sfumate, cartelli girevoli: `refine()` li rifiuta e dice perché.
- Una sola camera. Niente GI sulle parti suddivise. Niente vettori di moto: con il TAA un oggetto che si muove può lasciare scie.
- I triangoli che non si dividono costano un'istanza l'uno: su casa, ruota e Wren sono la maggioranza, uno spreco.
- `surface_height()` sposta i vertici ma non corregge le normali.
- Non provati: tempi sulla GPU, luci spot e omni, `instance uniform`, `next_pass`, `material_overlay`.

## Rifare le prove

Serve Godot 4.7 Forward+; `check.py` vuole numpy, scipy e pillow. I dati stanno fuori dal repository, in `Stage.FOLDER` (`stage.gd`).

```
python3 prendi_modelli.py <repository> /home/user/tools/data/suddivisione/models
godot --headless --path . --import
godot --path .                                   # dimostrazione: 1, 2, W, M, spazio
godot --headless --path . -s prova_spigoli.gd    # duro e tondo
godot --path . res://prove.tscn -- <prova> <cartella> [secchio,giara,...]
python3 check.py <shape|crack|dolly> <cartella>
```

Prove: `shape`, `cost`, `crack`, `dolly`, `rest`, `load`, `kit`. I modelli copiati da oggetti LFS assenti dal disco vengono saltati con un avviso.
