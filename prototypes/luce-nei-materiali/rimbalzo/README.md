# Rimbalzo colorato

PROTOTIPO, NON PER LA PRODUZIONE. Stato: concluso, spento nel gioco.

**Ipotesi.** Oggi l'ombra ha lo stesso colore ovunque: una camicia bianca è uguale sulla terra rossa, sull'erba e accanto a un muro ocra. Se le cose vicine si passano il colore, i volumi si leggono di più senza aggiungere effetti dipinti.

![confronto](shots/confronto.jpg)

Altre immagini: [i cinque luoghi](shots/luoghi.jpg), [particolare della camicia](shots/dettaglio.jpg) (terra rossa, erba, muro ocra; sopra prima, sotto dopo).

## Come funziona

1. **Mappa dall'alto** attorno alla camera, 64 m, un punto ogni 25 cm: terreno, un muro o tetto, una chioma. La disegna un compute da un elenco di scatole ed ellissoidi con il loro colore medio.
2. **Sole sulla mappa.** Si cammina verso il sole: ombra a terra, fascia di muro illuminata, foglie attraversate.
3. **Ventaglio.** Da colonne di punti ogni 50 cm, a 8 altezze, si guarda in 16 direzioni. A ogni passo si scopre una fetta di ciò che sta attorno, sommata con il suo angolo solido esatto. Ciò che sta dietro un muro non si scopre, quindi non trapela.
4. **Lettura.** `E(n) = c0 + c·n` in 8 numeri: due letture da due piccoli volumi. Entra in `light()` moltiplicata per `LIGHT_COLOR`: colore e forza sono quelli del sole, di notte è zero.
5. **Scambio.** Dove una superficie guarda il terreno, `(1 - n.y) / 2`, l'ombra piatta e l'ambiente piatto lasciano il posto alla luce del campo. È questo che dà volume.

La luce filtrata dalle chiome è la soluzione a due flussi di Meador e Weaver. Le macchie di sole restano bianche: si tinge solo la parte diffusa.

## Come si avvia

Serve una scheda grafica, anche software (`--headless` non ne ha). Prima di tutto `godot --path . --import`.

```
python3 riferimento/path_tracer.py            # riferimento a forza bruta, 15 s
godot --path . res://prova.tscn               # prove, codice di uscita 0 o 1
godot --path . --resolution 960x540 res://demo.tscn -- out=/tmp/foto light=side,low,noon,night
python3 affianca.py /tmp/foto shots/luoghi.jpg side/muro_ocra side/erba
```

La demo legge da `tmp_assets/` (non in git): `wren_outfit_default.glb`, `tree_oak_a_LOD0.glb`, `tree_oak_bark.png`, `tree_oak_bark_normal.png`, `tree_oak_leaves.png`.

## Numeri

Scarto quadratico medio dal path tracer (37 punti, 14 direzioni, luce media 0,056):

| Luogo | Stampini in compute | Quattro riprese SubViewport |
|---|---|---|
| terra, erba | 0,004 / 0,003 | 0,004 / 0,003 |
| muro al sole | 0,013 | 0,013 |
| sotto la chioma | 0,006 | 0,016 (chiome assenti) |
| casa e porta | 0,015 | 0,081 (il tetto diventa un blocco pieno) |
| **tutto** | **0,011** | **0,045** |

- Il limite di quattro numeri esatti per colore è 0,007.
- Terreno uniforme: muro 0,500, soffitto 1,000, pavimento 0,000, come da teoria.
- Camera spostata di 5 m: differenza massima 0,0024. Notte: 0, e immagini identiche.
- A mezzogiorno la luminosità dell'immagine cambia tra -0,1 e -0,4% all'aperto, -3,1% sulla porta. Il riquadro della figura scende dell'1,7-4,1% all'aperto e del 7,0% sulla porta.
- Scheda video: 7,0 MB. Per pixel 2 letture 3D e circa 35 operazioni; per vertice 1 lettura; nessun byte in più nelle mesh. Tutto per vertice, su Wren, dà la stessa immagine (99,9% dei pixel entro 2/255).
- Lavoro per fotogramma con 2 riquadri su 64: 2048 punti di mappa e 512 colonne, stimate 1-2 milioni di letture. Un giro completo ogni 32 fotogrammi. **Tempi sulla GTX 1660 Super non misurati.**

## Limiti

- **Controluce sulla porta: -16% di luminosità.** La facciata in ombra che guarda terreno in ombra si spegne troppo. Rimedio: `bounce_trade` più basso sugli edifici.
- Sotto l'albero il verde è appena percepibile.
- La mappa conosce solo ciò che le si dichiara, e una sola lastra per punto: niente ponti su case, niente piani sopra piani.
- Sul confine fra due terreni il lato rosso e il lato verde si mescolano (0,011 invece di 0,006 con 12 numeri).
- Entro mezzo metro da un muro la luce è approssimata: colonne ogni 50 cm.
- Le foglie e la corteccia della demo restano quelle di oggi: non ricevono il rimbalzo.
- Prove fatte solo con Vulkan software, non insieme a `SkyShade`.
