# Addon Blender e skill nuove, YouTube e Reddit

Ricerca del 25/12/2026, chiesta da Valerio: cosa non abbiamo ancora che può migliorare grafica e animazioni, e come
leggere video YouTube e post di Reddit. Niente è stato installato sul PC. Su richiesta di Valerio, poi, `keyframe-coach` è stata aggiunta al progetto (vedi la prova sotto). Gli otto addon già valutati sono in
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
| [keyframe-coach](https://github.com/Guilherme-M-Mateus/keyframe-coach) (MIT) | 12 principi per i giochi e un controllo automatico delle clip: piedi che scivolano, giunte dei cicli, rotazioni che saltano, chiavi lineari | **Aggiunta al progetto** il 25/12 (commit 9d21312). Lo script di controllo è di sola lettura e non usa la rete. Provata, vedi sotto |
| [blender-procedural-animation-skill](https://github.com/remi-kailli/blender-procedural-animation-skill) (MIT) | metodo di regia e animazione tutto in Python: pose chiave, peso, arti, mani e contatti, revisione | Utile il metodo per corpo e mani. Il flusso completo usa molti agenti: costa token. Non eseguito |
| [blender-game-skills](https://github.com/majidmanzarpour/blender-game-skills) | image-to-3D | L'abbiamo già, identica |
| [claude-blender-skills](https://github.com/mromidev/claude-blender-skills) (MIT) | filmati e foreste in Blender | Non serve al gioco |

## Prova di keyframe-coach sulle clip (25/12/2026)

Modulo `bpy` 5.3.1 nel cloud: 66 clip di Wren (`char_wren_blade_combat.glb`), cavallo d'acqua (kelpie, 6), bonnacon (6), Humbaba (17).
Nessuna rotazione ribaltata e nessuna chiave di scala.

| Cosa | Misura | Quanto fidarsi |
|---|---|---|
| Zoccoli e piedi sotto il terreno in camminata e corsa | kelpie 6-7 cm, bonnacon 5-6 cm, Humbaba 5-6 cm (corsa stanca) | Alto: a riposo stanno a quota zero. Da guardare nel gioco, che può correggere l'appoggio |
| Appoggio irregolare in camminata (il piede accelera e rallenta mentre tocca terra) | Humbaba da 3 a 25 cm per fotogramma; anche kelpie, bonnacon, Wren in jog e sprint | Indizio: può far sembrare che i piedi scivolino. Da guardare nel gioco |
| `Climb_Loop` di Wren non torna al punto di partenza | anche 8,6 cm più in alto, avambraccio 10,9 cm | Da guardare: può essere la salita voluta, o uno scatto a ogni ciclo |
| `Crouch_Fwd_Loop` di Wren | 1,8 cm di stacco sul piede | Piccolo, da correggere quando si tocca la clip |

Falsi allarmi sulle nostre clip: le righe `INTERPOLATION` (le chiavi di un GLB importato sono tutte lineari); le giunte sotto 1 cm nei
cicli da fermi; `Move_Jump_Run` e `Move_Land_Run`, che non sono cicli ma hanno "Run" nel nome; il piede "che scivola" di 5 mm da fermi.
Il file di combattimento di Wren non contiene la mesh: i controlli sul terreno usano le ossa e valgono meno.

## Addon per Blender

Tutti GPL o MIT: si possono usare per un gioco venduto. **Nessuno è stato provato.**

| Addon | A cosa ci servirebbe | Parere |
|---|---|---|
| [Flow](https://github.com/festivities/Flow) (GPL, gratis) | ondeggiamento di code, mantelli, stendardi, rampicanti, cotto in fotogrammi chiave | Provato il 25/12: tenere |
| [Ucupaint](https://github.com/ucupumar/ucupaint) (GPL) | livelli di pittura per ritoccare le texture dipinte | Provato il 25/12: solo per ritocchi a mano |
| [HairMesh](https://github.com/riel-gab/hairmesh) (GPL, Blender 5.1+) | capelli stilizzati per Wren e i paesani | Provato il 25/12: non adottare ora |
| [Tweenery](https://github.com/veymasriahrad1987/tweenery-anim), [Surface Weight Paint](https://github.com/yukinashiGG/blender-surface-weight-paint) | ritocco a mano di animazioni e pesi | No: lavoriamo da script |
| [BVH-Motion-Retargeter](https://github.com/BacteriaJun/BVH-Motion-Retargeter) (MIT) | retargeting di mocap | No: abbiamo già i nostri script |
| [Marionette](https://animatica.ai/marionette) (Animatica, 59 $, licenza per fatturato sotto 100.000 $ l'anno, rimborso 30 giorni) | posare e correggere animazioni trascinando mani, piedi e bacino; lavora in locale senza scheda video | No per ora (Valerio, 25/12): si usa a mano, è per corpi umani; solo schede lette. Fonti anche [Digital Production](https://digitalproduction.com/2026/10/21/animatica-marionette-blender-motion-editing/) e [80.lv](https://80.lv/articles/new-blender-add-on-makes-character-posing-much-easier/) |
| Kimodo Blender Bridge | animazioni da testo | No: chiede 8 GB di memoria video |

### Da provare quando riprendono le animazioni

Segnalati da Valerio il 26/12/2026, rimandati da lui a quando riprenderanno le animazioni. **Solo schede lette, nessuno installato o provato.** Per tutti va controllato che funzionino con Blender 5.3.

**Da dove partire:** Bone Animation Copy Tool, su una sola clip di Wren, a confronto con il nostro script di retargeting (`tools/mocap/studio/retarget/`). Si adotta solo se il risultato è migliore. Gli altri due per ora si lasciano.

| Addon | A cosa serve | Limiti |
|---|---|---|
| 1. [Bone Animation Copy Tool](https://extensions.blender.org/add-ons/bone-animation-copy-tool/) (GPL, gratis) | copia un'animazione da uno scheletro a un altro, corregge le rotazioni e tiene mani e piedi a contatto: per portare su Wren e sui paesani movimenti di altre fonti | gli abbinamenti fra le ossa si fanno in gran parte a mano; un nostro script fa già questo lavoro; poche recensioni |
| 2. [Trajectory Anim](https://extensions.blender.org/add-ons/trajectory-anim/) (GPL, gratis) | muove un oggetto o un osso lungo una linea disegnata, con una seconda linea per il ritmo: uccelli, pesci, barche | poco adatto a camminate e corpi; pensato per chi disegna a mano, per i percorsi semplici basta il codice; poche recensioni |
| 3. [In-Place Animation Tool](https://github.com/tijeyoff/inplace-anim-tool) (GPL 3.0, versione 1.0.1 secondo la sua pagina) | toglie l'avanzamento da una camminata, che poi muove il gioco, e conserva l'altezza da terra: per clip scaricate o ricavate da video | il nostro script lo fa già con l'opzione `--in-place`; la pagina dichiara Blender da 3.0 a 4.5 e oltre, la 5.3 non è citata |

La licenza GPL riguarda l'addon, non le animazioni che ci si fanno.

Versioni, licenze, prove con prima e dopo e parere: [tools/blender-addons/README.md](../../../tools/blender-addons/README.md).

## Fonti

Ricerca di GitHub (stelle, licenze, date dai metadati); due video di InspirationTuts letti con il browser
([gratuiti](https://www.youtube.com/watch?v=7KofvgrtesM), [2026](https://www.youtube.com/watch?v=9h0R2046FCM));
[Gemini, comprensione video](https://ai.google.dev/gemini-api/docs/video-understanding) (copia del 02/11/2026);
[guida di Cinevva agli addon](https://app.cinevva.com/guides/best-blender-addons-game-developers) (copia).
