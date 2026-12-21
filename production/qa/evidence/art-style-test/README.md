# Prova dello stile su Stillmere (20/12/2026)

Scena `prototypes/art-style-test/style_test.tscn` con gli shader di `assets/art/shaders/` (variante c, D-026): rampa a tre toni, rim dorato, contorno a inchiostro con scafo rovesciato, grana di carta a schermo intero, e i quattro stati della pagina su un proxy del Bonnacon.

## Come si usa

```bash
# dalla radice del repo, sul PC con la GTX 1660 Super
godot --path . res://prototypes/art-style-test/style_test.tscn                 # comandi 1-4, I, P, M, B, A, D
godot --path . res://prototypes/art-style-test/style_test.tscn -- --benchmark  # stampa la tabella e la salva in user://style_benchmark.txt
godot --headless --path . --script res://tools/art/compile_shaders.gd 2>&1 | grep -E "SHADER ERROR|failed"
```

Il benchmark confronta quattro configurazioni (materiale standard, libro, libro + contorno, libro + contorno + carta) con 600 fotogrammi ciascuna, 6000 canne, 14 capanne e una torre, a vsync spento.

## Cosa è verificato e cosa no

| Cosa | Esito |
| --- | --- |
| Compilazione dei tre shader (Godot 4.7.2, renderer headless) | Superata, nessun `SHADER ERROR` |
| Scena avviata con Vulkan software (llvmpipe), 1280×720 | Funziona, le quattro immagini qui accanto |
| Lettura dei quattro stati della pagina | Intera, tagliata (metà posteriore bianca, si legge subito), redatta (barre nere) e corretta (grigia) si distinguono a colpo d'occhio |
| **Frame time sulla GTX 1660 Super** | Misurato da Valerio (1920×1061, vsync spento, 600 fotogrammi, media di 2 esecuzioni): standard 1,47 ms, libro 1,48, libro + contorno 1,47, libro + contorno + carta 2,12 ms (p95 2,40). Contorno ≈ 0, carta ≈ +0,65 ms: sotto il budget di 1,5 ms. 1,47 ms è probabilmente un pavimento della CPU. I numeri di llvmpipe misurati nel mio ambiente (85-108 ms) non valgono e sono da ignorare |

## Limiti della prova

- Il proxy è fatto di sfere e capsule: serve a vedere materiale, contorno e stati, non la forma finale del Bonnacon. La mesh vera arriva dalla pipeline 3D (`tools/creature_pipeline/`) e la maschera si scrive nei colori dei vertici con la convenzione dello shader (R = 0 parte dimenticata, B = 0 parte coperta dalle barre).
- A questa distanza il bordo strappato, la cucitura e il tratteggio della carta non si vedono: vanno controllati da vicino con la camera libera.
- Il terreno e i canneti sono segnaposto di Stillmere, non l'arena di `design/levels/stillmere/`.
- Il contorno a scafo rovesciato richiede normali smussate: con spigoli duri (le capanne) si apre ai bordi, lo si vede nelle immagini.

## Modelli veri con lo stile c (21/12/2026)

`modelli-veri-hodag-kappa-tarantasio.jpg`: hodag, kappa e Tarantasio (GLB della pipeline, texture colore del modello nello shader `storybook_world`, contorno `ink_outline`). Comando: `godot --path . prototypes/art-style-test/style_test.tscn -- --models --focus=<0|1|2> --orbit=0.5 --screenshot=<file.png>`. I GLB sono in Git LFS: servono `git lfs pull` e il file letto a runtime (GLTFDocument), senza importazione.

Esito: gli stili funzionano sui modelli veri (texture e forme restano leggibili con rampa a tre toni, rim e contorno). **Trovato:** con lo spessore fisso il kappa (1,5 m) risultava annerito dal contorno; ora lo spessore segue la taglia del modello (`OUTLINE_PER_METER` = 0,004 per metro del lato più lungo). Render con driver software (OpenGL di ripiego), perciò esposizione e colori sono slavati: il look finale va visto sulla GPU di Valerio; costo del contorno su modelli da 26-60 mila triangoli ancora da misurare (la geometria viene disegnata due volte).
