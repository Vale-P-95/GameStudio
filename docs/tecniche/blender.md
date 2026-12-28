# Modelli, Blender e tavole

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Flow: code, stendardi e mantelli che ondeggiano
- **Che cosa fa:** Fa ondeggiare code, stendardi e mantelli in Blender senza muoverli a mano.
- **Stato:** in prova. Da tenere, provato su bonnacon e kelpie. Nessuna clip è ancora nel gioco.
- **Dove sta:** [README degli addon](../../tools/blender-addons/README.md). Scheda dalla PR 760.
- **Costo:** non misurato.
- **Fonte:** trovata.
- **Esito in breve:** da tenere per le code; per i panni ha vinto la simulazione
- **Come funziona:** l'addon aggiunge un'onda dalla base alla punta di una catena di ossa; il nostro script la cuoce nella clip.
- **Come si usa:** `tools/blender-addons/flow_sway.py <modello> <uscita> --bones tail_ --action Idle`.
- **Misurato:** il risultato cotto coincide con l'anteprima e resta uguale nel GLB.
- **Limiti:** effetto modesto se la coda si muove già. Il ciclo si chiude solo con un numero intero di onde (E-144); lo script lo fa da solo.

### Dal concept al modello di una creatura
- **Che cosa fa:** Il percorso che porta dalla tavola di una creatura al modello finito, partendo da quattro viste.
- **Stato:** strumento in uso.
- **Dove sta:** skill `fedelta-riferimento`, [tools/creature-pipeline.md](../tools/creature-pipeline.md). Scheda dalla PR 760.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** adattata.
- **Esito in breve:** quattro viste evitano fianchi inventati
- **Problema:** con una sola immagine il modello inventa retro e fianchi e tiene le ombre del disegno.
- **Come funziona:** tavola con quattro viste, base 3D di Higgsfield (Hunyuan), rifinitura in Blender. Il colore del concept si proietta solo sul corpo.
- **Limiti:** il volto resta quello della base: ridipingerlo lascia aloni e occhi doppi (E-22). Se è sbagliato si rigenera.

### Isole UV grandi con xatlas
- **Che cosa fa:** Stende la superficie di un modello generato in pochi pezzi grandi, invece di migliaia di schegge.
- **Stato:** strumento in uso. Nella pipeline delle creature.
- **Dove sta:** `tools/creature_pipeline/blender/uv_xatlas.py`. Scheda dalla PR 760.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** trovata.
- **Esito in breve:** niente migliaia di schegge
- **Problema:** lo strumento automatico di Blender spezza le mesh ridotte in migliaia di schegge.
- **Come funziona:** cerca le isole su una copia ammorbidita del modello. La testa può avere più dettaglio.

### Pietre ritagliate una per una
- **Che cosa fa:** Ritaglia le pietre dalla tavola una per una e le mette in rilievo.
- **Stato:** strumento in uso. Per mura, muretti a secco e fontana delle Pianure. Scheda completa in [Rilievo vero delle superfici](superfici.md#rilievo-vero-delle-superfici).
- **Dove sta:** `prototypes/rilievo-vero/rocce/spacca.py`.
- **Costo:** mesh da 5,4 a 3,7 MB, texture uguali (PR 737). Millisecondi non misurati.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/rilievo-suolo/muri-nel-gioco.jpg)
- **Esito in breve:** muri e fontana delle Pianure senza cuscini gonfi
- **Come funziona:** ogni pietra diventa un blocco a facce piane con spigoli rotti; la texture si proietta sui tre assi e si cuoce nelle UV che c'erano già.
- **Misurato:** in Godot: mesh da 5,4 a 3,7 MB, texture uguali (PR 737).
- **Limiti:** i muri di sostegno perdono carattere; i massi isolati aspettano un materiale. Va conservato il legame con le texture, altrimenti i muri escono bianchi (E-143).

### Modelli di Higgsfield per le tavole
- **Che cosa fa:** Dice quale modello usare per ogni tipo di tavola e quanto costa.
- **Stato:** strumento in uso. Muse per ambienti e oggetti, Seedream per la tavola finale delle creature.
- **Dove sta:** [confronto completo](../../assets/ai-generated/prompts/confronto-quattro-modelli-2026-12-24.md). Scheda dalla PR 760.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** trovata.
- **Esito in breve:** si resta su Muse: quasi pari, un ottavo del costo
- **Provato:** stesso prompt su quattro modelli, 20 crediti. GPT Image 2.6 è il più fedele, migliore su interni e dettagli; Muse è molto vicino e costa un ottavo. Nano Banana 3 è più piatto. FLUX 3.1 ha cambiato inquadratura nell'interno. È un giudizio di Claude.
- **Limiti:** con troppi riferimenti dello stesso oggetto tutti lo copiano.

### Modello grigio misurato come fonte unica
- **Che cosa fa:** Un modello semplice del porto, con le misure giuste, da cui partono scena, pianta e tavole.
- **Stato:** strumento in uso.
- **Dove sta:** [script](../../tools/blender/narrows_porto/), [tavole](../../assets/ai-generated/prompts/tavole-porto-narrows-2-2026-12-27.md). PR 887.
- **Costo:** nessuno nel gioco: è uno strumento. Zero crediti.
- **Fonte:** inventata.
- **Come funziona:** Modello grigio misurato in Blender come fonte unica: misure, controllo dei percorsi, pianta quotata e guida di inquadratura per le tavole.
- **Esito:** Trova gli errori prima di modellare (scala impossibile, pavimento mancante) senza crediti. Come guida per GPT funziona sulle viste ravvicinate; una vista d'insieme opposta a quella del riferimento viene ignorata.

### Camminata nel modello grigio
- **Che cosa fa:** Gira un video dentro il porto grigio, per provare spazi e percorsi prima di costruire.
- **Stato:** strumento in uso.
- **Dove sta:** [script](../../tools/blender/narrows_porto/). PR 887.
- **Costo:** nessuno nel gioco: è uno strumento. Un filmato di 56 secondi chiede circa 95 secondi di calcolo.
- **Fonte:** inventata.
- **Come funziona:** Camminata nel modello grigio: Blender esporta le maglie, three.js le disegna nel cloud senza scheda grafica, con telecamera in terza persona che evita i muri.
- **Esito:** 56 s a 1280x720 in circa 95 s di calcolo, zero crediti. Misura per quanto tempo il protagonista resta nascosto (massimo 0,20 s) e ha trovato due parapetti mancanti e un tramonto che dalla locanda non si vedeva. Le viste fisse servono da guida di inquadratura per le tavole.

### Scatti del modello grigio come guida delle tavole
- **Che cosa fa:** Dà al generatore di immagini l'inquadratura esatta da rispettare.
- **Stato:** strumento in uso. Passo fisso del piano.
- **Dove sta:** [guide](../../tools/blender/narrows_porto/guide/). PR 887.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Come funziona:** Scatti del modello grigio, senza personaggio, montati nella stessa griglia della tavola e allegati a GPT Image come unica fonte di inquadratura; la tavola approvata è l'unica fonte di aspetto.
- **Esito:** Nelle viste ad altezza giocatore inquadratura e aperture seguono la guida al primo tentativo; la vista dall'alto la segue meno e aggiunge una casetta. Con due immagini di aspetto molto simili alla guida, il riquadro più grande copia quelle.

### Manichino con pose come guida delle tavole
- **Che cosa fa:** Dà al generatore di immagini la posa esatta da disegnare.
- **Stato:** strumento in uso.
- **Dove sta:** [script](../../tools/blender/narrows_porto/manichino.js). PR 887.
- **Costo:** nessuno nel gioco: è uno strumento. Zero crediti.
- **Fonte:** inventata.
- **Come funziona:** Manichino con pose scritte come angoli (`manichino.js`), disegnato in griglia o dentro il porto grigio, come guida per le tavole di movimento.
- **Esito:** 25 pose, zero crediti. Camminata, corsa, salto e spada ricopiate al primo tentativo; la posa a testa in giù della capriola è stata ribaltata.

### Testo per tavole di armi come oggetto di scena
- **Che cosa fa:** Descrive un'arma come un oggetto, senza parole di combattimento, per non essere fermati dal controllo.
- **Stato:** strumento in uso.
- **Dove sta:** [testo 4 bis](../../assets/ai-generated/prompts/wren-definitive-2026-12-27.md). PR 887.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Come funziona:** Testo per tavole di armi scritto come oggetto di scena, senza parole di combattimento.
- **Esito:** Il primo testo della spada è stato fermato dal controllo di sicurezza di GPT Image; riscritto con la stessa forma e le stesse misure è passato al primo colpo.

### Concept di un luogo in due tempi
- **Che cosa fa:** Prima il solo testo, poi un ritocco con un elenco numerato di modifiche.
- **Stato:** strumento in uso.
- **Dove sta:** [porto medievale](../../assets/ai-generated/prompts/porto-narrows-medievale-2026-12-27.md). PR 887.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** provata.
- **Come funziona:** Concept di un luogo in due tempi: prima solo testo, un edificio per riga, poi ritocco con l'immagine scelta allegata e un elenco numerato di modifiche; seconda immagine allegata solo per l'usura dei materiali.
- **Esito:** Tiene inquadratura e posizioni, cambia solo ciò che è elencato. Al primo ritocco i materiali diventano troppo puliti: l'immagine più realistica allegata come riferimento di superficie li riporta indietro.

### Ritocco economico di una tavola
- **Che cosa fa:** Corregge solo un ritaglio della tavola con il modello economico.
- **Stato:** strumento in uso.
- **Dove sta:** [prova](../../assets/ai-generated/prompts/tavole-porto-narrows-2026-12-27.md). PR 887.
- **Costo:** 0,25 crediti invece di 2.
- **Fonte:** inventata.
- **Come funziona:** Ritocco economico di una tavola: Muse corregge l'originale di GPT, poi si ritagliano solo le zone chieste, riallineate e sfumate sull'originale.
- **Esito:** 0,25 crediti invece di 2; da solo Muse ha tolto anche la cesta della gru e spostato l'inquadratura di 11 pixel, con il ritaglio il resto è intatto. Muse non va bene per disegnare nuovi lati degli stessi edifici: cambia forme e piani.

### Addon e strumenti di Blender non adottati
- **Che cosa fa:** Elenco degli strumenti di Blender valutati e non adottati, con il motivo.
- **Stato:** scartata.
- **Dove sta:** [addon provati](../../tools/blender-addons/README.md), [otto addon valutati](../ricerche/addon-blender/README.md), [altri addon e skill](../ricerche/skill-video-e-addon/README.md). Scheda dalla PR 760.
- **Costo:** non misurato.
- **Fonte:** trovata.
- **Esito in breve:** da codice il risultato è piatto
- **HairMesh:** le ciocche generate da codice erano peggiori dei capelli attuali di Wren. Può servire a chi modella a mano.
- **Ucupaint:** da codice il risultato è piatto e non segue le pietre. Va bene solo per ritocchi a mano.
- **Sculta:** case più piatte che in Blender, niente texture né scheletri. Dettagli in fondo a [ERRORI.md](../ERRORI.md).
- **Marionette:** (Animatica, 59 $ una volta, Blender 5.0+, solo schede lette): si trascina mano, piede o bacino e il corpo segue. Scartato il 25/12 (Valerio): è pensato per il mouse e noi animiamo da script, è fatto per corpi umani e non risultano i quadrupedi. Da riprendere solo se Valerio vorrà animare Wren a mano (prima verificare lo scheletro). Fonti: [sito](https://animatica.ai/marionette), [Digital Production](https://digitalproduction.com/2026/10/21/animatica-marionette-blender-motion-editing/), [80.lv](https://80.lv/articles/new-blender-add-on-makes-character-posing-much-easier/).
- **MotionBricks:** (NVIDIA, [progetto](https://github.com/NVlabs/motionbricks), solo letto): genera fuori dal gioco un movimento umano tra pose date, da 0,6 a 1,9 s a 30 Hz, su scheletro SOMA o robot G1. Annotato e non provato per scelta di Valerio (25/12). Vuole una scheda NVIDIA con TensorRT (gli autori usano una RTX 4090), nessuna integrazione con Godot trovata, solo corpi umani. Codice Apache 2.0, pesi NVIDIA Open Model Agreement con uso commerciale; i movimenti di esempio sono solo per prove.
- **Solo valutati, non provati:** Auto UV (abbiamo xatlas), Easy HDRI, Realtime Materials (i materiali si perdono nel GLB), Alt Tab Ocean, Buildify, UniRig (vuole 8 GB di memoria video), UVgami, pesi aperti di Hunyuan3D (la licenza esclude l'Europa), Tweenery, Surface Weight Paint, BVH-Motion-Retargeter, Kimodo.
- **Provato: HairMesh:** scartata per ora. capelli peggiori di quelli di oggi.
- **Provato: Marionette (Animatica):** scartata per ora. Valerio, 25/12: non lo usiamo; serve se si anima a mano.
- **Provato: Sculta:** scartata per ora. niente texture né scheletri.

### Tavola illustrata sfocata come disposizione
- **Che cosa fa:** Usava la vecchia tavola sfocata per tenere le posizioni in un nuovo stile.
- **Stato:** scartata.
- **Dove sta:** [secondo test](../../assets/ai-generated/prompts/test-modelli-narrows-2-2026-12-27.md), [porto ripensato](../../assets/ai-generated/prompts/porto-narrows-ripensato-2026-12-27.md). PR 887.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Come funziona:** Tavola illustrata in grigio e sfocata come allegato di disposizione, quando si ridisegna un luogo in un altro stile.
- **Esito:** Tiene posizioni e inquadratura, ma anche le forme fiabesche delle case: a Valerio il risultato è sembrato un filtro sulla vecchia tavola. Se cambiano le forme, si parte dal solo testo, edificio per edificio.

### Controllo di una stanza prima di calcolarne la luce
- **Che cosa fa:** Trova da solo facce al rovescio, oggetti appesi al nulla, superfici stirate e fessure sul cielo.
- **Stato:** strumento in uso. Per le quattro stanze del porto.
- **Dove sta:** [controlla_stanza.py](../../tools/blender/narrows_porto/controlla_stanza.py), [pezzi_interni.py](../../tools/blender/narrows_porto/pezzi_interni.py).
- **Costo:** nessuno nel gioco.
- **Fonte:** inventata.
- **Esito in breve:** ha trovato difetti sfuggiti all'occhio
- **Problema:** tavole, botola e pesci erano neri nel motore e giusti in Blender (E-246); tre pareti della casa sparivano (E-248).
- **Come funziona:** raggi dal mezzo della stanza contano le facce viste al rovescio; i gruppi di pezzi che non toccano nient'altro sono segnalati; si misurano i pixel al metro nelle due direzioni. `raddrizza` gira i pezzi chiusi con volume negativo.
- **Come si usa:** prima di ogni calcolo della luce.
