# Addon Blender e skill nuove, YouTube e Reddit

Ricerca del 25/12/2026, chiesta da Valerio: cosa non abbiamo ancora che può migliorare grafica e animazioni, e come
leggere video YouTube e post di Reddit. Niente è stato installato nel progetto o sul PC. Gli otto addon già valutati sono in
[../addon-blender/README.md](../addon-blender/README.md).

## YouTube

| Via | Cosa dà | Costo | Stato |
|---|---|---|---|
| **Browser integrato dell'app Claude sul PC** | trascrizione, descrizione, capitoli, commenti, fotogrammi con uno screenshot | gratis | **Provato, funziona.** Serve il PC acceso con l'app aperta; la pubblicità va attesa |
| [claude-video `/watch`](https://github.com/bradautomates/claude-video) (MIT) | fotogrammi scelti e sottotitoli, oppure risposta di Gemini sul video | gratis | Letta, non eseguita. Con yt-dlp va installata sul PC. Con Gemini serve una chiave gratuita di Google AI Studio e il link va a Google (fino a 8 ore di video al giorno) |
| [watch-video](https://github.com/marwanm7moud/watch-video) (MIT) | come sopra, tutto in locale, con OCR | gratis | Letta, non eseguita. Scarica un modello di circa 650 MB se mancano i sottotitoli |
| Analisi video di Higgsfield | risposta o storyboard da un link YouTube | crediti | Non provata: saldo 190,67 il 25/12, con priorità ai video per le animazioni |

Dal cloud, senza PC: la pagina di YouTube si apre ma yt-dlp è fermato dal controllo anti-bot. Non va aggirato.

## Reddit

Oggi non c'è una via da installare.

- Il browser integrato rifiuta il sito e il cloud non lo raggiunge.
- Reddit non accetta nuove richieste di accesso all'API dal 31/10/2026 e chiude l'API pubblica a marzo 2027
  ([TechRepublic](https://www.techrepublic.com/article/news-reddit-rss-public-api-shutdown/)).
- Le skill che promettono di leggerlo lo stesso non sono proposte.
- Resta: Valerio incolla il testo o uno screenshot del thread.

## Skill per Blender

| Skill | Cosa aggiunge | Parere |
|---|---|---|
| [keyframe-coach](https://github.com/Guilherme-M-Mateus/keyframe-coach) (MIT) | 12 principi per i giochi e un controllo automatico delle clip: piedi che scivolano, giunte dei cicli, rotazioni che saltano, chiavi lineari | **La più utile.** Lo script di controllo è di sola lettura e non usa la rete (letto tutto). Non eseguito |
| [blender-procedural-animation-skill](https://github.com/remi-kailli/blender-procedural-animation-skill) (MIT) | metodo di regia e animazione tutto in Python: pose chiave, peso, arti, mani e contatti, revisione | Utile il metodo per corpo e mani. Il flusso completo usa molti agenti: costa token. Non eseguito |
| [blender-game-skills](https://github.com/majidmanzarpour/blender-game-skills) | image-to-3D | L'abbiamo già, identica |
| [claude-blender-skills](https://github.com/mromidev/claude-blender-skills) (MIT) | filmati e foreste in Blender | Non serve al gioco |

## Addon per Blender

Tutti GPL o MIT: si possono usare per un gioco venduto. **Nessuno è stato provato.**

| Addon | A cosa ci servirebbe | Parere |
|---|---|---|
| Flow (extensions.blender.org, gratis) | ondeggiamento di code, mantelli, stendardi, rampicanti, cotto in fotogrammi chiave | Da provare |
| [Ucupaint](https://github.com/ucupumar/ucupaint) (GPL) | livelli di pittura per ritoccare le texture dipinte | Da provare, lavoro in parte a mano |
| [HairMesh](https://github.com/riel-gab/hairmesh) (GPL, Blender 5.1+) | capelli stilizzati per Wren e i paesani | Da provare su un solo personaggio |
| [Tweenery](https://github.com/veymasriahrad1987/tweenery-anim), [Surface Weight Paint](https://github.com/yukinashiGG/blender-surface-weight-paint) | ritocco a mano di animazioni e pesi | No: lavoriamo da script |
| [BVH-Motion-Retargeter](https://github.com/BacteriaJun/BVH-Motion-Retargeter) (MIT) | retargeting di mocap | No: abbiamo già i nostri script |
| Kimodo Blender Bridge | animazioni da testo | No: chiede 8 GB di memoria video |

## Fonti

Ricerca di GitHub (stelle, licenze, date dai metadati); due video di InspirationTuts letti con il browser
([gratuiti](https://www.youtube.com/watch?v=7KofvgrtesM), [2026](https://www.youtube.com/watch?v=9h0R2046FCM));
[Gemini, comprensione video](https://ai.google.dev/gemini-api/docs/video-understanding) (copia del 02/11/2026);
[guida di Cinevva agli addon](https://app.cinevva.com/guides/best-blender-addons-game-developers) (copia).
