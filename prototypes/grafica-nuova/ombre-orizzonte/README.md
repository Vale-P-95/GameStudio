<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# Ombre d'orizzonte (ombre da campo di altezze)

Stato: concluso come prova di fattibilità (24/12/2026). Manca la misura su GPU vera.

**Ipotesi:** ombre lunghe a qualsiasi distanza da una mappa in pianta permettono di accorciare
la mappa d'ombra di Godot a 60 m, con meno draw call d'ombra e più profondità.

## Problema
All'alba e al tramonto colline, boschi e case dovrebbero gettare ombre lunghe su tutta la veduta.
Con le cascate di Godot serve una distanza enorme (tutto ridisegnato in ogni cascata); con la
distanza del gioco (140-190 m) lo sfondo resta piatto e illuminato.

## Come funziona
1. **Campo** 1024x1024, 1 m per cella: suolo, pieno (suolo o tetto), cima e **base** della chioma.
   Sotto le chiome resta aria, quindi l'ombra cade lontana dal tronco, come deve.
   Piramide di mip (massimo, minimo per la base) per non saltare occlusori con passi lunghi.
2. **Compute** sulla RenderingDevice globale: ogni cella marcia verso il sole (passo di 1 m fino a
   40 m, poi +2,5% per passo) e salva, relative al suolo, la quota del piano d'ombra, l'intervallo
   delle chiome e la distanza dell'occlusore (per la penombra).
3. Ricalcolo solo se il sole si muove di oltre 0,25 gradi, a strisce (64 righe per fotogramma,
   16 fotogrammi), anello di tre mappe e dissolvenza di 30 fotogrammi.
4. **Shader**: confronta la quota del punto col piano d'ombra (vale anche per tetti e chiome),
   e prende il minimo con `ATTENUATION` di Godot. Vicino (sotto 40-58 m e occlusore sotto
   25-55 m) comanda Godot, oltre comanda la mappa.
5. Auto-ombra di case e chiome: si legge la mappa 7 m più avanti verso il sole, alzando il punto
   di conseguenza (è la stessa retta).

La tecnica di base (horizon mapping, ombre del terreno alla Far Cry 5) è nota; in Godot non c'è.
La parte nostra: chiome come intervallo base-cima, penombra dalla distanza, fusione per distanza
di vista e di occlusore.

## Fonti (citate a memoria, non ricontrollate in rete)
- N. Max, "Horizon mapping: shadows for bump-mapped surfaces", The Visual Computer, 1988.
- J. Moore, "Terrain Rendering in Far Cry 5", GDC 2018.

## Come si rifà la prova
    cd <questa cartella>
    . /opt/lavapipe/use-lavapipe.sh          # solo nel cloud
    xvfb-run -a godot --audio-driver Dummy --path . --headless --import
    xvfb-run -a godot --audio-driver Dummy --path . --rendering-method forward_plus --resolution 960x540 -- --prove
Immagini e `numeri.json` finiscono in `out/` (circa 5 minuti su CPU). `--solo-fisse` salta il moto.
Senza argomenti si apre la scena. La tavola `confronto.jpg` è montata da quelle immagini.

## Misure fatte (cloud, lavapipe, 960x540; niente millisecondi)
Scena: 1024 m, 3896 alberi (MultiMesh), 70 case, terreno in 256 pezzi.

Draw call d'ombra (primitive d'ombra in migliaia):

| Vista | Godot 800 m | Godot 190 m | Godot 60 m + mappa |
|---|---|---|---|
| Alba 7°, alta | 326 (915k) | 132 (380k) | 38 (133k) |
| Tramonto 14°, alta | 304 (860k) | 91 (257k) | 21 (68k) |
| Alba, altezza di gioco | 314 (871k) | 142 (376k) | 50 (149k) |
| Tramonto, altezza di gioco | 294 (821k) | 111 (293k) | 30 (95k) |

Con o senza mappa i draw call a 60 m sono identici. Draw call visibili: 161-177 in tutti i casi.

Pixel di scena in disaccordo ombra/luce con il riferimento (Godot 900 m, atlante 8192):

| Vista | 800 m | 190 m | 60 m | 60 m + mappa |
|---|---|---|---|---|
| Alba, alta | 0,5% | 11,9% | 52,9% | 1,1% |
| Tramonto, alta | 2,2% | 11,2% | 26,4% | 4,8% |
| Alba, gioco | 0,2% | 4,8% | 29,4% | 0,9% |
| Tramonto, gioco | 0,9% | 5,5% | 12,1% | 3,7% |

- Camera che avanza (9 pose, 6 m): errore 4,7-6,1% stabile (190 m: 9,4-11,2%); il cambio tra pose
  (11,9-17,3% dei pixel) è vicino a quello del riferimento (11,8-16,4%).
- Sole in movimento (40 fotogrammi, 0,05° l'uno, camera ferma): massimo 0,20% di pixel che cambiano
  tra due fotogrammi con la dissolvenza (8 fotogrammi nella prova), 2,64% senza (soglia 64/255).
- Costi aggiunti: 3 letture di texture per pixel (6 durante la dissolvenza). Compute: al più circa
  170 passi da 2 letture per cella, 65 mila celle per fotogramma solo mentre si aggiorna.
  VRAM stimata dai formati: circa 52 MB (campo RGBA32F con mip circa 22, tre mappe circa 30).

## Riserve della revisione indipendente
- Le percentuali di disaccordo contano anche il cielo. Sulla sola geometria la mappa dà 1,5 / 6,8
  / 1,2 / 5,0% (stesso ordine delle righe sopra) e Godot a 190 m dà 17,0 / 16,1 / 6,4 / 7,4%: il
  vantaggio resta, con numeri un po' più alti per tutti.
- Il codice che calcola le percentuali e monta `confronto.jpg` non è nella cartella.
- Il test del sole in movimento usa dissolvenza di 8 fotogrammi e 256 righe, non i 30 e 64 di
  fabbrica: la configurazione predefinita non è misurata.

## Limiti
- Il tempo GPU sulla GTX 1660 **non è misurato**; il guadagno di fluidità è dedotto dai draw call.
- Materiali: Godot non permette di iniettare un'ombra in tutti i materiali. Serve uno shader
  proprio (terreno, vegetazione, edifici); `StandardMaterial3D` e glb importati resterebbero
  con la sola ombra corta.
- Personaggi e oggetti mobili lontani non sono nel campo. Lo stesso per ponti, archi e tettoie
  (una sola fascia "sotto vuoto", quella delle chiome). Più chiome in fila con buchi in mezzo
  vengono approssimate con un solo intervallo.
- Campo statico: chiome che non oscillano; un albero abbattuto richiede di riscrivere il campo
  (non fatto). Il campo si costruisce in GDScript all'avvio: nel gioco va precalcolato.
- Su pendii radenti al sole la penombra si allarga molto; nella fascia 40-60 m si vedono bordi
  più morbidi e qualche forma diversa dal riferimento (angolo basso a sinistra della maschera).
- Ombre lontane con dettaglio di 1 m (2 m se il campo copre 2 km); Far Cry 5 usa anch'esso una
  risoluzione grossa per il lontano.
- Luci diverse dal sole: invariate. La luna richiede lo stesso aggiornamento.

## Come si aggancerebbe al gioco (senza modifiche fatte)
- `src/levels/atmosphere/day_night_cycle.gd` 126-133: dove si calcola `to_light`, chiamare
  `HorizonShadowMap.set_sun(to_light)`. Con `day_minutes = 24` (riga 17) il sole fa 0,25°/s:
  circa un aggiornamento al secondo.
- Stesso file, `_shadows()` riga 300 circa: `shadow_distance` corto quando la mappa è attiva.
- `src/levels/stillmere/stillmere_world.gd` 116 (`shadow_distance = 190`),
  `eight_vales_world.gd` 90, `cedar_deep_world.gd` 135, `scrivenhold_world.gd` 89.
- `stillmere_world.gd` 388 (`_build_terrain`): il terreno è Terrain3D, quindi servirebbe un suo
  shader override che includa `horizon_shadow.gdshaderinc` e definisca `light()`.
  Compatibilità dell'override **non verificata**: è il primo rischio da provare.
- Terre da 512, 1024 e 1536 m (`data/*_layout.json`, `size_m`): cella 0,5, 1 o 1,5 m.
  La prova ha usato solo 1024 m.
- `horizon_shadow_map.gd` `register()`: oggi passa i parametri materiale per materiale; nel gioco
  meglio uniform globali.

## Skill usate
`godot-shaders` (letta: sintassi e verifica di compilazione).
