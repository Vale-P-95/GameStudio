<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# Il suolo in rilievo vero

**Domanda:** meglio la tessellazione che Terrain3D ha già (S1) o un anello nostro (S2)?
**Stato:** concluso nel container, **vince S2**; mancano i millisecondi sulla GTX 1660 Super. Immagine: `tavole/suolo.jpg`.
## Tecnica (S2)
Tre pezzi che leggono la stessa altezza:
`Y(xz) = terreno + sfumatura · max_i [ profondità_i·(h_i − livello_i) + 0,22 m·(quota_i − quota_max) ]`
Il massimo in metri fa la fusione: dove la quota della terra sale, i sassi affondano e restano fuori solo le cime.
1. **Anello** (`ring.gd`, `ring.gdshader`): 6 griglie annidate da 128×128 celle, passo da 1,56 cm a 50 cm, raggio 32 m.
   La mesh è fissa: il vertice porta solo il suo indirizzo, il posto nel mondo si calcola nello shader. Ogni griglia
   scatta di due celle; i vertici dispari scivolano sui pari verso il bordo. Il bordo interno segue lo scatto della
   griglia dentro, quello esterno cade sui metri interi del terreno: niente fessure, niente grembiuli.
   Mip dell'altezza: `log2(passo·1024/tile) − 0,35`.
2. **Residuo nel pixel** (`ground_pixel.gdshaderinc`): la marcia parte dal punto della mesh e cerca l'altezza piena.
   La prima lettura dice quanto sbaglia la mesh: finestra `(1,5·errore + 3 mm)/pendenza del raggio`, massimo 16 cm.
   Poi 3-6 passi e una secante. La normale è quella della mappa, riferita al terreno liscio.
3. **Luce**: mappe dell'orizzonte di `luce/`, `min(ATTENUATION, V)`. L'anello non proietta ombre sue: accenderle
   cambia lo 0,02% dei pixel (sole a 20°) e costa 620 mila triangoli in più.

Il terreno attorno (`plain.gdshader`) scende di 3 m sotto l'anello; i vertici sul bordo restano fermi.
## Uso
```
python3 suolo/prepara.py                      # una volta: altezze raddrizzate + orizzonti
./esegui.sh res://suolo/prova.tscn -- way=ring|t3d|plain cam=game|low|side out=nome
```
Altri argomenti in testa a `prova.gd` (`wire`, `walk`, `still`, `crack`...). `salti.py <cartella>` confronta i fotogrammi.
## Misure (1280×720, Vulkan software)
Errore = differenza media di luminosità (0-255), in creta grigia, dalla stessa scena con mesh da 3,9 mm (3,3 M di triangoli).

| | triangoli dell'anello | errore, camera di gioco | errore, camera radente |
|---|---|---|---|
| piatto + normal map | 0 | 26,9 | 34,0 |
| mesh da 1,56 cm, senza marcia | 156 mila | 13,6 | 17,5 |
| **mesh da 1,56 cm + marcia (scelta)** | **156 mila** | **8,6** | **6,7** |
| mesh da 3,1 cm + marcia | 131 mila | 8,6 | 6,9 |

- Dividere il rilievo per scala funziona: con la marcia una mesh due volte più larga perde quasi niente.
- Letture di altezza per pixel: media 5,1, 95° percentile 7, massimo 12; doppie dove due materiali si toccano.
- Triangoli in vista, terreno compreso: S2 286 mila (156 + 130), S1 568 mila (M=64, T=5, 4 livelli).
  Con le ombre accese S1 ne aggiunge 1,34 milioni.
- Fessure: 24 posizioni da 14 m di altezza e 24 da 56 m, 0 pixel bucati (solo S2).
- Camera ferma e anello che cammina (60 fotogrammi da 5 cm): cambia lo 0,10% dei pixel, massimo 0,17%, nessuno scatto.
  S1: 0,01% (a colori, non in creta). Camminata vera: massimo/mediana 1,03, nessun salto.
## Perché vince S2
S1 funziona e non ha salti, ma arrotonda i sassi: 3,1 cm non reggono una fuga da 4 cm, e nel pixel resta la normal map
piatta. Il confronto a colori favorisce S2 anche per la luce dell'orizzonte, che S1 non ha: si potrebbe aggiungere
anche lì. A parità di luce e senza marcia, S1 e la nostra mesh da 3,1 cm danno quasi la stessa forma.
**S1 resta il ripiego** a poco lavoro. Trappole di S1: la scala per texture si ferma a 2, quindi il consiglio "globale
0,05" da solo non basta: `t3d.gd` alza l'unità 0,04 a 0,16 nel `buffer_shader_override`. Resta a 8 bit (0,8 mm).
## Limiti
- **Nessun millisecondo misurato.** Il costo a rischio è il pixel (marcia + 4 texture per materiale), non i triangoli.
- **Altezze capovolte nella libreria**: in 11 materiali su 14 `_h.png` è una profondità (la correlazione con la normal map
  è negativa). Qui sistema `prepara.py`; vanno corretti alla fonte, e rifatte le `_or0/_or1` di `materiali/`.
- A 30 cm da terra i bordi dei sassi restano un po' seghettati (il contorno è della mesh). Serve l'antialias temporale.
- Solo piano XZ: sulle rive ripide il rilievo va spento con `normale.y`. Niente rotazioni anti-ripetizione, che il gioco usa.
- I fianchi dei sassi stirano la texture. L'erba di paglia in rilievo è scura col sole basso: meglio 4-6 cm.
- La fisica non vede il rilievo: `LEVEL` in `land.gd` porta le cime dei sassi vicino al suolo liscio.
## Innesto nel gioco (`src/levels/terrain_quality.gd`)
1. Nuovo passo `TerrainRelief.apply(terrain, hero)` **dopo** `paint_storybook`, quando il codice dello shader è definitivo.
2. Materiale dell'anello = copia di quel codice con `vertex()` sostituito dal nostro: stessi colori, stessa luce.
   Altezza e quote si leggono da `_height_maps` e `_control_maps`, non dalle texture di prova.
3. Nel `vertex()` del terreno, dopo `v_vertex.y = h`, abbassare i vertici dentro `ring_box`; T resta 0.
4. Marcia prima di `accumulate_material`, solo dove `one_ground` è vero (un materiale): altrove basta la mesh.
   La rotazione anti-ripetizione va applicata anche alle letture di altezza.
5. Array di altezze 1024 a un canale e due di orizzonti. `follow()` su Wren a ogni fotogramma.
6. Misurare in QHD: spento / solo mesh / mesh + marcia / tutto. Se sfora, ridurre `march_fade` (9-14 m), poi `half=48`.
