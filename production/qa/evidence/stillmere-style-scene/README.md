# Stillmere: una scena curata per scegliere lo stile

Data: 21/12/2026. Blender 5.3, EEVEE, headless.

La scena è la stessa per tutte le varianti, con la stessa camera e la stessa luce; cambiano solo materiali, contorni e post-process.

- **Tavola:** `tavola_stili_stillmere.jpg`. In alto le tre varianti, al centro il dettaglio del Bonnacon, in basso la prova della pagina tagliata.
- **Render a 1920×1080:** `stillmere_{a,b,c,c_taglio}.png`. Ritagli in `dettagli/`.
- **Scena e script:** `assets/art/environments/stillmere_test/`. Il file `stillmere_base.blend` contiene la scena senza stile; i `.blend` delle varianti sono pronti da aprire.
- **Per rifare tutto:** `BLENDER_EXE=... bash assets/art/environments/stillmere_test/scripts/build_all.sh <cartella> 1920`. Ci vuole circa 1 minuto e mezzo.

## La scena

Fonti: `design/art/art-direction.md` (sezione 3: palette e luce di Stillmere), `design/levels/stillmere/stillmere-level-design.md`, `design/narrative/lore-stillmere.md`.

- **Terreno:** 70×70 m, di cui circa 40×40 visibili. È ondulato con salvia `#7E8F5A` e fango `#5A4A38` verso la riva (skill **blender-environment-kits**, `terrain.py`, colline).
- **Lago:** basso, a specchio. Il bacino è scavato nello script 01; la riva opposta è fatta di tre quinte di colline basse e lunghe.
- **Vegetazione e rocce:** distribuite con la skill **blender-environment-kits** (`scatter.py`), tutte istanze:
  - canneto ocra `#C9A961` lungo la riva, 243 ciuffi nella fascia di quota bassa;
  - 6.200 ciuffi d'erba sagomati a ventaglio, non lame singole, come chiede l'art direction;
  - 128 rocce.
- **Rudere:** un arco di pietra crollato, metà in piedi e blocchi caduti. È modellato come pila hard surface Bevel + Weighted Normal (skill **blender-hardsurface-modeling**).
- **Pietra dell'approdo:** l'oggetto da studiare, preso dalla lore ("no he didnt").
- **Sfondo:** la **torre storta** del villaggio (9 gradi) con le case, a 140 m, come sagoma nella nebbia.
- **Bonnacon:** è il `Bonnacon_B.blend` del repo, al centro-sinistra, alto circa un terzo dell'inquadratura e girato di tre quarti verso la camera.
- **Figura umana:** semplice, 1,70 m (5 teste), con cappotto lino e borsa: serve a dare la scala.
- **Luce:** cielo coperto con sole basso (9 gradi) nella nebbia, da davanti a sinistra. Ho prima creato il cielo con la skill **blender-weather-fx** (`scene_mood.py`, coperto 0,75); poi lo script delle varianti mette sole e cielo dipinti uguali per tutte.
- **Nebbia:** fatta **col valore**, cioè il passaggio Mist mescolato al colore nebbia `#A7B8B4` nel compositor. È lo stesso principio della nebbia di profondità di Godot. Ho spento la nebbia volumetrica della skill: l'art direction (D3) la esclude.
- **Camera:** da action RPG in terza persona, alle spalle della figura e un po' in alto (2,7 m), con lente da 32 mm. Niente tilt-shift né profondità di campo.

## Le tre varianti

| | a) 09 diorama | b) 05 incisione | c) miscela raccomandata |
|---|---|---|---|
| **Come è fatta** | Principled morbido con piccola variazione di tono dipinta, bump da impronte d'argilla, subsurface leggero sulla creatura, acqua lucida con riflessi in ray tracing, AgX | Pergamena con velatura colorata a mano; tratteggio **in spazio oggetto** (piani paralleli nelle coordinate dell'oggetto, quindi stabile quando la camera si muove), che compare sotto una soglia di luce e si spegne oltre 14-44 m per evitare il moiré; contorni bruni con inverted hull, niente Freestyle | Rampa morbida a tre toni (Shader to RGB); ombra fredda con granulazione del pigmento; grana di carta come **unico passaggio di schermo**; rim dorato sulla creatura; contorno a inchiostro inverted hull su Bonnacon, figura e pietra da studiare; braci in oro d'inchiostro `#D9A441` come unico emissivo, con un bloom leggero |
| **(a) silhouette leggibile** | Buona da vicino. In lontananza il Bonnacon si confonde con le canne dello stesso tono, perché non ha un contorno | Ottima: il contorno e il tratteggio fitto la staccano. Lo sfondo però sbiadisce molto | **Ottima**: il contorno a inchiostro stacca creatura, figura e pietra anche davanti al canneto ocra |
| **(b) parte bruciata e criniera distinte** | Sì, con le braci arancio visibili | Solo in parte: la criniera e il corpo diventano lo stesso tratteggio, e le braci si perdono | **Sì**: criniera chiara, corpo arancio, posteriore nero, braci dorate. Di notte le braci restano l'unica luce, cosa da verificare in Godot |
| **(c) pagina tagliata in meno di 1 s** | Non provata, ma si leggerebbe: il bianco su una creatura colorata spicca | Debole: il bianco carta si confonde con la pergamena | **Sì**: le zampe posteriori bianco carta con bordo strappato e cucitura si notano subito, perché il bianco taglio non compare altrove nella scena |
| **Cosa serve in Godot** | StandardMaterial3D, poca normal map, SSAO; riflessi dell'acqua con la sky reflection (senza SSR, per D3) | Shader spaziale con tratteggio in coordinate oggetto e dissolvenza con la distanza; inverted hull (seconda passata del materiale con `cull_front` e vertex lungo la normale); terreno con tratteggio triplanare | Uno shader comune per il mondo (rampa a 3 toni con `light()` personalizzata e rumore del pigmento), uno per la creatura (rampa, rim fresnel, maschere dall'albedo o dalla texture maschera di pagina, emissione delle braci), inverted hull; un post-process (`hint_screen_texture`) con grana carta e nebbia di profondità; Glow del WorldEnvironment solo sull'emissivo |
| **Costo stimato a 1080p sulla GTX 1660 Super** | Basso: materiali standard; acqua e SSAO circa 0,5-0,8 ms | Medio-alto: tratteggio su terreno ed erba a pieno schermo (fill rate), hull su molti oggetti, rischio moiré da controllare in movimento | **Basso-medio**: shader a rampa poco più cari di Standard; hull pari a un raddoppio dei triangoli delle sole creature e degli interagibili; post-process di un passaggio, circa 0,3-0,5 ms. Sta nel budget di 1,5 ms della D3, da misurare |
| **Rischi** | Senza contorno è "un altro gioco in 3D morbido": poca identità di libro (art direction: identità bassa) | È il Bestiario, ma come mondo intero sporca la scena e appiattisce le sette terre (monocromo) | Il contorno deve restare sottile sugli oggetti lontani (spessore in spazio schermo nello shader del hull); la grana di carta va calibrata per non sembrare rumore |

## Esito

Per me la **c) miscela** supera i criteri (a), (b) e (c) della sezione 2 dell'art direction, e conferma la raccomandazione D1:

- l'inchiostro separa ciò che conta (creatura, figura, oggetti da studiare) da un mondo dipinto e calmo;
- il bianco della pagina tagliata funziona da segnale.

La a) è il ripiego previsto ("solo 09 con outline a inchiostro"): basta aggiungerle il hull della c. La b) resta adatta alle tavole del Bestiario e all'interfaccia, come previsto, non al mondo.

Il criterio (d), il frame time sotto 1,5 ms, si verifica solo in Godot sulla GTX 1660 Super. È il passo successivo: prototipo degli shader della variante c.

## Limiti della prova

- La figura umana è un segnaposto geometrico. Wren vera avrà silhouette e colori propri.
- Il bordo strappato della pagina tagliata è una maschera procedurale in coordinate oggetto. In gioco verrà dalla texture maschera di pagina (canale R), dipinta a mano.
- La scena è un'immagine ferma. Va ancora verificato in movimento che il tratteggio della b e la grana della c non sfarfallino.
