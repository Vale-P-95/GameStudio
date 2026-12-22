# Ricerca di tecniche utili per Godot (22/12/2026)

Richiesta di Valerio: leggere gli articoli di [Digital Production](https://digitalproduction.com/category/articles/) e cercare nei principali siti di sviluppo Godot, Reddit compreso. È una ricerca: il gioco non è stato modificato.

## Proposte, in ordine di valore

Sforzi stimati a occhio, non misurati.

### 1. Universal Animation Library 2 per le mosse di Wren
- **Cosa migliora:** oltre 130 clip umanoidi (combo da mischia, parkour, vita civile per i paesani), della stessa famiglia delle clip che Wren ha già. Le clip nuove di Wren sono state prese da Higgsfield a 8 crediti l'una ([wren-animazioni.md](../../design/art/wren-animazioni.md)) perché la libreria non si raggiungeva dal cloud.
- **Sforzo:** medio-piccolo (scaricare, provare le clip, portarle sul rig). Serve il PC di Valerio, con il suo sì al download.
- **Costo e licenza:** CC0. La versione Standard è gratuita e ne contiene una parte (circa il 70% secondo Digital Production); il resto e il `.blend` sono a pagamento.
- **Link:** [pagina della libreria](https://quaternius.com/packs/universalanimationlibrary2.html).

### 2. IK integrata di Godot per piedi e zampe
- **Cosa migliora:** piedi di Wren e zampe delle creature appoggiati su pendii e gradini. `LimitAngularVelocityModifier3D` limita gli scatti di rotazione, in linea con il criterio 1 della [guida alle animazioni](../../design/art/guida-animazioni.md). In `src/` non ho trovato nodi IK.
- **Sforzo:** medio (`TwoBoneIK3D` più un raggio verso il terreno per arto). La documentazione dell'articolo di lancio non copre l'appoggio dei piedi: va provato.
- **Costo e licenza:** nullo, fa parte di Godot (MIT).
- **Link:** [annuncio IK di Godot 4.6](https://godotengine.org/article/inverse-kinematics-returns-to-godot-4-6/).

### 3. Controllo degli scatti da compilazione degli shader, e Shader Baker
- **Cosa migliora:** niente blocchi la prima volta che compare un nemico o un effetto. Il debugger ha contatori delle pipeline compilate (Mesh, Surface, Draw): si può verificare subito. MSAA, sonde riflesso ed effetti simili vanno presenti già al caricamento. Lo Shader Baker si attiva nelle opzioni di esportazione e riduce l'attesa all'avvio; nel repo non c'è ancora `export_presets.cfg`, quindi oggi non si esporta.
- **Sforzo:** piccolo (verifica con i contatori), piccolo-medio (preset di esportazione; lo Shader Baker in CI senza scheda video va provato).
- **Costo e licenza:** nullo.
- **Link:** [documentazione 4.7](https://docs.godotengine.org/en/4.7/tutorials/performance/pipeline_compilations.html), [Godot 4.5](https://godotengine.org/releases/4.5/).

### 4. Mesh2Motion per rig e clip delle creature
- **Cosa migliora:** la nostra pipeline produce per i quadrupedi `Idle`, `Walk` e `Run`. Mesh2Motion offre rig e clip anche per uccelli, draghi, ragni, serpenti e volpi, in GLB.
- **Sforzo:** medio; la qualità sulle nostre creature non è provata.
- **Costo e licenza:** gratuito; clip CC0 secondo GameFromScratch. **Licenza del codice non verificata** (conta solo se lo integrassimo).
- **Link:** [articolo](https://gamefromscratch.com/mesh2motion-free-open-source-animation-app/).

### 5. OpenVAT per stormi, rane e folle lontane
- **Cosa migliora:** animazioni "cotte" in texture, così centinaia di copie si muovono con un solo MultiMesh.
- **Sforzo:** medio (componente Blender più shader in Godot, senza importatore dedicato). Da fare solo quando serve una folla.
- **Costo e licenza:** gratuito; il componente Blender è GPL-3.0, resta uno strumento di lavoro e non va nel gioco.
- **Link:** [componente](https://extensions.blender.org/add-ons/openvat/).

### 6. Stencil per vedere Wren dietro canne e muri
- **Cosa migliora:** sagoma o foro di visibilità quando la camera perde Wren. Integrato da Godot 4.5.
- **Sforzo:** medio-piccolo, da provare con i nostri materiali e il contorno seppia.
- **Costo e licenza:** nullo.
- **Link:** [Godot 4.5](https://godotengine.org/releases/4.5/).

## Valutato e non proposto
- **Cascadeur gratuito:** vieta l'uso commerciale e non esporta FBX ([FAQ](https://cascadeur.com/help/faq)).
- **Pacchetti di shader toon, contorno, erba e acqua** (itch.io, godotshaders): abbiamo già shader nostri nello stesso stile (D-053).
- **Motion matching** (per esempio [GuilhermeGSousa/godot-motion-matching](https://github.com/GuilhermeGSousa/godot-motion-matching), MIT): serve molto più materiale animato di quello che abbiamo.
- **GodotSteam:** servirà per Steam, che è rimandato.
- **Novità di Godot 4.7** come `AreaLight3D` e uscita HDR: nessun bisogno attuale.

## Copertura e limiti
- **Digital Production, categoria Articles:** 424 articoli. Ho scorso titolo e sommario dei primi 270, solo il titolo dei 154 più vecchi (2013-2023) e cercato parole chiave nel testo di tutti. Ne ho letti per intero o in buona parte 7. **Non li ho letti tutti:** sono circa 6 milioni di caratteri, quasi tutti su video, cinema, monitor e colore.
- In quella categoria nessun articolo nomina Godot. Il sito ha notizie su Godot fuori categoria: ne ho visti titoli e inizi (per esempio Material Maker, Terrain3D, Universal Animation Library).
- **Reddit non consultato:** il browser ha rifiutato l'accesso al sito e non l'ho aggirato. Se Valerio incolla dei link o il testo di un thread, lo valuto.
- **Altri siti:** sito e documentazione Godot, forum ufficiale, Asset Store, godotshaders, GitHub, GameFromScratch, 80.lv, itch.io, con ricerche mirate; non è una lettura completa di questi siti.

## Verifica delle fonti (22/12/2026)

| Affermazione | Esito | Fonte (titolo e indirizzo) | Nota o correzione |
| --- | --- | --- | --- |
| UAL2: oltre 130 clip, CC0, Standard gratuita parziale | confermato | [Quaternius](https://quaternius.com/packs/universalanimationlibrary2.html) | La quota del 70% viene solo da Digital Production |
| Nuovi nodi IK in Godot 4.6 | confermato | [godotengine.org](https://godotengine.org/article/inverse-kinematics-returns-to-godot-4-6/) | |
| Contatori delle pipeline e funzioni che ricompilano | confermato | [docs.godotengine.org 4.7](https://docs.godotengine.org/en/4.7/tutorials/performance/pipeline_compilations.html) | |
| Shader Baker si attiva all'esportazione | confermato | [Godot 4.5](https://godotengine.org/releases/4.5/) | Il guadagno di 20 volte citato riguarda una demo su Metal e D3D12 |
| Mesh2Motion: clip CC0, export GLB | confermato | [GameFromScratch](https://gamefromscratch.com/mesh2motion-free-open-source-animation-app/) | Fonte secondaria; licenza del codice non verificata |
| OpenVAT GPL-3.0, Blender 4.2+ | confermato | [Blender Extensions](https://extensions.blender.org/add-ons/openvat/) | |
| Cascadeur Free senza uso commerciale | confermato | [FAQ Cascadeur](https://cascadeur.com/help/faq) | |
