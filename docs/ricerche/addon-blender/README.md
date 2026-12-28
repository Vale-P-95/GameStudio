# Otto addon per Blender: valutazione

> Che cosa di questa ricerca è nel gioco, in prova o scartato: schede [blender](../../tecniche/blender.md) e [indice delle tecniche](../../TECNICHE.md).

Ricerca del 25/12/2026, chiesta da Valerio. Domanda: quali di questi addon servono davvero al gioco (Blender 5.3.1, Godot 4.7.2,
GTX 1660 Super da 6 GB, vendita su Steam anche in Europa)? Nessuno è stato installato sul PC.

## Esito

| Addon | Costo e licenza | Blender dichiarato | Verdetto | Motivo |
|---|---|---|---|---|
| **Poly Haven** | asset CC0, gratis; addon 49 $ su Superhive, codice GPL | da 3.2 a 5.3 | **Sì agli asset**, addon non necessario | superfici con mappe di altezza e rugosità vere, HDRI per le luci di prova |
| **Auto UV** (AutoUV di Blender Procedural) | gratis, GPL | da 3.4 a 5.3 | No | 3/5 su 20 voti, adatto a oggetti semplici; abbiamo già `uv_xatlas.py` |
| **Easy HDRI** (Codeofart) | gratis, licenza non indicata | non indicato | No | comodità a mano nella vista 3D; i nostri render partono da script |
| **Realtime Materials** | demo gratis con 40 materiali; 35, 49 o 129 $ | da 3.0 a 5.0 | No | materiali procedurali: non passano in Godot senza bake; aspetto lontano dal nostro stile dipinto |
| **Alt Tab Ocean & Water** | gratis, GPL | da 4.0 a 4.5 | No | l'acqua del gioco è uno shader di Godot (D-053); utile solo per un filmato reso in Blender |
| **Buildify** 1.0 | gratis, uso commerciale ammesso, vietato rivendere il grafo | 3.2, fermo alla 1.0 | No | genera palazzi ripetitivi da moduli; i nostri kit seguono i concept |
| **UniRig** | MIT | non è un addon: Python 3.11 e CUDA | No sul PC | servono almeno 8 GB di memoria video, noi ne abbiamo 6; il successore SkinTokens ne chiede 14 |
| **Hunyuan3D** (pesi aperti) | licenza Tencent | non dipende da Blender | **Escluso** | la licenza esclude l'Unione Europea e vieta lì anche l'uso dei risultati |

## Nomi interpretati

"Real time materiale addon" = Realtime Materials for Blender. "Buldify" = Buildify. "Hunyuwan 3D" = Hunyuan3D. "Poly Heaven" = Poly Haven.
"Auto UV" è un nome comune a più prodotti: qui è AutoUV di Blender Procedural, il più vicino al nome. "Easy HDRI" è quello di
Codeofart; esiste anche Alt Tab Easy HDRI, a pagamento.

## Prove fatte (cloud, modulo `bpy` 5.3.1)

- L'addon Poly Haven 1.2.4 si registra senza errori in Blender 5.3.1. È l'ultima serie: dalla 5.4 serve la nuova estensione.
- Un materiale con rumore procedurale, esportato in GLB, arriva **senza colore né texture**. Dopo il bake la texture c'è.
  È il limite di ogni raccolta di materiali procedurali, Realtime Materials compresa.
- **Superficie di Poly Haven nella nostra catena.** `stacked_stone_wall` a 2K (Dimitrios Savva, CC0), con lo spostamento della sua mappa
  di altezza, resa in Blender: [confronto](poly-haven-prova-muro.jpg). Da sinistra: il nostro `surface_stone_wall` (ha solo colore e
  normale), l'originale, la stessa forma con il colore ammorbidito e portato sulla nostra tavolozza da uno script. La forma delle pietre
  è reale e il colore si avvicina al nostro stile, ma non basta: mancano i tratti dipinti. Non provata in Godot, nessun file aggiunto al gioco.
- Realtime Materials, Alt Tab Ocean, Buildify, AutoUV ed Easy HDRI **non sono stati provati**: si scaricano da Superhive o Gumroad,
  non raggiungibili dal cloud. Il giudizio viene dalle loro pagine. Per UniRig e Hunyuan3D decidono memoria e licenza.

## Attenzioni

- **Hunyuan3D.** L'esclusione europea riguarda i pesi aperti fatti girare in proprio. Per il servizio dentro Higgsfield vedi
  [licenze-modelli-3d](../licenze-modelli-3d/README.md).
- **UVgami**, alternativa ad Auto UV trovata durante la ricerca: l'addon è GPL, ma la licenza dei suoi motori vieta l'uso
  commerciale automatizzato (script, server, pipeline). Non va messo nella nostra pipeline.
- **Poly Haven.** Le superfici sono scansioni realistiche: si usano altezza, normale e rugosità come base, il colore va ridipinto
  nello stile del gioco. Niente texture fotografica messa così com'è. Le texture seguono la regola della memoria video.
  L'uso dell'API richiede uno User-Agent proprio.

## Fonti

Le voci "copia" sono pagine lette da una copia salvata nei giorni precedenti: prezzi e versioni possono essere cambiati.

- Poly Haven: [licenza](https://polyhaven.com/license) (copia), [API](https://polyhaven.com/our-api) (copia),
  [codice](https://github.com/Poly-Haven/polyhavenassets), [Superhive](https://superhivemarket.com/products/poly-haven-asset-browser/ratings?page=2) (copia)
- [Realtime Materials](https://superhivemarket.com/products/realtime-materials-for-blender) (copia): pagina di vendita
- [Alt Tab Ocean & Water](https://superhivemarket.com/products/alt-tab-water): pagina di vendita
- [Easy HDRI](https://codeofart.gumroad.com/l/EasyHDRI) (copia): pagina dell'autore
- [AutoUV](https://superhivemarket.com/products/free-addon-autouv/ratings) e [articolo di 80.lv](https://80.lv/articles/uv-unwrap-in-one-click-with-this-free-blender-add-on)
- [UVgami](https://github.com/DanielBoxer/UVgami): README e licenza dei motori, letta nel pacchetto 2.7.0
- [Buildify](https://paveloliva.gumroad.com/l/buildify) (copia): pagina dell'autore
- [UniRig](https://raw.githubusercontent.com/VAST-AI-Research/UniRig/main/README.md) (copia) e
  [SkinTokens](https://github.com/VAST-AI-Research/SkinTokens): README
- [Licenza di Hunyuan3D 2.1](https://gitserver.onethingai.com/ai-models/Hunyuan3D-2.1/raw/branch/main/LICENSE) (copia su un mirror) e
  [licenza 2.0 ufficiale](https://huggingface.co/tencent/Hunyuan3D-2/blob/main/LICENSE), già citata in
  [3d-blender-senza-crediti.md](../../tools/3d-blender-senza-crediti.md)
