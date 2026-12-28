# Know-how: tecniche trovate, provate, usate e inventate

Richiesto da Valerio il 24/12/2026 ed esteso il 25/12/2026. Qui si registra **ogni tecnica o strumento**, dentro e fuori Godot: che cos'è, da dove viene, come funziona, com'è andata. Anche ciò che è stato scartato, così nessuno lo rifà.

Gli **errori e le correzioni** stanno in [ERRORI.md](ERRORI.md): qui si cita solo il numero (E-nn).

**In questa pagina:** [tabella](#tabella-stato-al-25122026) · [nel gioco](#tecniche-nel-gioco) · [pronte ma spente](#tecniche-pronte-ma-spente) · [in prova](#tecniche-in-prova) · [Blender e modelli](#blender-modelli-e-immagini) · [strumenti di misura](#strumenti-per-misurare-e-controllare) · [scartate](#scartate) · [trovate, da provare](#trovate-non-ancora-provate) · [come si aggiorna](#quando-si-aggiorna)

## Tabella (stato al 25/12/2026)

**Origine.** *Trovata*: tecnica o strumento di altri, usato com'è. *Adattata*: idea nota, riscritta per il nostro gioco. *Inventata*: costruita da noi. È un nostro giudizio: non abbiamo verificato che nessun altro l'abbia già fatta.

**Stato.** *In uso*: agisce nel gioco, o lo strumento si usa. *Spenta*: il codice è in `main` ma non agisce. *In prova*: prototipo o ramo aperto. *Scartata*: provata e abbandonata.

### Luce, superfici e ambiente

| Tecnica | Origine | Stato | Perché, in breve | Dettagli |
|---|---|---|---|---|
| Collaudatore nel cloud con OpenGL invece della scheda simulata | provata | in uso | con lavapipe il controllo degli oggetti supera i 16 GB in Cedar Deep e Hollow Plains; con OpenGL passa | [README del collaudatore](../tools/godot/playtester/README.md) |
| Oggetti sospesi cercati nella scena (scatole che non arrivano a terra né a un appoggio) | inventata | scartata | quasi tutti falsi allarmi: sfondi, ghiaccio sull'acqua, cose appese a muri più grandi di 25 m | — |
| Suoli cuciti dalle tavole | adattata | in uso | terreni vicini alle tavole e più leggeri | [scheda](#suoli-cuciti-dalle-tavole-approvate) |
| Libreria di 99 materiali 3D | adattata | in uso in parte | suolo di molte terre, rupi e massi; i pezzi modulari non sono ancora montati | [scheda](#libreria-di-materiali-3d) |
| Un solo lettore audio per tutte le tende (e uno per le api) | inventata | in uso | il suono va al pezzo mosso più vicino e sfuma prima di spostarsi: una terra intera costa tre lettori | `src/levels/audio/air_sounds.gd` |
| Suono di una linea (crepaccio) che scorre sotto chi ascolta | inventata | in uso | un solo lettore sta nel punto della linea più vicino e lo segue: niente catena di lettori lungo 200 m | `src/levels/audio/air_sounds.gd` (`add_crack`) |
| Fasi dei colpi di un gesto prese dallo script che lo anima | inventata | in uso | la mano più veloce dà un solo momento per giro; i gesti hanno da 2 a 7 colpi e le loro fasi sono già scritte nello script Blender | `src/gameplay/villagers/work_sounds.gd` (`STROKES`) |
| Varianti di un suono che piace, ricavate dal suono stesso | provata | in uso | rigenerare con un prompt nuovo cambia carattere (due lotti scartati); altezza, durata e sovrapposizione dei file buoni, o lo stesso prompt con lo spettro portato su quello di partenza, restano vicini | `assets/ai-generated/prompts/audio-lotto-2026-12-26-5.md` |
| Colle di zolla: erba sui pendii ripidi | inventata | in uso | un colle resta erboso anche a 60 gradi e la rupe esce solo dove è a picco, senza toccare altezze né modelli | [scheda](#colle-di-zolla) |
| Atlante con volume per gli edifici | inventata | in uso | intonaci, pietre, tavole e tetti di tutte le case si scavano e si fanno ombra senza toccare un modello | [scheda](#atlante-con-volume-e-rocce-della-libreria) |
| Roccia della libreria sotto la tinta di un masso | inventata | in uso | rupi, massi e sassi prendono grana e fratture vere e tengono i colori della terra | [scheda](#atlante-con-volume-e-rocce-della-libreria) |
| Base del masso che prende la terra | trovata | in uso | bordo irregolare di polvere e ombra di contatto, nessuna memoria | [prova](ricerche/video-youtube/prove/roccia_al_suolo.md) |
| Suoni misurati nel gioco vero, senza schermo | provata | in uso | un registratore per bus, Wren messo accanto a chi lavora, volume del gesto contro l'ambiente; si lancia come scena, perché con `-s` i caricamenti automatici mancano e Wren non si compila | `/mnt/project-files/audio/prova-gioco/` |
| Suono d'ambiente su un bus di prova, registrato insieme all'ambiente e alla musica | provata | in uso | dice di quanti dB un suono della scena sta sopra o sotto il sottofondo a 9 m da Wren, per tutte le terre in pochi minuti | `/mnt/project-files/audio/prova-ambienti/` |
| Rilievo vero: pietre ritagliate | adattata | in uso | muri e fontana delle Pianure senza cuscini gonfi | [scheda](#pietre-ritagliate-una-per-una) |
| Rilievo vero: suolo | adattata | spenta | cambia a colpo d'occhio; manca la misura sul PC | [scheda](#rilievo-vero-delle-superfici) |
| Superfici proprie di Stillmere | adattata | in uso | ogni terra ha le sue superfici | [scheda](#superfici-proprie-di-stillmere) |
| Nuvole cotte con volume vero | adattata | in uso | cumuli, veli e nubi cariche come nelle tavole, meno conti di prima | [scheda](#nuvole-e-sfondi-lontani-cotti-con-la-luce) |
| Nuvole una per una che nascono, viaggiano e si sciolgono | inventata qui | in uso | un cielo mai uguale, senza volumi calcolati nel gioco | [scheda](#nuvole-che-vivono) |
| Sole e luna rotondi in tutto lo schermo | inventata qui | in uso | un obiettivo largo non li allunga più a uovo ai bordi, senza costo misurabile | [scheda](#sole-e-luna-rotondi) |
| Striscia di nuvole cotta attorno all'orizzonte | inventata qui | scartata il 27/12 | la stessa striscia sei volte e quasi ferma: una tavola dipinta | [scheda](#nuvole-che-vivono) |
| Sfondi lontani cotti con rilievo vero | adattata | in uso | catene, rupi e boschi fino a 24 km senza un triangolo | [scheda](#nuvole-e-sfondi-lontani-cotti-con-la-luce) |
| Guglie scolpite, ritratti di alberi veri e costruzioni del kit a mezza distanza | adattata | in uso | il vuoto di Eight Vales ha roccia, cedri e una fortezza veri a 200-700 m, con meno triangoli di prima | [scheda](#mezza-distanza-scolpita) |
| Umore di luce delle stanze | inventata | in uso | giorno e notte diversi, sole dalle finestre e angoli freddi in 115 stanze senza una luce in più | [scheda](#umore-di-luce-delle-stanze) |
| Tavolozza della terra | adattata | in uso | ombre, contrasto e colori verso le tavole, una lettura per punto | [scheda](#tavolozza-della-terra) |
| Sfumature senza bande (debanding) | trovata | in uso | un'impostazione di Godot; il cielo l'aveva già, il resto no | [scheda](#sfumature-senza-bande) |
| Luce d'ombra dal cielo dipinto | adattata | in uso | l'ombra prende azzurro da sopra e colore del suolo da sotto | [scheda](#luce-dombra-dal-cielo-dipinto) |
| Cortecce con rilievo inciso nel tronco | adattata | in uso | tutti gli alberi di `trees/` rifatti, 34 ricette, 30 cortecce nel gioco; millisecondi non misurati | [scheda](#cortecce-con-rilievo-inciso-nel-tronco) |
| Chiome a rametti dal bordo ritagliato | inventata | in uso | chiome piene senza buchi né legno nudo, rametti veri al posto delle cupole di carta; millisecondi non misurati sul PC | [scheda](#chiome-a-rametti-dal-bordo-ritagliato) |
| Toni di luce, ombra e singola foglia nelle chiome | inventata | in uso | chiome non più di un solo verde, coste e tessuto leggibili da vicino; millisecondi da misurare sul PC | [scheda](#toni-di-luce-ombra-e-singola-foglia-nelle-chiome) |
| Luce del cielo che sa che cosa la copre | adattata | spenta | resa approvata; PR 720 aspetta la misura sul PC | [scheda](#luce-del-cielo-che-sa-che-cosa-la-copre) |
| Luce che attraversa chiome e prato | adattata | spenta | netta da vicino e a mezzogiorno; costo non misurato | [scheda](#luce-che-attraversa-i-materiali) |
| Luce nelle stoffe | adattata | in prova | sette pezzi pronti | [scheda](#luce-nelle-stoffe) |
| Ombre morbide che non tremano | inventata | in uso | bordi sfumati a ogni distanza e sole che gira a ogni fotogramma, senza letture in più | [scheda](#ombre-morbide-che-non-tremano) |
| Ombre d'orizzonte | adattata | spenta | ombre lontane con meno disegni; costo non misurato | [scheda](#ombre-dorizzonte) |
| Ciuffi e conche nel prato | adattata | spenta | scelta da Valerio; si accende dopo la misura in QHD | [scheda](#ciuffi-e-conche-nel-prato) |
| Chiome come volumi | adattata | spenta | scelta da Valerio; si accende dopo la misura in QHD | [scheda](#chiome-come-volumi) |
| Ombre di contatto | adattata | spenta | da vicino i fili d'erba sfarfallano | [scheda](#ombre-di-contatto) |
| Micro-ombre a terra e prato più fermo | adattata | in prova | prato migliorato; micro-ombre mai avviate | [scheda](#prato-più-fermo-e-micro-ombre-a-terra) |
| Geometria fitta da vicino | adattata | in prova | suolo delle Pianure e pelle del Tarantasio cambiano a colpo d'occhio; costo non misurato | [scheda](#geometria-che-si-infittisce-da-vicino) |
| Raggi dipinti che seguono il sole | inventata | in uso | coni leggeri che puntano sempre al sole disegnato in cielo e si allungano quando è basso (`light_shafts.gd`); prima avevano un angolo fisso e non tornavano | Cedar Deep, qualità bassa compresa |
| Aria con volume e nebbia | adattata | nel gioco a Cedar Deep, spenta | raggi e profondità netti; sul PC costava 2,3 ms in QHD, troppo: alleggerita, da rimisurare | [scheda](#aria-con-volume) |
| Acqua viva | adattata | in prova | funziona in una scena a parte; costo non misurato | [scheda](#acqua-viva) |
| Riva ferma e acqua limpida | inventata | in uso | la riva non avanza più di metri, il fondale si vede e il bordo si scioglie; costo sul PC da misurare | [scheda](#riva-ferma-e-acqua-limpida) |
| Acqua senza copia dello schermo | adattata | in uso | fiumi, sorgenti e polle senza specchio non pagano più lo specchio | [scheda](#acqua-senza-copia-dello-schermo) |
| Torrente a pozze e salti | adattata | in uso | il Cedar Run scende a gradini fra massi veri, come nelle tavole | [scheda](#torrente-a-pozze-e-salti) |
| Grotta nella roccia scolpita | inventata | in uso | una grotta con volta, dove si entra a piedi, dentro una terra all'aperto | [scheda](#grotta-nella-roccia-scolpita-dentro-una-terra-allaperto) |
| Aggiungere un luogo senza spostare il bosco | inventata | in uso | un sentiero o un oggetto nuovo non rimescola gli alberi già approvati | [scheda](#aggiungere-un-luogo-senza-spostare-il-bosco) |
| Radure morbide nella semina | inventata | in uso | una polla sta fra le radici di un cedro senza far sparire i cedri attorno | [scheda](#radure-morbide-nella-semina) |
| Meteo vivo | adattata | in prova | coerente, ma forse troppo caro | [scheda](#meteo-vivo) |
| Fumo illuminato da sei lati | adattata | spenta | bello in controluce, quasi uguale negli altri casi | [scheda](#fumo-illuminato-da-sei-lati) |
| Impronte su neve e fango | adattata | spenta | il terreno non le legge ancora | [scheda](#impronte-su-neve-e-fango) |
| Orme disegnate lungo i giri dei paesani | inventata | in uso a Floe | le piste dicono dove si cammina, senza calcoli mentre si gioca | [scheda](#orme-disegnate-lungo-i-giri-dei-paesani) |
| Erba che sente chi passa | adattata | spenta | manca la prova in uno scontro vero | [scheda](#terreno-che-sente-chi-passa) |
| Acqua sotto un villaggio | adattata | in uso | palafitte con i piedi nell'acqua | [scheda](#acqua-sotto-un-villaggio) |

### Fluidità e memoria

| Tecnica | Origine | Stato | Perché, in breve | Dettagli |
|---|---|---|---|---|
| Compressione BC7 delle texture | trovata | in uso | evita il crash di memoria, sulle copie dove è stata lanciata | [scheda](#compressione-bc7-delle-texture-dei-modelli) |
| Ombra del sole con metà letture | adattata | in uso | 0,6-1,4 ms in meno sul PC | [scheda](#ombra-del-sole-con-metà-letture) |
| Dissolvenza in lontananza | adattata | in uso | niente più comparse a blocchi | [scheda](#dissolvenza-in-lontananza) |
| Stesso punto di misura per i dettagli | inventata | in uso | le case non spariscono correndo | [scheda](#stesso-punto-di-misura-per-i-livelli-di-dettaglio) |
| Cambio in dissolvenza fra modello vicino e lontano | inventata | in uso | case, rocce, oggetti e persone non cambiano più modello in un fotogramma | [scheda](#cambio-in-dissolvenza-fra-modello-vicino-e-lontano) |
| Scambio di terra con le raccolte svuotate | inventata | in uso | due terre mai in memoria insieme; sul PC da misurare | [scheda](#scambio-di-terra-con-le-raccolte-svuotate) |
| Vernici di una terra preparate in caricamento | adattata | in uso | nessun fermo la prima volta che si incontra una vernice | [scheda](#vernici-di-una-terra-preparate-in-caricamento) |
| Luce che scivola nei momenti della trama | inventata | in uso | sole, cielo e pioggia non cambiano più in un fotogramma | [scheda](#luce-che-scivola-nei-momenti-della-trama) |
| Effetti preparati in caricamento | adattata | in uso | evita lo scatto al primo effetto; non misurato | [scheda](#effetti-preparati-in-caricamento) |
| Erba: ciuffi invisibili saltati | adattata | in uso | immagine quasi uguale; millisecondi non misurati | [scheda](#erba-meno-lavoro-per-ciò-che-non-si-vede) |
| Terreno: un passaggio dove è uniforme | adattata | in uso | fino a 0,5 ms in meno sul PC | [scheda](#terreno-un-passaggio-dove-il-suolo-è-uniforme) |
| Terreno: solo gli strati che si vedono | inventata | in uso | un terzo di letture in meno a Cedar Deep, stessa immagine; circa 1,2 ms in meno alle Pianure | [scheda](#terreno-solo-gli-strati-che-si-vedono) |
| Massi e radici con ombra leggera | adattata | in uso | triangoli delle ombre quasi dimezzati sul torrente di Cedar Deep, stessa immagine; sul PC nessun guadagno misurabile | [scheda](#massi-e-radici-con-ombra-leggera) |
| Memoria del suolo | adattata | in uso a Floe | aiuta dall'alto, non a piedi; usa molta memoria | [scheda](#memoria-del-suolo) |
| Grafica automatica | adattata | spenta | aspetta il confronto di Valerio | [scheda](#grafica-automatica) |
| Foglie disegnate come solide | inventata | in prova | meno colori ripetuti sulle chiome | [scheda](#foglie-disegnate-come-solide) |
| Bordi pieni, colori su un quarto dei punti | adattata | spenta | immagine più morbida; sul PC toglie 5,6-6,3 ms in Cedar Deep | [scheda](#bordi-pieni-colori-su-un-quarto-dei-punti) |
| Scelta pianta per pianta ("setaccio") | adattata | spenta | 21-58% di triangoli in meno; millisecondi non misurati | [scheda](#scelta-pianta-per-pianta-sulla-scheda-grafica-setaccio) |
| Texture caricate solo quando servono | adattata | in prova | da 672 a 251 MB nel corridoio di prova | [scheda](#texture-caricate-solo-quando-servono) |
| Regista del fotogramma | adattata | in prova | nessuno scatto attuale nasce da lì | [scheda](#regista-del-fotogramma) |
| Lontananza in cartolina | adattata | in prova | si rompe guardando dall'alto | [scheda](#lontananza-in-cartolina) |

### Animazione e telecamera

| Tecnica | Origine | Stato | Perché, in breve | Dettagli |
|---|---|---|---|---|
| Turni d'attacco e caratteri di gruppo | adattata | in uso | scontri con più creature leggibili, senza file d'attesa | [scheda](#turni-dattacco-e-caratteri-di-gruppo) |
| Appoggio e peso delle creature | adattata | in uso | piedi a terra e corpo che anticipa le curve | [scheda](#appoggio-e-peso-delle-creature) |
| Memoria della posa | inventata | in uso | carne e muscoli vivi su dieci creature | [scheda](#memoria-della-posa-animazione-viva) |
| Transizioni a inerzia e piedi a terra di Wren | adattata | in uso | il piede d'appoggio non scivola | [scheda](#transizioni-a-inerzia-e-piedi-a-terra-di-wren) |
| Passaggi per inerzia dei paesani | adattata | in uso | movimenti bruschi da 51 a 11 | [scheda](#passaggi-per-inerzia-dei-paesani) |
| Telecamera che prevede gli ostacoli | adattata | in uso | scatti gravi da 3518 a 265 | [scheda](#telecamera-che-prevede-gli-ostacoli) |
| Dissolvenza davanti all'obiettivo | adattata | in uso | mobili e lampade spariscono prima di coprire Wren | [scheda](#dissolvenza-davanti-allobiettivo) |
| Studio di animazione da video | adattata | in prova | la profondità da una sola camera è debole | [scheda](#studio-di-animazione-da-video) |
| Stoffa simulata una volta sola | inventata | in uso | panni e stendardi con pieghe vere, mai uguali fra loro | [scheda](#stoffa-simulata-una-volta-sola) |
| Pezzi del kit che ondeggiano per scatole | inventata | in uso | insegne, lanterne, drappi e corde si muovono senza riesportare i modelli | [scheda](#pezzi-del-kit-che-ondeggiano-per-scatole) |
| Vita dell'aria (stormi, pulviscolo, sciami) | inventata | in uso | le terre restano vive a Wren ferma, un disegno per gruppo | [scheda](#vita-dellaria-stormi-pulviscolo-sciami) |
| Luce di Cycles nei vertici per i modelli grigi | inventata | in uso | video di prova con luce vera senza rendere ogni fotogramma | [scheda](#luce-di-cycles-nei-vertici-per-i-modelli-grigi) |
| Ossa di torsione e mezze ossa alle giunture | adattata | in prova | braccia e gambe non si strizzano più nelle pose estreme | [scheda](#ossa-di-torsione-e-mezze-ossa-alle-giunture) |
| Flow (code, stendardi, mantelli) | trovata | in prova | da tenere per le code; per i panni ha vinto la simulazione | [scheda](#flow-code-stendardi-e-mantelli-che-ondeggiano) |

### Blender, modelli e immagini

| Tecnica | Origine | Stato | Perché, in breve | Dettagli |
|---|---|---|---|---|
| Masse di piante nel modello grigio, prima di modellare | inventata | in uso | posti, quantità e vento si decidono con un video, e un controllo conta le piante finite sui passaggi | `tools/blender/narrows_porto_verde/verde.py` |
| Dal concept al modello di una creatura | adattata | in uso | quattro viste evitano fianchi inventati | [scheda](#dal-concept-al-modello-di-una-creatura) |
| Isole UV grandi con xatlas | trovata | in uso | niente migliaia di schegge | [scheda](#isole-uv-grandi-con-xatlas) |
| Kit dei contenitori | inventata | in uso | 56 modelli animati senza crediti | [scheda](#kit-dei-contenitori) |
| Buca asciutta nel terreno a un metro | inventata | in uso | una fossa di 1,2 m entra in un terreno con un'altezza per metro senza che si veda lo scavo | [scheda](#buca-asciutta-nel-terreno-a-un-metro) |
| Coppia di attrezzi con due metà diverse | adattata | in uso | il compasso diviso ha l'arco in una mano e la vite nell'altra | [scheda](#coppia-di-attrezzi-con-due-metà-diverse) |
| Luoghi con una funzione, letti da un elenco | inventata | in uso | banchi, soste, vedette e pesca si aggiungono a una terra senza codice nuovo | [scheda](#luoghi-con-una-funzione-letti-da-un-elenco) |
| Testa da viste ravvicinate, quattro generatori a confronto | inventata | in uso | teste grandi il doppio e tre quarti veri portano lo scarto del profilo da 3,4 a 0,8 mm | [scheda](#testa-da-viste-ravvicinate) |
| Atlante delle ciocche da curve | adattata | in prova | otto ciocche disegnate in Blender, colori presi dalla tavola, senza crediti | [scheda](#atlante-delle-ciocche-da-curve) |
| Unione elastica di due teste generate | inventata | in uso | forma di Meshy e pelle di Tripo sulla stessa testa, scarto mediano 0,01 mm dalla forma | [scheda](#unione-elastica-di-due-teste-generate) |
| Topologia MakeHuman adattata al volto | adattata | in uso | maglia pulita da 17.905 vertici, pronta per 52 espressioni | [scheda](#topologia-makehuman-adattata-al-volto) |
| Capelli guidati dalla tavola | inventata | in uso | verso dei fili e volume letti dalle quattro viste, senza crediti | [scheda](#capelli-guidati-dalla-tavola) |
| Impugnatura per contatto | inventata | in uso | dita e pollice si chiudono da soli sul manico, pose uguali alla tavola | [scheda](#impugnatura-per-contatto) |
| Colletto e lacci costruiti sul collo | inventata | in uso | pezzi veri al posto del disegno spiegazzato | [scheda](#colletto-e-lacci-costruiti-sul-collo) |
| Colore della pelle dalla tavola | inventata | in uso | scarto del volto da 7,5 a 0,8 | [scheda](#colore-della-pelle-dalla-tavola) |
| Pelle viva sopra la base | inventata | in uso | lentiggini, rossore e pori messi in punti 3D del viso, 40 secondi | [scheda](#pelle-viva-sopra-la-base) |
| Rilievo dell'orecchio accentuato | inventata | in uso | pieghe leggibili senza rifare la forma | [scheda](#rilievo-dellorecchio-accentuato) |
| Riga e rosa dei capelli guidate | inventata | in uso | niente raggiera di fronte, onde che si incrociano | [scheda](#riga-e-rosa-dei-capelli-guidate) |
| Cavità ricolorate dalla forma | inventata | in uso | narici e orecchie senza macchie né bordi, un passaggio da 30 secondi | [scheda](#cavità-ricolorate-dalla-forma) |
| Confronto con ottica lunga | adattata | in uso | una camera a 68 cm stringeva il viso del 5-9%: era l'ottica, non il modello | [scheda](#confronto-con-ottica-lunga) |
| QuadriFlow per la testa | trovata | scartata | provato sulla forma e scartato: per le espressioni servono anelli su occhi e bocca | [scheda](#topologia-makehuman-adattata-al-volto) |
| Tavole riportate sul modello con il flusso ottico | inventata | in uso | le viste approvate diventano la texture 4K del corpo, senza crediti e senza cuciture visibili | [scheda](#tavole-riportate-sul-modello) |
| Abiti separati da un modello generato in un pezzo solo | inventata | in uso | giacca, farsetto, braghe, stivali e bracciale tagliati per zona e colore | [scheda](#abiti-separati-da-un-pezzo-solo) |
| Pesi da un corpo pieno di voxel | inventata | in uso | il calore delle ossa passa anche negli abiti vuoti e sovrapposti | [scheda](#pesi-da-un-corpo-pieno) |
| Espressioni dal volto MakeHuman | adattata | in prova | 52 espressioni, denti uno per uno e lingua sulla testa nuova | [scheda](#espressioni-dal-volto-makehuman) |
| DiffLocks (capelli da una foto) | trovata | scartata | licenza di un istituto di ricerca, da verificare prima di un uso commerciale | [scheda](#capelli-guidati-dalla-tavola) |
| Confronto fra quattro modelli Higgsfield | trovata | in uso | si resta su Muse: quasi pari, un ottavo del costo | [scheda](#modelli-di-higgsfield-per-le-tavole) |
| Musica dal filmato delle tavole | trovata | in uso | il filmato dà melodia e sviluppo; il solo testo è rimasto fermo | [scheda](#musica-dal-filmato-delle-tavole) |
| Ucupaint | trovata | solo a mano | da codice il risultato è piatto | [scheda](#addon-e-strumenti-di-blender-non-adottati) |
| Facce che nessuno vede | adattata | in uso | meno triangoli a pari aspetto | [scheda](#facce-che-nessuno-vede) |
| Modello leggero ricavato da quello ricco | inventata | in uso | pietre, tegole, edera ed erbe restano uguali quando un pezzo cambia modello | [scheda](#modello-leggero-ricavato-da-quello-ricco) |
| Controllo delle comparse tra i livelli di dettaglio | inventata | in uso | trova edera, erbe e pietre che cambiano avvicinandosi, e ferma le PR che le peggiorano | [scheda](#controllo-delle-comparse-tra-i-livelli-di-dettaglio) |
| Oggetti di scena da vicino a doghe, vimini e funi | inventata | in uso | 55 oggetti con giunti veri, senza texture nuove né crediti | [scheda](#oggetti-di-scena-da-vicino-a-doghe-vimini-e-funi) |
| Ricomporre un borgo sulla sua tavola | inventata | in uso | stessa inquadratura della tavola, pezzi spostati dai dati | [scheda](#ricomporre-un-borgo-sulla-sua-tavola) |
| Stanze con luce nei vertici e tabelle | inventata | in uso | 115 interni senza texture proprie, regolati da poche tabelle | [scheda](#stanze-con-luce-nei-vertici-e-tabelle) |
| Scala ad angolo con il vano aperto | adattata | in uso | Wren e telecamera salgono senza toccare il soffitto, in stanze di 6 m | [scheda](#scala-ad-angolo-con-il-vano-aperto) |
| Controllo delle scale interne | inventata | in uso | Pendenza, passaggio, altezza sopra la testa, imbocco e telecamera di ogni rampa in mezzo minuto | [scheda](#controllo-delle-scale-interne) |
| Controllo delle soglie senza aprire la terra | inventata | in uso | Dice in meno di un minuto se davanti a ogni porta visitabile c'è pavimento e posto per Wren | [scheda](#controllo-delle-soglie-senza-aprire-la-terra) |

### Strumenti di misura e controllo

| Tecnica | Origine | Stato | Perché, in breve | Dettagli |
|---|---|---|---|---|
| Sonda del borgo | inventata | in uso | dice quale parte pesa | [scheda](#sonda-del-borgo) |
| Mappa dei costi | inventata | in uso | stessa misura per ogni terra | [scheda](#mappa-dei-costi) |
| Laboratorio della luce | inventata | in uso | prova luce e colori di una terra senza ricaricarla | [scheda](#laboratorio-della-luce) |
| Lente dei costi | inventata | in uso | trova gli oggetti sprecati | [scheda](#lente-dei-costi) |
| Camminata anti pop-in | inventata | in uso | ha trovato uno scatto ogni 0,4 s | [scheda](#camminata-anti-pop-in-popin_walk) |
| Collaudatore automatico | inventata | in uso | 64 difetti nel primo giro a Stillmere | [scheda](#collaudatore-automatico) |
| Collaudatore della telecamera | inventata | in uso | misura la vista in ogni ambiente | [scheda](#collaudatore-della-telecamera) |
| Import riusato e test in parallelo nella CI | adattata | in uso | un giro completo era arrivato a 70 minuti | [scheda](#import-riusato-e-test-in-parallelo-nella-ci) |
| Controllo delle radici sospese | inventata | in uso | ha trovato 8 cedri giganti con radici in aria | [scheda](#controllo-delle-radici-sospese) |
| Controllo degli accessi | inventata | in uso | scale ed edifici sospesi, porte ostacolate e piani senza collisione: 109 segnalazioni nel primo giro | [scheda](#controllo-degli-accessi) |
| Controllo delle clip (`keyframe-coach`) | trovata | in uso | utile, ma con falsi allarmi noti | [scheda](#controllo-delle-clip-con-keyframe-coach) |

#### Giudice alla cieca contro il concept
- **Stato:** in prova.
- **Problema:** chi ha costruito un luogo non vede più che cosa lo distingue dalla tavola.
- **Come funziona:** un agente nuovo vede concept e schermata come A e B, senza sapere altro, e nomina le tre cose che tradiscono la più debole.
- **Come si usa:** [coppie_giudice.py](ricerche/video-youtube/prove/coppie_giudice.py) e le domande nella [prova](ricerche/video-youtube/prove/giudice_alla_cieca.md); poi controllo a occhio.
- **Misurato:** sette terre, un agente, circa 94 mila token; circa metà delle 21 segnalazioni non era nelle pagine di stato.
- **Limiti:** riconosce sempre il concept; risente di camera diversa e ritagli piccoli.
- **Dove sta:** `docs/ricerche/video-youtube/prove/`.

### Controllo dei pezzi sospesi
- **Stato:** in uso.
- **Problema:** nei modelli montati da script un pezzo può restare a mezz'aria e nessuno lo nota.
- **Come funziona:** divide il modello in pezzi collegati e segnala quelli sopra il terreno che non stanno entro 3 cm da un altro e non lo attraversano.
- **Come si usa:** `python3 docs/ricerche/video-youtube/prove/pezzi_sospesi.py modello.glb` (serve `bpy`).
- **Misurato:** 12 case in 22 secondi; confermato a occhio il difetto dei camini di Narrows.
- **Limiti:** non distingue i pezzi sospesi di proposito; presume il terreno a quota 0.
- **Correggere senza riesportare:** quando il difetto è lo stesso in molti modelli si spostano solo i vertici dentro il `.glb` (numpy), LOD compresi, e si corregge anche il generatore: triangoli, UV e materiali restano identici. Per i camini: `python3 tools/pipelines/chimney_collar_fix.py --check <cartella>` elenca i difetti, senza `--check` li corregge; rifarlo è innocuo.
- **Dove sta:** `docs/ricerche/video-youtube/prove/pezzi_sospesi.py`.

### Controllo degli accessi
- **Origine:** inventata
- **Stato:** in uso, nei test di ogni PR.
- **Problema:** scale che finivano a mezz'aria, oggetti davanti alle porte, assi che non reggevano Wren (Valerio, 27/12/2026); case intere sollevate da terra.
- **Come funziona:** trova le scale nei modelli dalle file di pioli, poi in ogni terra guarda con raggi che cosa c'è sotto il piede, se in cima si sta in piedi, che cosa sta davanti alle porte e quali piani raggiungibili non hanno collisione. Di ogni edificio guarda anche la base: se oltre il 40% ha più di 60 cm d'aria sotto, è sospeso.
- **Come si usa:** `godot --headless --path . -s res://tools/godot/access_audit/run.gd -- <terra>`; con `floors` per i pavimenti.
- **Misurato:** 12.000 pezzi in 7 terre, 10-30 secondi l'una, nel cloud (27/12).
- **Limiti:** non guarda le stanze interne; una scala in un modello nuovo si vede solo dopo `tools/audit/find_ladders.py`; una casa a cavallo di un salto, sospesa per meno del 40% della base, non viene segnalata.
- **Dove sta:** [tools/godot/access_audit/](../tools/godot/access_audit/README.md), `tests/integration/levels/test_building_access.gd`.

### Facce rovesce nei modelli
- **Stato:** in uso.
- **Problema:** una faccia girata al contrario si vede in Blender e nelle anteprime, ma nel gioco sparisce e al suo posto appare il guscio seppia del contorno: la scalinata del borgo sembrava di tronchi scuri (E-220).
- **Come funziona:** 40.000 raggi dall'alto e da ognuno dei quattro lati; conta quanti colpiscono per primo il retro di una faccia. Erba e stoffe, che hanno due facce, non contano.
- **Come si usa:** `python tools/pipelines/facce_rovesce.py modello.glb` (servono numpy ed embreex, circa un secondo a modello). Sotto il 3% va bene.
- **Limiti:** il retro dei muri di contenimento sta nella terra e risulta alto senza essere un errore.
- **Dove sta:** `tools/pipelines/facce_rovesce.py`.

### Anteprima veloce della tavola
- **Stato:** in uso a Stillmere.
- **Problema:** aprire la terra per una foto costa 5-6 minuti: troppo per decidere dove spostare una torre.
- **Come funziona:** legge le posizioni dei pezzi e i modelli lontani, e li disegna a tinte piatte dalla telecamera della tavola, con la pianta accanto.
- **Come si usa:** `python tools/pipelines/anteprima_tavola.py pezzi.json uscita.jpg` (numpy e Pillow, circa un secondo).
- **Limiti:** niente terreno, acqua, luce e texture: serve per masse, altezze e sovrapposizioni. La foto vera resta obbligatoria.
- **Dove sta:** `tools/pipelines/anteprima_tavola.py`.

## Scartate: non rifarle senza un motivo nuovo

| Tecnica | Origine | Stato | Perché, in breve | Dettagli |
|---|---|---|---|---|
| Pennellate ancorate in lontananza | inventata | scartata | Valerio: non basta pennellare, serve tridimensionalità | [scheda](#pennellate-ancorate-in-lontananza) |
| Pennellata d'inchiostro sui colpi | adattata | scartata | Valerio: sembra una macchia nera sul corpo | [scheda](#memoria-della-posa-animazione-viva) |
| Macchie di sole sotto le chiome | adattata | scartata | sull'erba fitta diventano puntini | [scheda](#macchie-di-sole-sotto-le-chiome) |
| Acqua a strati dipinti (come Wind Waker) | trovata | scartata | Valerio: l'acqua deve essere verosimile e realistica | [scheda](#acqua-a-strati-dipinti) |
| Gradoni e sponde prefabbricati nel torrente | inventata | scartata | sembravano oggetti posati e costavano un cedro gigante | [scheda](#torrente-a-pozze-e-salti) |
| Settimo strato di ghiaia nel terreno | adattata | scartata | il terreno accetta al massimo sei strati da 2048: usciva a scacchi | [scheda](#torrente-a-pozze-e-salti) |
| Luce morbida cotta nei modelli | trovata | scartata | su paesano e casa la differenza quasi non si vede | [scheda](#luce-morbida-cotta-nei-modelli) |
| Precisione di calcolo adattiva (VRS) | trovata | scartata | 0 ms guadagnati sul PC | [scheda](#precisione-di-calcolo-adattiva-vrs) |
| Godot 4.8 per lo streaming | trovata | scartata per ora | arriva in ritardo ed è sperimentale | [scheda](#passare-a-godot-48-per-il-caricamento-delle-texture) |
| HairMesh | trovata | scartata per ora | capelli peggiori di quelli di oggi | [scheda](#addon-e-strumenti-di-blender-non-adottati) |
| Marionette (Animatica) | trovata | scartata per ora | Valerio, 25/12: non lo usiamo; serve se si anima a mano | [scheda](#addon-e-strumenti-di-blender-non-adottati) |
| Sculta | trovata | scartata per ora | niente texture né scheletri | [scheda](#addon-e-strumenti-di-blender-non-adottati) |
| Giudice alla cieca contro il concept | adattata | in prova | trova differenze non annotate; una prova sola | [scheda](#giudice-alla-cieca-contro-il-concept) |
| Controllo dei pezzi sospesi nei modelli | inventata | in uso | ha trovato le pietre staccate in cima ai camini di Narrows e pezzi staccati in 107 edifici controllati | [scheda](#controllo-dei-pezzi-sospesi) |
| Facce rovesce nei modelli | inventata | in uso | trova i pezzi che nel gioco sembrano di un altro materiale | [scheda](#facce-rovesce-nei-modelli) |
| Anteprima veloce della tavola | inventata | in uso | la composizione si giudica in un secondo, senza aprire il gioco | [scheda](#anteprima-veloce-della-tavola) |
| Contatto col suolo per le rocce | adattata | in prova | la base passa nel terreno, senza memoria; visto su un masso di prova | [prova](ricerche/video-youtube/prove/roccia_al_suolo.md) |
| Sfaccettature nella normale (pennellate) | adattata | scartata | sembra una mimetica | [prova](ricerche/video-youtube/README.md#prove) |
| Filtro Kuwahara sulle texture | trovata | scartata | quasi invisibile sui materiali della libreria | [prova](ricerche/video-youtube/README.md#prove) |
| Coni, tessellazione e ritaglio dei bordi | adattata | scartata | più letture, sassi arrotondati, contorno scoperto | [scheda](#rilievo-vero-delle-superfici) |
| Volume alle articolazioni (dual quaternion) | adattata | messa da parte | la differenza si nota poco | [scheda](#memoria-della-posa-animazione-viva) |
| Luce in pelle e capelli di Wren, piume e ali | adattata | scartata | nessun guadagno visibile | [scheda](#luce-che-attraversa-i-materiali) |
| Human Shaders di MatMADNESS (pelle, occhio, velo umido) | adattata | in prova | gira su Godot 4.7.2; la nostra copia toglie il rosso acceso da naso e orecchie allo stesso costo. Serve nei primi piani e nei dialoghi, non alla distanza di gioco | [scheda](#human-shaders-sul-volto-di-wren) |
| Modello grigio misurato in Blender come fonte unica: misure, controllo dei percorsi, pianta quotata e guida di inquadratura per le tavole | inventata | usata | trova gli errori prima di modellare (scala impossibile, pavimento mancante) senza crediti. Come guida per GPT funziona sulle viste ravvicinate; una vista d'insieme opposta a quella del riferimento viene ignorata | [script](../tools/blender/narrows_porto/), [tavole](../assets/ai-generated/prompts/tavole-porto-narrows-2-2026-12-27.md) |
| Camminata nel modello grigio: Blender esporta le maglie, three.js le disegna nel cloud senza scheda grafica, con telecamera in terza persona che evita i muri | inventata | usata | 56 s a 1280x720 in circa 95 s di calcolo, zero crediti. Misura per quanto tempo il protagonista resta nascosto (massimo 0,20 s) e ha trovato due parapetti mancanti e un tramonto che dalla locanda non si vedeva. Le viste fisse servono da guida di inquadratura per le tavole | [script](../tools/blender/narrows_porto/) |
| Scatti del modello grigio, senza personaggio, montati nella stessa griglia della tavola e allegati a GPT Image come unica fonte di inquadratura; la tavola approvata è l'unica fonte di aspetto | inventata | usata, passo fisso del piano | nelle viste ad altezza giocatore inquadratura e aperture seguono la guida al primo tentativo; la vista dall'alto la segue meno e aggiunge una casetta. Con due immagini di aspetto molto simili alla guida, il riquadro più grande copia quelle | [guide](../tools/blender/narrows_porto/guide/) |
| Manichino con pose scritte come angoli (`manichino.js`), disegnato in griglia o dentro il porto grigio, come guida per le tavole di movimento | inventata | usata | 25 pose, zero crediti. Camminata, corsa, salto e spada ricopiate al primo tentativo; la posa a testa in giù della capriola è stata ribaltata | [script](../tools/blender/narrows_porto/manichino.js) |
| Più telecamere sullo stesso percorso (`telecamera.py`): Wren a una frazione fissa della larghezza dello schermo, distanza che cresce con la velocità e si accorcia fra i muri; animazioni vere mescolate sulla falcata misurata | inventata | usata per scegliere la telecamera | sei filmati da 26 s, zero crediti. Per non avere scatti il minimo si cerca su una finestra larga almeno tre volte la sfumatura che segue | [script](../tools/blender/narrows_porto/telecamera.py) |
| Mano che si chiude da sola (`presa.py`): ogni falange si piega finché tocca il manico, con misure e limiti veri; polso e avambraccio a parte | inventata | usata come guida per la presa | dà angoli delle dita riusabili nello scheletro e mostra che due mani stanno in un manico di 19 cm | [script](../tools/blender/narrows_porto/presa.py) |
| Testo per tavole di armi scritto come oggetto di scena, senza parole di combattimento | inventata | usata | il primo testo della spada è stato fermato dal controllo di sicurezza di GPT Image; riscritto con la stessa forma e le stesse misure è passato al primo colpo | [testo 4 bis](../assets/ai-generated/prompts/wren-definitive-2026-12-27.md) |
| Tavola illustrata in grigio e sfocata come allegato di disposizione, quando si ridisegna un luogo in un altro stile | inventata | scartata | tiene posizioni e inquadratura, ma anche le forme fiabesche delle case: a Valerio il risultato è sembrato un filtro sulla vecchia tavola. Se cambiano le forme, si parte dal solo testo, edificio per edificio | [secondo test](../assets/ai-generated/prompts/test-modelli-narrows-2-2026-12-27.md), [porto ripensato](../assets/ai-generated/prompts/porto-narrows-ripensato-2026-12-27.md) |
| Concept di un luogo in due tempi: prima solo testo, un edificio per riga, poi ritocco con l'immagine scelta allegata e un elenco numerato di modifiche; seconda immagine allegata solo per l'usura dei materiali | provata | usata | tiene inquadratura e posizioni, cambia solo ciò che è elencato. Al primo ritocco i materiali diventano troppo puliti: l'immagine più realistica allegata come riferimento di superficie li riporta indietro | [porto medievale](../assets/ai-generated/prompts/porto-narrows-medievale-2026-12-27.md) |
| Ritocco economico di una tavola: Muse corregge l'originale di GPT, poi si ritagliano solo le zone chieste, riallineate e sfumate sull'originale | inventata | usata | 0,25 crediti invece di 2; da solo Muse ha tolto anche la cesta della gru e spostato l'inquadratura di 11 pixel, con il ritaglio il resto è intatto. Muse non va bene per disegnare nuovi lati degli stessi edifici: cambia forme e piani | [prova](../assets/ai-generated/prompts/tavole-porto-narrows-2026-12-27.md) |
| Altre prove di alleggerimento | adattata | scartate | nessun guadagno, o immagine cambiata | [scheda](#altre-prove-di-alleggerimento) |
| Corteccia da immagine generata o da scansione pura | adattata | scartata | luce dipinta, niente altezza vera, giunte e bande visibili | [prove](ricerche/cortecce/README.md) |
| Filo chiaro dipinto sugli spigoli | adattata | messa da parte | si vede poco: la libreria dipinge già cavità e creste | [prova](ricerche/video-youtube/README.md#la-prova-fatta-filo-chiaro-sugli-spigoli) |

## Quando si aggiorna

- **Chi trova, prova, usa, inventa o scarta una tecnica o uno strumento aggiorna questa pagina nella stessa PR** (regola di Valerio, [REGOLE.md](REGOLE.md) §4.13): la riga in tabella e la scheda, oppure lo stato.
- Si riportano solo **misure fatte davvero**, con dove sono state fatte. Una stima si scrive come stima. Se non è stato misurato, si scrive "non misurato".
- Una tecnica scartata non si cancella: si scrive il perché.
- Un errore con la sua correzione va in [ERRORI.md](ERRORI.md), non qui.
- I dettagli lunghi stanno in `docs/tech/` e `docs/ricerche/`: qui il riassunto e il collegamento.

## Modello di scheda

```markdown
### Nome
- **Origine:** trovata | inventata | adattata
- **Stato:** in uso | spenta | in prova | scartata
- **Problema:** che cosa non andava.
- **Come funziona:** in parole semplici.
- **Come si usa:** interruttore o comando.
- **Misurato:** numero, dove (PC o cloud), data o PR. Altrimenti "non misurato".
- **Limiti:** che cosa non fa, che cosa può rompere.
- **Dove sta:** file, PR, documento.
```

**Le misure.** "PC" è il computer di Valerio (GTX 1660 Super). "Cloud" è il disegno fatto dal processore, senza scheda grafica: vale per confrontare le immagini e contare i triangoli, **non** per i millisecondi. Le regole di misura sono in [tech/misure-prestazioni.md](tech/misure-prestazioni.md).

## Tecniche nel gioco

### Ombra del sole con metà letture
- **Stato:** in uso in Pianure, Stillmere, Narrows e Floe. Le altre terre leggevano già 8 punti.
- **Problema:** il bordo morbido dell'ombra costa caro, perché ogni punto dello schermo legge la mappa delle ombre 16 volte.
- **Come funziona:** si legge 8 volte e si allarga la sfumatura (`sun_shadow_blur` da 1,6 a 2,4, poi 2,2 con le [ombre morbide](#ombre-morbide-che-non-tremano)). Il bordo resta uguale.
- **Come si usa:** è già attiva. Si torna indietro rimettendo i due valori.
- **Misurato:** PC, QHD: da 0,6 a 1,4 ms in meno (PR 638 e 642). Cloud, 1080p: differenza media dell'immagine 0,14 su 255.
- **Limiti:** con 4 letture da vicino si vede la grana. In movimento lo sfarfallio è stato controllato solo nel cloud.
- **Dove sta:** PR 642; [tech/tecniche-nuove-rendering-2026-12.md](tech/tecniche-nuove-rendering-2026-12.md) §1.

### Ombre morbide che non tremano
- **Stato:** in uso in tutte le terre con il ciclo del giorno.
- **Problema:** i bordi delle ombre erano a gradini e punteggiati, e tutte le ombre scattavano cinque volte al secondo (segnalato da Valerio il 26/12/2026).
- **Come funziona:** tre cause, tre rimedi.
  1. *Il sole girava a scatti.* Il ciclo lo spostava ogni 0,2 s: ora a ogni fotogramma. Da solo non basta: Godot aggancia i punti della mappa delle ombre a una griglia che passa per l'origine del mondo, e a 600 m dall'origine un centesimo di grado la fa scorrere di 10 cm: ogni bordo si ritaglia altrove. `SteadySun` fa girare la luce attorno a chi guarda: sopra di lui la griglia si sposta solo di passi fissi, interi per la fascia vicina. Per riuscirci usa il rollio della luce, che non si vede, e uno scarto di direzione sotto 0,01 gradi circa. Il passo è un punto dell'ultima fascia, un quinto o un decimo: più si è vicini all'origine, più un passo gira la luce, e l'ombra lunga di una cosa alta si vedeva saltare. I raggi delle quattro fasce stanno in proporzione 1:2:5:10, così un passo intero vale un numero intero di punti in tutte.
  2. *I tre toni tagliavano il bordo.* La sfumatura passava dentro le soglie della luce a tre toni e ne usciva come due gradini con la grana sopra. Ora il tono in luce si calcola a parte e l'ombra sfuma fra i due toni finiti (`storybook_ramp.gdshaderinc`, suolo, cortecce, pietre, erba, scogliere).
  3. *La sfumatura spariva lontano.* Godot tiene uguale in metri la larghezza del bordo: nella terza e quarta fascia restava meno di un punto della mappa. I nuovi confini delle fasce la tengono più larga.
- **Come si usa:** agisce da sola. Chi scrive uno shader con i toni non moltiplica `ATTENUATION` dentro le soglie: sfuma fra i due toni finiti. Chi cambia la grandezza della mappa delle ombre scrive anche `SteadySun.map_side`. Prova: `tools/godot/shadow_film.tscn`.
- **Misurato:** scena di prova su lavapipe, 1280×720, terra a circa 390 m dall'origine, pixel che cambiano di colpo tra un fotogramma e l'altro: prima fino a 3373 a ogni scatto del sole (5 volte al secondo); con la sola sfumatura nuova 735; con il sole mosso a ogni fotogramma ma griglia libera circa 590 sempre; con `SteadySun` circa 0, massimo 2. Vicino all'origine 9-24. Stillmere vera (cloud, 1280×720, vento fermo, 4 secondi, 300 m dall'origine): alla riva i salti passano da circa 1300 pixel ogni 0,2 s a circa 120 per fotogramma, senza picchi; alla casa da circa 2450 a circa 800 ogni 0,2 s, tutti sulle ombre sottili delle case lontane. Le altre sei terre (cloud, 1280×720, fermi per un secondo; punti dello schermo che cambiano a uno scatto, su immagine un poco sfocata come la vede l'occhio, prima e dopo): in primo piano Cedar Deep 415 → 55, Pianure 871 → 363, Eight Vales 9099 → 5543, Narrows 1404 → 1174, Scrivenhold 3179 → 461, Floe 10022 → 8150 benché lì le ombre siano ora molto più scure; in lontananza Cedar Deep 5531 → 2079, Eight Vales 1982 → 869, Scrivenhold 8242 → 1288, Pianure e Narrows uguali, Floe 171 → 266. CPU circa 0,04 ms a fotogramma, nessuna lettura in più della mappa, circa 5% di triangoli d'ombra in più (cinque viste di Stillmere). Sul PC (GTX 1660 Super, QHD, Stillmere vista peggiore, 6 giri alternati, 27/12): 18,40 → 18,30 ms, GPU 17,92 → 17,84, p99 19,6 invariato, memoria video uguale (4284 MB). Misurato il commit b0f0305c; dopo sono cambiati solo la grandezza del passo del sole e un colore di Floe.
- **Limiti:** quando il campo visivo cambia (mira, corsa) la griglia si ricalcola. Al confine tra due fasce il bordo si sposta ancora di 2-3 cm, ma la sfumatura (larga uguale prima e dopo, 18 cm) lo copre: prima era un gradino netto. La griglia sta ferma attorno a chi guarda: oltre i 100 m circa, a ogni suo passo le ombre più sottili (gronde di paglia) si ritagliano ancora un poco. Chiome ed erba mosse dal vento cambiano comunque ombra. Le foglie tengono le loro soglie.
- **Toni:** il tono d'ombra del suolo (`ground.tones` nel file di allestimento) va scelto guardando un'ombra portata, non solo il lato in ombra: a Floe era così chiaro che sulla neve né Wren né le tende facevano ombra.
- **Scartate:** griglia libera vicino all'origine e passi interi ovunque (primo valore scelto): contando solo i punti che cambiano molto sembravano meglio, ma con la penombra larga tante piccole variazioni si vedono come un tremito (Narrows 1870 punti a fotogramma contro 184); `directional_shadow_blend_splits` (bordi ancora più regolari da lontano, ma raddoppia le letture: circa 1 ms); 4 letture con fasce sfumate (stesso costo di oggi, ma grana visibile).
- **Dove sta:** `src/rendering/steady_sun.gd`, `src/levels/atmosphere/day_night_cycle.gd`; prova `tests/unit/rendering/test_steady_sun.gd`; immagini `production/qa/evidence/rendering/ombre-morbide-prima-dopo.jpg` e `ombre-sei-terre-prima-dopo.jpg`.

### Dissolvenza in lontananza
- **Stato:** in uso.
- **Problema:** erba, rocce, cespugli, fiumi e pareti comparivano o sparivano a blocchi (E-62, E-70, E-71).
- **Come funziona:** Godot nasconde un gruppo di oggetti tutto insieme, misurando dal suo centro. `DrawDistance` tiene in vita il gruppo più a lungo e fa ritirare ogni cosa per conto suo, rimpicciolendola nello shader o sfumandola a puntini. I pezzi grandi restano finché il loro bordo più vicino è lontano abbastanza.
- **Come si usa:** agisce da sola. Per shader e oggetti nuovi valgono le regole di [tech/pop-in.md](tech/pop-in.md).
- **Misurato:** PC: fotogrammi oltre 20 ms da 26-39 a 1-2 a Stillmere e da 30-37 a 4-6 nelle Pianure, insieme al limite sulla creazione dell'erba (PR 462). Bambù che sfuma fra 90 e 109 m; comparse nel Floe da 185 a 8 punti dello schermo (PR 561).
- **Limiti:** uno shader nuovo che non include `far_fade.gdshaderinc` torna a far comparire le cose di colpo.
- **Dove sta:** `src/levels/dressing/draw_distance.gd`; test `tests/unit/levels/test_draw_distance.gd`.

### Stesso punto di misura per i livelli di dettaglio
- **Stato:** in uso.
- **Problema:** correndo verso una casa, per un istante non si disegnava (E-73).
- **Come funziona:** un oggetto ha più versioni, dettagliata da vicino e semplice da lontano. Ognuna misurava la distanza dal proprio centro. Ora hanno tutte lo stesso riquadro.
- **Come si usa:** `LodBounds.share(radice, parti)` quando si costruiscono i livelli.
- **Misurato:** 55 pezzi su 82 avevano centri diversi di oltre 2 cm (PR 486).
- **Limiti:** vale solo per chi lo chiama.
- **Dove sta:** `src/levels/dressing/lod_bounds.gd`.

### Cambio in dissolvenza fra modello vicino e lontano
- **Origine:** inventata.
- **Stato:** in uso in tutte le terre, per tutto ciò che non è pianta.
- **Problema:** case, rocce, oggetti e persone passavano dal modello vicino a quello lontano in un solo fotogramma. La sfumatura di Godot dipende dalla distanza: chi si ferma sul confine la vede a metà, e tiene sempre accesi materiali più costosi.
- **Come funziona:** `LevelBlend` segue la distanza di ogni coppia di modelli. Al confine li mostra insieme per 0,45-1,2 secondi, più a lungo quanto più la cosa è grande sullo schermo: i punti che uno lascia sono quelli che l'altro prende. Solo in quel momento i due modelli indossano una copia della loro vernice che sa sfumare; prima e dopo hanno quella normale, senza costo. Le copie si preparano durante il caricamento, per non fermare il gioco al primo cambio. Il modello vicino torna via un poco più lontano di dove è arrivato (fino al 5%), così chi cammina sul confine non lo fa cambiare avanti e indietro.
- **Come si usa:** un nodo `LevelBlend` nella terra; trova da solo le coppie. Una cosa che non può ritirarsi in altro modo ci entra con `LevelBlend.end_at(nodo, distanza)`. Regole per i gruppi in [tech/pop-in.md](tech/pop-in.md).
- **Controlli:** `python3 tools/godot/walks.py <cartella> [terra]` cammina, corre e gira in ogni terra e segnala i fotogrammi in cui una zona cambia di colpo, con triangoli, oggetti disegnati e memoria video; `--compare prima dopo` mette a fianco due versioni. `tools/godot/level_check.tscn -- <terra> <cartella>` fotografa ogni coppia di modelli alla distanza del cambio e ogni vernice a metà cambio.
- **Misurato:** PC, QHD, due giri per versione: Stillmere con i paesani svegli 16,38 → 16,36 ms (p95 18,71 → 19,04), memoria 4290 MB invariata; corsa verso il borgo delle Pianure 18,94 → 18,50 ms (p95 21,7 → 22,0), memoria 3705 → 3725 MB; 164 cambi in 15 secondi senza fermi legati ai cambi. Cloud, 28 camminate nelle sette terre: triangoli da 0 a 10% in più, oggetti disegnati da 0 a 17% in più, da 0 a 19 MB in più.
- **Limiti:** la dissolvenza nasconde il momento del cambio, non le differenze fra i due modelli: dove quello lontano ha meno dettagli, chi guarda fisso li vede sciogliersi in un secondo. Per questo gli edifici cambiano un terzo più lontano di quanto chiede il catalogo (`KitBuilding.LATER` 1,3): 29-34 m. Costo a Narrows, il borgo più fitto: 7-14% di triangoli in più (con 1,5 erano 13-19%); i millisecondi vanno misurati sul PC, e se pesano si riporta a 1. Quelli più pesanti restano a 12-20 m.
- **Attenzioni:** i punti si scartano alla fine dello shader, altrimenti quelli accanto leggono le immagini alla grandezza sbagliata; un'immagine passata allo shader con il solo numero (`RID`) la conosce soltanto il renderer, e va chiesta a lui.
- **Dove sta:** `src/rendering/level_blend.gd`, `src/rendering/twin_code.gd`; test `tests/unit/rendering/test_level_blend.gd`.

### Scambio di terra con le raccolte svuotate
- **Origine:** inventata.
- **Stato:** in uso per ogni viaggio fra due terre (strada, barca, porte, pagina di viaggio, ricarica dal menu di pausa).
- **Problema:** le terre tengono modelli e vernici in raccolte condivise (`KitLibrary`, `SinkProps`, `SentinaProps` e altre), così cento case caricano un modello solo. Quelle raccolte restavano piene anche dopo aver lasciato la terra: la palude sarebbe rimasta in memoria video dentro il castello. In più la terra vecchia veniva liberata solo dopo aver costruito la nuova.
- **Come funziona:** `LandSwap.go` toglie la terra dalla scena, aspetta due fotogrammi che sia liberata, svuota le raccolte (`LandMemory.release`) e solo allora costruisce la nuova. Lo schermo è coperto dalla pagina del viaggio o dal buio di una porta. La luce che si lascia si ritrova al ritorno.
- **Come si usa:** automatico. Una raccolta nuova che sopravvive alla sua terra deve avere un `forget()` ed essere aggiunta a `LandMemory`.
- **Misurato:** nel cloud, contando i file della terra ancora caricati: dopo il passaggio da Stillmere al castello ne resta 1 della palude, quanti a gioco appena aperto (prima 10), e gli alberi non più usati spariscono (prima restavano tutti). Un giro completo Stillmere, castello, Sentina, castello, Stillmere, castello finisce con lo stesso numero di risorse del primo arrivo (2.356). Memoria video e tempi sul PC da misurare
- **Limiti:** tornando indietro la terra si ricarica da capo: il caricamento dura quanto il primo.
- **Dove sta:** `src/levels/travel/land_swap.gd`, `land_memory.gd`; passaggi in `src/levels/travel/data/passages.json`; test `tests/integration/levels/test_castle_passages.gd`.

### Vernici di una terra preparate in caricamento
- **Origine:** adattata (è la pratica consigliata da Godot, "pipeline compilations"; qui la lista si trova da sola).
- **Stato:** in uso in tutte le terre.
- **Problema:** la scheda video prepara un piccolo programma per ogni tipo di vernice la prima volta che la disegna. Incontrato camminando, ognuno è un fermo (sul PC uno era di 153 ms).
- **Come funziona:** `PaintWarmup` guarda tutto ciò che c'è nella terra e riconosce i tipi diversi: vernice, ombra, tipo di modello, scheletro. Di ogni tipo disegna davanti alla telecamera un granello di 0,2 mm, molto più piccolo di un pixel, per i primi 30 fotogrammi. Poi i granelli spariscono e non resta alcun costo.
- **Come si usa:** automatico. Colori, numeri e immagini diversi non contano: due vernici con lo stesso programma usano un solo granello.
- **Controlli:** `land_walks` stampa le vernici preparate mentre si cammina: deve restare vuoto.
- **Misurato:** le vernici di una terra si preparano tutte al caricamento (91 tipi a Narrows, 112 nelle Pianure, 115 a Stillmere). Vernici preparate correndo verso il borgo di Narrows: da 6 a 0; nelle altre camminate delle sette terre restano 0
- **Limiti:** ciò che nasce a gioco avviato con una vernice mai vista prepara la sua in quel momento.
- **Attenzioni:** i campioni delle foglie si vedono, perché il vento le sposta in metri veri, e tutti contano fra i disegni: chi apre una terra copre lo schermo con `ScreenFade.lift_over`, chi misura o fotografa aspetta `PaintWarmup.over` (E-179).
- **Dove sta:** `src/rendering/paint_warmup.gd`; test `tests/unit/rendering/test_paint_warmup.gd`.

### Luce che scivola nei momenti della trama
- **Origine:** inventata.
- **Stato:** in uso in tutte le terre con momenti di trama, e al riposo.
- **Problema:** quando la trama chiedeva un'altra ora o un altro tempo, sole, cielo, foschia e pioggia cambiavano in un solo fotogramma.
- **Come funziona:** `LightFade` ricorda la luce di prima e in 5 secondi la porta a quella nuova. Se il sole deve saltare in un altro punto del cielo passa una nuvola: la sua luce e le ombre si spengono dove erano e tornano dal lato nuovo, così nessuna ombra corre sul terreno.
- **Come si usa:** `DayNightCycle.slide_to(terra, luce)`. `apply_preset` resta immediato, per caricamenti e strumenti.
- **Misurato:** Pianure, da mezzogiorno a sera a 12 fotogrammi al secondo: il passo più grande fra due immagini è 4 su 255, contro 39 quando cambiava tutto insieme. Il lavoro in più dura solo i 5 secondi.
- **Limiti:** l'orologio salta subito: solo ciò che si vede scivola. I lampioni si accendono in 5 secondi.
- **Dove sta:** `src/levels/atmosphere/light_fade.gd`, `day_night_cycle.gd`; test `tests/unit/levels/test_light_fade.gd`.

### Effetti preparati in caricamento
- **Stato:** in uso.
- **Problema:** la prima volta che compare un effetto la scheda deve preparare il suo programma, e il gioco fa uno scatto.
- **Come funziona:** appena c'è una camera 3D, ogni effetto viene disegnato una volta dietro uno schermo nero.
- **Come si usa:** automatico. Un effetto creato a gioco avviato va aggiunto qui; il test elenca quelli attesi.
- **Misurato:** non ho trovato misure annotate.
- **Limiti:** copre solo gli effetti dell'elenco.
- **Dove sta:** `src/vfx/pipeline_warmup.gd`; test `tests/unit/vfx/test_pipeline_warmup.gd`.

### Riva ferma e acqua limpida
- **Origine:** inventata
- **Stato:** in uso in tutte le terre (D-068).
- **Problema:** le onde allagavano e asciugavano metri di riva piatta; il bordo era un taglio dritto lungo i triangoli del terreno; l'acqua era opaca già a una mano di profondità; il sole lasciava stelline.
- **Come funziona:** una mappa della profondità, calcolata al caricamento, spegne l'onda dove l'acqua è bassa, e le barche la leggono allo stesso modo. Lo shader misura l'acqua in verticale e non lungo lo sguardo, scioglie gli ultimi centimetri in una pellicola irregolare che lascia il terreno bagnato, e piega il fondale con le increspature. Dove si specchia una casa non si somma più il cielo. Il sole brilla sulle faccette delle onde. Sull'acqua aperta vista di sbieco le onde si inclinano verso chi guarda (`swell_lean`): danno indietro il cielo alto e non la foschia dell'orizzonte, quindi il lago resta scuro e la scia del sole si allunga e si spezza.
- **Come si usa:** `WaterMotion` fa tutto da solo; ogni terra regola `alpha_shallow`, `shore_fade` e `depth_fade` del suo materiale, i ruscelli `clearness`, il lago aperto `swell_lean` e `wave_strength`. Per vedere un cambio in pochi secondi: `tools/godot/water_bench.tscn -- <cartella> stillmere,narrows`; nella terra vera: `tools/godot/water_film.tscn`.
- **Misurato:** cloud, stesse inquadrature prima e dopo. PC: millisecondi e memoria da misurare; la mappa pesa 64 KB.
- **Limiti:** il fondale piegato c'è solo nell'acqua con lo specchio, che ha già la copia dello schermo. Solo Stillmere ha onde vere.
- **Dove sta:** `storybook_water.gdshaderinc`, `storybook_brook.gdshader`, `water_motion.gd`; E-205, E-206, E-207.

### Acqua senza copia dello schermo
- **Origine:** adattata
- **Stato:** in uso (PR 727).
- **Problema:** basta che lo shader dell'acqua dichiari la lettura dello schermo perché il motore copi l'intero fotogramma prima di disegnare ciò che è trasparente, anche con lo specchio a zero.
- **Come funziona:** il corpo dello shader sta in un file comune; la versione senza specchio non dichiara la lettura dello schermo.
- **Come si usa:** `StorybookAtmosphere.drop_mirror(materiale)`. `Brook` lo fa da solo quando `mirror` è 0,3 o meno.
- **Misurato:** cloud: stesso aspetto. PC: non ancora misurato da solo.
- **Limiti:** se nella vista c'è un'altra acqua con lo specchio, la copia si fa lo stesso. La lettura della profondità resta.
- **Dove sta:** `storybook_water.gdshaderinc`, `storybook_water_plain.gdshader`; E-160.

### Torrente a pozze e salti
- **Origine:** adattata
- **Stato:** in uso a Cedar Deep (PR 727).
- **Problema:** il Cedar Run era un nastro piatto; le tavole 100 e 103 mostrano pozze, soglie di pietra e salti.
- **Come funziona:** uno script scava il letto a gradini, posa massi e soglie dalla stessa lista che disegna la corrente, e mette una cascata vera dove il terreno scende. La schiuma sfuma dove tocca acqua e roccia (`soft_foot`); i massi non leggono le texture che non si vedono (`skip_unseen`).
- **Come si usa:** `design/levels/cedar-deep/gen_stream.py` e `gen_water.py`, poi `tools/blender/bake_flow_map.py cedar_run`.
- **Misurato:** PC, QHD, 25/12: cascata da 20,3 a 19,7 ms rispetto a prima.
- **Limiti:** gradoni e sponde prefabbricati sono stati provati e tolti; anche un settimo strato di ghiaia nel terreno, perché il limite è sei strati da 2048.
- **Dove sta:** `design/levels/cedar-deep/`, `src/levels/dressing/brook.gd` e `waterfall.gd`.

### Radure morbide nella semina
- **Origine:** inventata
- **Stato:** in uso a Cedar Deep (PR 727).
- **Problema:** una radura toglieva ogni cedro gigante entro 10 metri, perché di solito protegge i sentieri dalle radici.
- **Come funziona:** una riga di `trodden` con un quarto valore toglie erba, felci e tronchi caduti che la toccano, ma lascia in piedi gli alberi al bordo.
- **Come si usa:** `[x, z, raggio, 1]` nel layout; vale per le terre con `scatter_base`.
- **Misurato:** nessun costo in gioco, si decide in caricamento.
- **Limiti:** sui sentieri non si usa: lì le radici darebbero fastidio.
- **Dove sta:** `src/levels/dressing/scatter_history.gd`; E-161.

### Grotta nella roccia scolpita, dentro una terra all'aperto
- **Origine:** inventata
- **Stato:** in uso a Cedar Deep (la conca della sorgente).
- **Problema:** `rock_sculpt.py` faceva solo pareti: una grotta con volta, dove si entra a piedi, usciva aperta sul cielo.
- **Come funziona:** un luogo può chiedere quattro cose in più. `skin` alza un dosso sopra il terreno, `solid` ci scava dentro la grotta e ne tiene la volta, `dressed` mette roccia anche dove il suolo è in piano, `shade` scurisce i vertici verso il fondo. Il terreno resta il pavimento, la bocca è un pezzo del kit con radici modellate.
- **Come si usa:** `design/levels/cedar-deep/gen_hollow.py` è l'esempio; le terre che non chiedono queste voci escono identiche.
- **Misurato:** 24.996 triangoli per tutta la conca, nessuna texture nuova.
- **Limiti:** il buio del fondo è dipinto nei vertici, non segue la luce.
- **Dove sta:** `design/levels/rock_sculpt.py`; E-242.

### Aggiungere un luogo senza spostare il bosco
- **Origine:** inventata
- **Stato:** in uso a Cedar Deep (`luoghi.json`).
- **Problema:** ogni sentiero o oggetto nuovo cambia il sorteggio, e tutto il bosco già approvato si rimescola.
- **Come funziona:** il file del luogo porta con sé `scatter_base`: l'elenco di ciò che è arrivato dopo. La semina fa il sorteggio di sempre, poi toglie solo ciò che cade sui posti nuovi.
- **Come si usa:** voci `trodden_later`, `objects_later`, `pois_later`, `paths_later`, `remade` in un file di `data/outposts/`; `CedarOutposts` le unisce a quelle della terra.
- **Misurato:** nessun costo in gioco, si decide in caricamento.
- **Limiti:** per ora solo Cedar Deep unisce gli avamposti così.
- **Dove sta:** `src/levels/dressing/scatter_history.gd`, `src/levels/cedar_deep/cedar_outposts.gd`.

### Erba: meno lavoro per ciò che non si vede
- **Stato:** in uso.
- **Problema:** l'erba pesa molto, anche per i ciuffi fuori dalla dissolvenza e per i fili lontani più sottili di un punto dello schermo.
- **Come funziona:** i ciuffi fuori dalle distanze non calcolano colori, vento e onde (tutte le terre). Nelle Pianure, fra 20 e 32 m, una parte dei fili si corica; le spighe restano.
- **Come si usa:** la seconda parte si regola con `thin_share` e `thin_over` (0 la spegne).
- **Misurato:** ciuffi saltati: 0,05% di punti diversi nell'immagine, millisecondi non misurati (PR 560). Fili coricati: nessuna misura annotata.
- **Limiti:** il guadagno in millisecondi non è noto.
- **Dove sta:** `assets/art/shaders/storybook_grass.gdshader`, `src/levels/dressing/grass_ring.gd`.

### Terreno: un passaggio dove il suolo è uniforme
- **Stato:** in uso.
- **Problema:** il plugin del terreno legge le texture quattro volte per punto, anche quando il risultato è identico.
- **Come funziona:** se i quattro angoli hanno lo stesso suolo, si legge una volta sola.
- **Come si usa:** automatico.
- **Misurato:** cloud: immagine uguale (differenza massima 1 su 255), il 63-76% del suolo prende la via breve. PC: da 0 a 0,5 ms (PR 619). La stima iniziale era 3 ms.
- **Limiti:** se il plugin cambia il suo shader, va ricontrollato.
- **Dove sta:** `src/levels/terrain_quality.gd`, PR 619.

### Terreno: solo gli strati che si vedono
- **Stato:** in uso in tutte le terre (PR 727).
- **Problema:** a Cedar Deep quasi tutto il suolo mescola muschio e terra rossa secondo la pendenza, quindi "un passaggio dove è uniforme" non scatta mai: 7 strati su 8 letti per punto, due texture ciascuno.
- **Come funziona:** il plugin pesa ogni strato con una potenza molto ripida (40) di quota più altezza. Uno strato, o un angolo, con una quota più bassa di 0,7 rispetto al più forte non può vincere: non si legge.
- **Come si usa:** automatico, `LAYER_REACH` in `TerrainQuality`.
- **Misurato:** cloud, solo suolo: strati letti 6,6 → 5,0 alla pozza e 7,4 → 4,6 alla polla di Cedar Deep; punti che cambiano di più di 8 su 255: 0,09% e 0,28% (Stillmere 0,02-0,39%). Con 0,5 si dimezzano le letture ma le chiazze di terra rossa prendono bordi dritti: scartato. PC (QHD, Wren e armi, tutta la PR 727): pozza 19,76 → 18,74 ms, polla 19,67 → 18,53, cascata 21,57 → 19,62, arrivo delle Pianure 18,21 → 16,96, Stillmere 19,52 → 19,63 (rumore).
- **Limiti:** se il plugin cambia il suo shader, la modifica si toglie da sola e avvisa.
- **Dove sta:** `src/levels/terrain_quality.gd` (`only_seen_layers`), prova `tests/unit/levels/test_terrain_quality.gd`.

### Massi e radici con ombra leggera
- **Stato:** in uso a Cedar Deep, Stillmere (radici) e Narrows (massi) (PR 804).
- **Problema:** nelle viste sul torrente di Cedar Deep i massi della gola e le radici lunghe dei cedri davano al sole la maglia intera, in ogni fascia: fino a due terzi dei triangoli delle ombre. Un gruppo largo 32 m contiene quasi sempre la camera, quindi il motore non passa mai al livello leggero, e abbassare `lod_bias` da vicino non serve (provato: i massi restavano interi).
- **Come funziona:** l'ombra la getta una copia con una maglia che parte già leggera: 450-570 triangoli per un masso (da 3.100-4.500), il secondo livello per le radici (360 da 8.800).
- **Come si usa:** automatico in `GorgeWalls` e `LandDressing._add_roots`.
- **Misurato:** lente dei costi nel cloud, a 2560: triangoli delle ombre 2,75 → 1,49 milioni alla pozza, 2,80 → 1,21 alla polla, 3,38 → 1,83 alla cascata. Primi piani con sole basso senza differenze visibili. PC (QHD, 2 giri per parte): torrente 18,5-20,2 ms prima e 18,5-19,7 dopo, villaggio 23,9 e 23,4-23,9, memoria uguale: **nessun guadagno misurabile**.
- **Limiti:** su questa scheda i triangoli delle ombre non sono il collo di bottiglia: contare i triangoli non basta, serve la mappa dei costi prima di scegliere un taglio.
- **Dove sta:** `src/levels/cedar_deep/gorge_walls.gd`, `src/levels/dressing/land_dressing.gd`, prova `tests/unit/levels/test_light_shadows.gd`.

### Memoria del suolo
- **Stato:** in uso a Floe con qualità alta (PR 718). Spenta nelle altre terre; nelle Pianure è pronta insieme alla luce del cielo (PR 720 aperta, da misurare).
- **Problema:** il terreno rimescola a ogni fotogramma le stesse texture, che non cambiano mai.
- **Come funziona:** dipinge il suolo una volta, visto dall'alto, in tre anelli attorno alla camera, poi lo rilegge. Camminando dipinge solo le strisce nuove.
- **Come si usa:** a Floe si accende da sola con la qualità alta. Si prova con `tools/godot/rendering_ideas_probe.tscn`.
- **Misurato:** PC, QHD: 1,4-2,4 ms in meno nelle viste dall'alto, niente a piedi. Memoria video in più: circa 680-850 MB (PR 638). Floe, cloud: vista del campo circa 17% più svelta; sul PC non misurato qui.
- **Limiti:** in gioco si sta quasi sempre a piedi, dove l'erba copre il suolo. A Stillmere la memoria video è già quasi al limite.
- **Dove sta:** `src/rendering/ground_memory.gd` e `ground_memory_code.gd`; E-101; [tech](tech/tecniche-nuove-rendering-2026-12.md) §2.

### Compressione BC7 delle texture dei modelli
- **Stato:** in uso; va lanciata su ogni copia del progetto dopo un aggiornamento con modelli nuovi.
- **Problema:** Godot estrae le immagini dai `.glb` e le lascia non compresse: un 4K occupa 85 MB invece di 21. Le Pianure andavano in crash (E-134).
- **Come funziona:** uno script segna le immagini e Godot le rilegge in BC7, un formato che la scheda legge direttamente.
- **Come si usa:** `tools/godot/memory_lens/import_compresso.bat` (o `.sh`); controllo con `verify_vram.tscn -- <terra>`.
- **Misurato:** cloud, Cedar Deep: da 2754 a 1227 MB di texture; differenza media nei primi piani 0,8-1,2 su 255.
- **Limiti:** la prima volta dura ore. Va fatta anche prima di esportare il gioco. Il limite è 4,5 GB di picco per terra (REGOLE §3.12).
- **Dove sta:** [tech/memoria-texture.md](tech/memoria-texture.md), PR 726 e 735.

### Suoli cuciti dalle tavole approvate
- **Stato:** in uso nelle sette terre.
- **Problema:** i terreni erano generici e pesanti, lontani dalle tavole.
- **Come funziona:** dai campioni dipinti di una tavola si prendono tasselli che combaciano bene, si uniscono lungo il taglio meno visibile e si ottiene un quadrato che si ripete senza giunture (image quilting, Efros e Freeman 2001). Altezza, normali e rugosità si leggono dalla luce dipinta.
- **Come si usa:** `tools/art/ground_from_plate.py <tavola> <ricetta.json> <cartella>`, poi `ground_plate` nel mondo della terra. Nessun credito.
- **Misurato:** memoria dei suoli nelle Pianure da 213 a 64 MB (PR 743). Nelle altre sei da 128-213 a 30-75 MB, calcolata e non misurata (PR 749).
- **Limiti:** al massimo sei strati a 2048, tutti della stessa misura. L'altezza ricavata dal dipinto può essere al contrario: i solchi delle Pianure lo erano (E-142).
- **Dove sta:** [README dei suoli](../assets/art/environments/ground/README.md).

### Libreria di materiali 3D
- **Stato:** in uso in parte: alcuni strati fanno da suolo in alcune terre. Lo shader con rilievo e ombra propria e i 35 pezzi modulari non sono ancora montati in nessun livello.
- **Problema:** ogni terra si rifaceva le superfici da capo, spesso piatte.
- **Come funziona:** 89 ricette Python fanno lavorare Material Maker, che produce colore, altezza, normali, rugosità e gli orizzonti con cui il rilievo si fa ombra da solo.
- **Come si usa:** `Library3D.material("hollow_fieldstone")`. Prima di creare una superficie, cercarla qui.
- **Misurato:** 11,3 MB di memoria video per materiale a 2048, 3,3 MB a 1024 (calcolati). Millisecondi **non misurati**.
- **Limiti:** 68 materiali controllati solo su tavole piatte. Un materiale nuovo sostituisce il vecchio, non si aggiunge.
- **Dove sta:** [README della libreria](../assets/art/environments/library3d/README.md), PR 733.

### Umore di luce delle stanze
- **Stato:** in uso in tutte le 115 stanze (26/12). Costo sul PC da misurare.
- **Problema:** di giorno le finestre non illuminavano quasi nulla, giorno e notte si somigliavano e tutto era dello stesso ambra; nelle tavole ci sono pozze calde, sole sul pavimento e angoli viola.
- **Come funziona:** la luce rimbalzata è già nei vertici (fuoco e giorno separati), quindi basta pesarla di nuovo: di giorno le lampade scendono e il giorno sale; il sole delle finestre è cinque volte più forte; un colore freddo riempie solo i punti che né fuoco né finestre raggiungono (tre righe nello shader, nessuna luce in più); una [tavolozza](#tavolozza-della-terra) per terra.
- **Come si usa:** un file per terra in `src/levels/interiors/data/light/`, senza rifare i modelli.
- **Che cosa abbiamo imparato:** il fascio nell'aria deve crescere meno della macchia a terra (`RIBBON_SHARE`), altrimenti il sole diventa foschia. Il colore degli angoli va tenuto poco saturo: un blu pieno trasforma mobili scuri e tende verdi in macchie blu.
- **Limiti:** non cambia i materiali: legni e pietre troppo arancio restano tali. Le feritoie strette danno macchie piccole.
- **Dove sta:** `src/levels/interiors/interior_room.gd`, `assets/art/shaders/interior_kit_body.gdshaderinc`.

### Tavolozza della terra
- **Stato:** in uso; valori propri di ogni terra. Costo sul PC da misurare.
- **Problema:** nelle tavole le ombre sono brune o blu profonde e i toni medi scuri; nel gioco erano viola e slavate.
- **Come funziona:** una tabella 3D di colori (33 per lato) che il passaggio finale di Godot legge una volta per punto. Si calcola in OKLab, dove cambiare la luminosità non cambia la tinta: contrasto sopra e sotto un perno, viola delle ombre verso il bruno, azzurri più pieni. Di notte svanisce in 9 gradini. `leaf` [saturazione, giro in radianti] tocca soltanto i verdi e li porta verso l'oliva, senza spegnere rossi, legno e cielo.
- **Come si usa:** blocco `grade` in `day_cycle` nel file dei preset di luce della terra; `--no-land-grade` la spegne per confrontare. I valori si provano con il [laboratorio della luce](#laboratorio-della-luce).
- **Misurato:** cloud: circa 1 MB di memoria video a terra. Test in `tests/unit/rendering/test_land_grade.gd`.
- **Prima la direzione del sole:** se la tavola è in controluce, nessuna tinta la imita. Si gira `sun_turn` finché il sole sta dove lo mette la tavola, poi si toccano i colori: ambiente viola, `umber` più basso, `fog_sun_scatter` quasi a zero, perché un sole arancione su un cielo azzurro lo ingrigisce. Gratis, è solo un angolo (Narrows, 26/12).
- **Cielo azzurro con orizzonte dorato:** oro e blu si mescolano nel mezzo e danno malva. Si tiene `horizon_curve` molto basso (0,03 a Floe), così l'oro resta una striscia e il calore lo portano le nuvole (`cloud_light`) e l'alone del sole.
- **Ombre che si vedono:** prima di scurirle si abbassa il sole (`noon_elevation` 32 nelle Hollow Plains, 30 a Floe): facciate, muri e carretti le gettano da soli. Poi si dà loro il colore della tavola con l'ambiente viola e `grade.shadow`.
- **Limiti:** cambia tutta l'immagine, quindi corregge la tinta ma non può inventare una luce che manca. Non è il filtro abbandonato con D-050: niente grana, carta o vignetta. Fiori e stoffe viola restano viola.
- **Dove sta:** `src/rendering/land_grade.gd`, `src/levels/atmosphere/day_night_cycle.gd`.

### Nuvole e sfondi lontani cotti con la luce
- **Stato:** in uso nelle sette terre dal 26/12/2026. Origine: le nuvole a "sei direzioni di luce" degli effetti di fumo e i paesaggi a colonne dei vecchi simulatori di volo, uniti e riscritti per il cielo dipinto (rispetta D-053: niente volumi calcolati nel gioco).
- **Problema:** le nuvole erano cerchi sommati nello shader, piatte e uguali; dietro il terreno c'erano una linea vuota, sfere al posto dei boschi o sagome grigie. Nelle tavole il lontano è metà del quadro.
- **Come funziona:** fuori dal gioco si costruisce il volume vero (nuvole) o il rilievo vero (catene, tavolati, conifere e chiome una per una) e si misura la luce che ogni punto prende **da destra, da sinistra e dal lato di chi guarda**. Le tre luci stanno nei tre colori di un'immagine, la copertura nel quarto. Il cielo mescola le tre luci secondo dove sta il sole in quel momento: alba, controluce, tramonto e luna vengono da soli, con i colori dell'ora.
- **Nuvole:** dal 27/12 un foglio di nuvole separate al posto della striscia: vedi [Nuvole che vivono](#nuvole-che-vivono).
- **Sfondi:** giro completo (8192 x 512 la luce, 4096 x 256 il colore e la distanza; Eight Vales 800 e 400 righe, perché le cime arrivano a 33 gradi). Ogni terra ha un file di poche righe con altezza della cresta per direzione, distanza, alberi, neve e colori.
- **Come si usa:** `python3 tools/art/sky/bake_range.py ranges/narrows.py assets/art/sky` (circa un minuto; `--draft --preview prova.jpg` in 15 secondi), `python3 tools/art/sky/bake_clouds.py cumuli assets/art/sky`. Nei preset di luce, `day_cycle`: `clouds`, `range` (`name`, `air`, `mist`, `mist_top`, `gain`, `haze`: quanto il lontano sfuma nella nebbia della terra invece che nel cielo, 1 a Cedar Deep).
- **Costo:** nessuna geometria e nessuna ombra; poche letture di immagine per punto di cielo, solo dove il cielo si vede. Le righe vuote sopra la cima più alta si tagliano da sole (Stillmere 128 righe invece di 512) e dove `clouds.soft` è alto basta un foglio a metà misura (`bake_clouds.py veils <cartella> --soft`). Tolti il calcolo dei mucchi e il passaggio a metà risoluzione. Memoria: 5,3 MB le nuvole e 6,7 MB lo sfondo per la terra caricata (misurati 11 MB in più a 960x540; in QHD meno, perché sparisce il passaggio a metà risoluzione: Stillmere 537 MB prima, 542 dopo, 533 con le immagini tagliate). A Eight Vales sostituisce le montagne modellate e le loro due immagini da 4096 e 2048: 214.000 triangoli e **69 MB in meno**.
- **Limiti:** ciò che è nel cielo non si sposta quando si cammina, quindi vale da circa 700 m in poi: le cose più vicine restano modelli.
- **Trappole:** un pendio che toglie dettaglio in base al segno della cresta fa gradini a colonna (serve una soglia morbida); un tavolato va spezzato alla distanza, non abbassato, o sembra una collina; sotto l'orizzonte ogni colonna comincia a un'altezza diversa e si vede una riga a dentini (`settle` la spiana).
- **Dove sta:** `tools/art/sky/`, `assets/art/sky/`, `assets/art/shaders/storybook_sky.gdshader`, `DayNightCycle.shape_sky`.

### Nuvole che vivono
- **Stato:** in uso nelle sette terre dal 27/12/2026. Inventata qui; resta dentro D-053 (cielo dipinto, nessun volume calcolato nel gioco).
- **Problema:** la prima versione cuoceva una sola striscia di nuvole, letta due volte attorno e una terza specchiata: sei copie, che giravano in blocco una volta all'ora, con toni a gradini. Valerio: «una tavola di vernice con nuvole identiche e fisse».
- **Come funziona:** ogni set è un foglio (4096 x 1024) con una dozzina di nuvole diverse, ognuna col suo volume e le tre luci cotte, più un `.json` con i riquadri. `CloudDrift` ne tiene fino a 32 su un piano sopra la terra: le muove col vento della terra, le fa crescere, sciogliere e rinascere altrove con un'altra immagine, specchio e proporzioni; la quantità sale e scende da sola. Chi si avvicina sale e si ingrandisce, chi si allontana cala nella foschia. Lo shader ne sfrangia i bordi con un rumore che scorre, così la sagoma cambia mentre passa, e le ombreggia in modo continuo. In alto restano fili di cirro.
- **Come si usa:** blocco `clouds` in `day_cycle`: `set` (`cumuli`, `swept`, `veils`, `veils_soft`, `storm`), `count`, `size`, `speed`, `life`, `swing`, `soft`, `gain`, `body`. Un set nuovo: `python3 tools/art/sky/bake_clouds.py <set> assets/art/sky`.
- **Costo:** il cielo si disegna nel 61% del tempo di prima (178 contro 290 ms per fotogramma nel cloud senza scheda, media di 15 viste nelle sette terre: conta il rapporto, non il numero); 0,08 ms di processore per fotogramma con 32 nuvole. Memoria uguale: fogli della stessa misura delle strisce, 5,3 MB. Sul PC da misurare.
- **Trappole:** una nuvola larga curvata lungo l'orizzonte diventa un arcobaleno: va disegnata su un piano tangente. Una lunga e vicina si inclina come un bastone: chi è largo nasce lontano. Sciogliere con un rumore fine lascia briciole che sembrano uccelli: prima si perde il dettaglio (immagini più piccole del foglio), poi il corpo. Chi esce prima del tempo mentre cresce deve tornare indietro da dov'è, non saltare a «intera»: lo prende `test_no_cloud_appears_or_vanishes_at_once`.
- **Limiti:** le nuvole non gettano ombre proprie: quelle a terra restano un disegno a parte, con lo stesso vento.
- **Dove sta:** `src/levels/atmosphere/cloud_drift.gd`, `assets/art/shaders/storybook_sky.gdshader` (`drifting`, `cirrus`), `tools/art/sky/bake_clouds.py`, `tests/unit/levels/test_cloud_drift.gd`.

### Sole e luna rotondi
- **Stato:** in uso nelle sette terre dal 27/12/2026.
- **Problema:** il disco del sole era largo 11,5 gradi (quello vero 0,5), giallo piatto, e vicino ai bordi dello schermo si allungava a uovo, perché un obiettivo largo stira tutto ciò che sta di lato.
- **Come funziona:** `round_distance` in `storybook_sky.gdshader` misura la distanza dal sole in pixel, con i passi della direzione da un pixel all'altro (`dFdx`, `dFdy`): il disco resta un cerchio ovunque, senza sapere nulla della telecamera. La cubemap dei riflessi usa la distanza semplice.
- **Misure:** sole 3,4 gradi (`sun_disc_size`), luna 4,6 (`moon_disc_size`). Narrows tiene la sua grande luna delle tavole, 14,5 gradi: `moon.size` 10 nei preset (è un rapporto di area).
- **Raggi:** partono dallo stesso punto, il centro del disco è la direzione della luce.
- **Costo:** uguale a prima (88,5 contro 89,4 ms per fotogramma nel cloud senza scheda, 21 viste, due giri): i conti attorno al sole si saltano oltre 37 gradi.
- **Trappola:** moltiplicare il colore della luce per farlo brillare lo taglia in un giallo acido: prima si schiarisce verso il bianco, poi si alza.
- **Dove sta:** `assets/art/shaders/storybook_sky.gdshader`, prova in `tests/unit/levels/test_land_sky.gd`.

### Mezza distanza scolpita
- **Stato:** in uso a Eight Vales dal 27/12/2026 (guglie, cedri, ponti e fortezza nel mare di nuvole). Adattata: impostori e triplanare sono noti, la catena è nostra.
- **Problema:** fra la valle e le montagne cotte nel cielo (200-700 m) c'erano forme nate dal codice con un colore pieno: Valerio vedeva «ritagli piatti», abeti a sagoma tutti uguali e una pagoda su blocchi lisci. Le ombre diventavano azzurro acceso.
- **Rocce:** `tools/blender/rocks/make_far_needles.py` scolpisce cinque guglie (colonne, spaccature verticali, ripiani) in un volume, le riduce a 5.200 triangoli e scrive nei vertici cielo visto, erba e spigoli. Lo shader ci stende l'ardesia della valle da tre lati, con la vena in piedi.
- **Alberi:** `tools/art/far/bake_far_trees.py` ritrae otto cedri veri della valle: un foglio di colore, uno con il verso di ogni ramo e il cielo che vede. Ogni albero costa due triangoli e prende comunque il sole dell'ora dal lato giusto.
- **Fortezza e ponti:** `tools/blender/village_kit/late_vales_fortress.py`, con i pezzi e l'atlante delle case; un'unità vale 4 m. Si spedisce solo il livello più leggero.
- **Luce:** `far_light.gdshaderinc`, uguale per i tre: sole e cielo dell'ora, ombra cotta, aria. Il piede si scioglie a grana nel mare di nuvole vero: tingerlo del colore delle nuvole lasciava un bordo, perché luce e ombra del mare cambiano da punto a punto.
- **Costo:** 358 mila triangoli nella vista larga contro 369 mila di prima; memoria 2,8 MB in più (i due fogli dei cedri), perché ardesia e atlante sono già caricati dalla valle. Millisecondi sul PC da misurare.
- **Trappole:** il colore del cielo usato puro come luce d'ombra tinge tutto d'azzurro: a mezza distanza se ne tiene metà. La vena orizzontale fa sembrare le guglie pile di piatti. Di notte serve la luna, o restano sagome nere.
- **Limiti:** pensate per essere viste da oltre 150 m, dalla valle; Wren non ci arriva.
- **Dove sta:** `src/levels/dressing/far_spires.gd`, posizioni in `eight_vales_far.json`, modelli in `assets/art/3d/environments/eight_vales/far/`, prova in `tests/unit/levels/test_far_spires.gd`.

### Luce d'ombra dal cielo dipinto
- **Stato:** in uso nelle terre che la chiedono. Costo sul PC da misurare.
- **Problema:** l'ombra aveva un colore solo, viola, uguale da ogni lato.
- **Come funziona:** la luce ambiente viene in parte dal cielo già dipinto: chi guarda in su prende l'azzurro, chi guarda in giù il colore del suolo (`ground`), come un rimbalzo caldo.
- **Come si usa:** `sky_light` (0-1), `ground_drop` e `ground` per ora, nei preset di luce.
- **Limiti:** non sa se qualcosa copre il cielo: per quello c'è la PR 720, che si può sommare.
- **Attenzione ai colori opposti:** un orizzonte arancio sotto un cielo blu dà malva anche in alto, e la neve lo prende. Al Floe l'orizzonte è grigio caldo e l'oro sta solo nell'alone del sole.
- **Foschia blu su tronchi rossi:** dà viola e rosa. A Cedar Deep la foschia è grigio-azzurra (#4A707A di giorno) e si chiude già a 100 m: il colore dei cedri lontani scende da 0,10 a 0,03 di croma OKLab (tavola 0,02). Una foschia più verde toglie ancora viola ma porta tutto al turchese. Accorciando la distanza va abbassata la densità di notte, o il buio si schiarisce.
- **Prima il verso del sole, poi i colori:** a Cedar Deep la tavola è in controluce. Girare il percorso del sole dietro il villaggio (`sun_turn` 115, `noon_elevation` 40) ha avvicinato luce e contrasto più di ogni tinta.
- **Dove sta:** `src/levels/atmosphere/`, `assets/art/shaders/storybook_sky.gdshader`.

### Sfumature senza bande
- **Stato:** in uso. Costo sul PC da misurare (la guida di Godot lo dà per molto piccolo).
- **Problema:** su foschia, neve e acqua le sfumature lente possono mostrare gradini di colore.
- **Come funziona:** `rendering/anti_aliasing/quality/use_debanding`: un rumore sotto la soglia visibile, aggiunto dopo la tavolozza della terra, nello stesso passaggio.
- **Misurato:** cloud: il cielo ingrandito non mostrava bande nemmeno prima, perché il suo shader ha già la correzione propria.
- **Dove sta:** `project.godot`.

### Superfici proprie di Stillmere
- **Stato:** in uso (PR 654).
- **Problema:** gli edifici di Stillmere usavano le texture del villaggio delle Pianure.
- **Come funziona:** un atlante 4K composto dalle superfici dipinte già esistenti, con la stessa disposizione, così nessun modello cambia.
- **Come si usa:** `tools/art/material_maker/surface_atlas.py`.
- **Misurato:** memoria video in più circa 45 MB.
- **Limiti:** confrontato con un render di Blender, non nel gioco.
- **Dove sta:** PR 654.

### Atlante con volume e rocce della libreria
- **Origine:** inventata (parallasse e ombra propria sono note; nuovo è metterle in un atlante condiviso senza tangenti né modelli rifatti).
- **Stato:** in uso nelle sette terre.
- **Problema:** quasi tutti gli edifici e gli oggetti di una terra vestono un solo atlante 4K, ma le sue normali erano a 2048 e l'intonaco (ovunque) e la pietra (Narrows, Scrivenhold) non avevano rilievo. Rupi e massi di quattro terre usavano una sola roccia da 1024; i sassi sparsi non avevano nessuna texture.
- **Come funziona:** `atlas_volume.py` tiene la disposizione dell'atlante e il tono medio di ogni zona, ci stende facciate nuove fatte con Material Maker e scrive in una texture 4096 pendenza, altezza e quanto cielo vede ogni incavo (`<terra>_kit_volume.webp`). `kit_relief.gdshaderinc` ricava gli assi del disegno dalle derivate (i modelli non hanno tangenti), segue lo sguardo dentro il rilievo entro 12-20 m e rifà la strada verso il sole per l'ombra. La profondità è in pixel di atlante, quindi segue la misura del disegno sul pezzo. Per le rocce `library_rock.gdshaderinc` divide la texture per la sua media: la tinta scelta per la terra resta, entrano grana, fratture e ombre.
- **Come si usa:** `python3 tools/art/material_maker/atlas_volume.py <terra> <cartella basi>`, con il piano in `tools/art/material_maker/atlas_volume/<terra>.json`. Per una roccia: `"library": "vales_cliff", "library_metres": 1.6, "library_depth": 0.05` nel blocco `stone` di una regola o in `cliffs`; per le pareti `"rock"` in `ROCK_LOOK`. Sotto i 45 cm la profondità va a 0.
- **Misurato:** calcolato in BC7 con mipmap: atlante da 5,6 a 22,4 MB per terra, roccia di una terra da 2,8 a 11,2 MB, Floe 45 MB in meno (tolta una roccia da 4096), terreni invariati. Millisecondi sul PC da misurare. Prima e dopo in `production/qa/evidence/environments/superfici-volume-2026-12-26.jpg`.
- **Limiti:** il contorno di un pezzo resta quello del modello. Dove l'UV è stirata più di 3-7 volte (alcune travi e bugne) o il pezzo è dipinto con pochi pixel (foglie, stoffe) la profondità si spegne, altrimenti compaiono puntini. Le parti prese da un tratto stirato dell'atlante restano striate: va rifatta l'UV del modello.
- **Ombre che seguono le crepe (27/12):** nelle pareti le ombre larghe dipinte nei vertici erano nuvole morbide e facevano sembrare sfocata una roccia nitida. `shade_break` (0-1, spento se non richiesto) le rompe con l'altezza della roccia: il buio va nelle crepe, la luce sugli spigoli. In uso a Cedar Deep; da provare a Narrows ed Eight Vales.
- **Dove sta:** `assets/art/shaders/kit_relief.gdshaderinc`, `library_rock.gdshaderinc`, `gorge_rock.gdshader`, `src/levels/dressing/library_rock.gd`, foto con `tools/godot/surface_closeups.tscn`.

### Colle di zolla
- **Origine:** inventata.
- **Stato:** in uso sul colle del castello di Hollow Plains.
- **Problema:** oltre 35-50 gradi il terreno passava da solo ad argilla, lo shader ci dipingeva roccia a strati, l'erba si fermava e i moduli di rupe uscivano a riquadri isolati. La tavola mostra zolla secca con poche pietre.
- **Come funziona:** un disco `ground.turf_hill` [x, z, raggio] nel file di arredo. Dentro, lo shader non dipinge la roccia, `LandGround.paint_turf` stende lo strato d'erba con chiazze di ghiaia e bordo irregolare, e `MeadowMap.flat_at` lascia crescere i ciuffi su pendii più ripidi (la stessa regola vale per i ciuffi e per la mappa della luce). In `cliffs.steeper` [x0, x1, z0, z1, pendenza] i moduli di rupe partono da una pendenza maggiore, così restano in gruppi continui.
- **Come si usa:** si scrivono i due campi, più regole di pietre e cespugli con `area` e `min_slope`; in `_paint_ground` si chiama `ground.paint_turf(<strato di ghiaia>)` prima delle altre pitture.
- **Limiti:** un solo colle per terra; i ciuffi restano verticali, quindi sulle pareti a picco serve la rupe.
- **Dove sta:** `src/levels/dressing/land_ground.gd`, `meadow_map.gd`, `cliff_dressing.gd`, `src/levels/terrain_quality.gd`; prova `tests/unit/levels/test_hill_turf.gd`.

### Cortecce con rilievo inciso nel tronco
- **Origine:** adattata
- **Stato:** in uso su tutti gli alberi di `trees/` e su alberi, ceppi, tronchi caduti e rampicanti dei kit dei villaggi (circa 50 pezzi): `bark_limbs.py` raccoglie i tubi di legno dalle funzioni già scritte, scarta la loro superficie e li ricostruisce con corteccia e innesti, senza toccare chiome e collisioni.
- **Problema:** cortecce piatte a linee ondulate, tronchi lisci come tubi, muschio a macchie verdi.
- **Come funziona:** uno script costruisce in metri placche, strisce o pelli, e usa scansioni libere solo come grana. La stessa altezza sposta la superficie del tronco; Blender poi mette i triangoli dove ci sono gli spigoli. Il muschio è fatto di cuscini che partono dai solchi. Dove un ramo nasce dal tronco, le due superfici diventano una pelle sola (minimo morbido delle distanze), con la stessa luce: niente taglio netto. Brina e sale si posano sul lato del vento; la stessa forma cambia colore da una terra all'altra.
- **Come si usa:** [tools/art/bark/README.md](../tools/art/bark/README.md); quale corteccia per quale terra in [design/art/cortecce-per-terra.md](../design/art/cortecce-per-terra.md).
- **Misurato (cloud, 25/12/2026):** corteccia del primo livello dei tronchi da 5.000-17.200 a 9.700-44.900 triangoli; ceppi, tronchi caduti e radici da 400-1.900 a 6.600-10.100; gli altri livelli non crescono. Calcolati: 22 MB di memoria video per corteccia grande (2048×4096), 5,6 MB per quelle da 1024×2048, 1,4 MB per il muschio comune. Millisecondi sul PC non misurati.
- **Limiti:** il rilievo vero c'è solo sul tronco e solo entro 28 metri; i rami hanno la sola texture. Gli export non portano tangenti: le calcola Godot all'importazione (`meshes/ensure_tangents`).
- **Nel kit dei villaggi:** `tools/blender/village_kit/bark_limbs.py` raccoglie fusto, rami e radici mentre il pezzo si costruisce e li rifà con gli stessi tubi, senza toccare i sorteggi: chiome e collisioni restano uguali. `KitLibrary` riconosce la superficie `M_HP_Bark_<nome>`. `twist` fa girare la fibra del legno attorno al fusto. Il fusto scende 45 cm sotto terra, altrimenti su un pendio si vede il fondo aperto.
- **Colore e luce:** una corteccia giusta da sola può diventare arancio sotto una luce calda. `weathering` nel suo `look` toglie rosso senza rifare la texture (cedri giganti di Cedar Deep, ciliegi e gelsi di Eight Vales).
- **Dove sta:** `tools/art/bark/`, `tools/blender/trees/bark_relief.py`, `storybook_bark.gdshader`, `docs/ricerche/cortecce/`.

### Turni d'attacco e caratteri di gruppo
- **Stato:** in uso (PR 765). Oggi si vede solo se due creature combattono insieme: le nidiate non ci sono ancora.
- **Problema:** ogni creatura attaccava per conto suo; con tre insieme i colpi si sovrapponevano e i corpi si attraversavano.
- **Come funziona:** chi vuole attaccare chiede il turno con un punteggio (inquadrata, vicina, appena colpita, attesa, fortuna). Le altre girano, vanno alle spalle, entrano e scappano, minacciano od osservano, secondo il carattere scritto nella loro scheda.
- **Come si usa:** `group_temper` nella scheda della creatura, numeri comuni in `src/resources/creatures/group_rules.tres`.
- **Misurato:** cloud, hodag, kappa e mapinguari per 40 s con `tools/godot/group_fight.tscn`: due o più attacchi insieme dal 17% del tempo a mai; attacchi da 30 a 14; chi non attacca si muove il 63% del tempo invece del 45%.
- **Limiti:** le creature non trovano la strada attorno a muri e burroni: se si bloccano, tornano indietro.
- **Dove sta:** `src/gameplay/creatures/group/`, [scontri-di-gruppo.md](../design/mechanics/scontri-di-gruppo.md).

### Kit dei contenitori
- **Stato:** in uso; i contenitori sono posati nelle sette terre.
- **Problema:** 56 contenitori con apertura propria, senza crediti e senza texture nuove.
- **Come funziona:** script Blender sopra i kit di armi e oggetti; parti con perno e passi di un'unica animazione `open` (o una forma che si trasforma), superfici 4K condivise. Ai materiali morbidi (intrecci, corde, stoffe) si abbassa la maschera degli spigoli, altrimenti lo shader li consuma e li sbiadisce.
- **Come si usa:** `tools/blender/containers/build.py`, poi `link_weapon_materials.py`; in gioco `ContainerModel.create(...)`.
- **Misurato:** cloud: fino a circa 54 mila triangoli a contenitore, 81 MB di GLB in tutto.
- **Limiti:** un solo livello di dettaglio; prestazioni sul PC non misurate.
- **Dove sta:** `assets/art/3d/props/containers/`.

### Buca asciutta nel terreno a un metro
- **Stato:** in uso in Hollow Plains (la fossa del grano).
- **Problema:** il terreno ha un'altezza per metro: una fossa di 1,2 m non ci sta, e con un buco vero si vedono i pendii intorno.
- **Come funziona:** la riga del contenitore ha `"hollow": [raggio, profondità]`. `WeaponFinds.dig` spiana il cerchio alla quota `y` e abbassa solo i quattro punti attorno al centro; una striscia di zolla nel modello copre i pendii, con erba sempre più rada e secca verso il bordo. Un piano invisibile sotto la zolla regge Wren.
- **Come si usa:** il centro va a metà fra i punti (coordinate che finiscono in ,5), la zolla arriva ad almeno 1,75 m.
- **Perché la zolla si fonda col prato:** è un pezzo a parte (`Sod`) senza contorno né ombra, perché su fili di 5 mm il contorno diventa tutto inchiostro; normali quasi verso l'alto e niente ombra cotta (`kit._as_ground`); tinte `plainsoil` e `plainstraw` misurate sui pixel del prato alla luce della terra.
- **Limiti:** una sola fossa quadrata di un metro; più larga vuole più punti e più zolla.
- **Dove sta:** `src/levels/gathering/weapon_finds.gd`, `tools/blender/containers/land_hollow_plains.py` (`sod`).

### Coppia di attrezzi con due metà diverse
- **Stato:** in uso per il compasso diviso di Scrivenhold.
- **Problema:** le armi gemelle mostravano due volte lo stesso modello.
- **Come funziona:** `Weapon.off_hand_scene` è il modello della seconda metà, in mano e sulla schiena; se manca resta tutto come prima.
- **Dove sta:** `src/data/weapons/weapon.gd`, `weapon_visual.gd`, `equipment_rig.gd`; colonna `PARTED` di `make_regional_resources.py`.

### Luoghi con una funzione, letti da un elenco
- **Stato:** in uso a Scrivenhold e a Floe.
- **Problema:** i luoghi nuovi erano solo scenografia, e ogni terra avrebbe chiesto codice proprio.
- **Come funziona:** `LandServices` (`src/levels/services/`) legge `<terra>_services.json` e costruisce segni sulla mappa, vedette, macchine, banchi, soste, lenze e cera calda; l'altezza viene dal terreno. I prezzi sono quelli del documento di design e una prova li confronta.
- **Misurato:** cloud: Wren, mossa come da un giocatore, sale la torre, usa il montacarichi nei due sensi e raggiunge ogni banco (`tools/godot/verify_scrivenhold_services.tscn`). Millisecondi e memoria sul PC **non misurati**.
- **Regole:** [luoghi-con-funzione.md](../design/mechanics/luoghi-con-funzione.md).

### Appoggio e peso delle creature
- **Stato:** in uso su tutte le creature con `CreatureFooting`. Anche il kelpie (25/12/2026): il suo nodo resta in piano, la pendenza la dà l'appoggio.
- **Origine:** adattata (due video di YouTube, `docs/ricerche/video-youtube/README.md`).
- **Problema:** il gioco conosceva solo le ossa, non la pelle: tallone, dita e artigli finivano sotto terra (Humbaba fino a 28,7 cm quando parte), oppure il piede restava sospeso. Gambe tese al 100% con il ginocchio che scattava, corpo rigido nelle curve.
- **Come funziona:** di ogni piede si conoscono i punti della pianta (`creature_soles.tres`). Se entrano nel terreno si piegano le dita, poi si alza il piede; un piede d'appoggio scende finché tocca. La gamba resiste dal 94,5% e non supera il 98,5% della lunghezza (in aria resiste già dall'89%); il bacino si abbassa se serve; se la gamba non arriva più, la creatura fa un passo invece di trascinare il piede. `CreatureWeight` aggiunge testa e schiena che anticipano la curva e il tronco che si inclina in curva, in accelerazione e in frenata; durante un colpo si spegne da solo, e su una schiena lunga il busto si alza meno, perché le zampe davanti non si stacchino. Un corpo che corre a più di 11 gambe al secondo (il kappa) non pianta i piedi: resterebbero indietro in un fotogramma e il ginocchio frusterebbe.
- **Come si usa:** automatico. Se cambia il modello o lo scheletro di una creatura: `godot --headless --path . -s res://tools/godot/bake_creature_soles.gd -- nome`.
- **Come si controlla:** `tools/godot/creature_weight_bench.gd` misura la pelle vera su un percorso fisso (affonda, galleggia, scivola, gamba tesa, scatto del ginocchio); `film_creature.gd` ha la vista `feet` e l'azione `wheel` (curva di corsa).
- **Misurato (cloud, 25/12/2026), affondo massimo in camminata prima e dopo:** Humbaba 28,7 e 2,3 cm; Tarantasio 23,2 e 3,0; mapinguari 14,6 e 1,0; hodag 3,8 e 0,5. Piede d'appoggio più alto (Tarantasio): nel passo da 3,9 a 1,2 cm, in corsa da 9,2 a 4,8. Scatto del ginocchio in corsa: hodag da 47 a 23 gradi per fotogramma, kappa da 76 a 45, il livello delle clip da sole. Costo per creatura vicina: circa 0,35 ms di processore per hodag (prima 0,12) e 0,26 per Humbaba (prima 0,08), solo entro 45 m dalla camera. Nessuna memoria video in più. Non misurato sul PC.
- **Limiti:** il Tarantasio in curva stretta ha ancora piedi d'appoggio alti fino a 6 cm (gamba di 1,6 m). Le ginocchia di hodag e kappa in corsa sono rapide quanto le clip: per andare oltre vanno rifatte le clip. La pianta non segue la pelle che appartiene soprattutto alla tibia, che può sfiorare il terreno.
- **Dove sta:** `src/gameplay/creatures/creature_footing.gd`, `creature_weight.gd`, `creature_soles.gd`; immagini in `production/qa/evidence/appoggio-creature/`.

### Memoria della posa (animazione viva)
- **Stato:** nel gioco su hodag, humbaba, kappa, mapinguari, sasabonsam, tarantasio, leshy, uomo selvatico, squonk e kelpie (dove arriva dopo il nodo "Footing"). Il prototipo resta in `prototypes/anim_viva/`.
- **Problema:** le creature si muovono come statue snodate, e i materiali di Godot conoscono solo la posa di adesso.
- **Come funziona:** per ogni osso si tiene la posa "con inerzia" (una molla che reagisce solo ai cambi di velocità); una piccola texture la porta agli shader. Ne nascono carne che ondeggia e muscoli che si gonfiano. La mappa di quanto è molle ogni punto si ricava da sola dal modello, quando Godot lo importa. Code, criniere e barbe sono catene: ogni osso ruota soltanto, appeso a quello prima, così tengono lunghezza e spessore, e si appoggiano a terra invece di affondare.
- **Come si accende su una creatura:** `living_flesh = true` nel suo `.tres`, e `import_script/path="res://src/gameplay/creatures/living/living_import.gd"` nel `.glb.import` del modello con le ossa. Senza la seconda riga funziona lo stesso, ma il calcolo si fa al caricamento (circa mezzo secondo).
- **Come si tara un corpo:** tre valori nel `.tres` (leshy, uomo selvatico, squonk e kelpie, che non hanno un `CreatureData`, li tengono nella costante `FLESH` del loro script). `living_give` è quanto cede la carne (1,2 il normale, meno per corpi asciutti o corazzati), `living_muscle` quanto si gonfia un muscolo quando il giunto si piega (0,18), `living_frequency` quanto è svelta a tornare (1,9; un colosso sta fra 1 e 1,5).
- **Come si evitano gli strappi:** il passaggio fra rigido e molle è graduale, con una pendenza massima calcolata all'importazione, così un guscio non si stacca dalla pelle. Il muscolo spinge in fuori dall'asse dell'osso e non lungo la normale, altrimenti i ciuffi di pelo si gonfiano. Le ossa si riconoscono per parole intere del nome (`forearm` non è un `ear`).
- **Come si controlla:** `tools/film/memoria_posa.tscn` filma la creatura contro Wren con e senza (`memoria=si|no`); `prova=si` le fa eseguire i suoi attacchi in fila.
- **Attenzione:** uno strato steso sulla pelle (preavviso, macchia) va vestito con `creature.living.dress(materiale, variante)`, altrimenti resta fermo mentre la carne si muove.
- **Immagini:** `production/qa/evidence/memoria-posa-cinque-creature.jpg` e `memoria-posa-leshy-uomo-selvatico-squonk.jpg`, `memoria-posa-kelpie.jpg`.
- **Misurato:** nel cloud, circa 0,2-0,3 ms di processore per creatura (29 ossa); oltre 60 m dalla camera si spegne. Memoria video in più per specie (la mappa): leshy 0,81 MB, hodag 0,65, kelpie 0,61, uomo selvatico 0,60, squonk 0,48, sasabonsam 0,58, tarantasio 0,56, humbaba 0,54, kappa 0,51, mapinguari 0,50; più pochi KB per ogni creatura. Costo sulla scheda video non ancora misurato.
- **Limiti:** vettori di movimento (TAA, FSR2) non aggiornati, da provare sul PC.
- **Messi da parte (25/12/2026):** volume alle articolazioni (dual quaternion) e carne che si schiaccia a terra. Dimezzano il volume perso ai giunti (hodag dal 5,2% al 2,6%), ma dalla stessa inquadratura si nota poco. Da riprendere quando una creatura si sdraia o cade di peso: filmato e codice in `animazioni/memoria-posa/` tra i file del progetto.
- **Scartata:** la pennellata d'inchiostro sui colpi (Valerio, 25/12/2026): si leggeva come una macchia nera sul corpo. Vedi I-163.
- **Dove sta:** `prototypes/anim_viva/README.md`.

### Passaggi per inerzia dei paesani
- **Stato:** in uso.
- **Problema:** la dissolvenza tra due clip strappa se arriva un terzo gesto prima che sia finita, e i paesani cambiano gesto di continuo.
- **Come funziona:** al cambio di clip si misura, osso per osso, quanto il corpo è lontano dalla posa nuova e a che velocità andava. La clip nuova parte subito e la differenza svanisce come una molla senza rimbalzo.
- **Come si usa:** da sola, dentro `Villager.play()`. Durata in `blend_time` di `villagers.json`. Dopo uno spostamento fuori vista si chiama `blend.forget()`.
- **Misurato:** cloud, Pianure, 8 persone per 60 secondi: movimenti bruschi delle ossa da 51 a 11.
- **Limiti:** costa solo nel mezzo secondo dopo un cambio; le creature e Wren hanno sistemi propri.
- **Dove sta:** `src/gameplay/villagers/villager_blend.gd`; misura con `tools/godot/villager_motion_audit.tscn`.

### Transizioni a inerzia e piedi a terra di Wren
- **Stato:** in uso.
- **Problema:** le dissolvenze fra due clip facevano scivolare il piede d'appoggio e strappavano le pose (E-104, E-105, E-107).
- **Come funziona:** la clip nuova parte subito e la differenza con la posa vecchia svanisce da sola. Il piede in appoggio resta piantato: il ginocchio si ricalcola con un verso di piega fisso.
- **Come si usa:** da sola. Banco comune: `tools/godot/wren_bench.md`.
- **Misurato:** scivolamento mediano del piede d'appoggio: camminata da 0,23 a 0,00 m/s, corsa da 0,83 a 0,00 (numeri della PR 580, riportati in ERRORI.md).
- **Limiti:** una clip si giudica nel gioco, dopo la mescolanza; la posa si legge dopo i modificatori dello scheletro (E-106).
- **Dove sta:** `src/gameplay/player/inertial_blend.gd`, `foot_planter.gd`; per creature e paesani `creature_footing.gd` e `villager_footing.gd`.

### Telecamera che prevede gli ostacoli
- **Stato:** in uso in tutte le terre, negli interni e nella Sentina.
- **Problema:** la molla di Phantom Camera accorciava la distanza nel fotogramma in cui toccava un muro. La vista saltava a ogni angolo, palo e porta, entrava nel corpo di Wren con un muro alle spalle e finiva sott'acqua guardando in alto dalla riva.
- **Come funziona:** `CameraArm` spinge una sfera da Wren verso la telecamera dove la vista è adesso e dove sarà tra 0,08 e 0,6 secondi, se lei e la vista continuano così: comincia ad avvicinarsi prima che il muro arrivi. Torna indietro piano, e solo se nulla sta per spingerla di nuovo. Ciò che è sottile (un palo, un tronco giovane) le passa davanti senza muoverla; se resta lì, dopo 0,35 s la telecamera lo supera. Ciò che nessuno può prevedere la fa entrare veloce (18 m/s), non di colpo. Con un muro alle spalle la vista va sopra la spalla che ha più spazio e guarda più in basso. Con un nemico agganciato si sposta di lato quanto basta perché Wren non lo copra. Vicino all'acqua limita lo sguardo in alto. Nelle stanze incontra i muri e i soffitti come sono disegnati (livello fisico 8, `camera_only`), mentre i corpi incontrano scatole semplici. Lo stesso vale nella Sentina per i pezzi appesi a muri e volte (`CameraWalls`): una grata è una scatola sola, un argano è come è disegnato. Ciò che resta fra Wren e l'obiettivo a meno di 60 cm nelle stanze (stendini, lampade, montanti dei letti) si dissolve: vedi la scheda [Dissolvenza davanti all'obiettivo](#dissolvenza-davanti-allobiettivo).
- **Come si usa:** da sola. Chi sposta Wren di colpo chiama `reset_physics_interpolation()` e `camera_rig.snap()`. Una terra con l'acqua assegna `camera_rig.water`. I valori da regolare sono negli export di `player_camera.gd` e nelle costanti di `camera_arm.gd`.
- **Misurato:** cloud, 143 minuti di gioco in 7 terre, stanze e Sentina, stesso giro prima e dopo: scatti gravi da 3518 a 265, critici da 1793 a 15, secondi dentro il corpo di Wren da 291 a 12, sott'acqua da 41 a 14. Costo 0,09-0,18 ms per fotogramma sul processore del cloud; PC non misurato. Tabella ed elenco dei difetti in `production/qa/telecamera-2026-12-25.md`.
- **Limiti:** sotto un metro di spazio (stanze minuscole, sottoscala) resta addosso a Wren. Non rende trasparenti gli oggetti: chiome grandi e mobili alti possono coprirla. Un giro della vista partito di scatto accanto allo stipite di una porta accorcia ancora la distanza in fretta.
- **Dove sta:** `src/gameplay/player/camera_arm.gd`, `player_camera.gd`, `interior_room.gd` (`_add_camera_walls`); prove in `tests/unit/player/test_camera_arm.gd` e `tests/integration/player/test_camera_course.gd`.

### Dissolvenza davanti all'obiettivo
- **Stato:** in uso in tutte le stanze arredate.
- **Problema:** mobili e oggetti appesi non fermano la telecamera, altrimenti la vista salterebbe a ogni oggetto. Quando l'obiettivo li attraversava coprivano Wren e mostravano l'interno vuoto del modello (stendino della casa tonda a ovest, Cedar Deep).
- **Come funziona:** sotto i 60 cm dall'obiettivo i pixel spariscono con una grana fine, sotto i 22 cm non ne resta nessuno. Muri, soffitti e pavimento restano pieni, perché la telecamera ne sta già fuori. Le ombre non cambiano.
- **Come si usa:** da sola: `InteriorRoom.dress` dà `interior_kit_near.tres` a tutto ciò che non si chiama `Wall*` o `Ceiling*`. Chi cambia un valore in `interior_kit.tres` lo cambia anche nell'altro (lo controlla `test_camera_walls.gd`).
- **Misurato:** solo a vista, sullo stesso giro prima e dopo (`production/qa/evidence/telecamera/casa-tonda-cedar-deep.jpg`). Il costo sulla scheda video del PC non è misurato: per questo la dissolvenza non è negli shader usati all'aperto.
- **Limiti:** un `discard` fa eseguire la superficie anche nel passaggio di profondità. Gli oggetti della Sentina non l'hanno ancora.
- **Dove sta:** `assets/art/shaders/lens_fade.gdshaderinc`, `interior_kit_near.gdshader`, `interior_ink_near.gdshader`.

### Chiome a rametti dal bordo ritagliato
- **Origine:** inventata.
- **Stato:** in uso in 53 piante di `environments/trees`, nell'albero spinoso delle Pianure e in 5 alberi dei villaggi (ciliegi, frutteto, gelso, pino della costa).
- **Problema:** le chiome erano rade, con i rami nudi in vista, carte viste di taglio come righe e, nei villaggi, cupole lisce con foglietti quadrati.
- **Come funziona:** ogni carta porta un rametto dipinto ed è tagliata sul contorno del disegno, quindi non si paga il vuoto trasparente. I rametti stanno sui fianchi dei rami, sotto il legno e attorno al fusto; carte scure al centro chiudono i buchi e fanno profondità. Le carte ruotano verso chi guarda da terra e sono arcuate: di taglio non diventano righe. Per posto e numero si sceglie ogni volta il rametto più lontano da quelli già messi. Nei cedri alti i rami si raccolgono a piani, con ombra alla base di ogni piano.
- **Come si usa:** `make_tree.py`, `make_conifer.py` (con `conifer_sprays.py`), le terre in `tools/blender/flora/` (con `lush_wetwood.py`, `lush_openland.py`, `lush_northcoast.py`). Per un pezzo del kit: `spray_crown.py`, materiale `M_HP_Leaves_<atlante>`; `kit_library.gd` gli mette le foglie del gioco (vento, luce attraverso). Poi i modelli lontani: `relevel.py` per le piante basse, `respray.py` per gli alberi del kit.
- **Controlli:** `tools/godot/foliage_stage.tscn` fotografa molte piante in un giro solo, con la luce della loro terra. `pop_check.py` legge ora l'atlante dei rametti.
- **Misurato:** cloud, a parità di tronco. Triangoli di foglie del modello vicino da -10% a +60% secondo la pianta. Una texture in più (`tree_vale_garden_leaves.png`, 2048, BC7): circa 5,6 MB di memoria video, dove ci sono quegli alberi. Millisecondi sul PC non misurati.
- **Scartate per strada:** rametti piatti stesi sopra il ramo (spariscono di taglio), ventagli di carte, carte tangenti alla cupola, foglie di geometria piegata (sembrano carta), aghi troppo fitti (si fondono in una foglia), code del glicine tutte larghe uguali, scelta a caso delle carte per i livelli lontani.
- **Limiti:** nei due ciliegi le cime al sole tendono al pesca, colore dello shader delle foglie. Restano da rifare `mountain_mound_shrub`, `mountain_cloud_shrub`, `mountain_blossom_tree`, `hold_arch_garden_hedge`.
- **Prove:** `production/qa/evidence/chiome-piene/`, prima a sinistra e dopo a destra.

### Toni di luce, ombra e singola foglia nelle chiome
- **Stato:** in uso (PR in attesa della misura sul PC).
- **Problema:** le chiome si leggevano come un blocco di un solo verde e le foglie come sagome colorate (richiesta di Valerio, 26/12/2026).
- **Come funziona:** tre passaggi nello shader delle foglie: macchie larghe calde e fredde calcolate dal punto del mondo, quindi uguali in tutti i livelli di dettaglio e nei blocchi lontani; parti rivolte in basso fredde e scure, cime calde e chiare, con le parti fredde che prendono anche un poco dell'azzurro dell'aria (una tinta da sola può soltanto scurire un verde puro); ogni foglia confrontata con la luminosità tipica del suo atlante (`LEAF_MID`), così coste e bordi risaltano da vicino e svaniscono da soli lontano. Negli atlanti ogni foglia ha un tono suo, tessuto, coste doppie (scura e chiara) e qualche bordo ingiallito.
- **Come si usa:** da sola, su ogni albero di `TreeLibrary`. Regole in `LEAF_LOOK`: `patch_variation`, `patch_waves`, `mass_depth`, `air_amount`, `leaf_relief`. Atlanti: `tree_textures.py`, `conifer_sprays.py`, `own_tone` in `tools/blender/flora/atlas.py`.
- **Costo:** solo calcoli, nessuna lettura di texture, triangolo o MB in più. La prima versione leggeva anche l'immagine sfocata: stesso aspetto, ma sul PC p99 da 19,6 a 26,0 e 21,9 ms nel villaggio di Cedar Deep (27/12), quindi scartata.
- **Limiti:** gli aghi hanno rilievo basso (0,3) o diventano strisce; petali e frutti stanno negli stessi atlanti e tengono toni più tenui. Il tono di ogni foglia viene dal suo posto: sagome e modelli lontani restano identici.
- **Dove sta:** `assets/art/shaders/leaf_tones.gdshaderinc`, letto da `storybook_leaves` e `crown_leaves`.
- **Immagini:** `production/qa/evidence/foglie-luce-ombra/`.

### Modello leggero ricavato da quello ricco
- **Origine:** inventata.
- **Stato:** in uso per tutti i pezzi del kit, nelle sette terre (`relod.py`), e per le piante basse e l'edera (`relevel.py`).
- **Problema:** `build.py` costruiva ogni livello da capo, con meno pietre e circa metà delle foglie. Avvicinandosi il muro si ridisegnava e l'edera compariva, anche in dissolvenza: la dissolvenza addolcisce il cambio, non lo nasconde.
- **Come funziona:** si parte dal modello ricco e si porta un vertice alla volta su un suo vicino, sempre dove l'immagine cambia meno, finché restano i triangoli del vecchio modello leggero. Il costo di una mossa somma luce, colore, superficie perduta e superficie spazzata dai bordi, pesati con quanto la faccia è visibile (48 raggi) e con quanto spicca su ciò che ha intorno: finestre, frutti e insegne si tolgono per ultimi. Il terzo livello si ricava dal secondo nello stesso modo.
- **Foglie:** le isole piccole e sottili (foglie, fili, muschio, petali, frutti) si allargano quanto basta per coprire la stessa superficie di prima, con lo stesso colore medio. Quelle sparite le coprono le vicine entro mezzo metro. Nei pezzi quasi tutti di foglie (bambù), da oltre 30 m, possono crescere fino a quattro volte. È l'idea di Cook e altri, [Stochastic Simplification of Aggregate Detail](https://graphics.pixar.com/library/StochasticSimplification/) (2007).
- **Ciuffi e cespugli:** se il pezzo è fatto quasi solo di fili e foglie si prova anche `spikes`: ogni filo diventa un triangolo solo, con stessa superficie, colore sfumato uguale e stesso piede e cima (erba) o stesso centro (foglie). Tutti i fili restano: prima ne spariva fino al 90%. Stipa da 45 m: 298 triangoli invece di 414, e la parte che cambia scende da 0,53 a 0,09. `TUFTS` dice quanti triangoli in più può avere ogni ciuffo.
- **Scelta:** ogni pezzo prova più tagli; `pop_check` li confronta con il modello ricco alla distanza vera del cambio e tiene il migliore. Se il cambio si nota ancora concede altri triangoli, con un tetto che dipende da quante copie ci sono nella terra. Se niente migliora, il file resta com'è.
- **In più:** con `--slim` spariscono dal modello ricco le facce da cui nessun raggio esce per almeno 1 m (castello da 306 a 249 mila triangoli).
- **Come si usa:** `python tools/blender/village_kit/relod.py <cartella del pezzo>` (numpy, scipy, embreex, pillow; Blender non serve). `build.py` lo lancia da solo su ogni pezzo che costruisce. Per le piante: `python tools/blender/flora/relevel.py tree_<nome>`.
- **Risultati:** ([castello di corsa, prima e dopo](../production/qa/evidence/luce-e-dettagli/castello-edera-prima-dopo.jpg)) su 1.542 pezzi il verde cambiava a vista in 484 al primo cambio e in 459 al secondo; ora i cambi da rifare sono 176 su 3.084, quasi tutti ciuffi, cespugli e alberi. Costo misurato nel cloud, sulla stessa camminata: castello da 1,34 a 1,50 milioni di triangoli e di corsa da 1,75 a 2,06; Eight Vales da 2,2-2,6 a 2,7-3,1. Memoria video da 1.240 a 1.316 MB nelle Pianure e da 632 a 669 in Eight Vales, senza Wren. Millisecondi sul PC da misurare.
- **Limiti:** il bambù fitto e gli steli del grano, a centinaia, si notano ancora un poco. Gli alberi grandi hanno la chioma costruita a parte, da un altro generatore. I pezzi con un secondo colore per vertice (`COLOR_1`: cedri) si saltano.
- **Provato e scartato:** `Decimate` di Blender (mescola il nero delle fughe con le pietre: muro scuro); rimettere il verde del modello ricco sulle pietre di quello vecchio (le pietre cambiano lo stesso); togliere fili d'erba a caso invece che i meno visibili (peggio nelle prove sul grano); contare la superficie persa senza quella spazzata dai bordi (un pezzo di muro scivolava sulla porta, i tetti si aprivano: E-201).
- **Dove sta:** `tools/blender/village_kit/relod.py`, `tools/blender/flora/relevel.py`; test `tests/unit/levels/test_same_shape_levels.gd`.

### Controllo delle comparse tra i livelli di dettaglio
- **Origine:** inventata.
- **Stato:** in uso; parte da solo su ogni PR che tocca un pezzo (lavoro «Comparse tra i livelli di dettaglio»).
- **Problema:** il controllo delle camminate cerca salti fra un fotogramma e l'altro. Una dissolvenza di 1,2 s non salta mai, quindi l'edera che compare passava.
- **Come funziona:** disegna con i raggi i due modelli alla distanza del cambio, da otto lati, e confronta quadratini di mezzo grado. Misura quanta sagoma cambia, quanto verde (o fiori) compare, se cambia una zona grande come una finestra, se si vede il cielo attraverso un muro.
- **Come si usa:** `python tools/blender/village_kit/pop_check.py --png <cartella> <terra o pezzo>`: circa un minuto per una terra intera.
- **In CI:** la PR si ferma se un pezzo toccato pesa più di 4 (1 = si nota appena) e più di quanto pesava prima (`--limit 4 --before <commit>`): si può migliorare un pezzo difficile, non peggiorarlo.
- **Limiti:** niente ombre, contorni, vento né shader delle terre; le texture dentro i .glb non le legge. I pezzi grandi si guardano anche a occhio: le medie nascondono i danni piccoli.
- **Dove sta:** `tools/blender/village_kit/pop_check.py`.

### Facce che nessuno vede
- **Stato:** in uso per i pezzi `late_*` del kit dei villaggi.
- **Problema:** teste di trave dentro il muro, retro delle pietre, tavole sepolte: triangoli pagati e mai visti.
- **Come funziona:** da ogni triangolo partono raggi sui due lati, e altri 500 mila arrivano da fuori. Se nessuno passa, la faccia si toglie.
- **Come si usa:** automatico in `tools/blender/village_kit/build.py`, livelli di dettaglio 0 e 1.
- **Misurato:** confronto a raggi con il pezzo intero: diverso dallo 0,005% allo 0,06%. Sulla scena intera il guadagno è minimo.
- **Limiti:** guarda il pezzo da solo; non sa che cosa gli altri pezzi coprono.
- **Dove sta:** `tools/blender/village_kit/lean.py`.

### Oggetti di scena da vicino a doghe, vimini e funi
- **Origine:** inventata.
- **Stato:** in uso su 37 arredi sciolti (tutte le terre) e 18 pezzi del kit (Pianure, Stillmere, Narrows, Cedar Deep, Eight Vales, Scrivenhold).
- **Problema:** secchi, botti, sgabelli e staccionate avevano da 130 a 900 triangoli: pareti lisce con la venatura stirata, cesti con un disegno sfocato al posto dell'intreccio, vanghe in piedi da sole.
- **Come funziona:** una libreria di parti vere (doghe, cerchi ribattuti, assi con bordo consumato, pali torniti, funi ritorte, vimini, chiodi) prende colore dall'atlante comune. Ogni oggetto tiene nome, origine, ingombro e appoggio di quello che sostituisce, quindi le disposizioni delle terre non cambiano.
- **Come si usa:** `tools/blender/props_fine/run.py <hp_house_kit> <interiors> [nomi]` per gli arredi; `tools/blender/village_kit/build.py` per i pezzi del kit (file `props_fine/kit_*.py`), poi `relod.py` sulle cartelle rifatte. Foto con la luce e i materiali del gioco: `tools/godot/props_stage.tscn`.
- **Misurato:** cloud, 26/12. I modelli dei 55 oggetti, tutti insieme, passano da 7,0 a 20,2 MB di memoria video; nessuna texture nuova. Millisecondi sul PC non misurati ([arredi](../production/qa/evidence/oggetti-da-vicino/arredi-prima-dopo.jpg), [campi, lampioni e Scrivenhold](../production/qa/evidence/oggetti-da-vicino/campi-lampioni-scrivenhold-prima-dopo.jpg)).
- **Nelle terre:** cloud, 26/12, stesse inquadrature prima e dopo, senza Wren e armi, texture importate a 1024 px. Memoria dei modelli dell'intera terra: Hollow Plains 813 → 825 MB, Scrivenhold 432 → 437, Cedar Deep 382 → 387, Eight Vales 362 → 365; texture uguali. Appoggio a terra e luce uguali a prima ([tavola](../production/qa/evidence/oggetti-da-vicino/nelle-terre-prima-dopo.jpg)). Narrows fotografata dopo l'unione: tutto a posto, corretta la fiammella dei lampioni; a Stillmere e Floe nessuno di questi oggetti è sparso all'aperto. `pop_check.py`: 36 cambi di modello, 0 da rifare.
- **Limiti:** le stanze già costruite tengono i vecchi arredi nel proprio GLB finché non si rifanno. `relod.py` prima della PR 846 toglieva la catena ai due lampioni e la lanterna restava sospesa; con la versione di ora no. I colori si giudicano nel gioco: in Blender il legno del kit sembra più caldo di quanto è (`f_warm` compensa).
- **Dove sta:** `tools/blender/props_fine/`.

### Ricomporre un borgo sulla sua tavola

- **Che cosa fa:** avvicina un villaggio già costruito alla sua tavola senza rifarne i modelli.
- **Come:** si mette una telecamera fissa nel punto da cui è disegnata la tavola (`villaggio_tavola` in `cedar_deep_shots.gd`), si elencano le differenze di posizione, quota e primo piano, poi si cambiano solo i dati di `gen_village.py`. Terreno, roccia, strade e percorsi dei paesani si rigenerano.
- **Attenzioni:** la strada va scavata prima di alzare la terrazza, altrimenti taglia lo sperone; la zona di roccia scolpita sfuma negli ultimi 6 m, quindi va tenuta più larga della parete; i posti dei paesani (anche i punti di uscita) seguono l'edificio a cui appartengono; dove il cortile è battuto si aggiunge un poligono `bare` alle regole del verde.
- **Secondo giro, prima le masse:** spostare i pezzi non basta se le proporzioni non sono quelle della tavola. Si misura quanto occupa ogni massa nella tavola (altezza della casa, larghezza dei tronchi, cielo libero) e si cambiano solo quelle: una casa più alta, i due alberi scalati, pochi alberi lontani ripetuti per chiudere il cielo. I piccoli oggetti del primo piano si tolgono, non si aggiungono. Il confronto si fotografa nel formato della tavola, non in 16:9, altrimenti ai lati entra vuoto che la tavola non ha.
- **Terzo giro, i conti prima delle foto:** posizione e quota di un pezzo si ricavano dalla tavola con la proiezione della telecamera (spostamento sullo schermo = distanza laterale x focale / profondità), poi si scatta una foto sola di conferma. Le distanze fra i pezzi si misurano sui vertici dei `.glb` messi al loro posto, prima di importare.
- **Quarto giro, vicino e lontano insieme:** ogni cosa sparsa (cuscini di muschio, attrezzi, erbe, pietre) ha un sorteggio suo (`random.Random` con un seme preso dal nome o dalla forma), non quello comune: così i tre modelli mostrano gli stessi pezzi nello stesso posto. Poi il LOD1 si ricava dal ricco con `relod.py`: sulla casa dei boscaioli la parte che cambia aspetto a 28,6 m scende dal 27% al 5%. Per il LOD2 `relod.py` è stato provato e scartato: con così pochi triangoli le tinte delle assi si mescolano (da 13 a 18% sulla casa con la loggia), meglio il modello costruito apposta.
- **Quinto giro, un aiutante per edificio (Narrows, 26/12):** quando la composizione è giusta ma le case restano generiche, ogni edificio si rifà da solo contro il proprio ritaglio della tavola, in un file `late_<terra>_<pezzo>.py` che sostituisce il vecchio per nome. Si dichiarano intoccabili porta, pianta dei muri e scatole di collisione: così interni, percorsi e abitanti non si muovono, e il layout cambia solo per i fumi. Quello che avvicina di più è il contorno: colmi insellati, punte rialzate, gronde spesse, tronchi curvi al posto di quelli dritti.
- **Rupe a lastroni e cenge:** in `rock_sculpt.py` la voce facoltativa `broad` allarga le lastre (3,7 m invece di 1,9) e spinge fuori la roccia sotto ogni cengia: sopra resta un ripiano che prende l'erba da solo, perché il muschio segue la normale. Le terre che non la chiedono escono identiche.
- **Fili d'erba ai muri:** `SAME_TUFTS` in `hollow_plains_house_kit.py`: per i pezzi `forest_` cinque fili per ciuffo in tutti i modelli, invece di 16, 6 e 3.
- **Bosco che chiude il cielo in ogni direzione:** oltre alla vista della tavola si fotografano quattro lati da cinque punti dove il giocatore cammina, e i giganti si mettono dove manca il bosco (`BOSCO_GIRO`), scegliendo il punto con un conto: lontano da strade, acqua e oggetti, su terra piana. Per non pagare triangoli si usa `lod_bias` sull'albero (`TreeLibrary.build`): stesso modello già in memoria, che si alleggerisce prima. Cambiare invece `lod_ends` crea una seconda copia del modello (+6 MB).
- **Fogliame viola da una foglia verde:** una tinta moltiplica, quindi non può aggiungere il blu che la foglia non ha: al sole usciva salmone. `leaf_gain` porta la tinta sopra 1. La foschia resta grigio-azzurra: se vira al viola tinge anche i tronchi vicini.
- **Vene del legno:** `log`, `plank` e `root` seguono la lunghezza vera del pezzo; oltre 2,2 m la vena si specchia invece di stirarsi. Le teste dei tronchi vogliono una tinta quasi bianca: l'atlante ha già gli anelli dorati e una tinta ocra li scurisce.
- **Colore, trovare la causa:** stessa vista a bassa risoluzione, cambiando una cosa sola per volta (tinte della corteccia, poi foschia), e media dei colori negli stessi riquadri della tavola.
- **Neve modellata contro brina comune (Floe, 26/12):** la brina di `kit_surface.gdshader` imbianca tutto ciò che guarda in su, e un falò rifatto con cura tornava bianco come il resto. I pezzi vicini al fuoco o usati di continuo si elencano in `KitLibrary.SWEPT` con quanta brina togliere (0..1): resta solo la neve modellata.
- **Neve posata sui pezzi (Floe, 26/12):** superficie `M_HP_FloeSnow` (`M_SNOW` nel kit): nel gioco prende la neve del terreno in proiezione dal mondo, con la tinta `FLOE_DRIFT_TINT` che la accorda al manto. Mai la zona intonaco dell'atlante, che su Floe è pelle cucita.
- **Roccia bruna in primo piano (Floe, 26/12):** superficie `M_HP_FloeBluff` (`M_BLUFF` nel kit): colore dai vertici, grana e fratture con volume dalla [libreria](#atlante-con-volume-e-rocce-della-libreria) (`FLOE_BLUFF_ROCK`), nessuna texture nuova. La superficie dell'osso, usata prima, da vicino sembrava legno. Per un masso alto 2,6 m visto a due metri servono circa 11.000 triangoli: con 5.000 si vedevano le facce.
- **Telecamera ricavata, non cercata a occhio:** dalla riga dell'orizzonte, dal campo visivo e da una cosa di misura nota (una porta, una casa del kit) si calcolano altezza, distanza e lato dell'occhio. A Floe la prima telecamera a occhio era troppo lontana e faceva sembrare sbagliate cose già giuste.
- **Senza spostare il caso:** se la terra è seminata con numeri casuali, si scava e si sposta per ultimo, a pezzi già posati (`baia.py`, `rupe.py`, `campo.py` a Floe, `gen_porto.py` a Narrows): il resto della terra non cambia.
- **Che cosa segue una casa spostata:** luci, fumi, cumuli di neve, posti dei paesani, orme, casse e soprattutto le stanze di `*_rooms.json`, che riconoscono la casa dal punto in cui sta. Alla fine si passa `doors_check.gd` su tutta la terra.
- **Secondo passaggio:** quando i pezzi sono al posto giusto ma la scena non somiglia ancora, di solito si toglie: sagome grandi in un arco solo, un punto luce, oggetti sparsi via (Floe, 82 pezzi in meno), case di tre quarti invece che di fronte, un lato aperto sul vuoto (Eight Vales).
- **Misure:** `land_views` aspetta la fine di `PaintWarmup` prima di fotografare. Nei primi 30 fotogrammi i campioni di vernice contavano come disegni (4.503 invece di 1.039 nella stessa vista) e alcuni si vedevano nella foto.
- **Senza aggiungere peso:** a Stillmere, al limite della memoria video, si è ricomposto il villaggio spostando, girando e scalando solo pezzi già posati (`tavola_villaggio.py`): 9-12% di triangoli in meno. Un edificio con scale, dopo averlo scalato, si risale con la capsula di Wren.
- **Quando i pezzi sono a posto ma le forme no:** si misura ogni edificio sulla tavola (larghezza, altezza, spessore) e si rifa' solo quello, tenendo porte, solai e collisioni, cosi' stanze e percorsi non cambiano. Un sotto-agente per edificio, ognuno col suo `late_*.py`; alla fine un solo passaggio per uniformare colori e facce (Pianure e Stillmere, 26/12).
- **Applicata il 26/12 a:** Floe, Narrows, Scrivenhold (due tavole), Eight Vales, Pianure, Stillmere.
- **Attenzioni alla scala:** un albero ingrandito ha radici, lanterne, anelli e corpo solido da ricalcolare; `object_placer.gd` ora scala anche il raggio solido del tronco.
- **Dove:** `design/levels/cedar-deep/gen_village.py`, `gen_gorge_rock.py`, `tools/blender/village_kit/late_cedar*.py`; `design/levels/floe/campo.py`, `narrows/gen_porto.py`, `scrivenhold/gen_city.py`, `eight-vales/extra_borgo.py`, `hollow-plains/recompose_borgo.py`, `stillmere/tavola_villaggio.py`.

### Controllo delle radici sospese

- **Che cosa fa:** dice di quanti metri le radici di un albero grande restano in aria vicino a un ciglio.
- **Come:** si prendono i vertici bassi del modello, si girano e scalano come nella scena e si confronta la loro altezza con quella del terreno sotto. Si prova ogni rotazione a passi di 5° e si tiene la migliore; se non basta si arretra l'albero o si aggiunge un pendio di terra sotto le radici.
- **Risultato:** a Cedar Deep 8 cedri giganti avevano radici in aria, fino a 7,7 m.
- **Dove:** `CEDAR_TURN`, `ROOT_SLOPE` e `ROOT_FILL` in `design/levels/cedar-deep/gen_gorge.py`.

### Stanze con luce nei vertici e tabelle
- **Origine:** inventata
- **Stato:** in uso nei 115 interni.
- **Problema:** stanze strette, troppi oggetti piccoli sui piani, muri troppo chiari o scuri.
- **Come funziona:** la luce si calcola in Blender e si salva nei colori dei vertici. Quattro tabelle per stanza regolano ampiezza (`SPACE`, `WIDER`), numero di oggetti sciolti (`FEW`) e tinta di muri e soffitto (`TONE`), senza rifare gli arredi.
- **Come si usa:** `tools/blender/hollow_plains_interiors.py`. Prima si prova con luce rapida, poi si fa quella finale (`CAMPIONI=96`).
- **Misurato:** luce finale 3-12 minuti per stanza, cloud, 25/12/2026. Millisecondi e memoria video sul PC non misurati.
- **Stanze tonde (25/12/2026):** il guscio curvo (tronchi, assi dipinte, tetto a cono di assi, pavimento a raggiera) sta in `_57.py`; gli arredi si posano per angolo e distanza dal muro, e quelli lunghi (letti, attaccapanni) sono curvi in origine.
- **Lavoro in parallelo:** prima una stanza d'esempio che fissa tavolozza e tratto, poi una famiglia di oggetti per file (`_51.py` ... `_56.py`), ognuna provata da sola in una stanza vuota; il montaggio resta a una mano sola.
- **Una stanza per aiutante (26/12/2026):** le stanze dalla `_70.py` in poi sono nate insieme, un file e un prefisso `oNN_` a testa, con la stessa scheda di regole e tre giri di foto. Chi monta controlla solo la tavola di sei viste, la pianta percorribile e il numero di triangoli. Le facce al rovescio (dischi e profili torniti) escono nere: si riconoscono già nella foto rapida (E-164).
- **Limiti:** ogni spostamento di un arredo fisso chiede di rifare la luce. L'interno allargato può superare il guscio esterno.
- **Dove sta:** README degli interni, PR 756.

### Controllo delle soglie senza aprire la terra
- **Origine:** inventata
- **Stato:** in uso per Narrows, Floe, Hollow Plains e Scrivenhold (26/12/2026).
- **Problema:** il giro delle porte del collaudatore chiede la terra intera, con texture e personaggi: nel cloud sono centinaia di MB da scaricare.
- **Come funziona:** costruisce solo gli oggetti entro 14 m dagli edifici, senza immagini. Davanti a ogni porta cerca il pavimento con un raggio e prova se una capsula grande come Wren ci sta.
- **Come si usa:** `godot --headless --path . -s res://tools/godot/doors_check.gd -- narrows`. Bastano i `.glb` e i `_collision.glb`.
- **La strada fino alla porta (26/12/2026):** scrive `alone` accanto a una porta a cui non si arriva a piedi da 6 m, con lo stesso riempimento del pavimento del collaudatore. È giusto per una porta su un ballatoio che si apre da dentro, sbagliato per una porta di strada.
- **Il giro completo con Wren:** `playtester.tscn -- <terra> <cartella> check=rooms` funziona anche in un lavoro di GitHub, che ha già la cache degli asset: quattro terre insieme in circa 20 minuti, senza scaricare nulla nel cloud. Il lavoro si aggiunge al ramo e si toglie prima dell'unione.
- **Misurato:** da 6 a 47 porte in meno di un minuto. Alle Strette ha trovato soglie sospese fino a 70 cm e tre porte chiuse da reti ad asciugare.
- **Limiti:** non prova l'interno della stanza; i corpi più grossi della forma vera danno falsi allarmi.
- **Dove sta:** `tools/godot/doors_check.gd`.

### Scala ad angolo con il vano aperto
- **Origine:** adattata
- **Stato:** in uso in tre case delle Strette e una delle Valli (26/12/2026); il solo vano aperto, sopra la rampa dritta di prima, in casa da tè, mulino ad acqua, locanda e sala dei boscaioli.
- **Problema:** in una stanza di 6 m una rampa dritta lascia poco posto davanti al primo gradino, e sotto un soffitto chiuso la telecamera finisce addosso a Wren.
- **Come funziona:** tre gradini lungo un muro, pianerottolo nell'angolo, nove gradini lungo l'altro muro. Sopra la rampa il soffitto si apre sui muri del piano di sopra. `cam_top` alza il limite della telecamera e il solaio attorno al vano la ferma altrove.
- **Come si usa:** `o85_turn_stair` in `tools/blender/hollow_plains_interiors_85.py`, con legno, tinte, parapetto e pomo di ogni casa. Dove manca l'angolo libero basta `o86_open_well` (`_86.py`): taglia il soffitto già fatto sopra la rampa esistente e chiude il vano con travi, muri e solaio per la telecamera.
- **Prova in locale:** il giro `check=rooms` e `check=camera camera=rooms` gira nel cloud in circa 2 minuti su un progetto ridotto, con i soli `.glb` della terra.
- **Misurato:** Wren nascosta 11 s su 392 di giro nelle case delle Strette, contro 14 su 405 della vecchia rampa, e mai sulla scala; circa 33.000-43.000 triangoli e 5 MB di memoria video in più per stanza (cloud, 26/12/2026). Sul PC non misurato.
- **Limiti:** chiede un angolo libero di 3,3 x 1,9 m; il piano di sopra non si vede dal vano, è un cambio di stanza.
- **Dove sta:** E-177, README degli interni.

### Controllo delle scale interne
- **Origine:** inventata
- **Stato:** in uso (26/12/2026).
- **Problema:** una scala può essere bella e raggiungibile e finire lo stesso con la testa nel soffitto; il giro automatico cammina, ma non misura.
- **Come funziona:** il generatore scrive in `interiors.json` le rampe di ogni stanza (`stairs`). Il controllo monta la stanza arredata e, ogni pochi centimetri di salita, cerca con dei raggi la larghezza, l'altezza e il posto della telecamera nella direzione migliore; davanti al primo gradino fa avanzare il corpo di Wren.
- **Come si usa:** `godot --headless --path . -s res://tools/godot/stairs_check.gd -- stanza1 stanza2`; senza nomi le prova tutte.
- **Misurato:** 29 rampe in 24 stanze in meno di un minuto; 12 fuori misura, ora nessuna su 31.
- **Limiti:** non cammina: se una rampa ripida prosegue sul piano di sopra serve anche il giro `check=rooms` (nella tintoria ha trovato una caduta di lato e uno stop contro il bordo del solaio che le misure non vedevano).
- **Dove sta:** `tools/godot/stairs_check.gd`, E-180.

### Acqua sotto un villaggio
- **Stato:** in uso a Stillmere.
- **Problema:** le palafitte stavano su un prato asciutto.
- **Come funziona:** `MarshPools` scava pozze basse nell'area del villaggio e lascia asciutti i punti elencati in `dry` (oggetti, reperti, strade, passi dei paesani). Il file dell'altezza non cambia.
- **Come si usa:** `python3 design/levels/stillmere/village_fen.py` dopo ogni spostamento nel borgo.
- **Misurato:** nessuna texture in più. Millisecondi non misurati.
- **Limiti:** l'acqua resta sotto 0,4 m: si guada, non si nuota.
- **Dove sta:** `src/levels/stillmere/marsh_pools.gd`, chiave `pools.fens`.

### Stoffa simulata una volta sola
- **Origine:** inventata (la simulazione è quella di Blender).
- **Stato:** in uso, scelta da Valerio il 26/12/2026 sul video a tre (gioco di prima, Flow, simulazione).
- **Problema:** i panni si muovevano con due onde matematiche, tutti uguali, e per un errore di verso si spostavano alle mollette invece che all'orlo (E-182).
- **Come funziona:** Blender simula un lenzuolo e un drappo con brezza e con vento forte; lo spostamento di ogni punto finisce in quattro texture 3D minuscole in ciclo di 8 secondi. Lo shader le legge, le mescola secondo la raffica del momento e gira le normali, così la luce scorre sulle pieghe. Ogni panno parte da un punto diverso del ciclo.
- **Come si usa:** `KitCloth.wear_field(materiale, "sheet" | "banner")`; per rifare i campi `tools/blender/cloth/README.md`.
- **Misurato:** 1,3 MB su disco, 1,4 MB di memoria video per tutto il gioco (calcolati dal formato). Millisecondi sul PC da misurare.
- **Limiti:** il panno non sente Wren che lo tocca e non sbatte contro i muri; un drappo contro il muro usa `wall`, che lo stacca soltanto verso fuori.
- **Dove sta:** `assets/art/shaders/storybook_linen.gdshader`, `assets/art/cloth/`, `tools/blender/cloth/`.

### Pezzi del kit che ondeggiano per scatole
- **Origine:** inventata.
- **Stato:** in uso nelle sette terre, circa 85 pezzi.
- **Problema:** stendardi, insegne, lanterne, nasse e corde sono fusi nei modelli delle case: erano di pietra, e riesportarli tutti costava memoria e rischio.
- **Come funziona:** un file per terra dice quali scatole del pezzo si muovono, attorno a quale punto fermo e come (appeso, bandiera, dondolo, muro, corda, girandola). Solo quei pezzi usano una variante dello stesso shader. Il contorno segue lo stesso calcolo.
- **Come si usa:** `src/levels/kit/data/sway/<terra>.json`; le parti staccate si trovano con `tools/pipelines/kit_parts.py`, il controllo a foto è `tools/godot/sway_shots.tscn`.
- **Misurato:** cloud: 150 pezzi guardati fermi e in moto, nessuna parte staccata. Millisecondi sul PC da misurare.
- **Limiti:** al massimo 10 scatole per pezzo; la scatola deve contenere solo la parte mobile. La collisione resta ferma.
- **Dove sta:** `src/levels/kit/kit_sway.gd`, `assets/art/shaders/kit_sway.gdshaderinc`.

### Vita dell'aria: stormi, pulviscolo, sciami
- **Origine:** inventata.
- **Stato:** in uso nelle sette terre.
- **Problema:** a Wren ferma cielo e aria non avevano niente di vivo; il vecchio modo (particelle) nasce e muore in vista.
- **Come funziona:** ogni stormo, polline o sciame è un solo gruppo disegnato una volta, mosso tutto nello shader. Il pulviscolo sta in una scatola che si riavvolge attorno alla camera e sfuma ai lati; gli uccelli se ne vanno salendo, uno dopo l'altro. La strada fatta dal vento si somma nel codice: moltiplicare l'orologio per una forza che cambia farebbe saltare tutto.
- **Come si usa:** nodo `LandLife` nella terra, dati in `src/levels/life/data/<terra>_life.json`. Ogni voce ha il suo perché.
- **Misurato:** da 3 a 8 disegni in più a terra. Millisecondi sul PC da misurare.
- **Limiti:** gli stormi non evitano i monti: l'altezza si sceglie nei dati.
- **Dove sta:** `src/levels/life/`.

## Tecniche pronte ma spente

### Grafica automatica
- **Stato:** spenta di default, finché Valerio non vede il confronto. Si accende dal menu Grafica.
- **Problema:** lo stesso gioco deve restare fluido su computer diversi.
- **Come funziona:** fa una prima scelta in base a scheda e schermo, poi guarda il tempo della scheda. Se è lenta abbassa a gradini la risoluzione del 3D e, per ultimo, la qualità. Se c'è margine risale. Sotto il 100% l'immagine si ricostruisce con FSR 1.
- **Come si usa:** menu Grafica, "Grafica automatica". Confronto sul PC: `tools/godot/graphics_compare.tscn`.
- **Misurato:** non misurata sul PC.
- **Limiti:** sotto il 100% l'immagine perde qualcosa; da controllare contorno, erba e foglie in movimento.
- **Dove sta:** `src/core/settings/auto_graphics.gd` e `auto_graphics_driver.gd`; [note di prova](../production/qa/evidence/grafica-automatica/README.md).

### Terreno che sente chi passa
- **Stato:** spenta (`grass_feels_steps` è falso).
- **Problema:** Wren e le creature attraversano l'erba senza toccarla.
- **Come funziona:** una griglia di 40 m attorno alla camera, calcolata sulla scheda grafica. Dove passa un corpo l'erba si corica, resta calpestata, si rialza in una decina di secondi. I colpi d'ala la scuotono.
- **Come si usa:** `grass_feels_steps` sulla terra. Filmato e tempi: `tools/godot/touch_field_film.tscn`.
- **Misurato:** memoria prevista meno di 1 MB. Tempo sulla scheda **non ancora misurato** sul PC (la stima è sotto 0,2 ms).
- **Limiti:** non provata in uno scontro vero; fino a 16 corpi e 8 raffiche insieme.
- **Dove sta:** `src/rendering/touch_field.gd`, `touch_field.glsl`, `meadow_steps.gd` (PR 647); E-103.

### Foglie disegnate come solide
- **Stato:** in prova, da misurare sul PC. Nel gioco non è acceso.
- **Problema:** `alpha_to_coverage` con `ALPHA_ANTIALIASING_EDGE` fa passare tutte le chiome nella passata dei trasparenti di Godot, in ordine dal fondo: i bordi delle foglie si colorano più volte nello stesso punto. Nel villaggio di Cedar Deep quella passata vale 4,67 ms in QHD, ma quanta parte siano le foglie non è ancora misurato.
- **Come funziona:** senza bordo sfumato, solo con `ALPHA_SCISSOR_THRESHOLD`, le foglie si disegnano fra gli oggetti solidi. Le carte sono già tagliate sul contorno del disegno, quindi il bordo lo ammorbidisce l'MSAA.
- **Come si usa:** la mappa dei costi misura le varianti "foglie con bordo netto" e "senza foglie, ombre tenute".
- **Misurato:** cloud, soli cedri del villaggio, 1080p con bordi 4x: tempo del disegno software da 636-800 a 595-600 ms. Contro un'immagine a pixel doppi per lato, l'errore medio su 255 va da 2,55 a 2,69 e lo sfarfallio con la camera in movimento da 1,95 a 2,01.
- **Limiti:** la scheda software non sa fare i bordi 2x del gioco; provati solo gli alberi di Cedar Deep, non le piante delle altre terre.
- **Dove sta:** `tools/godot/gpu_cost_map.gd`; gli shader sono `storybook_leaves.gdshader` e `crown_leaves.gdshader`.

### Bordi pieni, colori su un quarto dei punti
- **Stato:** spenta (in `main` dalla PR 661).
- **Problema:** in QHD quasi tutto il tempo cresce con il numero di punti da colorare.
- **Come funziona:** bordi e fili d'erba restano a piena risoluzione, i colori si calcolano su un quarto dei punti. L'immagine si ricompone usando anche i fotogrammi precedenti.
- **Come si usa:** si accende aggiungendo il nodo `SplitShading` sotto la vista della terra.
- **Misurato:** cloud, errore medio su 255 contro un'immagine di riferimento: 3,4-4,7, contro 2,6-3,2 del disegno normale e 5,0-6,3 dell'FSR 2 di Godot a parità di punti. PC, QHD (27/12/2026, Cedar Deep): villaggio 25,53 → 19,23 ms, torrente 18,51 → 12,90.
- **Limiti:** immagine più morbida; non provata con Wren e creature in movimento; non va sommata all'FSR 2.
- **Dove sta:** `src/rendering/split_shading*.gd` e `.glsl` (PR 661); [tech](tech/tecniche-nuove-rendering-2026-12.md) §8.

### Fumo illuminato da sei lati
- **Stato:** spenta: nessuna scena la usa.
- **Problema:** il fumo dei camini ha una luce finta e in controluce resta grigio; la nube di gas ignora le luci.
- **Come funziona:** due texture dicono quanta luce attraversa lo sbuffo da destra, sinistra, alto, basso, davanti e dietro. Lo shader le mescola secondo la posizione di ogni luce.
- **Come si usa:** `SixWaySmoke.chimney(misura)`, `.campfire()`, `.heavy_blow(raggio).burst(nodo, punto)`.
- **Misurato:** cloud: rende in controluce e al tramonto, di lato e dall'alto è quasi pari a oggi. Letture per punto: 2,0 in media contro 2,3 di oggi, su un'area del 44% più piccola. Millisecondi **non misurati**.
- **Limiti:** in controluce ogni sbuffo ha un bordo chiaro, troppo evidente nella polvere; non riceve ombra da case e alberi; non provato in una terra vera.
- **Dove sta:** `src/vfx/six_way_smoke.gd`, `assets/art/shaders/six_way_smoke.gdshader`; le texture si rifanno con `tools/vfx/make_six_way_smoke.py`; [tech](tech/tecniche-nuove-rendering-2026-12.md) §C.

### Ombre di contatto
- **Stato:** spenta: nessuno shader del gioco la legge.
- **Problema:** l'erba non sta nella mappa delle ombre, quindi non fa ombra e sembra appoggiata.
- **Come funziona:** prima dei colori un calcolo parte da ogni punto dello schermo e cerca verso il sole se qualcosa lo copre. Il risultato toglie solo la luce del sole: lampade, cielo e ciò che è già in ombra non cambiano.
- **Come si usa:** `effect.sun = sole; ContactShadows.apply(world_environment, effect)`, e gli shader devono includere `contact_shade.gdshaderinc`.
- **Misurato:** cloud: differenza 0 su muro in ombra, lampada e cielo; il prato si scurisce da 128 a 120 su 255. Millisecondi **non misurati**, stima 0,7-1,3 ms in QHD.
- **Limiti:** le ombre dei fili sottili sono tratteggiate e da vicino sfarfallano di più (da 2,8 a 7,4 nella prova a 720p, ombre in movimento comprese). Per stivali e sassi vicini il guadagno è minimo. Il 25/12 provate nel borgo sui soli oggetti e sul suolo (`MicroShadows`, tolta): alla fontana cambia lo 0,1% dei punti, alla macina il 3,9%, e a occhio non si vede. **Scartate** per gli oggetti: quel compito resta a `SkyShade`. Nel cloud la profondità con bordi lisci 2x si legge vuota: provare con 4x o senza. Agisce solo su ciò che è a schermo.
- **Dove sta:** `src/rendering/contact_shadows.gd` e `.glsl`; prova `tools/godot/contact_shadows_shots.tscn`; [tech](tech/tecniche-nuove-rendering-2026-12.md) §6.

### Orme disegnate lungo i giri dei paesani
- **Stato:** in uso a Floe.
- **Problema:** le orme sparse a caso non portano da nessuna parte.
- **Come funziona:** il generatore legge i percorsi veri dei paesani e posa più file di orme lungo ciascuno, più fitte dove passano in tanti. Ogni orma è un solo incavo, suola e tacco, con il fondo più scuro.
- **Come si usa:** si rilancia `design/levels/floe/gen_layout.py --install` quando cambia un percorso.
- **Misurato:** cloud: memoria delle texture uguale (1266 MB). Millisecondi non misurati.
- **Limiti:** sono fisse; non registrano i passi di chi gioca.
- **Dove sta:** `design/levels/floe/gen_camp.py` (`tracks`), `src/levels/dressing/snow_tracks.gd`, `assets/art/shaders/snow_print.gdshader`.

### Impronte su neve e fango
- **Stato:** spenta: il terreno del gioco non la legge ancora.
- **Problema:** neve e fango restano intatti dove si cammina, e una pista non si può seguire (I-128).
- **Come funziona:** ogni impronta sta in una lista con forma (stivale, zampa, zoccolo, solco), profondità ed età. Una mappa di 20 m attorno alla camera, 2 cm a punto, ridisegna solo i riquadri che cambiano. Tornando sul posto le impronte ci sono ancora, invecchiate.
- **Come si usa:** nodo `FootprintField`, poi `dress(materiale)`, `lit_by(sole)` e `stamp(...)` a ogni piede che tocca terra.
- **Misurato:** cloud: allontanandosi 60 m e tornando l'immagine è identica. Memoria 5,2 MB. Millisecondi **non misurati**, stima sotto 0,2 ms.
- **Limiti:** tracce deboli sulla neve a sole alto; svaniscono a circa 14 m davanti alla camera; non si salvano su disco; non ancora legate ai piedi animati; zoccolo e `follow()` mai guardati a schermo.
- **Dove sta:** `src/rendering/footprint_field.gd`, `.glsl`, `footprint_ground.gdshaderinc`; prova `tools/godot/footprint_shots.tscn`; [tech](tech/tecniche-nuove-rendering-2026-12.md) §B.

### Luce del cielo che sa che cosa la copre
- **Stato:** spenta. Resa approvata da Valerio il 24/12/2026; si accende se la misura sul PC rientra nei limiti (1080p sotto 16,7 ms; in QHD al massimo +0,8 ms, oppure comunque sotto 16,7 ms).
- **Problema:** la luce d'ambiente è un colore caldo uguale ovunque: sotto gronde, chiome e muri non c'è buio, e l'ombra ha la tinta del sole.
- **Come funziona:** dalla profondità dell'immagine si calcola, a metà risoluzione, quanto cielo è coperto attorno a ogni punto e quanta luce rimbalza dalle cose vicine. Il risultato va al motore al posto della sua occlusione, che resta spenta: vale per tutti i materiali senza toccarne gli shader. La luce d'ambiente vira al viola-blu ma tiene la forza decisa dall'ora e dal tempo.
- **Come si usa:** `SkyShade.apply(world_environment, SkyShade.new())`; con `null` si toglie. Manopole: `radius`, `power`, `sky_hue`, `sky_share`, `sky_fill`, `on_lights`, `bounce`.
- **Misurato:** cloud: camminando nel prato non sfarfalla più di oggi (6,8 su 255 con e senza; borgo non misurato), prato più scuro del 4% (rosso da 165 a 156 su 255 dopo la regolazione, prima 149). Di notte le ombre si approfondiscono senza perdere le finestre. Versione leggera, `SkyShade.new(1)`: a occhio uguale. Millisecondi **non misurati**, stima 1,4 ms in QHD; la mappa dei costi ha le righe "con luce del cielo coperta, giri 2" (piena) e "giri 1" (leggera).
- **Limiti:** vede solo ciò che è sullo schermo; il prato perde un poco d'oro; negli interni si fa da parte, perché le stanze hanno già la loro luce e la loro occlusione; provata in Hollow Plains, e in Cedar Deep senza le texture del suolo; non provata con il disegno su filo separato.
- **Dove sta:** `src/rendering/sky_shade.gd` e `.glsl`; [tech](tech/tecniche-nuove-rendering-2026-12.md) §9.

### Ombre d'orizzonte
- **Stato:** spenta, solo Hollow Plains. Si accende se la misura sul PC la conferma.
- **Problema:** oltre l'ombra di Godot gli oggetti sembrano appoggiati sul nulla, e disegnare ombre lontane costa caro.
- **Come funziona:** la terra vista dall'alto diventa una mappa di altezze (suolo, case, chiome con la loro base). Un calcolo sulla scheda segue da ogni punto due raggi, al bordo alto e al bordo basso del sole: fra i due c'è la penombra. Entro 40-51 m resta l'ombra di Godot, oltre subentra la mappa. Si rifà solo quando il sole si sposta, a strisce, e sfuma dalla vecchia alla nuova. Gli shader si modificano in memoria, senza toccare i file.
- **Come si usa:** `-- --horizon-shadows` all'avvio, `true` nella riga di `hollow_plains_world.gd`, oppure `set_enabled(true)` durante il gioco.
- **Misurato:** cloud, alle 7: chiamate di disegno delle ombre all'arrivo da 1881 a 399, dall'alto da 782 a 21; triangoli nelle ombre da 1,18 milioni a 395 mila e da 631 a 114 mila. Millisecondi sul PC **non misurati**.
- **Limiti:** celle da 1,5 m, quindi vicino alle case le ombre di alberi affiancati possono fondersi; i materiali standard di Godot e le mesa non la ricevono; ombre brune come quelle di oggi, non viola.
- **Dove sta:** `src/rendering/horizon_*`; misura `tools/godot/shade_compare.tscn`; [confronti](../production/qa/evidence/ombre-e-volume/README.md); [ricerche](ricerche/ombre/README.md).

### Ciuffi e conche nel prato
- **Stato:** spenta, solo Hollow Plains. Scelta da Valerio il 25/12/2026: si accende dopo la misura in QHD. **Alternativa** alla parte prato di "Luce che attraversa i materiali": se quella è accesa, questa non parte.
- **Problema:** l'erba è un tappeto alto uguale, con la stessa luce alla radice e in punta.
- **Come funziona:** un solo campo di altezze attorno a chi guarda decide quanto cresce ogni ciuffo e ferma il sole lungo il suo raggio. La luce non viene tolta ma spostata: misurata contro la media di pochi metri attorno, va sulle cime e lascia viola le conche. Vicino a strade e case l'erba tiene l'altezza di oggi.
- **Come si usa:** `-- --meadow-shade`, `true` nella riga di `hollow_plains_world.gd`, oppure `set_enabled(true)`. Manopole: `shape`, `turn`, `splay`, `violet`, `ground_shade`.
- **Contro lo sfarfallio (dal metodo di [Ghost of Tsushima](https://www.youtube.com/watch?v=Ibe1JBF5i5Y), minuto 14):** ogni filo porta scritta la propria larghezza e si allarga quando è di taglio o più sottile di 1,5 punti dello schermo (`ms_pixel`, `ms_side`); i fili di un ciuffo prendono una luce sola; spighe e fili lontani vanno verso il colore del ciuffo (`ms_ears`, `ms_far`).
- **Misurato:** cloud, camminando a passi di 6 cm: differenza fra un fotogramma e l'altro 14,2 su 255 contro 15,6 di oggi (-9%; in lontananza -12%) con i bordi lisci 4x, 20,8 contro 22,3 (-7%) senza bordi lisci e con il vento. La prima versione era sopra oggi del 12%. Prato più chiaro del 3-4% a 720p. Quando la mappa si sposta con chi cammina, entro 25 m la luce non cambia affatto e la sua media al massimo dello 0,3%: nessun salto. Millisecondi sul PC **non misurati**: i fili più larghi coprono più punti, quindi la misura va rifatta con questa versione.
- **Limiti:** a mezzogiorno si vede poco; in campo aperto l'erba più alta può coprire oggetti piccoli e creature.
- **Dove sta:** `src/rendering/meadow_shade*`; prova in movimento `tools/godot/meadow_walk_check.tscn`; [confronti](../production/qa/evidence/ombre-e-volume/README.md).

### Chiome come volumi
- **Stato:** spenta, solo Hollow Plains. Scelta da Valerio il 25/12/2026: si accende dopo la misura in QHD. **Alternativa** alla parte chiome di "Luce che attraversa i materiali": se quella è accesa, questa non trova foglie da vestire.
- **Problema:** le chiome sono un blocco di un solo verde.
- **Come funziona:** per ogni foglia si calcola una volta quante foglie ha attorno in sei direzioni, e il numero sta in otto byte del vertice. Il sole si spegne attraversandole: lato chiaro, lato freddo, solchi scuri. Vale per tutti i livelli di dettaglio e non legge texture in più. Il calcolo si fa all'accensione, quindi un albero nuovo non va preparato.
- **Come si usa:** `-- --canopy-volume`, `true` nella riga di `hollow_plains_world.gd`, oppure `set_enabled(true)`. Manopola: `density`.
- **Misurato:** cloud: accensione 0,67 s, circa 0,4 MB più la copia delle mesh. Millisecondi sul PC **non misurati**.
- **Limiti:** veste solo gli alberi presenti all'accensione; al tramonto il lato in ombra è quasi una tinta sola.
- **Dove sta:** `src/rendering/canopy_*`; [confronti](../production/qa/evidence/ombre-e-volume/README.md).

### Scelta pianta per pianta sulla scheda grafica ("setaccio")
- **Stato:** spento (in `main` dalla PR 669). Entra solo con almeno 1 ms in meno sul PC, senza picchi peggiori e dopo che Valerio ha visto il confronto.
- **Problema:** Godot sceglie cosa disegnare a celle di piante, quindi disegna anche ciò che è fuori vista, nascosto o troppo fine.
- **Come funziona:** la scheda grafica controlla ogni pianta e ogni sasso e disegna solo quelli che servono, con il dettaglio giusto. Alberi e cespugli tengono il dettaglio di oggi, perché cambiandolo perdono rami (E-105).
- **Come si usa:** nessun livello lo usa. Prova sul PC: `tools/godot/instance_sieve_probe.tscn -- <terra> <viste> <cartella>`, lanciata con `tools/godot/model_lab/godot_forward.sh`.
- **Misurato:** cloud, conteggi: triangoli in meno dal 21% al 58% (borgo delle Pianure da 7,0 a 2,9 milioni); al cantiere di Cedar Deep chiamate di disegno da 3665 a 1481. Millisecondi **non misurati**.
- **Limiti:** non tocca ombre, collisioni, erba ad anelli e pezzi dei kit. Più memoria video (circa 50 MB nella prima prova sulle Pianure). Dopo una svolta secca un oggetto può comparire con un fotogramma di ritardo.
- **Dove sta:** `src/rendering/instance_sieve.gd` e `.glsl`, `far_depth.gd`; [tech/setaccio-istanze.md](tech/setaccio-istanze.md).

### Luce che attraversa i materiali
- **Stato:** spenta: chiome e prato sono pronti in `src/`. Ghiaccio, tende, lanterne, pelo e neve sono solo prototipi.
- **Problema:** la luce si ferma alla superficie. Le chiome sono un blocco unico, l'erba è chiara fino alla radice, il ghiaccio brilla anche al buio, tende e lanterne sono cartoni opachi.
- **Come funziona:** per ogni punto quattro numeri dicono quanta materia c'è fra lui e l'aria aperta, in ogni direzione. Dal sole si ricava quanta luce arriva e con che colore, calcolato dalla materia e non scelto a mano (Kubelka-Munk per i fogli sottili, assorbimento per ghiaccio e corpi spessi). Ogni modello di albero porta un piccolo volume; il prato usa una formula e una mappa di dove cresce l'erba, fatta al caricamento.
- **Come si usa:** aggiungere `-- light-in-matter` all'avvio, oppure `LightInMatter.use(true)` prima di caricare una terra. Un albero nuovo si prepara con `tools/art/crown_light/bake_crowns.py`; senza, tiene l'aspetto di oggi. Confronti: `tools/godot/light_in_matter_shots.tscn`.
- **Misurato:** cloud: nelle Pianure la luminosità media resta entro il 2% di oggi di giorno, con masse di foglie in luce e in ombra e steli scuri alla base ([prima e dopo](../production/qa/evidence/luce-nei-materiali/pianure-prima-e-dopo.jpg)). Chiome: 237 operazioni per punto contro 256, ma 718 per vertice contro 230. Erba: 2236 per punto contro 2185, circa 1620 per vertice contro 1219. Suolo: 7006 contro 6859. Memoria: al massimo 66 KB per modello di albero, 2,4 MB per la mappa del prato. Millisecondi e memoria video sul PC **non misurati**.
- **Limiti:** il guadagno è netto da vicino e a mezzogiorno, piccolo da lontano e sulle querce verdi con il sole dietro. L'erba sfarfalla un po' di più (55-70% in più sui dettagli fini). Di giorno le lampade non illuminano le chiome. Canne, felci e fiori restano come oggi.
- **Scartati per strada:** pelle e capelli di Wren, piume, membrane delle ali: nessun guadagno visibile. Il ghiaccio perde ancora contro oggi al crepuscolo.
- **Dove sta:** `src/rendering/light_in_matter.gd`, `src/rendering/crown_field.gd`, `src/levels/dressing/meadow_map.gd`, `assets/art/shaders/crown_*` e `meadow_*`, `prototypes/luce-nei-materiali/`, ricerche in `docs/ricerche/luce-nei-materiali/`.

### Rilievo vero delle superfici
- **Stato:** suolo pronto in `src/`, ma nessuna terra lo accende; mura, muretti a secco e fontana delle Pianure **in gioco**; edifici e tronchi solo prototipi.
- **Problema:** terra, selciati, tetti e tronchi sono piatti con una normal map: niente spessore, niente contorno.
- **Come funziona:** un anello di triangoli fitti (1,6 cm ai piedi) segue Wren e si sposta con l'altezza delle texture del suolo; il dettaglio più fine lo trova una ricerca corta nel pixel; orizzonti precalcolati dicono dove il rilievo si fa ombra da solo. Il terreno liscio si apre sotto l'anello con un foro quadrato. Pezzi nuovi: mesh scolpite dalla mappa di altezza. Muri già fatti: ogni pietra ritagliata a tagli piani e UV ricotte ([prova](../prototypes/rilievo-vero/rocce/README.md)), a pari triangoli.
- **Come si usa:** `tools/relief/bake_ground_relief.py` cuoce orizzonti e altezze di una terra; poi `GroundRelief.apply(terreno, sole, strati)` dopo `paint_storybook`, `follow(posizione)` a ogni fotogramma, `lift_at(punto)` per gli oggetti posati. I piedi si adattano da soli: `FootPlanter` (Wren) e `CreatureFooting` (creature) chiedono la quota a `DrawnGround`, che risponde solo se il raggio ha toccato quel terreno. Un `FootprintField` deve vestire anche `material()`. Vuole altezze vere nell'alfa del colore (1 = sporgente): la luminanza del dipinto non basta. Lastre e selciati senza rotazione anti-ripetizione, altrimenti le pietre si tagliano.
- **Misurato:** cloud: selciato, strada e greto delle Pianure cambiano a colpo d'occhio ([prima e dopo](../production/qa/evidence/rilievo-suolo/prima-e-dopo.jpg)); 88 mila triangoli; 3,3 MB di memoria video per cinque strati; `lift_at` 0,002-0,015 ms (prima 0,03-0,04 sulla stessa macchina) e combacia con la forma disegnata. Piedi di Wren con le clip vere: punti sepolti da 0,5-2,4 a 0,1-1,1 cm (95° percentile), 0,01-0,05 ms in più per tick. Millisecondi sul PC **non misurati**: la prova è pronta in `tools/godot/ground_relief_bench.gd`. La prima versione era stimata 3-5 ms in QHD; questa sceglie le texture prima di leggerle e non rifà i conti del terreno.
- **Limiti:** sui pendii ripidi si spegne da solo; erba, abitanti e fisica stanno ancora sul suolo liscio (fino a 10 cm nei solchi); Wren è [provato nel gioco](../production/qa/evidence/rilievo-suolo/piedi-di-wren.jpg), fra le creature solo Tarantasio e solo coi numeri. Oltre i 30 m manca la seconda scala delle texture; si fondono due strati per punto, non di più. Quando l'anello si sposta di 10 cm a telecamera ferma cambia lo 0,3% dei pixel del selciato, lo 0,03% in modo netto: punti isolati sul bordo delle pietre. In corsa i tremolii sono 0,29-0,33% dei punti contro 0,25-0,28% del suolo di oggi, dall'alto 0,19 contro 0,10. Muri ritagliati: bene mura, muretti a secco e fontana ([nel gioco](../production/qa/evidence/rilievo-suolo/muri-prima-e-dopo.jpg)); i muri di sostegno perdono carattere e vanno lasciati. Mura, muretti a secco e fontana delle Pianure sono già in gioco così.
- **Scartati per strada:** mappe di coni (12-16% di letture in più), tessellazione di Terrain3D (arrotonda i sassi, più triangoli), ritaglio del contorno sui tronchi del gioco (scopre il guscio dell'inchiostro).
- **Strati definitivi delle Pianure:** cotti con `tools/relief/lands/hollow_plains.json` in `assets/art/environments/ground/hollow_plains/hollow_plains_relief.tres` (4,0 MB di memoria video per sei strati). Profondità scelte a schermo: paglia 5 cm, sentiero 4, ghiaia 7, solchi 12, selciato 5,5, argilla 7 ([prima e dopo](../production/qa/evidence/rilievo-suolo/strati-definitivi-prima-e-dopo.jpg)). Sui pendii il rilievo arriva fin dove la terra smette di prendere le texture dall'alto (`side_view`: 44 gradi nelle Pianure, 33 altrove).
- **Dove sta:** `src/rendering/ground_relief*`, `tools/relief/`, `prototypes/rilievo-vero/`; [ricerche](ricerche/rilievo-superfici/README.md).

## Tecniche in prova

### Luce di Cycles nei vertici per i modelli grigi

- **Dove:** `tools/blender/narrows_porto/interni.py` e `interni.html`.
- **Come:** ogni faccia si divide in quadretti di 13 cm, Cycles calcola la luce una volta sola negli angoli, il browser disegna i fotogrammi con Wren animata. Una stanza chiede 1-3 minuti di calcolo, 400 fotogrammi circa 40 secondi.
- **Attenzione:** gli angoli esatti cadono dentro i pezzi vicini e diventano neri. Si leggono su una copia dei quadretti rientrata del 14% e staccata di 4 mm, poi si fa la media fra gli angoli in comune. Le facce girate al contrario restano nere: prima si orientano.
- **Limite:** le ombre hanno la finezza dei quadretti. Serve per decidere spazi e composizione, non per le immagini finali.

### Ossa di torsione e mezze ossa alle giunture
- **Stato:** in prova su tubi con le misure di Wren (27/12/2026). In Godot la calcola `LimbHelpers`, che nelle sette pose coincide con Blender entro 0,02 mm. Non è ancora attaccato a nessun personaggio: il Wren di oggi non ha queste ossa.
- **Problema:** con le 53 ossa di oggi, girando la mano di 85° il polso scende al 54% della sezione e il ginocchio piegato al 42%.
- **Come funziona:** tre ossa per tratto di arto distribuiscono il giro attorno all'asse. Un osso per giuntura gira della metà della piega e spinge di pochi millimetri verso l'esterno. Conta la sfumatura dei pesi: deve avere il massimo piatto, non a punta, altrimenti il ginocchio diventa uno spigolo.
- **Risultato:** sezione al 94% nelle torsioni, 74-89% nelle pieghe; volume fra 93 e 98% in sette pose.
- **Limiti:** resta una piccola fessura dietro il ginocchio a 130°, da chiudere con i pesi della maglia vera. L'osso di correzione deve avere gli stessi assi dell'osso che lo comanda.
- **Dove sta:** `tools/blender/wren/scheletro.py`, `src/gameplay/player/limb_helpers.gd`, [pagina](https://claude.ai/artifact/F9bP5nu6Tzt8Rsias4RbbP).

### Superfici realistiche degli interni: un nodo shader dentro Material Maker
- **Stato:** in prova su quindici superfici (28/12); Valerio le ha viste nella prima versione ("buona base"). Non usate nel gioco.
- **Problema:** le superfici della libreria sono dipinte e con le fughe scure; agli interni del porto servono realistiche e senza linee.
- **Come funziona:** ogni superficie è un solo nodo shader (GLSL con rumori periodici) in un grafo `.ptex`: si apre nella GUI e i cursori Wear e Variant rifanno le varianti. Material Maker ricava le normali; lo script calcola l'occlusione.
- **Come si usa:** `tools/art/material_maker/interior_surfaces.py <cartella> --godot <bin> --mm <sorgenti di Material Maker>`. Nessun credito.
- **Misurato:** quindici superfici (sei a 4096, quattro a 2048, cinque a 1024) in circa 6 minuti nel cloud (lavapipe); bordi senza giunte (salto ai bordi non superiore a quello fra pixel vicini). Memoria calcolata in BC7: 21,3 MB per mappa a 4096. Millisecondi non misurati.
- **Trappole:** Material Maker esporta la profondità, non l'altezza (va invertita); usura da passaggio, acqua e fumo va per posizione nello shader di gioco, non nella texture.
- **Dove sta:** grafi in `assets/art/environments/materials/interiors/`.

### Superfici degli interni dalle scansioni CC0
- **Stato:** in prova (28/12), su richiesta di Valerio di puntare al fotorealismo. Non usate nel gioco.
- **Problema:** il solo disegno a nodi resta "disegnato" (corteccia a strisce, legni uniformi).
- **Come funziona:** si parte da scansioni di materiali veri (Poly Haven, CC0): il legno si ritaglia dentro le assi e si
  ricompone senza giunti, il colore si porta verso la tavola, i rilievi a mano del nodo si sommano alle normali.
- **Come si usa:** `tools/art/material_maker/photo_surfaces.py <cartella> --made <uscita di interior_surfaces.py>`.
- **Trappole:** una scansione di 1 m ripetuta si nota; scegliere da 2 m quando c'è. La forma vista di profilo (trefoli,
  intreccio, placche) va modellata: la superficie porta solo la grana.
- **Dove sta:** fonti in `docs/ricerche/superfici-interni/README.md`.

### Dettaglio ripetibile per i vestiti dei personaggi
- **Stato:** in prova (28/12). Materiali consegnati, non ancora montati su Wren.
- **Problema:** il colore del modello è uno solo per tutto l'atlante e da vicino cuoio e tessuti sono lisci.
- **Come funziona:** tasselli 1024 con normali e un dettaglio impacchettato (moltiplicatore del colore neutro, rugosità, occlusione fine), tolte le variazioni larghe per non mostrare la ripetizione. Grana da scansioni CC0; cordino e filo da un nodo shader di Material Maker. Le maschere di usura nascono dalla geometria (pieghe, bordi, sfregamento) sulle UV esistenti.
- **Come si usa:** `tools/art/material_maker/garment_surfaces.py <cartella> [--godot <bin> --mm <dir>]` e `wren_wear_masks.py <glb> <png>`. Nessun credito.
- **Misurato:** memoria calcolata in BC7, circa 2,7 MB a materiale e 5,3 MB le maschere. Millisecondi non misurati.
- **Trappole:** le pieghe lunghe di una scansione si riconoscono subito in un tassello di 12 cm (scegliere il ritaglio più uniforme); le costine del farsetto sono già nel modello e non vanno rifatte nel tassello.
- **Dove sta:** script in `tools/art/material_maker/`, grafi in `assets/art/characters/wren/materials/`.

### Geometria che si infittisce da vicino
- **Origine:** adattata
- **Stato:** in prova, cinque prototipi, nessuno acceso nel gioco. Due vanno avanti (minuteria e scaglie), uno resta per pochi oggetti tondi (suddivisione), due sono fermi.
- **Problema:** da vicino il suolo è vuoto, la pelle delle creature è dipinta e i bordi dei modelli mostrano gli spigoli.
- **Come funziona ed esito nel cloud:**
  - **Minuteria:** cumuli di sassi, ghiaia, foglie, paglia e rametti veri, posati e scelti a ogni fotogramma dalla scheda grafica, senza comparse visibili. Provata nelle Pianure vere: si vede a colpo d'occhio su strada, cerchio di pietre e alberi, quasi niente in piazza ([prima e dopo](../prototypes/geometria-fitta/minuteria/gioco/prima-dopo.jpg)). In QHD fino a 307 mila triangoli, 98 MB.
  - **Scaglie:** scaglie sovrapposte che crescono dalla pelle e seguono lo scheletro. Sul Tarantasio, in scena di prova, netto fino a 4 m ([confronto](../prototypes/geometria-fitta/scaglie/confronto.jpg)): 231 mila triangoli a 3 m, circa 60 MB. Scartata per i tetti.
  - **Suddivisione:** arrotonda oggetti tondi con pochi triangoli (secchio, giara). Non serve a case e assi, da evitare sui personaggi. Ha difetti aperti con oggetti in movimento.
  - **Grappoli** (ferma): il dettaglio si sceglie pezzo per pezzo su modelli da 2 milioni di triangoli. Nessun guadagno visibile sui livelli di Godot; contando i vertici conviene solo entro circa 3 m.
  - **Vertici che scivolano** (ferma): cambio di dettaglio senza salti (al massimo 1 su 255), ma senza guadagno visibile.
- **Come si usa:** README di ogni cartella. Sul PC: `minuteria/gioco/prova_pc.tscn` dopo `porta.sh`.
- **Misurato:** solo cloud. Millisecondi **non misurati**.
- **Limiti:** Wren affonda fino allo stinco nei cumuli (manca la collisione) e l'erba li attraversa; fra 12 e 30 m sul Tarantasio ricompaiono le vecchie celle dipinte; non provati TAA, corsa a cavallo e suolo in rilievo acceso.
- **Dove sta:** `prototypes/geometria-fitta/` ([stato e difetti aperti](../prototypes/geometria-fitta/STATO.md)), [ricerche](ricerche/geometria-fitta/README.md), [limiti del motore](tech/geometria-gpu-godot-4.7.md).

### Texture caricate solo quando servono
- **Stato:** in prova, sul ramo [`claude/project-thread-supmeb`](https://github.com/Vale-P-95/GameStudio/tree/claude/project-thread-supmeb/prototypes/flusso-texture). Non provato in una terra vera.
- **Problema:** la scheda ha 6 GB e tiene in memoria texture intere anche per oggetti lontani.
- **Come funziona ed esito nel cloud:**
  - **Livelli:** di ogni texture si tiene solo la risoluzione che la vista richiede. Corridoio di prova da 672 a 251 MB di picco, senza cambiare gli shader. È la strada scelta.
  - **Pagine:** solo i quadratini visibili. Un 16K in 101 MB invece di 725, ma correndo in QHD il 10% dei punti resta morbido.
  - **Formato scelto mappa per mappa:** solo 13% in meno di BC7.
  - **Oltre il 4K:** dettaglio calcolato quando serve. Bene su tessuto e muratura; la corteccia sembra sughero.
- **Misurato:** solo cloud. Millisecondi **non misurati**.
- **Prossimo passo:** Cedar Deep vera, con Wren e le armi.

### Aria con volume

- **Origine:** adattata; il modo di mettere i campioni e di unire nebbia, raggi e nuvole è nostro. Studi e fonti in `docs/ricerche/aria-volume/`.
- **Stato:** nel gioco a Cedar Deep ma **spenta** (D-069): la misura del 27/12 non è passata, ora è alleggerita e va rimisurata. In prova nelle altre terre.
- **Problema:** l'aria non ha corpo: niente raggi, nebbia che scorre o foschia che si illumina.
- **Come funziona:** un effetto solo segue lo sguardo di un punto ogni nove e chiede alle ombre del sole dove l'aria è illuminata. I tratti si mettono con una formula chiusa e si pesano con lo spessore esatto dell'aria, senza tentativi ripetuti; i fotogrammi vicini ricompongono l'immagine piena. La nebbia fredda è una piccola simulazione che scende nelle conche e gira attorno a rocce e case. Le nuvole fanno ombra insieme a terra e aria. Nei boschi fitti i vuoti fra le chiome sono un disegno fermo nel mondo portato giù lungo il sole: raggi e aria in ombra anche dove le ombre del motore finiscono. Servono vuoti piccoli e rari con un sole forte: con tanti vuoti la luce si somma in un velo giallo e i raggi spariscono. L'aria sopra le chiome ha una luce a parte, così il cielo tiene il suo colore; col sole basso i vuoti si misurano di traverso alla luce. Le tinte vengono dal sole e dalla nebbia della terra, così l'aria non cambia i colori scelti da chi cura la luce.
- **Come si usa:** una terra chiama `LivingAir.follow_quality`; i numeri stanno in `src/rendering/living_air/data/<terra>.json`. **Per spegnerla:** `"on": false` in quel file, oppure `-- --no-living-air` per una sola partita; con la qualità grafica bassa è già spenta. Per confrontare: `prototypes/aria-viva/terra/scatta.sh gioco=1`; per misurare: `terra/misura.gd`, che scrive anche il tempo di ogni passaggio. Per provare modifiche agli shader in secondi: `terra/scatti.gd` registra fotogrammi veri (ordine `registra`) e `terra/ripeti.sh` rifà solo l'aria su quelli.
- **Misurato sul PC (GTX 1660 Super, 27/12, prima di alleggerirla):** QHD +2,3 ms (villaggio 23,1 → 25,5; gola 25,3 → 27,5; bosco 20,2 → 22,4), +1,4 alla qualità leggera, 1080p +1,2/1,7, +35 MB. Limite 0,9 ms: non passata.
- **Alleggerita il 27/12, da rimisurare (obiettivo 0,5 ms):** letture in QHD da 46 a circa 18 milioni per fotogramma e molti meno conti, scarto medio dell'immagine 0,14% da fermo; in cammino la grana sale da 0,3% a 0,5% e a occhio non si distingue. Che cosa ha reso: (1) le formule chiuse dipendono solo da distanza e pendenza dello sguardo, quindi si calcolano una volta a fotogramma in una tabella 256x256, e una lettura vale centinaia di conti; la stessa tabella rovesciata dà il posto dei campioni; (2) si chiede prima se il vuoto fra le chiome è aperto, e solo allora si leggono ombre e nuvole; (3) dove il bosco è chiuso non si cammina, e dove l'aria o la nebbia sono sottili si guarda in meno punti; (4) l'ultimo passaggio lavora su 2x2 pixel e salta quelli senza aria davanti; (5) la finezza si conta in righe dello schermo, non in pixel: in QHD un raggio ogni 4x4; (6) il riepilogo della nebbia si rifà solo quando la nebbia cambia.
- **Imparato:** contare le letture non basta a stimare il tempo. La stima di 1-1,5 ms ignorava i conti per raggio e per pixel, che erano la parte grossa.
- **Provato su:** Cedar Deep (villaggio nuovo, gola, bosco, sera), Stillmere e Narrows a confronto con le loro tavole, Eight Vales in una vista sola; tutto in disegno software.
- **Limiti:** in movimento resta un po' di grana (circa due volte meno di prima) e i raggi sottili si ammorbidiscono; le chiome sono una media del bosco, non seguono ogni albero. I pezzi di shader sono file `.glslinc` letti a mano: quando si farà l'esportazione vanno aggiunti ai file inclusi, con `data/*.json` e `blue_noise.png`.
- **Dove sta:** `src/rendering/living_air/`; prove, confronti e altre terre in `prototypes/aria-viva/` (stato in `STATO.md`).

### Luce nelle stoffe
- **Stato:** in prova, sul ramo [`claude/project-thread-djgbvp`](https://github.com/Vale-P-95/GameStudio/tree/claude/project-thread-djgbvp/tools/art/sheet_light), spenta. Pronti i primi sette pezzi.
- **Problema:** tende, vele, stendardi e lanterne sono cartoni opachi.
- **Come funziona:** uno strumento separa la tela dal resto del modello, le dà pieghe e peso, e uno shader la fa attraversare dalla luce. I modelli di oggi non cambiano.
- **Come si usa:** `tools/art/sheet_light/bake_sheets.py`, con una ricetta per pezzo.
- **Misurato:** millisecondi **non misurati**.
- **Limiti:** i controlli non vedono una piega brutta: ogni pezzo va guardato da due lati. La tela non urta sé stessa.

### Prato più fermo e micro-ombre a terra
- **Stato:** in prova, sul ramo [`claude/project-thread-kemd8m`](https://github.com/Vale-P-95/GameStudio/tree/claude/project-thread-kemd8m), spente.
- **Problema:** il prato a ciuffi sfarfalla camminando; sassi, assi e stivali non fanno ombra dove toccano terra.
- **Come funziona:** valori nuovi per il prato a ciuffi; per le micro-ombre, quelle di contatto limitate a suolo e oggetti solidi, così l'erba non sfarfalla.
- **Misurato:** cloud: differenza fra fotogrammi +5% rispetto a oggi, contro +14% prima dei valori nuovi. Micro-ombre **mai avviate**.
- **Limiti:** le micro-ombre si scartano se la differenza non si vede a colpo d'occhio.

### Acqua viva
- **Stato:** in prova (solo scena separata).
- **Problema:** l'acqua del gioco ha tre onde da formula e cerchi disegnati: non reagisce davvero.
- **Come funziona:** la scheda grafica simula le onde in una finestra che segue il giocatore; rive e rocce le fanno rimbalzare, i corpi fanno scie, la schiuma nasce e viene trasportata.
- **Come si usa:** nodo `LivingWater`; vedi il README.
- **Misurato:** cloud: 5 controlli numerici superati. Millisecondi sul PC **non misurati** (stima 0,3-0,6 ms).
- **Limiti:** un solo livello d'acqua, niente cascate o fiumi in pendenza.
- **Dove sta:** `prototypes/atmosfera-viva/acqua/`.

### Meteo vivo
- **Stato:** in prova (solo scena separata).
- **Problema:** nuvole, ombre e pioggia sono indipendenti: piove ovunque con qualunque cielo.
- **Come funziona:** una mappa del tempo di 4 km simulata sulla scheda grafica dice dove sono le nubi; cielo, ombre, cortine di pioggia, suolo bagnato, pozzanghere e arcobaleno leggono quella.
- **Come si usa:** nodo `WeatherField`, con comandi per le scene di storia; vedi il README.
- **Misurato:** cloud: 7 controlli superati; nella scena di prova pesa quasi quanto il resto. Millisecondi sul PC **non misurati**, probabilmente oltre 0,8 ms.
- **Limiti:** la mappa si ripete ogni 4 km; pioggia anche sotto i tetti; bordi delle nubi da rifinire.
- **Dove sta:** `prototypes/atmosfera-viva/meteo/`, ricerche in `docs/ricerche/acqua-cielo-meteo/`.

### Studio di animazione da video
- **Stato:** in prova: lo strumento è in `main` (PR 687), nessuna clip nuova è ancora nel gioco.
- **Problema:** i movimenti ricavati da un video hanno buchi, tremolio, piedi che scivolano e parti che la camera non ha visto.
- **Come funziona:** un modello 3D (GEM-X) ricava il corpo, MediaPipe le dita e dice che cosa si è visto davvero. Ogni articolazione ha una confidenza: sotto 0,5 è "non misurata". Poi si pulisce in ordine: buchi, scatti, chiusura del ciclo, filtro dove il moto è lento, limiti delle articolazioni, terreno, peso, piedi. Infine si riporta sullo scheletro di Wren.
- **Come si usa:** `tools/mocap/studio/` e il pannello di confronto `tools/godot/anim_studio/` (ognuno ha il suo README).
- **Trappola nota:** un video a 24 fps portato a 30 ripetendo un fotogramma fa pulsare il movimento ogni 5. Si passano solo i fotogrammi veri e si ricampiona a 30; di ogni clip si controlla il ritmo, non solo le pose (E-129, la riga sulla pulsazione).
- **Regole del video:** camera fissa, una persona, fondo liscio, abiti aderenti, figura intera.
- **Misurato:** nelle prove 2D e 3D differiscono sugli arti di 8-26 gradi (mediana): la profondità da una sola camera è debole.
- **Limiti:** un controllo che non si può misurare non conta come superato. Nel gioco entrano solo le animazioni.
- **Licenze e tecniche complete:** [tech/studio-animazione-licenze.md](tech/studio-animazione-licenze.md). Le clip vanno dichiarate nel modulo IA di Steam.

### Regista del fotogramma
- **Stato:** in prova (prototipo separato, non agganciato al gioco).
- **Problema:** istanziare e costruire tutto insieme dà scatti.
- **Come funziona:** i lavori diventano passi piccoli, eseguiti entro il tempo che resta.
- **Come si usa:** progetto Godot autonomo, comandi nel suo README.
- **Misurato:** cloud, resto del gioco simulato: fotogrammi oltre 16,7 ms da 229 a 2. Millisecondi sul PC non misurati.
- **Limiti:** non accorcia un passo grosso; l'anticipo sul movimento non ha dato vantaggi.
- **Verdetto per ora (25/12/2026):** non si aggancia. Nelle misure esistenti nessuno scatto del gioco viene dal creare oggetti mentre si gioca; l'erba ha già il suo limite di 3 ms. Da riaprire se `popin_walk bench` sul PC mostra picchi con `process_ms` alto e nodi nuovi.
- **Dove sta:** [prototypes/grafica-nuova/regista-fotogramma](../prototypes/grafica-nuova/regista-fotogramma/README.md).

### Lontananza in cartolina
- **Stato:** in prova (prototipo separato, non agganciato al gioco).
- **Problema:** nelle vedute molto lavoro sta lontano e cambia poco.
- **Come funziona:** il lontano si disegna di rado in una cache e si ricompone con la parallasse.
- **Come si usa:** progetto Godot autonomo, comandi nel suo README.
- **Misurato:** cloud: draw da circa 500 a 100 da fermi. Millisecondi sul PC non misurati.
- **Limiti:** si rompe dall'alto; guadagno gonfiato dalla scena di prova.
- **Dove sta:** [prototypes/grafica-nuova/lontananza-in-cartolina](../prototypes/grafica-nuova/lontananza-in-cartolina/README.md).

## Blender, modelli e immagini

### Dal concept al modello di una creatura
- **Stato:** in uso.
- **Problema:** con una sola immagine il modello inventa retro e fianchi e tiene le ombre del disegno.
- **Come funziona:** tavola con quattro viste, base 3D di Higgsfield (Hunyuan), rifinitura in Blender. Il colore del concept si proietta solo sul corpo.
- **Limiti:** il volto resta quello della base: ridipingerlo lascia aloni e occhi doppi (E-22). Se è sbagliato si rigenera.
- **Dove sta:** skill `fedelta-riferimento`, [tools/creature-pipeline.md](tools/creature-pipeline.md).

### Isole UV grandi con xatlas
- **Stato:** in uso nella pipeline delle creature.
- **Problema:** lo strumento automatico di Blender spezza le mesh ridotte in migliaia di schegge.
- **Come funziona:** cerca le isole su una copia ammorbidita del modello. La testa può avere più dettaglio.
- **Dove sta:** `tools/creature_pipeline/blender/uv_xatlas.py`.

### Pietre ritagliate una per una
- **Stato:** in uso per mura, muretti a secco e fontana delle Pianure. Scheda completa in [Rilievo vero delle superfici](#rilievo-vero-delle-superfici).
- **Come funziona:** ogni pietra diventa un blocco a facce piane con spigoli rotti; la texture si proietta sui tre assi e si cuoce nelle UV che c'erano già.
- **Misurato:** in Godot: mesh da 5,4 a 3,7 MB, texture uguali (PR 737).
- **Limiti:** i muri di sostegno perdono carattere; i massi isolati aspettano un materiale. Va conservato il legame con le texture, altrimenti i muri escono bianchi (E-143).
- **Dove sta:** `prototypes/rilievo-vero/rocce/spacca.py`.

### Flow: code, stendardi e mantelli che ondeggiano
- **Stato:** da tenere, provato su bonnacon e kelpie. Nessuna clip è ancora nel gioco.
- **Come funziona:** l'addon aggiunge un'onda dalla base alla punta di una catena di ossa; il nostro script la cuoce nella clip.
- **Come si usa:** `tools/blender-addons/flow_sway.py <modello> <uscita> --bones tail_ --action Idle`.
- **Misurato:** il risultato cotto coincide con l'anteprima e resta uguale nel GLB.
- **Limiti:** effetto modesto se la coda si muove già. Il ciclo si chiude solo con un numero intero di onde (E-144); lo script lo fa da solo.
- **Dove sta:** [README degli addon](../tools/blender-addons/README.md).

### Controllo delle clip con `keyframe-coach`
- **Stato:** in uso come skill.
- **Come funziona:** legge una clip e segnala piedi che scivolano o affondano, giunte che saltano, rotazioni sbagliate.
- **Misurato:** 66 clip di Wren e tre creature: piedi 5-7 cm sotto terra, giunta di `Climb_Loop` di 8,6 cm.
- **Limiti:** dà falsi allarmi; quelli noti sono elencati nella ricerca.
- **Dove sta:** [ricerche/skill-video-e-addon](ricerche/skill-video-e-addon/README.md).

### Modelli di Higgsfield per le tavole
- **Stato:** in uso: Muse per ambienti e oggetti, Seedream per la tavola finale delle creature.
- **Provato:** stesso prompt su quattro modelli, 20 crediti. GPT Image 2.6 è il più fedele, migliore su interni e dettagli; Muse è molto vicino e costa un ottavo. Nano Banana 3 è più piatto. FLUX 3.1 ha cambiato inquadratura nell'interno. È un giudizio di Claude.
- **Limiti:** con troppi riferimenti dello stesso oggetto tutti lo copiano.
- **Dove sta:** [confronto completo](../assets/ai-generated/prompts/confronto-quattro-modelli-2026-12-24.md).

## Strumenti per misurare e controllare

### Sonda del borgo
- **Stato:** in uso.
- **Problema:** non si sapeva quale parte pesasse, e si ottimizzava a caso (E-74).
- **Come funziona:** misura una vista intera, poi spegne una parte alla volta. La differenza è il costo di quella parte.
- **Come si usa:** `godot --path . --resolution 1920x1080 res://tools/godot/village_probe.tscn -- <uscita.json>` sul PC.
- **Misurato:** nelle viste alte del borgo il terreno costa 5-6 ms in 1080p.
- **Limiti:** solo le due viste alte delle Pianure; nel cloud i numeri non valgono.
- **Dove sta:** `tools/godot/village_probe.gd` (PR 578).

### Mappa dei costi
- **Stato:** in uso.
- **Problema:** serve la stessa misura per ogni terra e per ogni passata del motore.
- **Come funziona:** disegna ogni vista intera e senza una parte alla volta, e legge il profilo del motore.
- **Come si usa:** `python tools/audit/gpu_cost_map.py --godot <eseguibile> --land <terra> --views <viste> --out <cartella>`. Con `--pictures` salva anche le immagini delle varianti da giudicare a occhio.
- **Misurato:** la prima corsa sul PC sulla luce del cielo non vale, per un errore nella tecnica misurata (E-132); va rifatta (PR 720).
- **Limiti:** serve Python; le parti si coprono, quindi la somma non fa il totale. Nel conteggio dei triangoli il motore sbaglia per le piante con livelli di dettaglio (i millisecondi sono giusti).
- **Dove sta:** `tools/audit/gpu_cost_map.py`, `tools/godot/gpu_cost_map.gd` (PR 647).

### Lente dei costi
- **Stato:** in uso (PR 669).
- **Problema:** la mappa dei costi dice quale parte pesa, non quali oggetti.
- **Come funziona:** per ogni inquadratura elenca gli oggetti in ordine di triangoli, con quanti sono fuori vista, nascosti o più fini del necessario, e il costo nelle ombre.
- **Come si usa:** `tools/godot/cost_lens/cost_lens_run.tscn -- <terra> <viste> <cartella>`, lanciata con `tools/godot/model_lab/godot_forward.sh`. Funziona anche nel cloud.
- **Misurato:** cloud: nel borgo delle Pianure circa metà dei triangoli è fuori inquadratura o più fine del necessario; al cantiere di Cedar Deep il 40% è nascosto.
- **Limiti:** conta il lavoro, non i millisecondi.
- **Dove sta:** `tools/godot/cost_lens/`; [tech/setaccio-istanze.md](tech/setaccio-istanze.md).

### Camminata anti pop-in (`popin_walk`)
- **Stato:** in uso.
- **Problema:** scatti, lampi e comparse si vedono solo muovendosi.
- **Come funziona:** la camera percorre una linea. In `film` salva i fotogrammi e segna quelli che cambiano di colpo; in `bench` elenca i fotogrammi lenti e dove è andato il tempo; `flicker` cerca i lampi.
- **Come si usa:** `tools/godot/popin_walk.tscn -- <terra> <x0> <z0> <x1> <z1> <uscita> [film|bench|flicker]`.
- **Misurato:** ha trovato uno scatto di 11,6 ms ogni 0,4 s nelle Pianure, poi corretto (PR 521, E-72).
- **Limiti:** `flicker` scatta anche per il solo movimento di erba e corpi.
- **Dove sta:** `tools/godot/popin_walk.gd`.

### Collaudatore della telecamera
- **Stato:** in uso.
- **Problema:** gli scatti della telecamera si vedevano solo giocando, e una correzione in un punto ne peggiorava un altro.
- **Come funziona:** il collaudatore gioca la terra guardandosi intorno e a ogni fotogramma misura distanza, sobbalzi, muri, acqua, corpo di Wren, nemico e strada coperti. Un percorso di prova con muri, pali, vicolo, stanza bassa e scale gira nella CI a passo fisso.
- **Come si usa:** `check=camera` (vedi `tools/godot/playtester/README.md`); `tools/godot/film_camera.tscn` filma lo stesso punto con due versioni.
- **Misurato:** cloud, 3-4 minuti per terra e per gruppo di prove; a passo fisso due giri uguali danno gli stessi numeri.
- **Limiti:** a passo fisso non misura i millisecondi. I modelli delle creature vere non ci sono: il nemico è finto.
- **Dove sta:** `tools/godot/playtester/camera_*.gd`.

### Collaudatore automatico
- **Stato:** in uso (PR 666, poi esteso con il controllo generale, PR 705, e con `check=camera`).
- **Problema:** blocchi, cadute e oggetti attraversabili si scoprivano solo giocando.
- **Come funziona:** Wren percorre da sola i sentieri e il fuori strada con il controllo vero, poi scrive un resoconto per gravità con mappa e foto. `compare_views.gd` alterna `main` e un ramo sulle stesse viste e dà un verdetto.
- **Come si usa:** [README](../tools/godot/playtester/README.md).
- **Misurato:** cloud, primo giro su Stillmere: 30 km, 52.891 oggetti controllati, 64 difetti.
- **Limiti:** fluidità e lampi richiedono il PC; non guarda creature, dialoghi e interni; non giudica la bellezza. Sul PC gira da solo solo per una notte di prova, approvata una volta.
- **Dove sta:** `tools/godot/playtester/`.

### Import riusato e test in parallelo nella CI
- **Stato:** in uso (25/12/2026).
- **Problema:** il giro completo su `main` era arrivato a 70 minuti su un limite di 75: 26 di test, 24 di import, 9 per salvare una cache mai ripresa.
- **Come funziona:** `import_sidecars.sh` conserva nella cache anche i `.import` scritti da Godot; senza, il motore reimporta ogni modello che non li ha in git (circa 7000). Se un `.import` cambia in git, vince git. `run_tests.sh` divide i file di test in tre processi di durata simile, ognuno con la sua cartella `user://`, e fallisce se un file non è stato eseguito.
- **Come si usa:** gira da solo. In locale, con Godot 4.7.2 nel percorso: `tools/ci/run_tests.sh 3`. I tempi in `tools/ci/test_seconds.txt` servono solo a bilanciare i gruppi.
- **Misurato:** su un progetto di prova, da 5 modelli reimportati su 6 a nessuno; un modello cambiato viene reimportato. Nella CI, con la cache nuova: import da 30 a 4 minuti, test da 26 a 11, giro di una PR da circa 45 a 22 minuti (PR 787).
- **Limiti:** dopo modifiche a molti modelli l'import torna lungo. Su `main` si aggiungono 4-5 minuti per salvare la cache. I file LFS si riscaricano a ogni giro (11 GB, sopra il limite delle cache di GitHub).
- **Dove sta:** `tools/ci/`, `.github/workflows/godot-ci.yml`.

### Laboratorio della luce
- **Stato:** in uso.
- **Problema:** ogni prova di luce ricostruiva la terra, un minuto e mezzo ogni volta.
- **Come funziona:** costruisce la terra una volta e resta in attesa; ogni file `.job` nella cartella rifà le stesse viste con altri preset, altri valori dell'acqua o dei materiali.
- **Come si usa:** `tools/godot/light_lab.tscn -- <terra> <cartella>`; il formato è in testa allo script. Funziona anche nel cloud.
- **Più terre:** se ne apre una alla volta (6-9,5 GB di memoria l'una), con i lavori in coda. Una vista con `eye_level` tiene la telecamera all'altezza degli occhi; l'ora si chiede con un numero, perché il nome di un preset mostra il preset grezzo e non il giorno.
- **Misurato:** cloud: circa 30 secondi per vista a 960x540.
- **Limiti:** dopo un cambio di ora aspetta che il cielo si ridipinga: senza, la notte usciva rosa. Non misura i tempi. Resta un caso raro, non spiegato: una notte delle Pianure uscita con la luce chiara di un'altra ora e normale alla seconda foto. Una vista che stona si rifà prima di correggere i valori.
- **Dove sta:** `tools/godot/light_lab.gd`.

## Scartate

### Luce morbida cotta nei modelli
- **Perché si era provata:** consigliata dalla ricerca sui video (terzo giro): un'ombra ambiente dolce già nel modello.
- **Come funzionava:** luce del cielo e incavi calcolati in Blender; nella texture per un paesano (`net_mender`), nei colori dei vertici per una casa (`coast_house_pink`), perché le case condividono le texture. Nessuna memoria in più.
- **Perché no:** sul paesano il cambiamento quasi non si vede, e i pezzi sovrapposti (scialle, occhi) uscivano neri e sono rimasti fuori. Sulla casa le pareti sotto il tetto sono un po' più profonde, ma ogni edificio e ogni suo livello di dettaglio andrebbe ricotto, e la PR 720 fa lo stesso lavoro mentre si gioca. Da riprendere solo se la 720 costa troppo.
- **Dove sta:** non unita; confronto in `production/qa/evidence/environments/luce-morbida-2026-12-25.jpg`.

### Pennellate ancorate in lontananza
- **Perché si era provata:** erba, chiome e suolo lontani sono masse uniformi.
- **Come funzionava:** un passaggio del Compositor aggiungeva a schermo masse di ciuffi ancorate alle superfici.
- **Perché no:** Valerio (25/12/2026): non basta «pennellare qui e là», servono tecniche che aggiungano dettaglio e tridimensionalità. Niente filtri o decorazioni sopra l'immagine.
- **Dove sta:** codice tolto; si ritrova nella storia della PR 723.

### Macchie di sole sotto le chiome
- **Perché si era provata:** l'ombra degli alberi è una macchia piena, senza la luce che filtra.
- **Come funzionava:** immagini tonde del sole disegnate a terra e sull'erba dove la chioma ha un varco.
- **Perché no:** cloud, 25/12/2026: sull'erba fitta diventano puntini, e la vista peggiora rispetto a oggi.
- **Dove sta:** codice non unito; lo studio è in [ricerche/ombre](ricerche/ombre/README.md).

### Acqua a strati dipinti
- **Perché era stata proposta:** un video mostra l'acqua di Wind Waker, dipinta con pochi strati di schiuma, leggera per la scheda.
- **Perché no:** Valerio (25/12/2026): non gli piace, vuole acqua «verosimile e realistica, proseguendo ciò che stavamo già facendo». Mai provata nel gioco.
- **Che cosa si fa invece:** si prosegue con l'acqua di oggi (`storybook_water.gdshader`, `storybook_brook.gdshader`) e con [Acqua viva](#acqua-viva). Decisione D-068.
- **Dove sta:** [ricerche/video-youtube](ricerche/video-youtube/README.md), secondo giro.

### Precisione di calcolo adattiva (VRS)
- **Perché si era provata:** calcolare un colore ogni 2×2 punti nelle zone piatte.
- **Misurato:** PC: 0 ms. Cloud: salta solo l'11% dei colori, quasi tutti nel cielo e nel prato lontano (E-102).
- **Perché no:** il nostro stile ha pennellate e fili d'erba ovunque.
- **Dove sta:** `src/rendering/adaptive_shading.gd` e `.glsl`, spento.

### Altre prove di alleggerimento
Occlusion culling a Eight Vales, ombre a metà distanza, celle di piante da 20 m e letture di texture condivise sul terreno (PR 583, non unita) non hanno dato guadagno o cambiavano l'immagine (E-74). Le ombre fuse fra un livello e l'altro (`blend_splits`) costavano circa 1,1 ms (PR 462).

### Passare a Godot 4.8 per il caricamento delle texture
- **Perché si era provato:** la 4.8 ha un caricamento delle texture già pronto.
- **Misurato:** cloud, stesso corridoio: 57 fotogrammi sfocati su 466, contro 1 del nostro prototipo.
- **Perché no:** arriva in ritardo, è sperimentale e chiede una versione più nuova del plugin LimboAI. Si resta alla 4.7.2; da rivedere quando sarà stabile.
- **Dove sta:** `prototypes/flusso-texture/godot-48/` sul ramo `claude/project-thread-supmeb`.

### Addon e strumenti di Blender non adottati
- **HairMesh:** le ciocche generate da codice erano peggiori dei capelli attuali di Wren. Può servire a chi modella a mano.
- **Ucupaint:** da codice il risultato è piatto e non segue le pietre. Va bene solo per ritocchi a mano.
- **Sculta:** case più piatte che in Blender, niente texture né scheletri. Dettagli in fondo a [ERRORI.md](ERRORI.md).
- **Marionette** (Animatica, 59 $ una volta, Blender 5.0+, solo schede lette): si trascina mano, piede o bacino e il corpo segue. Scartato il 25/12 (Valerio): è pensato per il mouse e noi animiamo da script, è fatto per corpi umani e non risultano i quadrupedi. Da riprendere solo se Valerio vorrà animare Wren a mano (prima verificare lo scheletro). Fonti: [sito](https://animatica.ai/marionette), [Digital Production](https://digitalproduction.com/2026/10/21/animatica-marionette-blender-motion-editing/), [80.lv](https://80.lv/articles/new-blender-add-on-makes-character-posing-much-easier/).
- **MotionBricks** (NVIDIA, [progetto](https://github.com/NVlabs/motionbricks), solo letto): genera fuori dal gioco un movimento umano tra pose date, da 0,6 a 1,9 s a 30 Hz, su scheletro SOMA o robot G1. Annotato e non provato per scelta di Valerio (25/12). Vuole una scheda NVIDIA con TensorRT (gli autori usano una RTX 4090), nessuna integrazione con Godot trovata, solo corpi umani. Codice Apache 2.0, pesi NVIDIA Open Model Agreement con uso commerciale; i movimenti di esempio sono solo per prove.
- **Solo valutati, non provati:** Auto UV (abbiamo xatlas), Easy HDRI, Realtime Materials (i materiali si perdono nel GLB), Alt Tab Ocean, Buildify, UniRig (vuole 8 GB di memoria video), UVgami, pesi aperti di Hunyuan3D (la licenza esclude l'Europa), Tweenery, Surface Weight Paint, BVH-Motion-Retargeter, Kimodo.
- **Dove sta:** [addon provati](../tools/blender-addons/README.md), [otto addon valutati](ricerche/addon-blender/README.md), [altri addon e skill](ricerche/skill-video-e-addon/README.md).

### Musica dal filmato delle tavole
- **Origine:** trovata
- **Stato:** in uso, metodo approvato da Valerio il 26/12
- **Problema:** i modelli di musica non accettano immagini, quindi il luogo si poteva solo descrivere.
- **Come funziona:** sei tavole diventano un filmato; ElevenLabs (`eleven_video_to_music_v1`) lo riceve insieme al prompt. Il brano dura quanto il filmato.
- **Come si usa:** `tools/audio/music_film.py <brano> 60 <uscita.mp4>`, filmato dato con un indirizzo https (`creative_attach_reference_file`), poi `tools/audio/music_measure.py`. Sempre `generations_count: 1`: senza, ne parte e se ne paga quattro. Nel prompt: tonalità, battiti, misura, strumenti, note della firma, e un gruppo che suona «from the first second to the last». Evitare «alone», «pauses», «silence».
- **Misurato:** cloud, 26/12, 11 generazioni. Con 60 s nessun buco muto in 3 su 4 (Narrows ha 18 s di fruscio e due buchi, E-191); con 75 s uno su 4; con 100 e 120 s due su 3. Con le note e la tonalità scritte così, 9 brani su 10 stanno nella tonalità chiesta. 7,5 crediti al secondo.
- **Limiti:** non segue sempre gli strumenti (bassi mancanti a Floe e Scrivenhold). Le misure non sostituiscono l'ascolto. Il piano Starter ha 17 minuti di musica al mese ([condizioni](https://elevenlabs.io/music-terms), 9/10/2026). Lo stesso metodo c'è su Higgsfield (`elevenlabs_video_to_music`, modello `music_v2_5`), circa 9 crediti al minuto da preventivo, non ancora provato.
- **Dove sta:** [identità dei brani](../design/audio/identita-musicale.md), [Cedar Deep](../assets/ai-generated/prompts/musica-cedar-deep-prova-2026-12-26.md), [altre terre](../assets/ai-generated/prompts/musica-terre-2026-12-26.md).

## Trovate, non ancora provate

- **Tre addon di Blender per le animazioni** (Bone Animation Copy Tool, Trajectory Anim, In-Place Animation Tool), rimandati da Valerio a quando riprendono le animazioni: [schede e ordine di prova](ricerche/skill-video-e-addon/README.md#da-provare-quando-riprendono-le-animazioni).
- **Erba che reagisce a Wren, galleggiamento con `buoyancy.gd` (scritta, non usata), corde a punti di Jakobsen:** [fisica](ricerche/fisica/README.md).
- **Skill nostra per i prompt Higgsfield** e **script per alleggerire le basi generate** (UV nuove, cottura, confronto a schermate): [skill per Blender e Higgsfield](ricerche/skill-blender-higgsfield/README.md).
- **Visibilità calcolata prima per le terrazze di The Narrows** (idea nostra, non provata): fuori dal gioco si calcola che cosa si vede da ogni terrazza e in gioco si spegne il resto, comprese le ombre che nessuno raccoglie. Diversa dall'occlusione del motore, che a Eight Vales non ha reso (E-74). Da misurare: millisecondi, memoria degli elenchi, nessun oggetto che sparisce a vista. Richiesta R-022.
- **Accordo di fase dei piedi** al ritorno al passo e **tetto alla velocità di rotazione delle ossa** (`LimitAngularVelocityModifier3D`): [animazioni](ricerche/animazioni/README.md).
- **Debanding di Godot** (`use_debanding`): toglie le bande del cielo, costo dato per molto basso. Vedi [difetti grafici](ricerche/difetti-grafici/README.md).
- **Cottura da alto a basso e normali pesate con forza delle facce:** [modellazione](ricerche/modellazione-blender/README.md).
- **Confronto alla cieca delle scale di disegno in QHD:** [alleggerimento](ricerche/alleggerimento/README.md).
Qui sta solo il riassunto: fonti e dettagli sono nelle ricerche.

- **Sfumatura scura alla base** di muri e rocce: [sesto giro](ricerche/video-youtube/README.md#sesto-giro-26122026-blender-con-claude-higgsfield-material-maker).
- **Dai video di YouTube** ([cinque giri](ricerche/video-youtube/README.md)): testa che guida la svolta e corpo che si inclina nei quadrupedi; limite di allungamento delle zampe; vento con due rumori; fili d'erba allargati quando sono di taglio; nemici che si danno il turno per attaccare; capelli di Wren con ossa a molla; luce ambiente morbida cotta nella texture di un paesano; Godot MCP Runtime su una copia del progetto; ombre illuminate dal cielo con rimbalzo caldo, invece del colore piatto; controllo dei valori in bianco e nero contro la tavola; composizione dei borghi con punti di riferimento e sagome che guidano; schiuma d'acqua che resta e svanisce; detriti e strati sulle pareti di roccia; vento a tre scale sugli alberi; cortecce a placche da una sola altezza per specie, con radici e rilievo nella mesh; margine di griglia nei kit modulari.
- **Poly Haven** ([addon valutati](ricerche/addon-blender/README.md)): altezza, normali e rugosità libere (CC0) come base, con il colore ridipinto da noi. L'addon non serve.
- **Particelle che rimbalzano ed erba scelta dalla scheda grafica**: [classifica con stime](tech/tecniche-nuove-rendering-2026-12.md).
- **Altre ricerche:** [tecniche Godot](tech/ricerca-tecniche-godot-2026-12.md), [salto grafico](tech/salto-grafico-godot-4.7.md), [acqua, cielo e meteo](ricerche/acqua-cielo-meteo/README.md), [castelli](ricerche/castelli-ambienti/README.md), [licenze dei modelli 3D](ricerche/licenze-modelli-3d/README.md).

### Testa da viste ravvicinate
- **Origine:** inventata
- **Stato:** in uso
- **Problema:** la prima testa 3D di Wren non gli somigliava. Nelle viste di partenza la testa era alta 640 pixel e mancavano i tre quarti.
- **Come funziona:** due tavole 4K con tre teste l'una (fronte, tre quarti, profilo; poi l'altro lato e la nuca), stessa scala e stessa riga degli occhi. Ogni vista si ritaglia su grigio uniforme e va al generatore nell'ordine che chiede.
- **Come si usa:** `python tools/blender/wren/testa_viste.py MODELLO.glb CARTELLA NOME GIRO ALTEZZA_TESTA luce,creta fronte,trequarti_sx,profilo_sx`, poi si confrontano i contorni con la tavola.
- **Misurato:** scarto medio del contorno del viso, cloud, 27/12/2026, su una testa di 23,5 cm:

| Generatore | Crediti | Profilo | Tre quarti | Fronte | Texture | In breve |
|---|---|---|---|---|---|---|
| Meshy 7.1 | 46 | 0,8 mm | 1,3 mm | 1,1 mm | 2K | forma più fedele e giovane, pelle morbida, solchi nei capelli |
| Tripo H3.1 | 18 | 0,9 mm | 2,6 mm | 0,7 mm | 4K | pelle migliore, pieghe attorno alla bocca che invecchiano |
| Rodin 2.5 | 38 | 2,3 mm | 2,1 mm | 2,4 mm | 4K | più lentiggini, testa più profonda dell'8%, segni scuri sulla fronte |
| Hunyuan 3.1 | 22 | 3,4 mm | 3,9 mm | 1,0 mm | 4K | partito dalle viste vecchie: confronto non alla pari |

- **Lezione (Valerio, 27/12/2026):** per i prossimi modelli si parte da Meshy per la forma e da Tripo per la pelle, nelle versioni più recenti e alla qualità massima, sempre da viste ravvicinate. L'unione delle due è riuscita ([scheda](#unione-elastica-di-due-teste-generate)). Per i corpi vestiti vale l'inverso: **Meshy per la forma dei volti, Tripo per i corpi vestiti** (28/12/2026), perché Tripo rende più netti unghie, bracciale, stivali e fibbia. Anche la mano destra viene da Tripo.
- **Limiti:** il contorno non dice nulla su occhi e pieghe, che si guardano nelle viste in creta. Una prova sola per generatore e un solo volto: su corpi, creature e oggetti la coppia non è ancora stata provata.
- **Dove sta:** [confronto](../production/qa/evidence/wren-definitivo/testa-quattro-generatori.jpg), [prompt, job e viste](../assets/ai-generated/prompts/wren-presa-testa-2026-12-27.md).

### Atlante delle ciocche da curve
- **Origine:** adattata
- **Stato:** in prova
- **Problema:** i capelli di Wren vanno rifatti a strisce, e serve una texture di ciocche vere.
- **Come funziona:** Blender disegna otto tipi di ciocca con curve e li fotografa in una texture 4K; una seconda texture porta radice-punta, numero del filo e profondità.
- **Come si usa:** `python tools/blender/wren/capelli_atlante.py CARTELLA`.
- **Misurato:** non misurato in gioco: le strisce non sono ancora montate sulla testa.
- **Limiti:** i colori vengono dalla tavola del volto; se cambia, va rifatta.
- **Dove sta:** `tools/blender/wren/capelli_atlante.py`.

### Unione elastica di due teste generate
- **Origine:** inventata
- **Stato:** in uso
- **Problema:** Meshy ha la forma migliore, Tripo la pelle migliore, ma le due teste non coincidono.
- **Come funziona:** 478 punti del volto trovati sulle due teste danno la prima corrispondenza; una deformazione elastica in cinque giri porta Tripo su Meshy. Il colore si cuoce sulla testa finale; dalle normali di Tripo si prende solo il dettaglio sotto 2,5 mm.
- **Come si usa:** passi 01-12 in `tools/blender/wren/testa/`.
- **Misurato:** testa finale contro forma scolpita, cloud, 28/12/2026: mediana 0,01 mm, 99% entro 0,2 mm. Contro la testa solo Tripo la somiglianza con la tavola è pari (circa 1,5 mm di fronte), ma Tripo scava pieghe che invecchiano.
- **Limiti:** orecchie, orli e bocca vanno trattati a parte. Provata su un volto solo.
- **Dove sta:** [confronto](../production/qa/evidence/wren-definitivo/testa-meshy-tripo-contro-solo-tripo.jpg).

### Topologia MakeHuman adattata al volto
- **Origine:** adattata. Maglia base di MakeHuman e unità facciali ARKit, licenza CC0, prese dal pacchetto Python `anny` 0.6.2.
- **Stato:** in uso
- **Problema:** le teste generate hanno triangoli a caso: palpebre e labbra non si possono animare.
- **Come funziona:** la maglia si stende sulla forma, con anelli concentrici attorno a occhi e bocca appoggiati sul bulbo e sulle labbra.
- **Come si usa:** passi 05-07.
- **Misurato:** 17.905 vertici, circa 10-13 texel per mm sul volto a 4K.
- **Limiti:** le 52 espressioni non sono ancora trasferite. Instant Meshes è servito solo per le prove; QuadriFlow è stato provato e scartato.
- **Dove sta:** `tools/blender/wren/testa/05_base_makehuman.py`, `06_avvolgi.py`.

### Capelli guidati dalla tavola
- **Origine:** inventata
- **Stato:** in uso
- **Problema:** strisce disposte con regole scritte a mano davano un altro taglio: poco volume, ciuffo dritto, rosa fuori posto, ciocche a corda.
- **Come funziona:** le quattro viste della tavola si allineano alla testa; il tensore di struttura legge il verso dei fili, la sagoma dà lo spessore. Verso e volume finiscono su un guscio attorno alla testa; ogni striscia lo segue dalla radice e si ferma dove nella tavola i capelli finiscono.
- **Come si usa:** passi 16-22; il secondo argomento di `22_capelli.py` è il seme.
- **Secondo giro (28/12/2026):** le strisce strette da 3-7 mm con molti fili uguali parevano corde. Ora sono larghe 8-14 mm, con meno fili e più grossi, tono diverso per ciocca e onda lunga in fase con le vicine. Un'onda più corta di 5 cm sembra crespa.
- **Misurato:** 69.346 triangoli nella prima versione, 97.610 nella seconda; il guscio è coperto dalle viste al 94%. Costo in gioco non misurato.
- **Limiti:** la vista di profilo della tavola non coincide in profondità con quella di fronte, quindi si allinea per punti estremi. Il contrasto dei fili è ancora nel materiale di Blender: va cotto nell'atlante prima di Godot.
- **Scartato:** DiffLocks, che ricostruisce i capelli da una foto, non provato: la [licenza](https://difflocks.is.tue.mpg.de/license.html) è di un istituto di ricerca e va verificata.
- **Dove sta:** [confronto](../production/qa/evidence/wren-definitivo/testa-e-capelli-tavola-e-modello.jpg).
- **Riflesso in controluce:** con l'indice di rifrazione normale (1,5) la sommità diventava grigia. In Blender 1,12, con riflesso tinto di bruno.

### Impugnatura per contatto
- **Origine:** inventata
- **Stato:** in uso
- **Problema:** chiudere a mano 15 falangi su un manico ovale lascia dita sospese o dentro il legno.
- **Come funziona:** le falangi diventano capsule con il raggio letto dalla mesh, il manico un ovale. Un calcolo ai minimi quadrati cerca insieme posizione del manico nel palmo e piega di ogni dito, finché toccano senza entrare. Poi il pollice si posa su indice e medio. Il risultato sono gradi per osso e la posizione della spada rispetto alla mano.
- **Come si usa:** `python tools/blender/wren/corpo/19_impugna.py`, controllo con `prova_presa.py`.
- **Misurato:** mano destra, cloud, 28/12/2026: 342 punti a meno di 1,5 mm dal manico, 19 oltre 2 mm dentro, massimo 6,3 mm.
- **Limiti:** provata la mano destra. La sinistra è calcolata ma non guardata. Per lance e pugnali basta cambiare i due semiassi, ma non è stato provato.
- **Dove sta:** [confronto](../production/qa/evidence/wren-definitivo/riepilogo-notte.jpg), punto 5.

### Colletto e lacci costruiti sul collo
- **Origine:** inventata
- **Stato:** in uso
- **Problema:** nel modello generato colletto, camicia e lacci erano pieghe fuse e disegno strisciato.
- **Come funziona:** si misura il raggio del collo per angolo e altezza e il colletto si costruisce a quella distanza, con spessore, cordoncino e orlo di lino. La giacca si allarga dove lo toccherebbe. Il fianco del farsetto si liscia, poi si posano lacci e occhielli veri. Dove le tavole non vedono, il panno pulito copre il residuo nero del generatore.
- **Limiti:** le altezze sono scritte per questo abito.
- **Dove sta:** `tools/blender/wren/corpo/colletto.py`, chiamato da `05_pezzi.py`.

### Colore della pelle dalla tavola
- **Origine:** inventata
- **Stato:** in uso
- **Problema:** la pelle generata era più arancione della tavola e aveva perso lentiggini e barba corta.
- **Come funziona:** si confrontano i rapporti rosso/verde e verde/blu in cinque punti del volto, che non dipendono dalla luce, e si applica un solo guadagno a volto e mani. Sopracciglia, lentiggini e peli corti si aggiungono sulla texture intera, senza bordi.
- **Lezione:** la resa del render può mentire: «Khronos PBR Neutral» scurisce e satura i colori scuri (E-250).
- **Misurato:** scarto del volto dalla tavola da 7,5 a 0,8; stivali da 8,7 a 2,3.
- **Dove sta:** `tools/blender/wren/testa/32_pelle_tavola.py`.
- **Difetti dipinti su un solo lato:** se in creta la forma è pulita, `34_piega_occhio.py` prende lo stesso punto del viso dall'altro lato e lo fonde con un passaggio morbido, su colore e normali. Provato sulla piega sotto l'occhio sinistro: nessun bordo visibile a 10 cm.
- **Iride e pupilla:** il riflesso sta solo sulla cornea. Se riflette anche l'iride, la pupilla diventa grigia.

### Cavità ricolorate dalla forma
- **Origine:** inventata
- **Stato:** in uso
- **Problema:** portando la pelle di Tripo sulla forma di Meshy, narici e orecchie avevano macchie nere e buchi dipinti fuori posto.
- **Come funziona:** per ogni vertice si misura quanta luce arriva guardando solo la forma entro 12 mm. La pelle della zona si ricostruisce dai texel buoni attorno, poi il bruno si aggiunge solo dove la forma è davvero cava. Le normali della zona tornano lisce, perché il dettaglio grande è già nella forma.
- **Lezione:** se in creta la parte è giusta, il difetto è nel colore. Il passaggio fra la zona e la pelle deve seguire anche la profondità, altrimenti dietro l'orecchio resta un bordo a denti.
- **Limiti:** la pelle ricostruita è più liscia di quella attorno.
- **Dove sta:** `tools/blender/wren/testa/35_narici_orecchie.py`, con `zona_texel.py`.

### Pelle viva sopra la base
- **Origine:** inventata
- **Stato:** in uso
- **Problema:** portata verso il colore della tavola, la pelle era giusta in media ma liscia e uniforme.
- **Come funziona:** rossore e lentiggini si danno come punti 3D sul viso (centro, raggio, quantità), non come disegno sulla texture. Lo stesso passaggio aggiunge i pori a colore e normali.
- **Lezione:** al primo tentativo naso e guance sembravano scottati. La tavola ha un rossore debole e caldo, con lentiggini piccole, scure e rade fino a mandibola e collo: il confronto va fatto affiancando lo stesso ritaglio, non a memoria.
- **Dove sta:** `tools/blender/wren/testa/37_pelle_viva.py`.

### Rilievo dell'orecchio accentuato
- **Origine:** inventata
- **Stato:** in uso
- **Problema:** nella base le pieghe dell'orecchio erano poco profonde, e senza le macchie dipinte l'orecchio sembrava liscio.
- **Come funziona:** la differenza fra la forma e la sua versione ammorbidita si amplifica, con un tetto di 1,3 mm. Cresta e solchi ricevono poi una tinta più chiara o più scura in `35_narici_orecchie.py`: la forma da sola non basta, perché la luce che passa nella pelle spiana le pieghe.
- **Limiti:** ammorbidendo troppo (60 passaggi) il bordo si assottiglia; ne bastano 14.
- **Dove sta:** `tools/blender/wren/testa/36_orecchie_forma.py`.

### Riga e rosa dei capelli guidate
- **Origine:** inventata
- **Stato:** in uso
- **Problema:** tutte le ciocche partivano da un punto visibile di fronte e cadevano dritte.
- **Come funziona:** la rosa si sposta di 66 mm verso la nuca, e davanti il verso si apre ai due lati di una riga morbida. L'onda ha passo 46-66 mm e ampiezza 3-7 mm, con direzioni che variano fra ciocche vicine. I fili che escono troppo dal profilo della tavola si scartano.
- **Provato e scartato:** onda di 38-50 mm con ampiezza fino a 8,5 mm: capelli ricci, non mossi.
- **Pelle sotto i capelli:** si scurisce con la maschera del cuoio, altrimenti la riga sembra calva.
- **Bordi in Godot:** il taglio netto dell'alfa con antialias 2x lasciava i fili seghettati al sole. Con `depth_prepass_alpha` la parte piena scrive la profondità e i bordi si sfumano.
- **Costo sul PC** (GTX 1660 SUPER, 1920x1080, Wren intero da 279.440 triangoli, senza armi né ambiente, due lanci; scena vuota 0,35 ms):

| Distanza | Scena intera | Solo capelli sfumati | Solo capelli a taglio netto |
|---|---|---|---|
| Primo piano (0,62 m) | 8,8-9,0 ms | 5,2 ms | 1,9 ms |
| Gioco (3,2 m) | 1,6 ms | 0,2-0,25 ms | 0,15-0,17 ms |

- **Memoria video di Wren intero:** 421 MiB; le texture dei capelli ne occupano 27, la loro mesh è contata con il corpo.
- **Lezione:** i bordi sfumati da vicino costano 3,3 ms in più del taglio netto. Vanno tenuti solo dove si vedono.
- **Misurato:** 86.930 triangoli, prima 97.610.
- **Dove sta:** `tools/blender/wren/testa/24_capelli_rifiniti.py`.

### Confronto con ottica lunga
- **Origine:** adattata
- **Stato:** in uso
- **Problema:** il viso di Wren sembrava più stretto della tavola.
- **Come funziona:** la tavola è disegnata senza prospettiva; una camera a 68 cm ingrandisce naso e bocca e fa rientrare guance e mandibola. Si confronta con camera ortografica o ad almeno 2 m con lo zoom.
- **Come si usa:** `16_testa_calva.py`, poi `misura_larghezze.py`.
- **Misurato:** mandibola su altezza occhi-mento: tavola 0,99, camera a 68 cm 0,91, ortografica 1,00. Zigomi 1,19, 1,13 e 1,22.
- **Limiti:** i punti automatici sbagliano sulle palpebre scure: occhi e iride vanno misurati a mano su una griglia.
- **Dove sta:** [misura](../production/qa/evidence/wren-definitivo/testa-larghezza-del-viso.jpg).

### Tavole riportate sul modello
- **Origine:** inventata
- **Stato:** in uso
- **Problema:** la texture di Tripo è più sfocata delle viste da cui nasce, e le viste non combaciano al pixel con la forma.
- **Come funziona:** si rende il modello con la stessa inquadratura della vista, il flusso ottico (DIS di OpenCV) sposta la vista sulla sagoma del render, poi ogni punto della texture prende il colore dalla vista che lo guarda di fronte. Dove nessuna vista arriva resta Tripo, corretto nel tono pezzo per pezzo. La grana della tavola dà anche il rilievo fine.
- **Limiti:** nei fianchi la mano copre il vestito: attorno ai salti di profondità serve un margine largo, altrimenti la pelle finisce sulla stoffa. Le viste di fianco della mano deformano le dita: si usano solo dorso e palmo.
- **Dove sta:** `tools/blender/wren/corpo/`, script 04, 08, 11 e 14.

### Abiti separati da un pezzo solo
- **Origine:** inventata
- **Stato:** in uso
- **Problema:** il modello generato è un guscio unico: la giacca non può muoversi e sotto non c'è nulla.
- **Come funziona:** ogni faccia riceve un nome da posizione, colore e vicini. I bordi tagliati si voltano verso l'interno, la giacca riceve una fodera e sotto l'apertura si costruisce il farsetto che manca. Il bracciale non si salvava, ed è stato rifatto come tubo con spacco e lacci veri, con il cuoio preso dalla tavola degli abiti smontati.
- **Provato e scartato:** cancellare i lacci dal bracciale con il ritocco dell'immagine lasciava macchie.
- **Dove sta:** `tools/blender/wren/corpo/05_pezzi.py`.

### Pesi da un corpo pieno
- **Origine:** inventata
- **Stato:** in uso
- **Problema:** i pesi automatici di Blender su abiti vuoti e sovrapposti danno schegge: il lato interno vede l'osso e quello esterno no.
- **Come funziona:** tutti i pezzi diventano una griglia di voxel da 7 mm, riempita fetta per fetta. I pesi automatici si calcolano su questo corpo pieno, e ogni vestito li legge con una media dei punti vicini: fodera e stoffa si muovono insieme. Torsione, correzioni di gomito e ginocchio e ossa della giacca si ricavano dopo, con una formula.
- **Lezione:** il braccio alzato trascinava il fianco della giacca. Oltre 15 cm dall'osso del braccio, 10 nel farsetto, il peso torna al busto. La distanza però non basta: a riposo il braccio è vicino al fianco. Ora il taglio segue la linea dell'ascella e i pesi si sfumano lungo la stoffa, non nello spazio. La cintura segue solo il bacino: se la muovono anche le cosce, borsa e pendenti si staccano quando ci si accovaccia. La giacca chiede 8 ossa per punto: con 4 il bordo si frastaglia.
- **Dove sta:** `tools/blender/wren/corpo/18_collega.py`, pose in `pose.py`.

### Espressioni dal volto MakeHuman
- **Origine:** adattata
- **Stato:** in prova
- **Problema:** la testa nuova non aveva espressioni, denti né lingua.
- **Come funziona:** la testa usa la topologia di MakeHuman (CC0), quindi i suoi spostamenti di labbra, guance e sopracciglia si trasportano sulla forma nuova. Il battito delle palpebre è costruito a parte perché l'occhio è più grande. Denti, gengive e lingua sono procedurali.
- **Limiti:** nella «a» i denti di sopra si vedono poco. Provate a occhio otto espressioni su 52.
- **Dove sta:** `tools/blender/wren/testa/30_espressioni.py`.

### Peli più sottili di un pixel
- **Origine:** inventata
- **Stato:** in prova, non nel gioco
- **Problema:** ciglia e sopracciglia modellate diventavano una fila di puntini neri, anche con MSAA e SMAA, perché la pelle con diffusione passa da un'immagine a parte.
- **Come funziona:** il vertice allarga il filo fino a 1,5 pixel e lo rende trasparente quanto lo ha allargato. La mezza larghezza vera sta nella seconda UV.
- **Da sapere:** quella larghezza è una misura: se il modello cambia scala va scalata anche lei.
- **Dove sta:** `prototypes/volto-materiali/nostri/wren_peli.gdshader`, `tools/blender/wren/testa/39_peli_sguardo.py`.

### Strisce dei capelli ritagliate sul dipinto
- **Origine:** pratica comune, script nostro
- **Stato:** in prova, non nel gioco
- **Problema:** il 58% dell'area delle strisce era trasparente, e la scheda video la calcolava lo stesso.
- **Come funziona:** ogni anello di vertici si stringe fino al bordo del dipinto, con 14 pixel di margine per le mipmap. Posizione e UV scorrono insieme, quindi l'immagine non cambia.
- **Misurato:** area da 14.710 a 10.352 cm² (−30%). Sul PC (GTX 1660 SUPER, 1920x1080, mediana di due corse, Wren intero): primo piano da 9,1 a 7,5 ms, dialogo da 4,0 a 3,55; a distanza di gioco nessuna differenza.
- **Provato e scartato:** togliere le ciocche mai visibili. Da 60 direzioni solo 43 su 3.104 coprono meno di 20 pixel: non conviene.
- **Dove sta:** `tools/blender/wren/testa/41_capelli_stretti.py`.

### Versioni per la distanza con le espressioni
- **Origine:** inventata
- **Stato:** in prova, non nel gioco
- **Come funziona:** Blender riduce ogni pezzo e interpola pesi e UV; le espressioni si riportano dal pezzo intero con le coordinate dentro il triangolo più vicino. I capelli perdono anelli, poi ciocche, e quelle rimaste si allargano.
- **Misurato:** 267.829 triangoli da vicino, 117.852 dalla distanza di gioco, 25.096 da lontano. A 3,4 m le due immagini differiscono in media di 0,56 su 255 (rendering in Cycles, rumore compreso).
- **Sul PC** (GTX 1660 SUPER, 1920x1080, mediana di due corse, scena vuota di 0,36 ms compresa):

| Distanza | Intera | Media | Leggera |
|---|---|---|---|
| Primo piano | 7,5 ms | | |
| Dialogo | 3,55 | 2,65 | |
| Gioco | 1,10 | 0,91 | |
| Lontano | 0,61 | 0,54 | 0,48 |

- **Memoria:** 652 MiB con le tre versioni caricate (95 di mesh, 426 di texture; la scena vuota ne usa 204). Senza armi né ambiente.
- **Lezione:** Blender crea le espressioni nuove già accese: senza azzerarle il volto è deformato.
- **Dove sta:** `tools/blender/wren/corpo/24_lod.py`.

### Camminata dal movimento catturato
- **Origine:** pratica comune, script nostro; cattura CMU 39_04 ([credito](third-party/art-assets.md))
- **Stato:** in prova, in attesa del parere di Valerio
- **Problema:** una cattura portata così com'è non si ripete senza scatto, il piede scivola e la punta entra nel terreno, perché attore e personaggio hanno gambe e scarpe diverse.
- **Come funziona:** ogni segnale della cattura diventa una somma di poche onde, quindi il ciclo si chiude da sé e si ricampiona a 60 fotogrammi. Il piede si ricostruisce sulla suola vera dello scarpone: tallone, pianta, giuntura, punta, alla velocità del terreno. Il bacino descrive un arco sopra la gamba d'appoggio, la gamba si chiude con due ossa. Giacca, borsa, pendenti, capelli e polsi arrivano in ritardo, come molle.
- **Misurato:** ciclo di 1,067 s, 1,36 m/s, falcata 1,45 m. In appoggio il piede scivola meno di 0,8 mm a fotogramma, tranne il primo contatto; la suola non scende sotto −1 mm.
- **Scartate:** circa 50 catture (passo irregolare, braccia diverse fra loro, curva). 100STYLE Neutral è lenta, 0,77 m/s, e curva.
- **Dove sta:** `tools/blender/wren/anima/`, con le correzioni a mano in `REGOLE`.
- **Corsa (28/12):** stesso script, regole `VELOCE`, cattura CMU 102_10 (fotogrammi 8-85). Ciclo di 0,567 s, 6,02 m/s come deciso da Valerio, falcata 3,40 m. In appoggio il piede scivola al massimo 1,9 mm a fotogramma.

### Mani naturali nel passo
- **Origine:** inventata
- **Stato:** in prova, in attesa del parere di Valerio
- **Problema:** le mani catturate erano piatte e con i palmi indietro: la cattura non ha le dita, e il giro del polso era preso rispetto a una posa neutra diversa dalla nostra.
- **Come funziona:** si dice nel mondo dove guarda il palmo (la coscia, un po' indietro) e lo si porta sulla mano con il pollice avanti. Le dita stanno raccolte a cascata, più chiuse verso il mignolo.
- **Dove sta:** `tools/blender/wren/anima/mani.py`.

### Salti, capriole e colpi da movimento catturato
- **Origine:** pratica comune, script nostro
- **Stato:** in prova. Primo parere di Valerio (28/12): buona base, da rifare i due colpi, l'atterraggio e le braccia della corsa
- **Problema:** una mossa singola non si ripete, si stacca da terra, tocca il suolo con tutto il corpo e porta una spada che l'attore non aveva.
- **Come funziona:** una scheda JSON per mossa dice cattura, tempi, appoggi, passi e piano del colpo; `azione.py` fa il resto.
  - Tempi: il caricamento rallenta e il colpo accelera, senza toccare le pose.
  - Capriola: si misura il punto più basso della mesh vera e si sposta il bacino finché il corpo poggia a terra, né dentro né sospeso.
  - Spada: la mano destra decide la lama, la sinistra arriva al manico con due ossa. Il polso resta indietro nel caricamento (circa 110° fra lama e avambraccio) e frusta fino a 35° all'impatto.
  - Lama e corpo: testa, collo, spalle e schiena sono capsule. Se la lama ci entra, si sposta la mano quanto basta e la correzione si distribuisce sui fotogrammi vicini; nel caricamento una posa di guardia tiene i gomiti naturali.
  - Ginocchio: a gamba tesa lo guida la punta del piede, perché lì la cattura è solo rumore.
  - Mani e avambracci fuori dal corpo: `tocca_corpo.py` lancia raggi dall'asse del corpo verso fuori, misura di quanto pelle e vestiti sporgono oltre la mano e allarga il braccio dalla spalla, con la spinta distribuita sui fotogrammi vicini. Il punto più vicino sulla superficie non basta: su giacca e cintura, che sono gusci aperti, sbaglia lato.
  - Atterraggio (`talloni`): dopo l'avampiede il tallone scende a terra in 4 fotogrammi e ci resta, mentre ginocchia, anche e busto assorbono.
  - Colpi (`torci`, `mani`, `lama`): bacino, poi petto, poi lama; dopo l'impatto un passo assorbe lo slancio e la guardia torna senza fermarsi.
  - Verso del filo: nel colpo guarda dove va la lama, da ferma segue l'avambraccio. Seguendo solo l'avambraccio la mano si ribaltava all'impatto.
  - Fasi (`fasi`): carica, colpo, impatto, recupero e concatena sono segnalibri dell'azione. `esporta_colpo.py` scrive sorgente Blender, GLB e un JSON con base e punta della lama a ogni fotogramma, per scie ed effetti.
- **Misurato dopo le correzioni:** mani e avambracci nel corpo, al massimo: corsa da 143 a 4 mm, camminata da 31 a 2, salto da 64 a 2, capriola da 250 a 0. Tallone del salto a 1-2 mm da terra dal quarto fotogramma dopo il contatto (prima restava a 40-57). Lama nel corpo nei quattro colpi nuovi: al massimo 5 mm.
- **Misurato al primo giro:** salto 1,73 s; capriola 1,18 s, il corpo non scende sotto terra e resta entro 2 cm dal suolo, tranne un tuffo di 6 cm all'inizio; colpo leggero 0,8 s; colpo pesante 1,45 s. Le gambe dei colpi girano al massimo 6° a fotogramma (prima lo scatto era di 27°).
- **Colpi scelti da Valerio (28/12):** leggero da 02_08 (montante a una mano, scherma vera, impatto a 0,27 s) e pesante da 124_07 (spazzata larga a due mani, battuta di baseball, impatto a 0,52 s). Sono la base; quelli personalizzati si faranno dopo tutte le animazioni base e la mappa completa. Non scelte: diagonale a due mani (124_07) e fendente dall'alto (79_01), nei file del progetto, `wren/animazioni/colpi-in-scelta/`. Le catture del primo giro giravano il bacino solo di 4-28°: per questo i colpi sembravano deboli.
  - Gomito: a braccio quasi teso non ha un verso stabile e scatta. Il suo verso si liscia nel tempo, una volta sola (a ogni giro del calcolo si sposterebbe), e il polso rallenta prima del limite. Scatto massimo del colpo pesante da 20° a 5,5°, del leggero 3,4°.
- **Cercate e non usabili:** catture di spada a due mani. Bath "Touché" non è raggiungibile e ha un file di licenza incerta, Longsword di EUROCAST è chiusa, longsword-spatial-physics-100 su Hugging Face è vuota.
- **Scartate al primo giro:** 02_08 per il colpo leggero con la lama su un piano (ora la direzione della lama è data a mano); 80_71 senza specchiarla (caricava dal lato sbagliato).
- **Dove sta:** `tools/blender/wren/anima/azione.py`, `tocca_corpo.py`, `esporta_colpo.py`, schede in `anima/schede/`, film di prova in `prototypes/wren-animazioni/`.

### Film di Godot con prova di un secondo
- **Origine:** script nostro
- **Stato:** provato nel cloud, da usare sul PC
- **Problema:** un giro lungo sul PC può fallire a metà per un file mancante o uno shader rotto, e PowerShell cambia da macchina a macchina.
- **Come funziona:** `gira.gd` è uno script di Godot, quindi è lo stesso su Linux e Windows. Controlla versione, file e spazio, importa, gira un secondo di film e si ferma se trova errori, un'immagine nera o una durata prevista troppo lunga; poi scrive un filmato per mossa in una cartella nuova, senza cancellare nulla.
- **Risoluzione:** con `--write-movie` Godot registra alla misura del progetto e ignora `--resolution`: i 2560x1440 stanno in `project.godot`, e lo script si ferma se il primo fotogramma ha un'altra misura.
- **Misurato:** si ferma con file mancante, schermo assente, tempo scaduto e shader rotto, anche in una cartella con spazi e accenti.
- **Scartata:** la versione in PowerShell, che dal cloud non si poteva provare.
- **Dove sta:** `prototypes/wren-animazioni/gira.gd`.

### Capelli mossi da quattro ossa
- **Origine:** pratica comune, script nostro
- **Stato:** in prova
- **Come funziona:** quattro ossa figlie della testa (avanti, dietro, ai lati) prendono peso solo verso le punte; le radici restano ferme sul cranio.
- **Dove sta:** `tools/blender/wren/corpo/26_capelli_ossa.py`.

### Guardia degli scarponi
- **Origine:** inventata, si appoggia ai piedi a terra già in uso
- **Stato:** in prova, non nel gioco
- **Problema:** su scale e rampe i piedi a terra lasciavano entrare la punta fino a 7 cm.
- **Come funziona:** dopo i piedi a terra controlla la suola ogni 2 cm, sui due bordi, e guarda 0,07 s avanti lungo la direzione del piede: lo scalino si evita prima di toccarlo. La punta si piega verso l'alto, la caviglia sale per il resto, con una velocità massima per non scattare.
- **Misurato:** scale in salita 0 mm, in discesa al massimo 9 mm (con cinque punti e senza guardare avanti erano 26). Costo dei raggi non misurato.
- **Dove sta:** `prototypes/wren-passo/`.

### Human Shaders sul volto di Wren
- **Origine:** adattata da [Human Shaders](https://github.com/matmadness/humanshaders) di MatMADNESS, licenza MIT
- **Stato:** in prova, non nel gioco
- **Problema:** pelle e occhi con i materiali normali sembrano duri nei primi piani.
- **Che cosa abbiamo corretto nella copia:** l'occlusione si moltiplicava a ogni luce; la luce che attraversa le orecchie ignorava le ombre e arrossava anche naso e labbro; il rumore cambiava nel tempo; la diffusione si spegneva oltre un metro; il rilievo si leggeva tre volte per ogni luce.
- **Risultati sul PC** (GTX 1660 SUPER, 1920x1080, media di due misure, tutta la scena di prova):

| Distanza | Normale | Pelle di Godot | Originale | Nostra |
|---|---|---|---|---|
| Primo piano, mezzogiorno | 4,99 ms | 5,70 | 5,66 | 5,53 |
| Dialogo, mezzogiorno | 2,66 | 3,18 | 3,10 | 3,20 |
| Gioco (3,2 m), mezzogiorno | 0,84 | 1,29 | 1,27 | 1,28 |
| Gioco (3,2 m), lanterna | 0,97 | 1,60 | 1,59 | 1,59 |

- **Capelli:** nel primo piano di mezzogiorno pesano 1,8 ms, a distanza di gioco 0,14.
- **Con i capelli del secondo giro (97.610 triangoli):** la nostra versione a mezzogiorno costa 5,8-6,1 ms in primo piano, 3,3-3,4 a distanza di dialogo e 1,32-1,34 a distanza di gioco. I capelli pesano 2,0-2,3 ms in primo piano e circa 0,19 in gioco. Memoria 622 MiB, di cui 451 di texture. Tre corse, tutte con un altro Godot aperto: la scena vuota è rimasta a 0,36-0,37 ms, ma una corsa pulita manca.
- **Memoria:** 604 MiB, di cui 435 di texture, con tutte le versioni caricate insieme. Quella di ogni versione da sola non è misurata.
- **Lezione:** le tre pelli avanzate costano uguale, entro l'errore di misura. Alla distanza di gioco non si distinguono: lì basta il materiale normale, che risparmia 0,4-0,6 ms.
- **Vicino e lontano (28/12):** ogni effetto della nostra pelle cala fra 1,8 e 3 m fino a coincidere con il materiale leggero, poi si cambia materiale. A 3,1 m la differenza media è 0,14-0,17 su 255: il cambio non si vede.
- **Limiti:** manca il confronto con `wren_skin` e `wren_eye`, legati al volto vecchio. La scansione Digital Emily del pacchetto non va usata: licenza non chiara.
- **Dove sta:** `prototypes/volto-materiali/`, immagini in `production/qa/evidence/wren-definitivo/riepilogo-notte.jpg`.
