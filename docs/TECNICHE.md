# Know-how: tecniche trovate, provate, usate e inventate

Richiesto da Valerio il 24/12/2026, esteso il 25 e riordinato per argomento il 28/12/2026. Qui c'è l'indice di **ogni tecnica o strumento** del gioco: pioggia, acqua, vento, cielo, luce, superfici, Wren, animazioni, fisica, fluidità e il resto. Le schede complete stanno in [tecniche/](tecniche/), un file per argomento. Anche ciò che è stato scartato, così nessuno lo rifà.

Da leggere con le immagini: [pagina delle tecniche](https://claude.ai/artifact/EvPdyprey74ucHTNUNdhjf), generata dalle stesse schede.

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
| Mare che conosce la riva: arrivo, altezza e rottura delle onde calcolati una volta in una mappa | inventata | in prova | onde, schiuma e sabbia bagnata coerenti senza simulazioni; costo da misurare | [scheda](#mare-che-conosce-la-riva) |
| Sole con il suo vero percorso (latitudine e stagione) e raggio dipinto nell'arco | adattata | in prova nel porto grigio | porta il tramonto dentro l'arco; costo nullo | [scheda](#sole-con-il-suo-vero-percorso) |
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
| Texture intere solo da vicino | inventata | in prova | circa 295 MB in meno lontano dalle stanze, stima | [scheda](#texture-intere-solo-da-vicino) |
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
| Dal concept al modello di una creatura | adattata | in uso | quattro viste evitano fianchi inventati | [scheda](#dal-concept-al-modello-di-una-creatura) |
| Isole UV grandi con xatlas | trovata | in uso | niente migliaia di schegge | [scheda](#isole-uv-grandi-con-xatlas) |
| Kit dei contenitori | inventata | in uso | 56 modelli animati senza crediti | [scheda](#kit-dei-contenitori) |
| Buca asciutta nel terreno a un metro | inventata | in uso | una fossa di 1,2 m entra in un terreno con un'altezza per metro senza che si veda lo scavo | [scheda](#buca-asciutta-nel-terreno-a-un-metro) |
| Coppia di attrezzi con due metà diverse | adattata | in uso | il compasso diviso ha l'arco in una mano e la vite nell'altra | [scheda](#coppia-di-attrezzi-con-due-metà-diverse) |
| Luoghi con una funzione, letti da un elenco | inventata | in uso | banchi, soste, vedette e pesca si aggiungono a una terra senza codice nuovo | [scheda](#luoghi-con-una-funzione-letti-da-un-elenco) |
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
| Human Shaders di MatMADNESS (pelle, occhio, velo umido) | trovata | da provare | adatta a un volto realistico; dichiarata per Godot 4.5, non più mantenuta, costo non noto. Il tentativo precedente sulla pelle era su un volto senza pori | [ricerca](ricerche/primo-scenario/README.md) |
| Modello grigio misurato in Blender come fonte unica: misure, controllo dei percorsi, pianta quotata e guida di inquadratura per le tavole | inventata | usata | trova gli errori prima di modellare (scala impossibile, pavimento mancante) senza crediti. Come guida per GPT funziona sulle viste ravvicinate; una vista d'insieme opposta a quella del riferimento viene ignorata | [script](../tools/blender/narrows_porto/), [tavole](../assets/ai-generated/prompts/tavole-porto-narrows-2-2026-12-27.md) |
| Modello grigio portato in Godot come dati (`esporta.py` → `porto_grigio.json`): la scena costruisce da sola maglie e collisioni, senza `.glb` | inventata | usata nel porto di prova | un solo file di testo da 130 kB, si rigenera in due secondi quando cambia `pianta.py`. Camminando si trovano difetti che i raggi non vedono: fessure accanto alle scale e un vuoto di 25 m dietro la locanda | [scena](../src/levels/narrows_porto/narrows_porto.gd) |
| Scale con un piano liscio per il corpo e i gradini veri solo per i piedi (strato a parte letto da `FootPlanter`) | adattata | usata nel porto di prova | contro ogni alzata Wren rallentava e la salita era a scatti (circa 2,1 m/s); sul piano sale costante a 3,3 m/s e i tremolii misurati della telecamera passano da 5 a 0. Da valutare per le scale delle altre terre | [scena](../src/levels/narrows_porto/narrows_porto.gd) |
| Piedi sui gradini veri (`FootPlanter.follow_steps`): l'altezza del gradino resta nel mondo, lo scarpone si sposta sulla pedata per non entrare nell'alzata, la gamba si apre e si piega a velocità limitata | nostra | usata nel porto di prova | errore mediano sotto la suola vicino a 0; punta nell'alzata da 10 cm a quasi 0 al passo; ginocchio da 64° a 36° per fotogramma scendendo di corsa. Scartato: altezza misurata dal corpo che sale (ritardo di 10-18 cm). Le misure dello scarpone sono due valori da rifare con il corpo nuovo | [codice](../src/gameplay/player/foot_planter.gd) |
| Telecamera dietro la spalla che tiene Wren a una frazione fissa della larghezza (`CameraView`), con distanza e campo che crescono con la velocità e si accorciano fra i muri | adattata | usata nel porto di prova, scelta da Valerio il 27/12 | la soglia dei passaggi stretti deve sfumare, non scattare: la larghezza misurata cambia a ogni giro dello sguardo. Le altre terre tengono la telecamera di prima | [dati](../src/data/camera_view.gd) |
| Telecamera che segue Wren attraverso porte e arcate: se ai due lati dello sguardo c'è lo stesso muro, la lente guarda da un'apertura e rientra dalla parte di lei (`CameraArm.through_doors`) | inventata | usata nel porto di prova | locanda: da un salto di 2,0 m in un fotogramma a 0,6; loggia: da 0,8 a 0,6. Le pareti di un vicolo non contano, perché non guardano verso di lei. Resta uno scatto ai gradini della gru, dove si gira fra due muri. Accesa solo con le viste nuove (`CameraView`) | [braccio](../src/gameplay/player/camera_arm.gd) |
| Passi in acqua letti dai piedi: ogni piede che rompe la superficie lancia gocce e un anello nello shader del mare (`WadingFeet`, `WaterSplash`), con l'onda calcolata anche in gioco (`HarbourSwell`) | inventata | usata nel porto di prova | niente oggetti nuovi a ogni passo: due emettitori tengono 400 particelle. La forza segue la velocità del piede. Costo sul PC da misurare | [codice](../src/vfx/wading_feet.gd) |
| Ombre che si allargano con la distanza (`light_angular_distance` 0,5) con sfumatura 2 e filtro massimo | provata | **scartata** | nel cloud sembrava pulita, sulla GTX 1660 Super lascia gradini e puntini, costa fino a 1,8 ms in più e al tramonto fa entrare il sole nelle stanze chiuse. Con angolo 0 e sfumatura 1 le ombre sono pulite; mappa da 8192 non serve | [scena](../src/levels/narrows_porto/narrows_porto.gd) |
| Ombra di un edificio dettagliato affidata a scatole e falde piene che nessuno vede (`Ombra`, solo ombre); pietre, ardesie e lastre non entrano nel passaggio delle ombre | adattata | usata nella loggia | 56 triangoli al posto di circa 350 mila, e il sole basso non filtra fra le pietre. Sul PC, davanti alla loggia al tramonto, da 13,8 a 8,2 ms (insieme alla correzione del sole) | [scena](../src/levels/narrows_porto/finished_corner.gd) |
| Intonaco scrostato con spessore: parallasse profonda sulla mappa di altezza e riga d'ombra dipinta sotto ogni scaglia | adattata | usata nella loggia | la profondità in Godot si conta in unità di UV: su un materiale da 4 m basta `heightmap_scale` 0,35 | [materiali](../assets/art/environments/narrows_porto/README.md) |
| Edificio costruito pietra per pietra da script (`pezzi_veri.py`): blocchi smussati e storti, conci d'arco, ardesie, assi, botti a doghe, vimini intrecciato, ognuno con la sua tinta nei vertici e la grana girata a caso | inventata | usata nel primo angolo del porto | si rifà in 6 secondi dalle misure della pianta, quindi una correzione degli spazi non butta via niente. 470 mila triangoli per loggia, lastricato e oggetti, zero crediti. Le pietre vanno tagliate sul dorso dell'arco: con giunti inclinati vengono schegge | [script](../tools/blender/narrows_porto/angolo_loggia.py) |
| Un sotto-agente per edificio, tutti con la stessa libreria di pezzi, lo stesso esempio approvato, un tetto di triangoli e un'anteprima in Cycles da 30 secondi (`anteprima.py`) | inventata | usata per porta, scala, rimessa e case | quattro edifici in circa 16 minuti, nello stesso stile senza uniformarli dopo; ognuno scrive solo file propri e la scena la monta una sola sessione | [script](../tools/blender/narrows_porto/) |
| Scansioni libere CC0 di Poly Haven rielaborate in `materiali_veri.py`: intonaco a scaglie con rumore e celle, ardesia con licheni, pietra neutralizzata | adattata | usata nel primo angolo del porto | più vicine alle tavole delle superfici dipinte di `library3d`; 4K compresse BC7, 167 MB per quattro materiali condivisi da tutto il porto | [materiali](../assets/art/environments/narrows_porto/README.md) |
| Luce rimbalzata sotto i portici: due luci senza ombra che seguono altezza e colore del sole (`FinishedCorner`) | adattata | usata nella loggia | senza, l'interno prende solo l'azzurro del cielo e di giorno sembra cupo. Tre luci costavano 0,7 ms sul PC | [scena](../src/levels/narrows_porto/finished_corner.gd) |
| Ardesie da lontano cotte in una texture che si ripete, con cambio netto (`far_from` in `FinishedCorner`) | nostra | usata per tetti (24 m) e ceste (8 m) | lastre e vimini più fini di un pixel tremolano a ogni passo, le mipmap no; 4 MB in tutto. Le lastre di bordo sono ripetute identiche dall'altra parte: nessuna giunta. Scartati: il passaggio a puntini di Godot (si vede attraverso la cesta) e la cesta liscia senza intreccio (sembra un secchio). Il tremolio si misura con `tools/godot/shimmer_check.tscn` | [cottura](../tools/blender/narrows_porto/tetto_lontano.py) |
| Luce fredda dal cielo aperto quando il sole è dietro le case (`OpenSky`), con meno luce uguale dappertutto | nostra | usata al tramonto nel porto | con la sola luce diffusa il fronte in ombra era piatto; questa ha una direzione e un'ombra, e si spegne di giorno. Usa `SKY_MODE_LIGHT_ONLY`, o il cielo disegna un secondo sole | [scena](../src/levels/narrows_porto/open_sky.gd) |
| Lanterne con lamine di corno: bagliore nello shader, luce con ombra che parte dentro la lanterna | nostra | usata nel porto | la lanterna stessa non fa ombra, o il corno chiuderebbe la fiamma; scartato: ombra solo da forme semplici (`shadow_caster_mask`), perché risparmia 0,1-1,2 ms ma lascia filtrare la luce fra le pietre e toglie l'ombra a Wren e agli oggetti; senza ombra la luce passava i muri fino alla scala | [modello](../tools/blender/narrows_porto/lanterne.py) |
| Piedi su gradini veri sotto una rampa liscia (`FootPlanter.follow_steps`) | nostra | usata nel porto di prova | la quota del piede va tenuta nel mondo: misurata dal corpo che sale a 2 m/s e poi ammorbidita, restava indietro di 10-18 cm. Solo il salto da un gradino all'altro si ammorbidisce; il bacino scende quanto serve alle gambe. Niente misure del corpo scritte a mano: vale per ogni scheletro | [codice](../src/gameplay/player/foot_planter.gd) |
| Camminata nel modello grigio: Blender esporta le maglie, three.js le disegna nel cloud senza scheda grafica, con telecamera in terza persona che evita i muri | inventata | usata | 56 s a 1280x720 in circa 95 s di calcolo, zero crediti. Misura per quanto tempo il protagonista resta nascosto (massimo 0,20 s) e ha trovato due parapetti mancanti e un tramonto che dalla locanda non si vedeva. Le viste fisse servono da guida di inquadratura per le tavole | [script](../tools/blender/narrows_porto/) |
| Scatti del modello grigio, senza personaggio, montati nella stessa griglia della tavola e allegati a GPT Image come unica fonte di inquadratura; la tavola approvata è l'unica fonte di aspetto | inventata | usata, passo fisso del piano | nelle viste ad altezza giocatore inquadratura e aperture seguono la guida al primo tentativo; la vista dall'alto la segue meno e aggiunge una casetta. Con due immagini di aspetto molto simili alla guida, il riquadro più grande copia quelle | [guide](../tools/blender/narrows_porto/guide/) |
| Manichino con pose scritte come angoli (`manichino.js`), disegnato in griglia o dentro il porto grigio, come guida per le tavole di movimento | inventata | usata | 25 pose, zero crediti. Camminata, corsa, salto e spada ricopiate al primo tentativo; la posa a testa in giù della capriola è stata ribaltata | [script](../tools/blender/narrows_porto/manichino.js) |
| Più telecamere sullo stesso percorso (`telecamera.py`): Wren a una frazione fissa della larghezza dello schermo, distanza che cresce con la velocità e si accorcia fra i muri; animazioni vere mescolate sulla falcata misurata | inventata | usata per scegliere la telecamera | sei filmati da 26 s, zero crediti. Per non avere scatti il minimo si cerca su una finestra larga almeno tre volte la sfumatura che segue | [script](../tools/blender/narrows_porto/telecamera.py) |
| Mano che si chiude da sola (`presa.py`): ogni falange si piega finché tocca il manico, con misure e limiti veri; polso e avambraccio a parte | inventata | usata come guida per la presa | dà angoli delle dita riusabili nello scheletro e mostra che due mani stanno in un manico di 19 cm | [script](../tools/blender/narrows_porto/presa.py) |
| Luce rimbalzata di una stanza cotta per sorgente (`cuoci_luce.py`): un valore per punto della maglia, otto strati (cielo, fuoco, sole a sei ore) in una sola immagine, pesati ogni fotogramma con colore e forza di adesso | inventata | usata nella casa dei pescatori | la stanza segue l'ora e il respiro del fuoco senza luci finte; 437 mila punti, 10 MB, zero luci aggiunte. Niente UV da impacchettare né cuciture. Va rifatta quando cambia la maglia: `controlla_luce.py` lo dice | [script](../tools/blender/narrows_porto/cuoci_luce.py), [scena](../src/levels/narrows_porto/lit_room.gd) |
| Occhio che si apre su due livelli: i rimbalzi alzati, il sole diretto abbassato, e solo il resto con l'esposizione | adattata | usata nella casa dei pescatori | una stanza vera è cento volte più buia della banchina: con la sola esposizione o si brucia la finestra o si perde la parete. Così si leggono insieme, come nella tavola | [scena](../src/levels/narrows_porto/lit_room.gd) |
| Finestre riflesse calcolate come rettangoli esatti nello shader | inventata | usata nella casa dei pescatori | pavimento bagnato e pentole mostrano porta e finestre senza sonde di riflessione; dove non arriva cielo il riflesso si spegne | [shader](../src/levels/narrows_porto/room_surface.gdshaderinc) |
| Fiamma con un volume: sei lingue seguite dall'occhio in trenta passi, che respirano a 1,5 / √larghezza giri al secondo e muovono insieme luce, ombre e braci | adattata | usata nella casa dei pescatori | un valore solo per fiamma, lampada e strato di luce rimbalzata: il fuoco non sembra incollato | [fuoco](../src/levels/narrows_porto/room_fire.gd) |
| Trama vista due volte, la seconda 4,3 volte più piccola sopra la prima | adattata | usata nella casa dei pescatori | le superfici da 2 m restano nitide a 40 cm senza texture più grandi | [shader](../src/levels/narrows_porto/room_surface.gdshaderinc) |
| Grana della luce tolta con la media fra vicini nello spazio, pesata su distanza, verso e differenza, dopo aver escluso i punti murati | adattata | usata in `cuoci_luce.py` | senza, i muri larghi restano a macchie e il cielo di fuori cola negli angoli dalle teste delle assi | [script](../tools/blender/narrows_porto/cuoci_luce.py) |
| Forma semplice che fa le ombre al posto della stanza: la maglia già cotta ridotta a un quarto dei triangoli (`ombra_stanza.py`), il modello vero non ne fa | adattata | usata nella casa dei pescatori | da 5 a 7 fps in più sul PC con ombre uguali a vista | [script](../tools/blender/narrows_porto/ombra_stanza.py) |
| Sonda di riflessione usata solo per la luce d'ambiente di chi si muove in una stanza cotta, riempita ogni ora con le tre quote di cielo, fuoco e sole | adattata | usata nella casa dei pescatori | senza, Wren in casa riceve il cielo di fuori e resta azzurro; la sonda va larga 35 cm oltre le pareti, o i piedi restano fuori | [scena](../src/levels/narrows_porto/lit_room.gd) |
| Ombra morbida di un personaggio sulla luce cotta: poche sfere lungo il corpo che nascondono parte della stanza, calcolate nello shader | adattata | usata nella casa dei pescatori | Wren tocca terra anche dove non arriva luce diretta, senza passate in più | [shader](../src/levels/narrows_porto/room_surface.gdshaderinc) |
| Personaggio al riparo dal cielo: la tinta d'ombra dei suoi materiali scende al 12% di giorno e al 50% di notte entrando in una stanza cotta, in circa un metro, e torna uguale uscendo | inventata | usata nella casa dei pescatori | la pittura di Wren teneva il colore del sole anche sotto un tetto, e al tramonto era arancio; col 12% anche di notte spariva nel buio | [scena](../src/levels/narrows_porto/lit_room.gd) |
| Fiamma che si adatta all'occhio: la sua luminosità è divisa per l'apertura del momento | inventata | usata nella casa dei pescatori | di notte la fiamma non diventa una macchia bianca, di giorno non sparisce | [fuoco](../src/levels/narrows_porto/room_fire.gd) |
| Fuliggine che beve la luce: sotto un certo buio del colore si spengono riflesso e metallo | inventata | usata nella casa dei pescatori | il fondo del paiolo vicino alla fiamma faceva un disco bianco | [shader](../src/levels/narrows_porto/room_surface.gdshaderinc) |
| Trapianto della luce cotta: dopo un ritocco a un oggetto piccolo ogni punto nuovo prende la luce del vecchio più vicino che guarda dalla stessa parte | inventata | usata in `cuoci_luce.py` | venti secondi al posto di venti minuti; oltre un punto nuovo su venti, o a più di 5 cm, lo script si ferma e chiede la cottura vera | [script](../tools/blender/narrows_porto/cuoci_luce.py) |
| Atlante dei riflessi a 8 posti al posto dei 64 di fabbrica | adattata | usata in tutto il progetto (`project.godot`) | la prima sonda di una scena prenotava 520 MB di memoria video; la scena che ne usa di più ne ha una | [progetto](../project.godot) |
| Strati di luce salvati da Godot senza schermo come `Texture2DArray` | provata | **scartata** | il disegno finto della modalità senza schermo salva una risorsa vuota: meglio un EXR a strisce con l'importatore `2d_array_texture` | [scena](../src/levels/narrows_porto/casa_pescatori.tscn) |
| Testo per tavole di armi scritto come oggetto di scena, senza parole di combattimento | inventata | usata | il primo testo della spada è stato fermato dal controllo di sicurezza di GPT Image; riscritto con la stessa forma e le stesse misure è passato al primo colpo | [testo 4 bis](../assets/ai-generated/prompts/wren-definitive-2026-12-27.md) |
| Tavola illustrata in grigio e sfocata come allegato di disposizione, quando si ridisegna un luogo in un altro stile | inventata | scartata | tiene posizioni e inquadratura, ma anche le forme fiabesche delle case: a Valerio il risultato è sembrato un filtro sulla vecchia tavola. Se cambiano le forme, si parte dal solo testo, edificio per edificio | [secondo test](../assets/ai-generated/prompts/test-modelli-narrows-2-2026-12-27.md), [porto ripensato](../assets/ai-generated/prompts/porto-narrows-ripensato-2026-12-27.md) |
| Concept di un luogo in due tempi: prima solo testo, un edificio per riga, poi ritocco con l'immagine scelta allegata e un elenco numerato di modifiche; seconda immagine allegata solo per l'usura dei materiali | provata | usata | tiene inquadratura e posizioni, cambia solo ciò che è elencato. Al primo ritocco i materiali diventano troppo puliti: l'immagine più realistica allegata come riferimento di superficie li riporta indietro | [porto medievale](../assets/ai-generated/prompts/porto-narrows-medievale-2026-12-27.md) |
| Ritocco economico di una tavola: Muse corregge l'originale di GPT, poi si ritagliano solo le zone chieste, riallineate e sfumate sull'originale | inventata | usata | 0,25 crediti invece di 2; da solo Muse ha tolto anche la cesta della gru e spostato l'inquadratura di 11 pixel, con il ritaglio il resto è intatto. Muse non va bene per disegnare nuovi lati degli stessi edifici: cambia forme e piani | [prova](../assets/ai-generated/prompts/tavole-porto-narrows-2026-12-27.md) |
| Zone nuove come scena che eredita quella finita: uno script solo legge la pianta esistente, taglia i varchi nei volumi e scrive un secondo file di dati | inventata | usata | chi lavora al porto non viene toccato e i suoi aggiornamenti arrivano da soli; i percorsi scritti nella pianta diventano prove automatiche | `tools/blender/narrows_porto/zone/zone.py` |
| Film del grigio senza scheda video: volumi nudi, senza pezzi finiti né stanze arredate, ombre dure, niente SSAO (`zone_tour.gd`, opzione `grey=1`) | inventata | usata | da 3 s a un quarto di secondo per immagine a 960x540, con il mare vero; da non usare per misurare la fluidità | `src/levels/narrows_porto/zone/zone_tour.gd` |
| Pianta e sezioni ricavate tagliando i solidi convessi del grigio (`disegna_relitto.py`), senza disegnarle a mano | inventata | usata | pianta sempre uguale al livello; si rigenera in pochi secondi, zero crediti. I pezzi inclinati o girati vanno riportati prima negli assi della nave | `tools/blender/narrows_porto/zone/` |
| Altre prove di alleggerimento | adattata | scartate | nessun guadagno, o immagine cambiata | [scheda](#altre-prove-di-alleggerimento) |
| Corteccia da immagine generata o da scansione pura | adattata | scartata | luce dipinta, niente altezza vera, giunte e bande visibili | [prove](ricerche/cortecce/README.md) |
| Filo chiaro dipinto sugli spigoli | adattata | messa da parte | si vede poco: la libreria dipinge già cavità e creste | [prova](ricerche/video-youtube/README.md#la-prova-fatta-filo-chiaro-sugli-spigoli) |
**In questa pagina:** [come si aggiorna](#quando-si-aggiorna) · [modello di scheda](#modello-di-scheda) · [indice](#indice) · [verdetti sull'alleggerimento](#verdetti-sullalleggerimento) · [scartate](#scartate) · [trovate, da provare](#trovate-non-ancora-provate)

## Quando si aggiorna

- **Chi aggiunge, prova, cambia o scarta una tecnica o uno strumento aggiorna la sua scheda nella stessa PR** (regola di Valerio, [REGOLE.md](REGOLE.md) §4.13). Si scrive nel file dell'argomento, poi si lancia `python3 tools/tecniche/tecniche.py genera`: l'indice qui sotto non si tocca a mano.
- Prima di provarne una si cerca qui: se è scartata, serve un motivo nuovo.
- Si riportano solo **misure fatte davvero**, con dove sono state fatte e a quale risoluzione. Una stima si scrive come stima. Se manca, si scrive "non misurato".
- Una tecnica scartata non si cancella: si scrive il perché.
- Se due PR toccano l'indice, il conflitto si risolve rilanciando il comando.
- Un errore con la sua correzione va in [ERRORI.md](ERRORI.md), non qui.
- I dettagli lunghi stanno in `docs/tech/` e `docs/ricerche/`: nella scheda il riassunto e il collegamento.

## Modello di scheda

```markdown
### Nome
- **Che cosa fa:** una o due frasi che capisce anche chi non programma.
- **Stato:** in gioco | nel porto di prova | in prova | spenta | strumento in uso | solo studiata | scartata. Poi dove, o perché.
- **Dove sta:** file, PR, documento.
- **Costo:** numero, dove (PC o cloud), risoluzione, data. Altrimenti "non misurato".
- **Fonte:** trovata, adattata o inventata, con il collegamento.
- **Immagine:** [prima e dopo](percorso), se c'è un confronto.
- **Problema:** / **Come funziona:** / **Come si usa:** / **Misurato:** / **Limiti:** / **Provato e scartato:** quando servono.
```

**Stato.** *Nel porto di prova*: solo nella scena nuova di The Narrows. *In prova*: prototipo, ramo aperto o Wren nuova. *Spenta*: il codice c'è ma non agisce. *Solo studiata*: nessuna prova fatta.

**Fonte.** *Trovata*: di altri, usata com'è. *Adattata*: idea nota, riscritta per il nostro gioco. *Inventata* o *nostra*: costruita da noi; non abbiamo verificato che nessun altro l'abbia già fatta. Le schede senza PR annotata sono state ricavate dal codice.

**Tecniche di alleggerimento** (richiesta di Valerio, 31/12/2026). La scheda dice sempre quattro cose: **Problema** (perché serve), **Come funziona** o **Che cosa fa** (che cosa fa in pratica), **Misurato** (la prova e il risultato; se manca, che cosa manca) e **Verdetto**: buona o no, con il confronto prima e dopo in numeri, in fps quando i dati lo permettono (1000 diviso i millisecondi registrati), in QHD e Full HD. Il verdetto non si basa su stime. La tabella dei [verdetti](#verdetti-sullalleggerimento) si genera da quel campo.

**Le misure.** "PC" è il computer di Valerio (GTX 1660 Super). "Cloud" è il disegno fatto dal processore, senza scheda grafica: vale per confrontare le immagini e contare i triangoli, **non** per i millisecondi. Le regole di misura sono in [tech/misure-prestazioni.md](tech/misure-prestazioni.md).

## Indice

<!-- indice:inizio (generato da tools/tecniche/tecniche.py) -->

| Argomento | Schede | In gioco | Nel porto di prova |
|---|---|---|---|
| [Pioggia e bagnato](#pioggia-e-bagnato) | 6 | 3 | 1 |
| [Acqua e riva](#acqua-e-riva) | 23 | 8 | 10 |
| [Vento e vita nell'aria](#vento-e-vita-nellaria) | 4 | 4 |  |
| [Cielo, nuvole e distanza](#cielo-nuvole-e-distanza) | 13 | 8 | 4 |
| [Luce e ombre](#luce-e-ombre) | 41 | 8 | 21 |
| [Nebbia, fumo e raggi](#nebbia-fumo-e-raggi) | 7 | 4 | 1 |
| [Superfici, suolo e sabbia](#superfici-suolo-e-sabbia) | 37 | 12 | 10 |
| [Piante](#piante) | 24 | 11 | 6 |
| [Wren: pelle, capelli, occhi e abiti](#wren-pelle-capelli-occhi-e-abiti) | 42 | 4 | 2 |
| [Animazioni e contatto dei piedi](#animazioni-e-contatto-dei-piedi) | 31 | 8 | 1 |
| [Fisica: corda, stoffa, galleggiamento, collisioni](#fisica-corda-stoffa-galleggiamento-collisioni) | 10 | 4 | 3 |
| [Fluidità e memoria](#fluidità-e-memoria) | 47 | 18 | 14 |
| [Telecamera](#telecamera) | 6 | 2 | 3 |
| [Edifici e oggetti](#edifici-e-oggetti) | 34 | 5 | 28 |
| [Modelli, Blender e tavole](#modelli-blender-e-tavole) | 15 |  |  |
| [Suono e musica](#suono-e-musica) | 10 | 3 | 3 |
| [Strumenti di misura e controllo](#strumenti-di-misura-e-controllo) | 24 |  | 1 |

### Pioggia e bagnato

Schede complete: [tecniche/pioggia.md](tecniche/pioggia.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="pioggia-di-ogni-terra"></a>[Pioggia di ogni terra](tecniche/pioggia.md#pioggia-di-ogni-terra) | in gioco | Fa cadere la pioggia attorno alla telecamera, inclinata dal vento, e bagna tutto ciò che si vede. |
| <a id="acquazzoni-di-passaggio"></a>[Acquazzoni di passaggio](tecniche/pioggia.md#acquazzoni-di-passaggio) | in gioco | In alcuni giorni di gioco piove per qualche ora e poi schiarisce. |
| <a id="riflessi-delle-lampade-e-gocce-dalle-gronde"></a>[Riflessi delle lampade e gocce dalle gronde](tecniche/pioggia.md#riflessi-delle-lampade-e-gocce-dalle-gronde) | in gioco | Sul selciato bagnato allunga i riflessi delle lampade e fa cadere gocce da gronde e balconi. |
| <a id="pioggia-che-conosce-i-tetti"></a>[Pioggia che conosce i tetti](tecniche/pioggia.md#pioggia-che-conosce-i-tetti) | nel porto di prova | La pioggia bagna e fa luccicare le pietre, si ferma sotto i tetti e cola dalle gronde. |
| <a id="meteo-vivo"></a>[Meteo vivo](tecniche/pioggia.md#meteo-vivo) | in prova | Lega pioggia, nuvole, vento e bagnato in un solo tempo che cambia. |
| <a id="memoria-del-bagnato"></a>[Memoria del bagnato](tecniche/pioggia.md#memoria-del-bagnato) | solo studiata | Ricorderebbe quanto è bagnato ogni punto: la pioggia riempie, il sole asciuga. |

### Acqua e riva

Schede complete: [tecniche/acqua.md](tecniche/acqua.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="onde-del-lago-legate-al-vento"></a>[Onde del lago legate al vento](tecniche/acqua.md#onde-del-lago-legate-al-vento) | in gioco | Muove laghi e mari con tre onde che seguono il vento, e fa salire e scendere le barche ormeggiate. |
| <a id="cerchi-nellacqua-sotto-i-passi"></a>[Cerchi nell'acqua sotto i passi](tecniche/acqua.md#cerchi-nellacqua-sotto-i-passi) | in gioco | Wren e le creature lasciano cerchi che si allargano dove camminano nell'acqua. |
| <a id="cascate-arcobaleno-e-gorgo"></a>[Cascate, arcobaleno e gorgo](tecniche/acqua.md#cascate-arcobaleno-e-gorgo) | in gioco | Fa scendere le cascate in fili che accelerano, con schiuma e arcobaleno, e gira il gorgo dello stretto. |
| <a id="marea-da-due-onde-vere"></a>[Marea da due onde vere](tecniche/acqua.md#marea-da-due-onde-vere) | spenta | Fa salire e scendere il mare del porto con le ore, con maree vive e morte. |
| <a id="distesa-scoperta-dalla-bassa-marea"></a>[Distesa scoperta dalla bassa marea](tecniche/acqua.md#distesa-scoperta-dalla-bassa-marea) | in gioco | Mostra sabbia bagnata, pozze e rivoli dove il mare si è ritirato. |
| <a id="riva-ferma-e-acqua-limpida"></a>[Riva ferma e acqua limpida](tecniche/acqua.md#riva-ferma-e-acqua-limpida) | in gioco | Tiene ferma la linea della riva, rende l'acqua bassa trasparente e scioglie il bordo sulla terra. |
| <a id="acqua-senza-copia-dello-schermo"></a>[Acqua senza copia dello schermo](tecniche/acqua.md#acqua-senza-copia-dello-schermo) | in gioco | Fiumi e sorgenti senza specchio usano un'acqua più leggera, che non copia lo schermo. |
| <a id="torrente-a-pozze-e-salti"></a>[Torrente a pozze e salti](tecniche/acqua.md#torrente-a-pozze-e-salti) | in gioco | Il torrente scende a gradini, con pozze ferme e salti fra massi veri. |
| <a id="acqua-sotto-un-villaggio"></a>[Acqua sotto un villaggio](tecniche/acqua.md#acqua-sotto-un-villaggio) | in gioco | Mette l'acqua del lago sotto le case su palafitte. |
| <a id="mare-che-conosce-la-riva"></a>[Mare che conosce la riva](tecniche/acqua.md#mare-che-conosce-la-riva) | nel porto di prova | Le onde sanno dov'è la riva: girano verso la spiaggia, si alzano, si rompono e bagnano la sabbia. |
| <a id="luci-spezzate-riflessi-e-onde-contro-gli-ostacoli-nel-mare-del-porto"></a>[Luci spezzate, riflessi e onde contro gli ostacoli nel mare del porto](tecniche/acqua.md#luci-spezzate-riflessi-e-onde-contro-gli-ostacoli-nel-mare-del-porto) | nel porto di prova | Spezza in scintille le luci sul mare, riflette le case e fa rimbalzare le onde su pali e muri. |
| <a id="riva-che-resta-bagnata"></a>[Riva che resta bagnata](tecniche/acqua.md#riva-che-resta-bagnata) | nel porto di prova | Sabbia, muri e pali restano bagnati dove è arrivata l'ultima onda e poi si asciugano. |
| <a id="riva-del-porto-marea-massi-e-alghe"></a>[Riva del porto: marea, massi e alghe](tecniche/acqua.md#riva-del-porto-marea-massi-e-alghe) | nel porto di prova | Disegna su muro, massi e sabbia le fasce lasciate dalla marea, con balani, licheni e alghe. |
| <a id="passi-in-acqua-letti-dai-piedi"></a>[Passi in acqua letti dai piedi](tecniche/acqua.md#passi-in-acqua-letti-dai-piedi) | nel porto di prova | Ogni piede che rompe l'acqua alza gocce e un anello, più forti se corre. |
| <a id="acqua-viva"></a>[Acqua viva](tecniche/acqua.md#acqua-viva) | in prova | Fa rispondere l'acqua a corpi e ostacoli, con onde che si propagano. |
| <a id="vasche-dellacqua"></a>[Vasche dell'acqua](tecniche/acqua.md#vasche-dellacqua) | strumento in uso | Mette la nostra acqua sotto cieli fotografati, accanto a quella vera, per vedere che cosa non torna. |
| <a id="acqua-a-strati-dipinti"></a>[Acqua a strati dipinti](tecniche/acqua.md#acqua-a-strati-dipinti) | scartata | Acqua dipinta a pochi strati di schiuma, come nei disegni animati. |
| <a id="velo-bagnato-solo-dove-serve"></a>[Velo bagnato solo dove serve](tecniche/acqua.md#velo-bagnato-solo-dove-serve) | nel porto di prova | Il velo d'acqua sopra pietra e legno rinuncia subito ai punti asciutti, senza calcolarne le luci. |
| <a id="velo-bagnato-solo-su-chi-si-può-bagnare"></a>[Velo bagnato solo su chi si può bagnare](tecniche/acqua.md#velo-bagnato-solo-su-chi-si-può-bagnare) | scartata | Il velo d'acqua non si stende più sui pezzi che stanno sopra l'onda più alta del loro punto di riva. |
| <a id="schiuma-e-bagnato-senza-calcoli-che-si-buttano"></a>[Schiuma e bagnato senza calcoli che si buttano](tecniche/acqua.md#schiuma-e-bagnato-senza-calcoli-che-si-buttano) | nel porto di prova | La schiuma e il bagnato lasciati dal mare (pietra, sabbia, grigio) saltano i conti che non arrivano nell'immagine. |
| <a id="getti-e-veli-dacqua-che-cade"></a>[Getti e veli d'acqua che cade](tecniche/acqua.md#getti-e-veli-dacqua-che-cade) | nel porto di prova | Fa cadere l'acqua da scoli, gronde e sorgenti come una corda trasparente che si assottiglia e si spezza, e la fa scorrere aderente alla pietra dove trabocca. |
| <a id="segnali-della-marea-cesto-sullalbero-e-tavola-nel-pozzo"></a>[Segnali della marea: cesto sull'albero e tavola nel pozzo](tecniche/acqua.md#segnali-della-marea-cesto-sullalbero-e-tavola-nel-pozzo) | nel porto di prova | Dice a chi sta al guado se si passa, da lontano e senza scritte; nella casa della marea si legge il livello esatto. |
| <a id="zattera-che-sale-e-scende-con-la-marea"></a>[Zattera che sale e scende con la marea](tecniche/acqua.md#zattera-che-sale-e-scende-con-la-marea) | nel porto di prova | Fa da ascensore lento: con la bassa sta sul fondo, con l'alta porta Wren dove prima non arrivava. |

### Vento e vita nell'aria

Schede complete: [tecniche/vento.md](tecniche/vento.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="un-solo-vento-per-terra"></a>[Un solo vento per terra](tecniche/vento.md#un-solo-vento-per-terra) | in gioco | Un vento comune muove insieme foglie, erba, acqua, panni, fumo e nuvole. |
| <a id="foglie-portate-dal-vento"></a>[Foglie portate dal vento](tecniche/vento.md#foglie-portate-dal-vento) | in gioco | Fa volare foglie attorno a Wren, nella direzione del vento. |
| <a id="pezzi-del-kit-che-ondeggiano-per-scatole"></a>[Pezzi del kit che ondeggiano per scatole](tecniche/vento.md#pezzi-del-kit-che-ondeggiano-per-scatole) | in gioco | Fa dondolare insegne, lanterne e corde scegliendo quale parte del modello si muove. |
| <a id="vita-dellaria-stormi-pulviscolo-sciami"></a>[Vita dell'aria: stormi, pulviscolo, sciami](tecniche/vento.md#vita-dellaria-stormi-pulviscolo-sciami) | in gioco | Aggiunge stormi, polline, scintille di polvere e sciami mossi dal vento. |

### Cielo, nuvole e distanza

Schede complete: [tecniche/cielo.md](tecniche/cielo.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="giorno-e-notte"></a>[Giorno e notte](tecniche/cielo.md#giorno-e-notte) | in gioco | Fa girare sole e luna e passa da alba a notte mescolando le luci scelte per ogni ora. |
| <a id="ombre-delle-nuvole-sul-terreno"></a>[Ombre delle nuvole sul terreno](tecniche/cielo.md#ombre-delle-nuvole-sul-terreno) | in gioco | Fa scorrere sulla terra l'ombra delle nuvole. |
| <a id="mare-di-nuvole-e-aurora"></a>[Mare di nuvole e aurora](tecniche/cielo.md#mare-di-nuvole-e-aurora) | in gioco | Stende il mare di nuvole sotto le Eight Vales e accende l'aurora a Floe. |
| <a id="nuvole-e-sfondi-lontani-cotti-con-la-luce"></a>[Nuvole e sfondi lontani cotti con la luce](tecniche/cielo.md#nuvole-e-sfondi-lontani-cotti-con-la-luce) | in gioco | Mette in cielo nuvole e montagne lontane già calcolate con la loro luce, senza geometria. |
| <a id="nuvole-che-vivono"></a>[Nuvole che vivono](tecniche/cielo.md#nuvole-che-vivono) | in gioco | Ogni nuvola nasce, cresce, attraversa il cielo col vento e si scioglie: il cielo non è mai uguale. |
| <a id="sole-e-luna-rotondi"></a>[Sole e luna rotondi](tecniche/cielo.md#sole-e-luna-rotondi) | in gioco | Tiene tondi sole e luna anche ai bordi dello schermo. |
| <a id="mezza-distanza-scolpita"></a>[Mezza distanza scolpita](tecniche/cielo.md#mezza-distanza-scolpita) | in gioco | Riempie la distanza fra 200 e 700 metri con rocce, cedri e ponti veri ma leggeri. |
| <a id="sfumature-senza-bande"></a>[Sfumature senza bande](tecniche/cielo.md#sfumature-senza-bande) | in gioco | Toglie le strisce nelle sfumature del cielo e della nebbia. |
| <a id="sole-con-il-suo-vero-percorso"></a>[Sole con il suo vero percorso](tecniche/cielo.md#sole-con-il-suo-vero-percorso) | nel porto di prova | Il sole segue il percorso vero per latitudine e stagione, e al tramonto passa dentro l'arco. |
| <a id="porto-sotto-un-cielo-vero"></a>[Porto sotto un cielo vero](tecniche/cielo.md#porto-sotto-un-cielo-vero) | strumento in uso | Illumina il porto con la foto di un cielo vero, per confrontarlo con il nostro. |
| <a id="cirri-presi-da-cieli-veri"></a>[Cirri presi da cieli veri](tecniche/cielo.md#cirri-presi-da-cieli-veri) | nel porto di prova | le nuvole alte del porto hanno la trama di cirri fotografati, al posto dei fili ondulati disegnati dallo shader. |
| <a id="tempo-grigio-del-porto"></a>[Tempo grigio del porto](tecniche/cielo.md#tempo-grigio-del-porto) | nel porto di prova | Chiude il cielo del porto con nubi basse o con la foschia, e spegne sole e ombre nette. |
| <a id="orizzonte-a-due-colori"></a>[Orizzonte a due colori](tecniche/cielo.md#orizzonte-a-due-colori) | nel porto di prova | Al tramonto accende solo il cielo attorno al sole e lascia azzurro quello dalla parte opposta. |

### Luce e ombre

Schede complete: [tecniche/luce.md](tecniche/luce.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="ombra-del-sole-con-metà-letture"></a>[Ombra del sole con metà letture](tecniche/luce.md#ombra-del-sole-con-metà-letture) | in gioco | Calcola il bordo morbido delle ombre del sole con metà delle letture, senza differenze visibili. |
| <a id="ombre-morbide-che-non-tremano"></a>[Ombre morbide che non tremano](tecniche/luce.md#ombre-morbide-che-non-tremano) | in gioco | Tiene ferme le ombre mentre il sole gira: niente bordi che tremano o scattano. |
| <a id="luce-che-scivola-nei-momenti-della-trama"></a>[Luce che scivola nei momenti della trama](tecniche/luce.md#luce-che-scivola-nei-momenti-della-trama) | in gioco | Quando la trama cambia l'ora o il tempo, la luce ci arriva in cinque secondi invece che di colpo. |
| <a id="massi-e-radici-con-ombra-leggera"></a>[Massi e radici con ombra leggera](tecniche/luce.md#massi-e-radici-con-ombra-leggera) | in gioco | Massi e radici fanno ombra con un modello più semplice: l'ombra sembra la stessa. |
| <a id="umore-di-luce-delle-stanze"></a>[Umore di luce delle stanze](tecniche/luce.md#umore-di-luce-delle-stanze) | in gioco | Dà a ogni stanza una luce propria di giorno e di notte, con il sole che entra dalle finestre. |
| <a id="tavolozza-della-terra"></a>[Tavolozza della terra](tecniche/luce.md#tavolozza-della-terra) | in gioco | Avvicina ombre, contrasto e colori di ogni terra a quelli della sua tavola. |
| <a id="luce-dombra-dal-cielo-dipinto"></a>[Luce d'ombra dal cielo dipinto](tecniche/luce.md#luce-dombra-dal-cielo-dipinto) | in gioco | Colora le ombre con l'azzurro del cielo da sopra e il riflesso del suolo da sotto. |
| <a id="stanze-con-luce-nei-vertici-e-tabelle"></a>[Stanze con luce nei vertici e tabelle](tecniche/luce.md#stanze-con-luce-nei-vertici-e-tabelle) | in gioco | Illumina le stanze con una luce calcolata prima e poche tabelle da regolare. |
| <a id="ombra-di-un-edificio-affidata-a-forme-piene"></a>[Ombra di un edificio affidata a forme piene](tecniche/luce.md#ombra-di-un-edificio-affidata-a-forme-piene) | nel porto di prova | Forme semplici e invisibili fanno l'ombra al posto di migliaia di pietre. |
| <a id="sagome-dombra-con-meno-triangoli"></a>[Sagome d'ombra con meno triangoli](tecniche/luce.md#sagome-dombra-con-meno-triangoli) | scartata | Le forme che non si vedono e fanno solo ombra passano prima a un livello di dettaglio più leggero. |
| <a id="luce-rimbalzata-sotto-i-portici"></a>[Luce rimbalzata sotto i portici](tecniche/luce.md#luce-rimbalzata-sotto-i-portici) | nel porto di prova | Due luci deboli imitano il sole che rimbalza dal lastricato sotto la loggia. |
| <a id="luce-fredda-dal-cielo-aperto"></a>[Luce fredda dal cielo aperto](tecniche/luce.md#luce-fredda-dal-cielo-aperto) | nel porto di prova | Quando il sole è dietro le case, illumina i fronti con la luce del cielo. |
| <a id="lanterne-con-lamine-di-corno"></a>[Lanterne con lamine di corno](tecniche/luce.md#lanterne-con-lamine-di-corno) | nel porto di prova | La luce della lanterna esce dalle lamine e fa ombre vere. |
| <a id="luce-rimbalzata-cotta-per-sorgente"></a>[Luce rimbalzata cotta per sorgente](tecniche/luce.md#luce-rimbalzata-cotta-per-sorgente) | nel porto di prova | Calcola prima come cielo, fuoco e sole rimbalzano nella stanza e li mescola secondo l'ora. |
| <a id="occhio-che-si-apre-su-due-livelli"></a>[Occhio che si apre su due livelli](tecniche/luce.md#occhio-che-si-apre-su-due-livelli) | nel porto di prova | Fa vedere insieme la stanza buia e la finestra chiara. |
| <a id="finestre-riflesse-calcolate"></a>[Finestre riflesse calcolate](tecniche/luce.md#finestre-riflesse-calcolate) | nel porto di prova | Pavimento bagnato e pentole riflettono porta e finestre. |
| <a id="fiamma-con-un-volume"></a>[Fiamma con un volume](tecniche/luce.md#fiamma-con-un-volume) | nel porto di prova | Un fuoco con profondità, che muove insieme luce, ombre e braci. |
| <a id="grana-della-luce-tolta-fra-vicini"></a>[Grana della luce tolta fra vicini](tecniche/luce.md#grana-della-luce-tolta-fra-vicini) | nel porto di prova | Ripulisce le macchie dalla luce calcolata della stanza. |
| <a id="forma-semplice-per-lombra-della-stanza"></a>[Forma semplice per l'ombra della stanza](tecniche/luce.md#forma-semplice-per-lombra-della-stanza) | nel porto di prova | Un modello ridotto fa le ombre al posto della stanza vera. |
| <a id="sonda-per-la-luce-di-chi-entra"></a>[Sonda per la luce di chi entra](tecniche/luce.md#sonda-per-la-luce-di-chi-entra) | nel porto di prova | Dà a Wren la luce della stanza invece di quella di fuori. |
| <a id="ombra-morbida-di-wren-sulla-luce-cotta"></a>[Ombra morbida di Wren sulla luce cotta](tecniche/luce.md#ombra-morbida-di-wren-sulla-luce-cotta) | nel porto di prova | Fa toccare terra a Wren anche dove non arriva il sole. |
| <a id="wren-al-riparo-dal-cielo"></a>[Wren al riparo dal cielo](tecniche/luce.md#wren-al-riparo-dal-cielo) | nel porto di prova | Entrando in casa, Wren perde il colore del sole in circa un metro. |
| <a id="fiamma-che-si-adatta-allocchio"></a>[Fiamma che si adatta all'occhio](tecniche/luce.md#fiamma-che-si-adatta-allocchio) | nel porto di prova | Tiene la fiamma leggibile di giorno e di notte. |
| <a id="fuliggine-che-beve-la-luce"></a>[Fuliggine che beve la luce](tecniche/luce.md#fuliggine-che-beve-la-luce) | nel porto di prova | Toglie il riflesso alle superfici annerite dal fuoco. |
| <a id="trapianto-della-luce-cotta"></a>[Trapianto della luce cotta](tecniche/luce.md#trapianto-della-luce-cotta) | nel porto di prova | Dopo un ritocco piccolo riusa la luce già calcolata. |
| <a id="ombre-di-contatto"></a>[Ombre di contatto](tecniche/luce.md#ombre-di-contatto) | spenta | Aggiunge l'ombra sottile dove un oggetto tocca terra. |
| <a id="luce-del-cielo-che-sa-che-cosa-la-copre"></a>[Luce del cielo che sa che cosa la copre](tecniche/luce.md#luce-del-cielo-che-sa-che-cosa-la-copre) | spenta | Scurisce la luce del cielo sotto chiome, tetti e pareti. |
| <a id="occlusione-letta-dalla-profondità"></a>[Occlusione letta dalla profondità](tecniche/luce.md#occlusione-letta-dalla-profondità) | nel porto di prova | Tiene il buio sotto gronde, ai piedi dei muri e fra le piante, senza far disegnare due volte i materiali. |
| <a id="ombre-dorizzonte"></a>[Ombre d'orizzonte](tecniche/luce.md#ombre-dorizzonte) | spenta | Dà alle cose lontane l'ombra di colline e case senza ridisegnarle tutte. |
| <a id="luce-che-attraversa-i-materiali"></a>[Luce che attraversa i materiali](tecniche/luce.md#luce-che-attraversa-i-materiali) | spenta | Fa passare la luce attraverso foglie, erba e altri materiali sottili. |
| <a id="luce-di-cycles-nei-vertici-per-i-modelli-grigi"></a>[Luce di Cycles nei vertici per i modelli grigi](tecniche/luce.md#luce-di-cycles-nei-vertici-per-i-modelli-grigi) | strumento in uso | Calcola la luce una volta negli angoli delle superfici, per girare video di prova del porto grigio. |
| <a id="luce-morbida-cotta-nei-modelli"></a>[Luce morbida cotta nei modelli](tecniche/luce.md#luce-morbida-cotta-nei-modelli) | scartata | Cuoceva nei modelli un'ombra dolce negli incavi. |
| <a id="macchie-di-sole-sotto-le-chiome"></a>[Macchie di sole sotto le chiome](tecniche/luce.md#macchie-di-sole-sotto-le-chiome) | scartata | Disegnava a terra le macchie di sole che filtrano fra le foglie. |
| <a id="ombre-che-si-allargano-con-la-distanza"></a>[Ombre che si allargano con la distanza](tecniche/luce.md#ombre-che-si-allargano-con-la-distanza) | scartata | Sfumava le ombre quanto più erano lontane da ciò che le fa. |
| <a id="strati-di-luce-salvati-senza-schermo"></a>[Strati di luce salvati senza schermo](tecniche/luce.md#strati-di-luce-salvati-senza-schermo) | scartata | Salvava la luce delle stanze direttamente da Godot senza schermo. |
| <a id="sole-che-entra-in-una-stanza-cotta-solo-dalle-sue-aperture"></a>[Sole che entra in una stanza cotta solo dalle sue aperture](tecniche/luce.md#sole-che-entra-in-una-stanza-cotta-solo-dalle-sue-aperture) | nel porto di prova | Dentro una stanza il sole batte solo dove passa davvero da una porta o da una finestra. |
| <a id="candele-senza-lampade"></a>[Candele senza lampade](tecniche/luce.md#candele-senza-lampade) | nel porto di prova | Le candele accese illuminano la stanza senza aggiungere una sola luce in tempo reale. |
| <a id="riflessi-del-mare-sulle-volte"></a>[Riflessi del mare sulle volte](tecniche/luce.md#riflessi-del-mare-sulle-volte) | nel porto di prova | La luce del sole rimbalzata dal mare corre sui soffitti delle stanze aperte sull'acqua. |
| <a id="pulizia-della-luce-calcolata-nei-punti"></a>[Pulizia della luce calcolata nei punti](tecniche/luce.md#pulizia-della-luce-calcolata-nei-punti) | strumento in uso | Toglie puntini e macchie dalla luce calcolata in Blender, senza ricalcolarla. |
| <a id="ombre-del-sole-un-gradino-meno-morbide-di-giorno"></a>[Ombre del sole un gradino meno morbide di giorno](tecniche/luce.md#ombre-del-sole-un-gradino-meno-morbide-di-giorno) | nel porto di prova | Di giorno filtra le ombre del sole del porto con meno campioni. Con il sole basso era già così, di notte restano le più morbide. |
| <a id="ombra-dei-capelli-da-una-forma-liscia"></a>[Ombra dei capelli da una forma liscia](tecniche/luce.md#ombra-dei-capelli-da-una-forma-liscia) | in prova | Toglie il tremolio dell'ombra dei capelli sul viso di Wren nei primi piani. |

### Nebbia, fumo e raggi

Schede complete: [tecniche/nebbia.md](tecniche/nebbia.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="foschia-con-la-distanza"></a>[Foschia con la distanza](tecniche/nebbia.md#foschia-con-la-distanza) | in gioco | Schiarisce le cose lontane e lascia nitido ciò che è vicino. |
| <a id="banchi-di-nebbia-bassa"></a>[Banchi di nebbia bassa](tecniche/nebbia.md#banchi-di-nebbia-bassa) | in gioco | Mette veli di nebbia sull'acqua e sul fondo del bosco. |
| <a id="fumo-dei-camini"></a>[Fumo dei camini](tecniche/nebbia.md#fumo-dei-camini) | in gioco | Fa salire dai camini un fumo che si allarga, si arriccia e piega con il vento. |
| <a id="raggi-dipinti-che-seguono-il-sole"></a>[Raggi dipinti che seguono il sole](tecniche/nebbia.md#raggi-dipinti-che-seguono-il-sole) | in gioco | Coni di luce leggeri fra gli alberi, sempre puntati verso il sole. |
| <a id="fumo-filmato-da-una-simulazione"></a>[Fumo filmato da una simulazione](tecniche/nebbia.md#fumo-filmato-da-una-simulazione) | nel porto di prova | Il fumo di un fuoco che non si spegne: un velo sfilacciato che sale, si arrotola e si perde, invece di una fila di sbuffi. |
| <a id="fumo-illuminato-da-sei-lati"></a>[Fumo illuminato da sei lati](tecniche/nebbia.md#fumo-illuminato-da-sei-lati) | spenta | Il fumo prende luce dal lato giusto, grazie a sei illuminazioni calcolate prima. |
| <a id="aria-con-volume"></a>[Aria con volume](tecniche/nebbia.md#aria-con-volume) | spenta | Riempie l'aria di foschia vera, con raggi di sole che si fermano contro le cose. |

### Superfici, suolo e sabbia

Schede complete: [tecniche/superfici.md](tecniche/superfici.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="grotta-nella-roccia-scolpita-dentro-una-terra-allaperto"></a>[Grotta nella roccia scolpita, dentro una terra all'aperto](tecniche/superfici.md#grotta-nella-roccia-scolpita-dentro-una-terra-allaperto) | in gioco | Una grotta con la volta, scolpita nella roccia, in cui si entra a piedi dalla terra all'aperto. |
| <a id="scogli-e-pietrame-da-scansioni-portati-al-colore-del-porto"></a>[Scogli e pietrame da scansioni portati al colore del porto](tecniche/superfici.md#scogli-e-pietrame-da-scansioni-portati-al-colore-del-porto) | nel porto di prova | Porta scansioni di scogli veri al colore del porto e li riveste con la stessa marea degli scogli. |
| <a id="rupe-a-strati-in-un-pezzo-solo"></a>[Rupe a strati in un pezzo solo](tecniche/superfici.md#rupe-a-strati-in-un-pezzo-solo) | nel porto di prova | Trasforma i blocchi grigi di una rupe in una parete unica, con strati inclinati, fratture e cenge che continuano da un capo all'altro. |
| <a id="rive-e-rupi-posate-sul-modello-grigio"></a>[Rive e rupi posate sul modello grigio](tecniche/superfici.md#rive-e-rupi-posate-sul-modello-grigio) | nel porto di prova | Riveste rupi, spiaggia e promontorio del porto grigio senza spostare le misure collaudate a piedi. |
| <a id="raccordi-fra-i-fogli-del-terreno"></a>[Raccordi fra i fogli del terreno](tecniche/superfici.md#raccordi-fra-i-fogli-del-terreno) | nel porto di prova | Chiude le fessure fra prati, muri e rupi da cui si vedeva il mare. |
| <a id="suoli-cuciti-dalle-tavole-approvate"></a>[Suoli cuciti dalle tavole approvate](tecniche/superfici.md#suoli-cuciti-dalle-tavole-approvate) | in gioco | Ricava i terreni che si ripetono dalle tavole approvate, senza giunte visibili. |
| <a id="sabbia-della-spiaggia-a-cinque-stati-con-orme"></a>[Sabbia della spiaggia a cinque stati, con orme](tecniche/superfici.md#sabbia-della-spiaggia-a-cinque-stati-con-orme) | in gioco | Sabbia asciutta, compatta, increspata, con conchiglie e smossa, con le orme di uno stivale che l'onda cancella. |
| <a id="orme-scavate-nella-sabbia-che-franano-e-si-bagnano"></a>[Orme scavate nella sabbia, che franano e si bagnano](tecniche/superfici.md#orme-scavate-nella-sabbia-che-franano-e-si-bagnano) | in gioco | Gli stivali di Wren scavano la sabbia asciutta: la buca ha fondo, pareti in ombra e bordo rialzato, e quando il piede si alza le pareti franano. Nella sabbia bagnata l'orma è bassa e netta, con la suola leggibile, finché un'onda la cancella. |
| <a id="sabbia-senza-i-conti-che-non-si-vedono"></a>[Sabbia senza i conti che non si vedono](tecniche/superfici.md#sabbia-senza-i-conti-che-non-si-vedono) | in gioco | La sabbia salta i sorteggi che non arrivano nell'immagine e cerca le orme solo nel riquadro dove ce ne sono. |
| <a id="libreria-di-materiali-3d"></a>[Libreria di materiali 3D](tecniche/superfici.md#libreria-di-materiali-3d) | in gioco | Una raccolta di pietre, legni e suoli con rilievo, uguale per tutte le terre. |
| <a id="superfici-proprie-di-stillmere"></a>[Superfici proprie di Stillmere](tecniche/superfici.md#superfici-proprie-di-stillmere) | in gioco | Dà a Stillmere le sue superfici, diverse da quelle delle altre terre. |
| <a id="atlante-con-volume-e-rocce-della-libreria"></a>[Atlante con volume e rocce della libreria](tecniche/superfici.md#atlante-con-volume-e-rocce-della-libreria) | in gioco | Fa sporgere pietre, tavole e tegole delle case e dà grana vera alle rocce, senza toccare i modelli. |
| <a id="colle-di-zolla"></a>[Colle di zolla](tecniche/superfici.md#colle-di-zolla) | in gioco | Tiene erboso un colle ripido: la roccia esce solo dove è a picco. |
| <a id="buca-asciutta-nel-terreno-a-un-metro"></a>[Buca asciutta nel terreno a un metro](tecniche/superfici.md#buca-asciutta-nel-terreno-a-un-metro) | in gioco | Scava una fossa stretta in un terreno che ha una sola altezza per metro. |
| <a id="orme-disegnate-lungo-i-giri-dei-paesani"></a>[Orme disegnate lungo i giri dei paesani](tecniche/superfici.md#orme-disegnate-lungo-i-giri-dei-paesani) | in gioco | Disegna sulla neve le piste lasciate dai giri quotidiani dei paesani. |
| <a id="base-del-masso-che-prende-la-terra"></a>[Base del masso che prende la terra](tecniche/superfici.md#base-del-masso-che-prende-la-terra) | in gioco | La base del masso si sporca di terra e prende un'ombra dove tocca il suolo. |
| <a id="intonaco-scrostato-con-spessore"></a>[Intonaco scrostato con spessore](tecniche/superfici.md#intonaco-scrostato-con-spessore) | nel porto di prova | Dà profondità vera ai bordi dell'intonaco caduto. |
| <a id="pochi-danni-nel-porto-scelti-a-mano"></a>[Pochi danni nel porto, scelti a mano](tecniche/superfici.md#pochi-danni-nel-porto-scelti-a-mano) | in prova | Rompe il muro solo dove c'è un motivo: la facciata della Casa 1 sulla terrazza (crepa che sale dal crollo per le fughe, due pietre cadute ai piedi) quattro spigoli sulla banchina (stipite della porta del porto, due del pilastro di mezzo della rimessa, quello verso il mare) e due più in alto (la testa del muro all'arrivo della scala, l'angolo della Casa 3), con la sagoma che cambia e i blocchi ai piedi. |
| <a id="scansioni-libere-rielaborate-per-il-porto"></a>[Scansioni libere rielaborate per il porto](tecniche/superfici.md#scansioni-libere-rielaborate-per-il-porto) | nel porto di prova | Parte da fotografie misurate di intonaco, ardesia e pietra e le avvicina alle tavole. |
| <a id="molti-materiali-da-poche-immagini-invecchiati-dal-posto"></a>[Molti materiali da poche immagini, invecchiati dal posto](tecniche/superfici.md#molti-materiali-da-poche-immagini-invecchiati-dal-posto) | in prova | dà al porto 29 superfici diverse e mai uguali fra loro con 16 coppie di immagini. |
| <a id="mappe-del-porto-a-2k-dove-il-4k-non-aggiunge-niente"></a>[Mappe del porto a 2K dove il 4K non aggiunge niente](tecniche/superfici.md#mappe-del-porto-a-2k-dove-il-4k-non-aggiunge-niente) | solo studiata | libera memoria video dai materiali di oggi senza togliere dettaglio. |
| <a id="lastre-del-selciato-e-assi-del-pontile-da-scansioni-a-confronto-con-le-foto"></a>[Lastre del selciato e assi del pontile da scansioni, a confronto con le foto](tecniche/superfici.md#lastre-del-selciato-e-assi-del-pontile-da-scansioni-a-confronto-con-le-foto) | nel porto di prova | Dà al selciato del porto e al pontile una superficie propria, diversa da quella dei muri e delle travi. |
| <a id="ardesia-dei-tetti-dallo-spacco-di-una-scansione"></a>[Ardesia dei tetti dallo spacco di una scansione](tecniche/superfici.md#ardesia-dei-tetti-dallo-spacco-di-una-scansione) | nel porto di prova | Dà ai tetti del porto lastre grigio azzurre lisce come nella tavola 6, al posto di una superficie granulosa e gialla. |
| <a id="corda-di-canapa-da-scansione"></a>[Corda di canapa da scansione](tecniche/superfici.md#corda-di-canapa-da-scansione) | nel porto di prova | Dà alle cime del porto trefoli, solchi e fibre presi da una corda vera. |
| <a id="trama-vista-due-volte"></a>[Trama vista due volte](tecniche/superfici.md#trama-vista-due-volte) | nel porto di prova | Ripete la trama più in piccolo, così la superficie resta nitida da vicino. |
| <a id="sabbie-della-spiaggia-e-orme"></a>[Sabbie della spiaggia e orme](tecniche/superfici.md#sabbie-della-spiaggia-e-orme) | in prova | Cinque sabbie che si ripetono (asciutta, compatta, increspata, con conchiglie, smossa) e le orme di Wren sull'asciutto e sul bagnato. |
| <a id="superfici-realistiche-degli-interni-un-nodo-shader-dentro-material-maker"></a>[Superfici realistiche degli interni: un nodo shader dentro Material Maker](tecniche/superfici.md#superfici-realistiche-degli-interni-un-nodo-shader-dentro-material-maker) | in prova | Crea legno, pietra e intonaco realistici per gli interni, con l'usura regolabile. |
| <a id="superfici-degli-interni-dalle-scansioni-cc0"></a>[Superfici degli interni dalle scansioni CC0](tecniche/superfici.md#superfici-degli-interni-dalle-scansioni-cc0) | in prova | Parte da fotografie misurate di materiali veri per le superfici degli interni. |
| <a id="terra-che-sfuma-sui-confini-e-cuori-dei-muretti"></a>[Terra che sfuma sui confini e cuori dei muretti](tecniche/superfici.md#terra-che-sfuma-sui-confini-e-cuori-dei-muretti) | in prova | toglie i tagli netti fra un terreno e l'altro e chiude le fessure dei muretti, su tutta la mappa. |
| <a id="geometria-che-si-infittisce-da-vicino"></a>[Geometria che si infittisce da vicino](tecniche/superfici.md#geometria-che-si-infittisce-da-vicino) | in prova | Aggiunge forma vera a suolo e scaglie solo quando si è vicini. |
| <a id="contatto-col-suolo-per-le-rocce"></a>[Contatto col suolo per le rocce](tecniche/superfici.md#contatto-col-suolo-per-le-rocce) | in prova | Fa passare gradualmente la base della roccia nel terreno. |
| <a id="impronte-su-neve-e-fango"></a>[Impronte su neve e fango](tecniche/superfici.md#impronte-su-neve-e-fango) | spenta | Lascia le impronte dei passi su neve e fango. |
| <a id="rilievo-vero-delle-superfici"></a>[Rilievo vero delle superfici](tecniche/superfici.md#rilievo-vero-delle-superfici) | spenta | Fa sporgere davvero sassi e selciato, anche nel profilo e sotto i piedi. |
| <a id="pennellate-ancorate-in-lontananza"></a>[Pennellate ancorate in lontananza](tecniche/superfici.md#pennellate-ancorate-in-lontananza) | scartata | Aggiungeva pennellate sopra l'immagine per rompere le masse lontane. |
| <a id="sfaccettature-nella-normale"></a>[Sfaccettature nella normale](tecniche/superfici.md#sfaccettature-nella-normale) | scartata | Spezzava la luce sulle superfici come colpi di pennello. |
| <a id="filtro-kuwahara-sulle-texture"></a>[Filtro Kuwahara sulle texture](tecniche/superfici.md#filtro-kuwahara-sulle-texture) | scartata | Semplificava le immagini dei materiali come un dipinto. |
| <a id="filo-chiaro-dipinto-sugli-spigoli"></a>[Filo chiaro dipinto sugli spigoli](tecniche/superfici.md#filo-chiaro-dipinto-sugli-spigoli) | scartata | Schiariva gli spigoli per farli leggere meglio. |

### Piante

Schede complete: [tecniche/piante.md](tecniche/piante.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="radure-morbide-nella-semina"></a>[Radure morbide nella semina](tecniche/piante.md#radure-morbide-nella-semina) | in gioco | Apre una radura attorno a un luogo senza cancellare gli alberi vicini. |
| <a id="piante-del-porto-muri-rupe-e-pini"></a>[Piante del porto: muri, rupe e pini](tecniche/piante.md#piante-del-porto-muri-rupe-e-pini) | nel porto di prova | Fa crescere dalle fughe del muro armeria, finocchio marino, felce e muschio, e in cima alle rupi festuca, ginestrone, erica e pini quasi dritti. |
| <a id="fiori-della-scogliera-seminati-per-suolo-vento-e-umidità"></a>[Fiori della scogliera seminati per suolo, vento e umidità](tecniche/piante.md#fiori-della-scogliera-seminati-per-suolo-vento-e-umidità) | in gioco | Porta armeria, finocchio marino, felce e muschio in tutto il porto, ciascuno dove nascerebbe davvero, al posto di una parte dei ciuffi d'erba ripetuti. |
| <a id="cinque-fiori-di-costa-in-tre-livelli-sullo-stesso-foglio"></a>[Cinque fiori di costa in tre livelli sullo stesso foglio](tecniche/piante.md#cinque-fiori-di-costa-in-tre-livelli-sullo-stesso-foglio) | in gioco | Aggiunge silene marina, vulneraria, camomilla di mare, jasione e ombelico di Venere senza texture né materiali nuovi. |
| <a id="fiori-composti-dallalto-zona-per-zona"></a>[Fiori composti dall'alto, zona per zona](tecniche/piante.md#fiori-composti-dallalto-zona-per-zona) | in gioco | Distribuisce i fiori del porto secondo un disegno visto dall'alto: un colore per zona, masse fitte, vuoti voluti. |
| <a id="piante-sempre-a-terra-nel-porto"></a>[Piante sempre a terra nel porto](tecniche/piante.md#piante-sempre-a-terra-nel-porto) | in gioco | Trova nel gioco ogni pianta staccata da terra o a sbalzo e la riporta sul terreno, spostandola il meno possibile. |
| <a id="mucchio-dalghe-degli-orti"></a>[Mucchio d'alghe degli orti](tecniche/piante.md#mucchio-dalghe-degli-orti) | nel porto di prova | Un cumulo di alghe di spiaggia che si riconosce come concime: nastri di laminaria, ciuffi di fuco, lattuga di mare, una forca piantata dentro. |
| <a id="alberi-pieni-del-porto-chiome-a-palchi-senza-trasparenza"></a>[Alberi pieni del porto: chiome a palchi senza trasparenza](tecniche/piante.md#alberi-pieni-del-porto-chiome-a-palchi-senza-trasparenza) | in gioco | Dà al porto alberi dalla chioma piena (corbezzolo, leccio, Hawserwood) che sfarfallano meno dei pini. |
| <a id="aggiungere-un-luogo-senza-spostare-il-bosco"></a>[Aggiungere un luogo senza spostare il bosco](tecniche/piante.md#aggiungere-un-luogo-senza-spostare-il-bosco) | in gioco | Aggiunge un sentiero o un oggetto senza rimescolare il bosco già approvato. |
| <a id="erba-meno-lavoro-per-ciò-che-non-si-vede"></a>[Erba: meno lavoro per ciò che non si vede](tecniche/piante.md#erba-meno-lavoro-per-ciò-che-non-si-vede) | in gioco | Non disegna i ciuffi d'erba che nessuno può vedere. |
| <a id="cortecce-con-rilievo-inciso-nel-tronco"></a>[Cortecce con rilievo inciso nel tronco](tecniche/piante.md#cortecce-con-rilievo-inciso-nel-tronco) | in gioco | Incide le scanalature della corteccia nella forma del tronco, non solo nel disegno. |
| <a id="chiome-a-rametti-dal-bordo-ritagliato"></a>[Chiome a rametti dal bordo ritagliato](tecniche/piante.md#chiome-a-rametti-dal-bordo-ritagliato) | in gioco | Riempie le chiome con rametti veri, senza buchi né cupole di carta. |
| <a id="toni-di-luce-ombra-e-singola-foglia-nelle-chiome"></a>[Toni di luce, ombra e singola foglia nelle chiome](tecniche/piante.md#toni-di-luce-ombra-e-singola-foglia-nelle-chiome) | in gioco | Dà a ogni foglia un tono un po' diverso, fra luce e ombra. |
| <a id="piante-nelle-fughe-del-muro"></a>[Piante nelle fughe del muro](tecniche/piante.md#piante-nelle-fughe-del-muro) | nel porto di prova | Fa nascere armeria, finocchio marino, felci e muschio dalle fughe vere del muro. |
| <a id="prato-più-fermo-e-micro-ombre-a-terra"></a>[Prato più fermo e micro-ombre a terra](tecniche/piante.md#prato-più-fermo-e-micro-ombre-a-terra) | in prova | Riduce il tremolio del prato e aggiunge piccole ombre fra i fili. |
| <a id="terreno-che-sente-chi-passa"></a>[Terreno che sente chi passa](tecniche/piante.md#terreno-che-sente-chi-passa) | spenta | L'erba si piega dove passa Wren o una creatura e poi si rialza. |
| <a id="foglie-disegnate-come-solide"></a>[Foglie disegnate come solide](tecniche/piante.md#foglie-disegnate-come-solide) | spenta | Disegna le foglie come oggetti pieni, per non colorare più volte lo stesso punto. |
| <a id="ciuffi-e-conche-nel-prato"></a>[Ciuffi e conche nel prato](tecniche/piante.md#ciuffi-e-conche-nel-prato) | spenta | Fa crescere il prato a ciuffi e conche, con luci e ombre fra i ciuffi. |
| <a id="chiome-come-volumi"></a>[Chiome come volumi](tecniche/piante.md#chiome-come-volumi) | spenta | Tratta la chioma come una massa piena, più scura all'interno. |
| <a id="masse-di-piante-nel-modello-grigio"></a>[Masse di piante nel modello grigio](tecniche/piante.md#masse-di-piante-nel-modello-grigio) | strumento in uso | Decide posti e quantità delle piante con forme semplici, prima di modellarle. |
| <a id="corteccia-da-immagine-generata-o-da-scansione-pura"></a>[Corteccia da immagine generata o da scansione pura](tecniche/piante.md#corteccia-da-immagine-generata-o-da-scansione-pura) | scartata | Usava come corteccia una sola immagine, senza altezza vera. |
| <a id="pini-sfumati-senza-colorare-il-nascosto"></a>[Pini sfumati senza colorare il nascosto](tecniche/piante.md#pini-sfumati-senza-colorare-il-nascosto) | nel porto di prova | Tiene i bordi sfumati delle chiome dei pini senza colorare le foglie coperte da altre foglie. |
| <a id="pini-a-bordo-netto-con-fsr-2"></a>[Pini a bordo netto con FSR 2](tecniche/piante.md#pini-a-bordo-netto-con-fsr-2) | nel porto di prova | Quando FSR 2 ricostruisce l'immagine, gli aghi dei pini si ritagliano netti come le altre foglie ed escono dai trasparenti. |
| <a id="foglie-ritagliate-sulla-forma"></a>[Foglie ritagliate sulla forma](tecniche/piante.md#foglie-ritagliate-sulla-forma) | nel porto di prova | Le carte che portano le foglie delle piante basse seguono la forma della foglia, così la scheda disegna meno punti trasparenti. |

### Wren: pelle, capelli, occhi e abiti

Schede complete: [tecniche/wren.md](tecniche/wren.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="pelle-occhi-e-capelli-di-wren-di-oggi"></a>[Pelle, occhi e capelli di Wren di oggi](tecniche/wren.md#pelle-occhi-e-capelli-di-wren-di-oggi) | in gioco | Dà a Wren pelle morbida, labbro umido, occhi che seguono lo sguardo e capelli con una fascia di luce. |
| <a id="dettaglio-ripetibile-per-i-vestiti-dei-personaggi"></a>[Dettaglio ripetibile per i vestiti dei personaggi](tecniche/wren.md#dettaglio-ripetibile-per-i-vestiti-dei-personaggi) | in prova | Aggiunge trama di lino, lana e cuoio ai vestiti visti da vicino. |
| <a id="testa-da-viste-ravvicinate"></a>[Testa da viste ravvicinate](tecniche/wren.md#testa-da-viste-ravvicinate) | in prova | Costruisce la testa partendo da viste ravvicinate della tavola, molto più precise. |
| <a id="atlante-delle-ciocche-da-curve"></a>[Atlante delle ciocche da curve](tecniche/wren.md#atlante-delle-ciocche-da-curve) | in prova | Disegna le ciocche di capelli in Blender e le raccoglie in una sola immagine. |
| <a id="unione-elastica-di-due-teste-generate"></a>[Unione elastica di due teste generate](tecniche/wren.md#unione-elastica-di-due-teste-generate) | in prova | Unisce la forma di una testa generata con la pelle di un'altra. |
| <a id="topologia-makehuman-adattata-al-volto"></a>[Topologia MakeHuman adattata al volto](tecniche/wren.md#topologia-makehuman-adattata-al-volto) | in prova | Dà al volto una maglia ordinata, con anelli attorno a occhi e bocca, che si può animare. |
| <a id="capelli-guidati-dalla-tavola"></a>[Capelli guidati dalla tavola](tecniche/wren.md#capelli-guidati-dalla-tavola) | in prova | Legge dalla tavola verso e volume dei capelli e ci posa le ciocche. |
| <a id="colletto-e-lacci-costruiti-sul-collo"></a>[Colletto e lacci costruiti sul collo](tecniche/wren.md#colletto-e-lacci-costruiti-sul-collo) | in prova | Costruisce colletto e lacci veri attorno al collo. |
| <a id="colore-della-pelle-dalla-tavola"></a>[Colore della pelle dalla tavola](tecniche/wren.md#colore-della-pelle-dalla-tavola) | in prova | Porta la pelle del modello al colore della tavola. |
| <a id="cavità-ricolorate-dalla-forma"></a>[Cavità ricolorate dalla forma](tecniche/wren.md#cavità-ricolorate-dalla-forma) | in prova | Ripulisce narici e orecchie e le scurisce solo dove la forma è davvero cava. |
| <a id="pelle-viva-sopra-la-base"></a>[Pelle viva sopra la base](tecniche/wren.md#pelle-viva-sopra-la-base) | in prova | Aggiunge lentiggini, rossore e pori in punti precisi del viso. |
| <a id="rilievo-dellorecchio-accentuato"></a>[Rilievo dell'orecchio accentuato](tecniche/wren.md#rilievo-dellorecchio-accentuato) | in prova | Rende leggibili le pieghe dell'orecchio. |
| <a id="riga-e-rosa-dei-capelli-guidate"></a>[Riga e rosa dei capelli guidate](tecniche/wren.md#riga-e-rosa-dei-capelli-guidate) | in prova | Sistema la riga e il punto da cui partono i capelli, con onde naturali. |
| <a id="tavole-riportate-sul-modello"></a>[Tavole riportate sul modello](tecniche/wren.md#tavole-riportate-sul-modello) | in prova | Riporta le viste approvate sul corpo, come pelle e stoffa del modello. |
| <a id="abiti-separati-da-un-pezzo-solo"></a>[Abiti separati da un pezzo solo](tecniche/wren.md#abiti-separati-da-un-pezzo-solo) | in prova | Divide il modello generato in giacca, farsetto, braghe, stivali e bracciale. |
| <a id="espressioni-dal-volto-makehuman"></a>[Espressioni dal volto MakeHuman](tecniche/wren.md#espressioni-dal-volto-makehuman) | in prova | Dà al volto 52 espressioni, denti e lingua. |
| <a id="peli-più-sottili-di-un-pixel"></a>[Peli più sottili di un pixel](tecniche/wren.md#peli-più-sottili-di-un-pixel) | in prova | Tiene leggibili ciglia e sopracciglia più sottili di un punto dello schermo. |
| <a id="strisce-dei-capelli-ritagliate-sul-dipinto"></a>[Strisce dei capelli ritagliate sul dipinto](tecniche/wren.md#strisce-dei-capelli-ritagliate-sul-dipinto) | in prova | Ritaglia le ciocche sul disegno, così la scheda video non calcola il vuoto. |
| <a id="versioni-per-la-distanza-con-le-espressioni"></a>[Versioni per la distanza con le espressioni](tecniche/wren.md#versioni-per-la-distanza-con-le-espressioni) | in prova | Tre versioni di Wren per la distanza, che conservano le espressioni. |
| <a id="solo-le-espressioni-del-viso-che-si-usano"></a>[Solo le espressioni del viso che si usano](tecniche/wren.md#solo-le-espressioni-del-viso-che-si-usano) | nel porto di prova | All'importazione di Wren tiene le espressioni del viso che il gioco muove e lascia fuori dalla memoria le altre. |
| <a id="immagini-di-spada-e-fodero-a-metà-lato"></a>[Immagini di spada e fodero a metà lato](tecniche/wren.md#immagini-di-spada-e-fodero-a-metà-lato) | nel porto di prova | Le sei immagini di spada e fodero entrano nel gioco a 2048 invece che a 4096. |
| <a id="capelli-mossi-da-quattro-ossa"></a>[Capelli mossi da quattro ossa](tecniche/wren.md#capelli-mossi-da-quattro-ossa) | in prova | Muove i capelli con quattro ossa, lasciando ferme le radici. |
| <a id="human-shaders-sul-volto-di-wren"></a>[Human Shaders sul volto di Wren](tecniche/wren.md#human-shaders-sul-volto-di-wren) | in prova | Materiali realistici per pelle, occhi e velo umido, presi da un progetto libero e adattati. |
| <a id="confronto-con-ottica-lunga"></a>[Confronto con ottica lunga](tecniche/wren.md#confronto-con-ottica-lunga) | strumento in uso | Confronta volto e tavola con un'ottica che non deforma i lineamenti. |
| <a id="wren-definitiva-in-godot-come-in-blender"></a>[Wren definitiva in Godot come in Blender](tecniche/wren.md#wren-definitiva-in-godot-come-in-blender) | in prova | Porta in Godot il volto, le mani e i vestiti approvati, quasi indistinguibili dal render di Blender. |
| <a id="fascia-dombra-per-il-volto"></a>[Fascia d'ombra per il volto](tecniche/wren.md#fascia-dombra-per-il-volto) | in prova | Fa tornare sul viso le ombre di capelli, naso e mento senza perdere quelle dello sfondo. |
| <a id="ombra-leggera-per-le-lanterne"></a>[Ombra leggera per le lanterne](tecniche/wren.md#ombra-leggera-per-le-lanterne) | in prova | Una copia di Wren di 27 mila triangoli che proietta soltanto l'ombra delle lanterne, al posto dei 302 mila del corpo intero. |
| <a id="vita-chiusa-sotto-farsetto-e-giacca"></a>[Vita chiusa sotto farsetto e giacca](tecniche/wren.md#vita-chiusa-sotto-farsetto-e-giacca) | in prova | Toglie i buchi neri che si aprivano in vita quando Wren si piega o alza una gamba. |
| <a id="ginocchio-e-risvolto-dello-stivale"></a>[Ginocchio e risvolto dello stivale](tecniche/wren.md#ginocchio-e-risvolto-dello-stivale) | in prova | Tiene pulito il ginocchio di Wren quando la gamba si chiude molto. |
| <a id="orlo-e-cintura-del-farsetto"></a>[Orlo e cintura del farsetto](tecniche/wren.md#orlo-e-cintura-del-farsetto) | in prova | Tiene pulito l'orlo del farsetto quando le cosce si alzano, e chiusa la vita dietro quando la schiena si curva. |
| <a id="avambraccio-dentro-la-manica"></a>[Avambraccio dentro la manica](tecniche/wren.md#avambraccio-dentro-la-manica) | in prova | Toglie la macchia scura che si apriva nella piega del gomito a braccio piegato. |
| <a id="collo-cucito-alla-testa"></a>[Collo cucito alla testa](tecniche/wren.md#collo-cucito-alla-testa) | in prova | Toglie dal collo di Wren le striature simili a cicatrici, le macchie e la riga orizzontale. |
| <a id="maglia-ordinata-stesa-su-un-corpo-generato"></a>[Maglia ordinata stesa su un corpo generato](tecniche/wren.md#maglia-ordinata-stesa-su-un-corpo-generato) | in prova | Dà al corpo generato da Tripo una maglia regolare, che si piega bene, e lo riporta alle misure delle viste approvate. |
| <a id="pieghe-del-corpo-da-carne-simulata"></a>[Pieghe del corpo da carne simulata](tecniche/wren.md#pieghe-del-corpo-da-carne-simulata) | in prova | Fa piegare gomiti, polsi, spalle, ginocchia e anche senza che si schiaccino o si assottiglino. |
| <a id="testa-e-mani-cucite-al-corpo"></a>[Testa e mani cucite al corpo](tecniche/wren.md#testa-e-mani-cucite-al-corpo) | in prova | Unisce la testa e le mani già approvate al corpo nuovo in una sola pelle, senza riga al collo e ai polsi. |
| <a id="stivali-cintura-e-bracciale"></a>[Stivali, cintura e bracciale](tecniche/wren.md#stivali-cintura-e-bracciale) | in prova | Mette addosso al corpo nuovo stivali con risvolto, cintura con fibbia, borsa e pendenti, e bracciale allacciato, costruiti come oggetti veri. |
| <a id="mosse-portate-su-uno-scheletro-di-misure-diverse"></a>[Mosse portate su uno scheletro di misure diverse](tecniche/wren.md#mosse-portate-su-uno-scheletro-di-misure-diverse) | in gioco | fa fare al Wren vestito tutte le mosse già approvate, senza rianimarle. |
| <a id="materiali-di-un-capo-portati-su-un-capo-nuovo"></a>[Materiali di un capo portati su un capo nuovo](tecniche/wren.md#materiali-di-un-capo-portati-su-un-capo-nuovo) | in gioco | dà a giacca, calzoni e stivali nuovi il cuoio e la lana del Wren di prima, con pieghe, cuciture e usura al loro posto. |
| <a id="camicia-e-farsetto-in-vista-suola-e-fibbia"></a>[Camicia e farsetto in vista, suola e fibbia](tecniche/wren.md#camicia-e-farsetto-in-vista-suola-e-fibbia) | in gioco | toglie la giacca e mostra camicia e farsetto interi senza buchi al giro manica; dà a stivali e cintura una suola cucita e una fibbia forgiata. |
| <a id="farsetto-accorciato-senza-risimularlo"></a>[Farsetto accorciato senza risimularlo](tecniche/wren.md#farsetto-accorciato-senza-risimularlo) | in prova | alza l'orlo di un capo già approvato senza cambiarne forma, pieghe e trapunta. |
| <a id="giacca-di-cuoio-sopra-il-farsetto"></a>[Giacca di cuoio sopra il farsetto](tecniche/wren.md#giacca-di-cuoio-sopra-il-farsetto) | in prova | veste il corpo nuovo con la giacca di cuoio aperta, maniche arrotolate e fodera di lino, che segue il busto anche a braccia aperte. |
| <a id="camicia-e-calzoni-da-stoffa-simulata"></a>[Camicia e calzoni da stoffa simulata](tecniche/wren.md#camicia-e-calzoni-da-stoffa-simulata) | in prova | Veste il corpo nuovo con camicia, calzoni e farsetto separati che cadono con pieghe proprie e seguono ogni posa senza far uscire la pelle. |

### Animazioni e contatto dei piedi

Schede complete: [tecniche/animazioni.md](tecniche/animazioni.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="turni-dattacco-e-caratteri-di-gruppo"></a>[Turni d'attacco e caratteri di gruppo](tecniche/animazioni.md#turni-dattacco-e-caratteri-di-gruppo) | in gioco | Le creature in gruppo si danno il turno per attaccare, ognuna con il suo carattere. |
| <a id="coppia-di-attrezzi-con-due-metà-diverse"></a>[Coppia di attrezzi con due metà diverse](tecniche/animazioni.md#coppia-di-attrezzi-con-due-metà-diverse) | in gioco | Un attrezzo composto da due pezzi diversi, uno per mano. |
| <a id="appoggio-e-peso-delle-creature"></a>[Appoggio e peso delle creature](tecniche/animazioni.md#appoggio-e-peso-delle-creature) | in gioco | Le creature poggiano i piedi sul terreno vero e spostano il peso prima di una curva. |
| <a id="memoria-della-posa-animazione-viva"></a>[Memoria della posa (animazione viva)](tecniche/animazioni.md#memoria-della-posa-animazione-viva) | in gioco | Muscoli, pelle e pancia delle creature seguono il movimento con un piccolo ritardo. |
| <a id="passaggi-per-inerzia-dei-paesani"></a>[Passaggi per inerzia dei paesani](tecniche/animazioni.md#passaggi-per-inerzia-dei-paesani) | in gioco | I paesani passano da un gesto all'altro senza strappi. |
| <a id="transizioni-a-inerzia-e-piedi-a-terra-di-wren"></a>[Transizioni a inerzia e piedi a terra di Wren](tecniche/animazioni.md#transizioni-a-inerzia-e-piedi-a-terra-di-wren) | in gioco | Wren cambia passo senza scatti e il piede d'appoggio resta fermo a terra. |
| <a id="piedi-sui-gradini-veri"></a>[Piedi sui gradini veri](tecniche/animazioni.md#piedi-sui-gradini-veri) | nel porto di prova | Posa ogni scarpone sulla pedata giusta e piega la gamba senza scatti. |
| <a id="studio-di-animazione-da-video"></a>[Studio di animazione da video](tecniche/animazioni.md#studio-di-animazione-da-video) | in prova | Ricava una prima animazione da un video. |
| <a id="ossa-di-torsione-e-mezze-ossa-alle-giunture"></a>[Ossa di torsione e mezze ossa alle giunture](tecniche/animazioni.md#ossa-di-torsione-e-mezze-ossa-alle-giunture) | in prova | Aggiunge ossa di aiuto perché polsi, gomiti e ginocchia non si strizzino piegandosi. |
| <a id="impugnatura-per-contatto"></a>[Impugnatura per contatto](tecniche/animazioni.md#impugnatura-per-contatto) | in prova | Chiude le dita di Wren sul manico finché lo toccano, senza entrarci. |
| <a id="pesi-da-un-corpo-pieno"></a>[Pesi da un corpo pieno](tecniche/animazioni.md#pesi-da-un-corpo-pieno) | in prova | Decide quale osso muove ogni punto degli abiti, anche dove sono vuoti o sovrapposti. |
| <a id="camminata-dal-movimento-catturato"></a>[Camminata dal movimento catturato](tecniche/animazioni.md#camminata-dal-movimento-catturato) | in prova | Una camminata ricavata da un movimento umano catturato, con i piedi fermi a terra. |
| <a id="mani-naturali-nel-passo"></a>[Mani naturali nel passo](tecniche/animazioni.md#mani-naturali-nel-passo) | in prova | Orienta palmi e dita in modo naturale mentre Wren cammina. |
| <a id="pose-chiave-costruite-da-zero"></a>[Pose chiave costruite da zero](tecniche/animazioni.md#pose-chiave-costruite-da-zero) | in prova | Costruisce le pose di un colpo a mano, senza movimento catturato, per approvarle ferme prima di animarle. |
| <a id="salti-da-pose-chiave-agganciati-a-unaltra-mossa"></a>[Salti da pose chiave agganciati a un'altra mossa](tecniche/animazioni.md#salti-da-pose-chiave-agganciati-a-unaltra-mossa) | in prova | Costruisce salto lungo in corsa e discesa dall'alto, che partono e finiscono dentro corsa o posa ferma senza scatti. |
| <a id="scavalco-dei-muretti"></a>[Scavalco dei muretti](tecniche/animazioni.md#scavalco-dei-muretti) | in prova | Porta Wren sopra un muretto in corsa: mano sinistra e piede destro sulla pietra, la gamba sinistra passa in mezzo. |
| <a id="arrampicata-su-parete"></a>[Arrampicata su parete](tecniche/animazioni.md#arrampicata-su-parete) | in prova | Fa salire Wren su una parete con gli appigli: mano destra, mano sinistra, piede sinistro, piede destro. |
| <a id="appiglio-e-risalita-sul-bordo"></a>[Appiglio e risalita sul bordo](tecniche/animazioni.md#appiglio-e-risalita-sul-bordo) | in prova | Porta Wren da appeso al bordo a in piedi sopra, già in cammino. |
| <a id="mosse-nuove-nel-gioco-di-oggi"></a>[Mosse nuove nel gioco di oggi](tecniche/animazioni.md#mosse-nuove-nel-gioco-di-oggi) | in prova | Porta scavalco, arrampicata e risalita sul bordo nel gioco, prima che ci sia il nuovo Wren. |
| <a id="presa-della-spada-nel-gioco"></a>[Presa della spada nel gioco](tecniche/animazioni.md#presa-della-spada-nel-gioco) | in gioco | tiene le mani di Wren chiuse sull'impugnatura come mani vere, a una mano e a due, con i polsi entro gli angoli di una persona. |
| <a id="estrazione-e-rinfodero-della-spada"></a>[Estrazione e rinfodero della spada](tecniche/animazioni.md#estrazione-e-rinfodero-della-spada) | in prova | Wren tira fuori la spada dal fodero e ce la rimette, anche mentre cammina o corre. |
| <a id="borsa-e-linguette-appoggiate-alla-coscia"></a>[Borsa e linguette appoggiate alla coscia](tecniche/animazioni.md#borsa-e-linguette-appoggiate-alla-coscia) | in prova | Tiene la borsa e le linguette della cintura sopra i pantaloni quando la coscia si alza. |
| <a id="presa-di-oggetti-e-raccolta"></a>[Presa di oggetti e raccolta](tecniche/animazioni.md#presa-di-oggetti-e-raccolta) | in prova | Wren si accovaccia o allunga il braccio e prende davvero l'oggetto: a terra o a mezza altezza, con la spada in mano o nel fodero. |
| <a id="manovella-della-gru-sul-wren-realistico"></a>[Manovella della gru sul Wren realistico](tecniche/animazioni.md#manovella-della-gru-sul-wren-realistico) | in prova | Porta sul nuovo corpo il giro di manovella già approvato sul vecchio, con le mani ferme sulla barra. |
| <a id="posa-viva-da-fermo-e-gesti"></a>[Posa viva da fermo e gesti](tecniche/animazioni.md#posa-viva-da-fermo-e-gesti) | in prova | Tiene vivo Wren quando sta fermo, con respiro, peso che passa da una gamba all'altra e tre gesti. |
| <a id="salti-capriole-e-colpi-da-movimento-catturato"></a>[Salti, capriole e colpi da movimento catturato](tecniche/animazioni.md#salti-capriole-e-colpi-da-movimento-catturato) | in prova | Salti, capriole e colpi di spada ricavati da movimenti catturati. |
| <a id="salti-nuovi-atterraggi-passo-furtivo-e-corsa-laterale"></a>[Salti nuovi, atterraggi, passo furtivo e corsa laterale](tecniche/animazioni.md#salti-nuovi-atterraggi-passo-furtivo-e-corsa-laterale) | in prova | Darà a Wren due salti nuovi, atterraggi diversi per altezza, camminata accovacciata e corsa laterale. |
| <a id="passo-furtivo-da-video-generato"></a>[Passo furtivo da video generato](tecniche/animazioni.md#passo-furtivo-da-video-generato) | in gioco | Camminata bassa di Wren, di tre quarti, per non farsi notare e passare sotto i ripari; da un video dell'attore in tuta letto da GEM-X. |
| <a id="guardia-degli-scarponi"></a>[Guardia degli scarponi](tecniche/animazioni.md#guardia-degli-scarponi) | in prova | Evita che gli scarponi entrino negli scalini, guardando un attimo avanti. |
| <a id="controllo-delle-clip-con-keyframe-coach"></a>[Controllo delle clip con `keyframe-coach`](tecniche/animazioni.md#controllo-delle-clip-con-keyframe-coach) | strumento in uso | Controlla se in un'animazione i piedi entrano a terra o la ripetizione scatta. |
| <a id="mano-che-si-chiude-da-sola-prova-semplice"></a>[Mano che si chiude da sola, prova semplice](tecniche/animazioni.md#mano-che-si-chiude-da-sola-prova-semplice) | strumento in uso | Calcola quanto si piega ogni dito attorno a un manico. |

### Fisica: corda, stoffa, galleggiamento, collisioni

Schede complete: [tecniche/fisica.md](tecniche/fisica.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="motore-fisico-e-movimento-fluido"></a>[Motore fisico e movimento fluido](tecniche/fisica.md#motore-fisico-e-movimento-fluido) | in gioco | Calcola urti, cadute e appoggi con Jolt e rende fluido il movimento fra un calcolo e l'altro. |
| <a id="collisioni-divise-per-gruppi"></a>[Collisioni divise per gruppi](tecniche/fisica.md#collisioni-divise-per-gruppi) | in gioco | Separa mondo, Wren, creature, colpi, oggetti da usare e telecamera, così ognuno urta solo ciò che gli serve. |
| <a id="mantelli-con-ossa-a-molla"></a>[Mantelli con ossa a molla](tecniche/fisica.md#mantelli-con-ossa-a-molla) | in gioco | Fa oscillare mantelli e code delle giacche senza farli entrare in braccia e gambe. |
| <a id="stoffa-simulata-una-volta-sola"></a>[Stoffa simulata una volta sola](tecniche/fisica.md#stoffa-simulata-una-volta-sola) | in gioco | Le pieghe di panni e stendardi si calcolano una volta sola in Blender e nel gioco si ripetono, sfasate fra loro. |
| <a id="scale-lisce-per-il-corpo-e-gradini-veri-per-i-piedi"></a>[Scale lisce per il corpo e gradini veri per i piedi](tecniche/fisica.md#scale-lisce-per-il-corpo-e-gradini-veri-per-i-piedi) | nel porto di prova | Il corpo sale su un piano invisibile e i piedi si posano sui gradini. |
| <a id="luce-nelle-stoffe"></a>[Luce nelle stoffe](tecniche/fisica.md#luce-nelle-stoffe) | in prova | Fa passare la luce attraverso tende, vele e panni. |
| <a id="galleggiamento-degli-oggetti"></a>[Galleggiamento degli oggetti](tecniche/fisica.md#galleggiamento-degli-oggetti) | spenta | Fa galleggiare casse, barche e tronchi secondo il loro peso, seguendo le onde. |
| <a id="corda-a-punti"></a>[Corda a punti](tecniche/fisica.md#corda-a-punti) | solo studiata | Farebbe muovere una corda tesa fra due pali con il vento e con chi la tocca. |
| <a id="gru-a-ruota-mossa-da-una-manovella"></a>[Gru a ruota mossa da una manovella](tecniche/fisica.md#gru-a-ruota-mossa-da-una-manovella) | nel porto di prova | Wren, in piedi accanto alla ruota, gira la manovella a due mani e alza o cala il carico; spinge il timone e gira tutta la gru dalla riva alla banchina. |
| <a id="palo-di-paglia-che-si-piega-sotto-la-spada"></a>[Palo di paglia che si piega sotto la spada](tecniche/fisica.md#palo-di-paglia-che-si-piega-sotto-la-spada) | nel porto di prova | Bersaglio del cortile d'armi: cede nel verso del colpo, oscilla e torna dritto. |

### Fluidità e memoria

Schede complete: [tecniche/fluidita.md](tecniche/fluidita.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="dissolvenza-in-lontananza"></a>[Dissolvenza in lontananza](tecniche/fluidita.md#dissolvenza-in-lontananza) | in gioco | Le cose lontane appaiono e spariscono sfumando, invece di comparire a blocchi. |
| <a id="stesso-punto-di-misura-per-i-livelli-di-dettaglio"></a>[Stesso punto di misura per i livelli di dettaglio](tecniche/fluidita.md#stesso-punto-di-misura-per-i-livelli-di-dettaglio) | in gioco | Tutti i pezzi di una casa cambiano versione alla stessa distanza, così nessuno sparisce correndo. |
| <a id="cambio-in-dissolvenza-fra-modello-vicino-e-lontano"></a>[Cambio in dissolvenza fra modello vicino e lontano](tecniche/fluidita.md#cambio-in-dissolvenza-fra-modello-vicino-e-lontano) | in gioco | Quando un oggetto passa dalla versione vicina a quella lontana, le due sfumano l'una nell'altra. |
| <a id="scambio-di-terra-con-le-raccolte-svuotate"></a>[Scambio di terra con le raccolte svuotate](tecniche/fluidita.md#scambio-di-terra-con-le-raccolte-svuotate) | in gioco | Viaggiando fra due terre, la prima esce davvero dalla memoria prima che entri la seconda. |
| <a id="vernici-di-una-terra-preparate-in-caricamento"></a>[Vernici di una terra preparate in caricamento](tecniche/fluidita.md#vernici-di-una-terra-preparate-in-caricamento) | in gioco | Prepara tutti i materiali di una terra durante il caricamento, per non avere fermi camminando. |
| <a id="effetti-preparati-in-caricamento"></a>[Effetti preparati in caricamento](tecniche/fluidita.md#effetti-preparati-in-caricamento) | in gioco | Prepara in caricamento scintille, colpi e altri effetti, così il primo non fa scattare il gioco. |
| <a id="terreno-un-passaggio-dove-il-suolo-è-uniforme"></a>[Terreno: un passaggio dove il suolo è uniforme](tecniche/fluidita.md#terreno-un-passaggio-dove-il-suolo-è-uniforme) | in gioco | Dove il suolo è di un solo tipo, il terreno prende una strada di calcolo più corta. |
| <a id="terreno-solo-gli-strati-che-si-vedono"></a>[Terreno: solo gli strati che si vedono](tecniche/fluidita.md#terreno-solo-gli-strati-che-si-vedono) | in gioco | Il terreno legge solo gli strati di suolo che si vedono davvero in quel punto. |
| <a id="memoria-del-suolo"></a>[Memoria del suolo](tecniche/fluidita.md#memoria-del-suolo) | in gioco | Ricorda il colore del suolo già calcolato e lo riusa finché non serve rifarlo. |
| <a id="compressione-bc7-delle-texture-dei-modelli"></a>[Compressione BC7 delle texture dei modelli](tecniche/fluidita.md#compressione-bc7-delle-texture-dei-modelli) | in gioco | Comprime le immagini dei modelli per la scheda video: stessa risoluzione, meno della metà della memoria. |
| <a id="modello-leggero-ricavato-da-quello-ricco"></a>[Modello leggero ricavato da quello ricco](tecniche/fluidita.md#modello-leggero-ricavato-da-quello-ricco) | in gioco | Il modello leggero si ricava da quello ricco, così pietre e foglie restano allo stesso posto. |
| <a id="facce-che-nessuno-vede"></a>[Facce che nessuno vede](tecniche/fluidita.md#facce-che-nessuno-vede) | in gioco | Toglie dai modelli le facce nascoste dentro i muri. |
| <a id="atlante-dei-riflessi-a-8-posti"></a>[Atlante dei riflessi a 8 posti](tecniche/fluidita.md#atlante-dei-riflessi-a-8-posti) | nel porto di prova | Prenota meno posti per i riflessi e libera memoria video. |
| <a id="texture-caricate-solo-quando-servono"></a>[Texture caricate solo quando servono](tecniche/fluidita.md#texture-caricate-solo-quando-servono) | in prova | Carica le immagini grandi solo quando servono e le toglie quando ci si allontana. |
| <a id="regista-del-fotogramma"></a>[Regista del fotogramma](tecniche/fluidita.md#regista-del-fotogramma) | in prova | Distribuisce i lavori pesanti su più fotogrammi, così nessuno dura troppo. |
| <a id="lontananza-in-cartolina"></a>[Lontananza in cartolina](tecniche/fluidita.md#lontananza-in-cartolina) | in prova | Sostituisce il paesaggio lontano con immagini aggiornate ogni tanto. |
| <a id="grafica-automatica"></a>[Grafica automatica](tecniche/fluidita.md#grafica-automatica) | spenta | Abbassa e rialza da sola la qualità per restare fluida. |
| <a id="bordi-pieni-colori-su-un-quarto-dei-punti"></a>[Bordi pieni, colori su un quarto dei punti](tecniche/fluidita.md#bordi-pieni-colori-su-un-quarto-dei-punti) | spenta | Calcola i colori su un quarto dei punti e tiene i bordi a piena finezza. |
| <a id="scelta-pianta-per-pianta-sulla-scheda-grafica-setaccio"></a>[Scelta pianta per pianta sulla scheda grafica ("setaccio")](tecniche/fluidita.md#scelta-pianta-per-pianta-sulla-scheda-grafica-setaccio) | spenta | La scheda video sceglie da sola quali piante disegnare. |
| <a id="precisione-di-calcolo-adattiva-vrs"></a>[Precisione di calcolo adattiva (VRS)](tecniche/fluidita.md#precisione-di-calcolo-adattiva-vrs) | scartata | Calcolava meno colori nelle zone piatte dell'immagine. |
| <a id="altre-prove-di-alleggerimento"></a>[Altre prove di alleggerimento](tecniche/fluidita.md#altre-prove-di-alleggerimento) | scartata | Quattro prove per disegnare meno: oggetti coperti, ombre più corte, celle più piccole, letture condivise. |
| <a id="passare-a-godot-48-per-il-caricamento-delle-texture"></a>[Passare a Godot 4.8 per il caricamento delle texture](tecniche/fluidita.md#passare-a-godot-48-per-il-caricamento-delle-texture) | scartata | Passare a una versione più nuova del motore per caricare le texture a pezzi. |
| <a id="ombre-leggere-delle-stanze"></a>[Ombre leggere delle stanze](tecniche/fluidita.md#ombre-leggere-delle-stanze) | nel porto di prova | Le ombre di fuoco, cielo e sole ridisegnano solo ciò che possono mostrare, con la stessa immagine. |
| <a id="il-sole-basso-non-ridisegna-ciò-che-è-già-al-buio"></a>[Il sole basso non ridisegna ciò che è già al buio](tecniche/fluidita.md#il-sole-basso-non-ridisegna-ciò-che-è-già-al-buio) | nel porto di prova | Al tramonto toglie dall'ombra del sole tutto ciò che la rupe e i muri tengono già in ombra, con la stessa immagine. |
| <a id="copie-per-le-ombre-che-nessuno-legge"></a>[Copie per le ombre che nessuno legge](tecniche/fluidita.md#copie-per-le-ombre-che-nessuno-legge) | nel porto di prova | Toglie dalla memoria video la seconda copia dei modelli quando il motore non può usarla. |
| <a id="muri-che-nascondono-nel-porto"></a>[Muri che nascondono nel porto](tecniche/fluidita.md#muri-che-nascondono-nel-porto) | nel porto di prova | Quello che sta dietro muri, tetti e rocce non viene disegnato (occlusion culling). |
| <a id="cittadina-che-si-carica-da-vicino"></a>[Cittadina che si carica da vicino](tecniche/fluidita.md#cittadina-che-si-carica-da-vicino) | nel porto di prova | La cittadina di levante compare intera solo quando Wren ci arriva; da lontano se ne disegna la sagoma. |
| <a id="ombre-leggere-delle-piante-basse"></a>[Ombre leggere delle piante basse](tecniche/fluidita.md#ombre-leggere-delle-piante-basse) | nel porto di prova | I ciuffi d'erba gettano l'ombra con la forma più semplice, e quelli lontani non ne gettano. |
| <a id="ombra-del-ciuffo-lontano-sui-ciuffi-a-mezza-distanza"></a>[Ombra del ciuffo lontano sui ciuffi a mezza distanza](tecniche/fluidita.md#ombra-del-ciuffo-lontano-sui-ciuffi-a-mezza-distanza) | nel porto di prova | L'erba fra 8 e 26 m getta l'ombra con la forma del livello lontano. |
| <a id="piante-ferme-nellombra-delle-lanterne"></a>[Piante ferme nell'ombra delle lanterne](tecniche/fluidita.md#piante-ferme-nellombra-delle-lanterne) | nel porto di prova | Le piante vicine a una lanterna le prestano una sola sagoma ferma: la lanterna disegna le ombre una volta e le tiene, invece di rifarle a ogni fotogramma. |
| <a id="stanze-lontane-fuori-dallombra-del-sole"></a>[Stanze lontane fuori dall'ombra del sole](tecniche/fluidita.md#stanze-lontane-fuori-dallombra-del-sole) | nel porto di prova | Oltre 25 m la sagoma di una stanza non entra più nell'ombra del sole e i suoi arredi passano prima ai livelli leggeri. |
| <a id="livelli-di-dettaglio-per-rocce-con-le-uv-spezzate"></a>[Livelli di dettaglio per rocce con le UV spezzate](tecniche/fluidita.md#livelli-di-dettaglio-per-rocce-con-le-uv-spezzate) | scartata | Dà alle rupi e alla secca i livelli lontani che Godot non riusciva a fare. |
| <a id="vento-spento-sulle-foglie-lontane"></a>[Vento spento sulle foglie lontane](tecniche/fluidita.md#vento-spento-sulle-foglie-lontane) | nel porto di prova | Il livello più lontano di piante basse e pini sta fermo: da lì il vento sposta circa un punto. |
| <a id="vento-delle-piante-con-lorologio-del-mare"></a>[Vento delle piante con l'orologio del mare](tecniche/fluidita.md#vento-delle-piante-con-lorologio-del-mare) | nel porto di prova | Le piante basse si muovono come prima, ma il tempo del vento lo dà il gioco e non il motore. |
| <a id="vento-delle-foglie-calcolato-nel-mondo"></a>[Vento delle foglie calcolato nel mondo](tecniche/fluidita.md#vento-delle-foglie-calcolato-nel-mondo) | in prova | La spinta del vento si somma alla foglia già al suo posto nel mondo, senza riportarla prima nel modello. |
| <a id="foglie-lette-meno-fini-con-fsr-2"></a>[Foglie lette meno fini con FSR 2](tecniche/fluidita.md#foglie-lette-meno-fini-con-fsr-2) | in prova | Con FSR 2 le immagini delle foglie si leggono alla finezza che decide il motore, senza la nitidezza in più chiesta dal nostro shader. |
| <a id="foglie-senza-rilievo-dal-secondo-livello"></a>[Foglie senza rilievo dal secondo livello](tecniche/fluidita.md#foglie-senza-rilievo-dal-secondo-livello) | in prova | Le piante basse oltre i primi metri (5-8 secondo la pianta) non leggono più il rilievo della singola foglia. |
| <a id="fili-derba-con-meno-tratti"></a>[Fili d'erba con meno tratti](tecniche/fluidita.md#fili-derba-con-meno-tratti) | nel porto di prova | I ciuffi di festuca hanno fili fatti di meno pezzi. |
| <a id="regolarità-misurata-camminando"></a>[Regolarità misurata camminando](tecniche/fluidita.md#regolarità-misurata-camminando) | strumento in uso | Misura la durata di ogni fotogramma lungo i percorsi del porto, per trovare gli scatti che le medie nascondono. |
| <a id="fsr-2-al-67-e-scheda-prestazioni"></a>[FSR 2 al 67% e scheda Prestazioni](tecniche/fluidita.md#fsr-2-al-67-e-scheda-prestazioni) | in gioco | Disegna il 3D più piccolo e lo ricostruisce alla grandezza dello schermo; chi gioca sceglie quanto dal menu Prestazioni. |
| <a id="limite-a-30-fotogrammi-al-secondo"></a>[Limite a 30 fotogrammi al secondo](tecniche/fluidita.md#limite-a-30-fotogrammi-al-secondo) | in gioco | Tiene il gioco a 30 fotogrammi regolari, per chi preferisce un ritmo costante. |
| <a id="piante-piccole-fuori-dallombra-del-cielo-aperto"></a>[Piante piccole fuori dall'ombra del cielo aperto](tecniche/fluidita.md#piante-piccole-fuori-dallombra-del-cielo-aperto) | nel porto di prova | Le piante sotto i 70 cm non entrano nell'ombra della luce del cielo, dove non lasciavano traccia. |
| <a id="luci-delle-stanze-a-metà-memoria-e-tetto-per-il-porto"></a>[Luci delle stanze a metà memoria e tetto per il porto](tecniche/fluidita.md#luci-delle-stanze-a-metà-memoria-e-tetto-per-il-porto) | in gioco | Le quattro stanze occupano meno memoria con la stessa immagine, e GitHub avvisa quando il porto cresce troppo. |
| <a id="ruvidità-e-occlusione-in-formato-leggero"></a>[Ruvidità e occlusione in formato leggero](tecniche/fluidita.md#ruvidità-e-occlusione-in-formato-leggero) | in gioco | Le immagini che dicono quanto una superficie è ruvida e dove fa ombra occupano metà memoria, a pari risoluzione. |
| <a id="texture-intere-solo-da-vicino"></a>[Texture intere solo da vicino](tecniche/fluidita.md#texture-intere-solo-da-vicino) | in prova | Un luogo tiene sempre in memoria una copia piccola delle sue texture (512 pixel); quelle intere si leggono dal disco quando la telecamera si avvicina ed escono quando se ne va. Non manca mai niente: se il disco è in ritardo, per un momento un muro è meno nitido. |
| <a id="stanza-finta-dietro-le-finestre"></a>[Stanza finta dietro le finestre](tecniche/fluidita.md#stanza-finta-dietro-le-finestre) | in gioco | Da lontano una stanza non è in memoria: al suo posto si vedono le sue fotografie, stese sulla sagoma che già serve per le ombre. Hanno la profondità giusta mentre si cammina e la luce dell'ora e del fuoco. La stanza vera entra a 20 m ed esce a 26. |
| <a id="modelli-letti-dal-disco-solo-quando-si-vedono"></a>[Modelli letti dal disco solo quando si vedono](tecniche/fluidita.md#modelli-letti-dal-disco-solo-quando-si-vedono) | in gioco | Le armi, gli oggetti rapidi e i vestiti tengono nei loro dati solo il nome del modello: le immagini entrano in memoria quando qualcosa li mostra ed escono quando nessuno li usa più. |

### Telecamera

Schede complete: [tecniche/telecamera.md](tecniche/telecamera.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="telecamera-che-prevede-gli-ostacoli"></a>[Telecamera che prevede gli ostacoli](tecniche/telecamera.md#telecamera-che-prevede-gli-ostacoli) | in gioco | La telecamera vede arrivare muri e soffitti e si sposta prima di toccarli. |
| <a id="dissolvenza-davanti-allobiettivo"></a>[Dissolvenza davanti all'obiettivo](tecniche/telecamera.md#dissolvenza-davanti-allobiettivo) | in gioco | Mobili e lampade si sciolgono quando stanno per coprire Wren. |
| <a id="pesce-appeso-che-svanisce-davanti-a-wren"></a>[Pesce appeso che svanisce davanti a Wren](tecniche/telecamera.md#pesce-appeso-che-svanisce-davanti-a-wren) | nel porto di prova | Il pesce degli stenditoi svanisce piano dove copre Wren, e torna quando non la copre più. |
| <a id="telecamera-dietro-la-spalla"></a>[Telecamera dietro la spalla](tecniche/telecamera.md#telecamera-dietro-la-spalla) | nel porto di prova | Tiene Wren sempre nello stesso punto dello schermo e si allarga quando corre. |
| <a id="telecamera-che-segue-wren-attraverso-le-porte"></a>[Telecamera che segue Wren attraverso le porte](tecniche/telecamera.md#telecamera-che-segue-wren-attraverso-le-porte) | nel porto di prova | Passa per la stessa apertura di Wren invece di saltare oltre il muro. |
| <a id="più-telecamere-sullo-stesso-percorso"></a>[Più telecamere sullo stesso percorso](tecniche/telecamera.md#più-telecamere-sullo-stesso-percorso) | strumento in uso | Gira lo stesso percorso con telecamere diverse, per sceglierne una a confronto. |

### Edifici e oggetti

Schede complete: [tecniche/edifici.md](tecniche/edifici.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="kit-dei-contenitori"></a>[Kit dei contenitori](tecniche/edifici.md#kit-dei-contenitori) | in gioco | Casse, bauli e barili animati che si aprono e contengono oggetti. |
| <a id="luoghi-con-una-funzione-letti-da-un-elenco"></a>[Luoghi con una funzione, letti da un elenco](tecniche/edifici.md#luoghi-con-una-funzione-letti-da-un-elenco) | in gioco | Banchi, soste, vedette e punti di pesca si aggiungono scrivendo una riga in un elenco. |
| <a id="oggetti-di-scena-da-vicino-a-doghe-vimini-e-funi"></a>[Oggetti di scena da vicino a doghe, vimini e funi](tecniche/edifici.md#oggetti-di-scena-da-vicino-a-doghe-vimini-e-funi) | in gioco | Rifà gli oggetti con doghe, vimini e funi vere al posto dei disegni. |
| <a id="ricomporre-un-borgo-sulla-sua-tavola"></a>[Ricomporre un borgo sulla sua tavola](tecniche/edifici.md#ricomporre-un-borgo-sulla-sua-tavola) | in gioco | Sposta gli edifici di un borgo finché l'inquadratura coincide con la tavola. |
| <a id="scala-ad-angolo-con-il-vano-aperto"></a>[Scala ad angolo con il vano aperto](tecniche/edifici.md#scala-ad-angolo-con-il-vano-aperto) | in gioco | Una scala ad angolo con il soffitto aperto, dove Wren e la telecamera passano senza urtare. |
| <a id="porto-grigio-portato-in-godot-come-dati"></a>[Porto grigio portato in Godot come dati](tecniche/edifici.md#porto-grigio-portato-in-godot-come-dati) | nel porto di prova | La scena costruisce da sola muri e collisioni leggendo un file di testo. |
| <a id="edificio-costruito-pietra-per-pietra"></a>[Edificio costruito pietra per pietra](tecniche/edifici.md#edificio-costruito-pietra-per-pietra) | nel porto di prova | Uno script mette ogni pietra, tegola e asse, tutte un po' diverse. |
| <a id="un-aiutante-per-edificio-con-pezzi-comuni"></a>[Un aiutante per edificio con pezzi comuni](tecniche/edifici.md#un-aiutante-per-edificio-con-pezzi-comuni) | nel porto di prova | Più edifici crescono insieme con gli stessi pezzi e restano nello stesso stile. |
| <a id="ardesie-e-ceste-semplificate-da-lontano"></a>[Ardesie e ceste semplificate da lontano](tecniche/edifici.md#ardesie-e-ceste-semplificate-da-lontano) | nel porto di prova | Da lontano sostituisce tegole e vimini fini con un'immagine che non tremola. |
| <a id="torre-a-facce-con-pietre-piegate-sugli-spigoli"></a>[Torre a facce con pietre piegate sugli spigoli](tecniche/edifici.md#torre-a-facce-con-pietre-piegate-sugli-spigoli) | nel porto di prova | Una torre ottagonale in cui le pietre d'angolo sono intere, una lunga e una corta, e non due muri accostati. In alto una galleria più larga del fusto, portata da mensole; gli spigoli dal lato del vento sono rotti davvero. |
| <a id="banchina-scala-e-scivolo-dalla-linea-della-salita"></a>[Banchina, scala e scivolo dalla linea della salita](tecniche/edifici.md#banchina-scala-e-scivolo-dalla-linea-della-salita) | nel porto di prova | Muri, gradini e rampa di pietra che si tagliano da soli sulla pendenza; i bassi sono scuri e verdi dove arriva la marea. |
| <a id="barche-a-fasciame-asse-per-asse"></a>[Barche a fasciame, asse per asse](tecniche/edifici.md#barche-a-fasciame-asse-per-asse) | nel porto di prova | Due barche a doppia prua, con corsi, costole, caviglie, banchi, vela serrata e cime: una sotto la gru, una sullo scivolo. |
| <a id="cengia-di-roccia-sul-filo-del-grigio"></a>[Cengia di roccia sul filo del grigio](tecniche/edifici.md#cengia-di-roccia-sul-filo-del-grigio) | nel porto di prova | Una strada bassa di roccia viva sotto un muro di terrazza: masso caduto, tratto crollato da saltare, scala di pietra, scala di corda, anelli e cime. |
| <a id="protezioni-che-si-vedono-al-posto-delle-barriere-invisibili"></a>[Protezioni che si vedono al posto delle barriere invisibili](tecniche/edifici.md#protezioni-che-si-vedono-al-posto-delle-barriere-invisibili) | nel porto di prova | Reti ad asciugare, vele, graticci, sbarre e una siepe dove Wren non può passare, così il limite ha una ragione che si legge. |
| <a id="orti-a-secco-dentro-il-porto-con-terreno-e-piante-propri"></a>[Orti a secco dentro il porto, con terreno e piante propri](tecniche/edifici.md#orti-a-secco-dentro-il-porto-con-terreno-e-piante-propri) | nel porto di prova | Muretti a secco, aiuole coltivate, rastrelliere di stoccafisso, vasca con sorgente e canaletta, muro della strada con gli appigli per arrampicarsi. |
| <a id="corderia-e-vedetta-pietrame-tagliato-attorno-alle-aperture-legno-di-barca-sacchi-di-tela"></a>[Corderia e vedetta: pietrame tagliato attorno alle aperture, legno di barca, sacchi di tela](tecniche/edifici.md#corderia-e-vedetta-pietrame-tagliato-attorno-alle-aperture-legno-di-barca-sacchi-di-tela) | nel porto di prova | Lo strumento che torce le funi con lo spiazzo dei sacchi dietro la veleria, e la capanna di guardia sul ciglio con gradini, tetto praticabile, corno d'allarme e sperone di roccia. |
| <a id="casotto-del-montacarichi-cava-e-anelli-dormeggio-macchina-che-si-muove-fronte-tagliato-a-lastroni"></a>[Casotto del montacarichi, cava e anelli d'ormeggio: macchina che si muove, fronte tagliato a lastroni](tecniche/edifici.md#casotto-del-montacarichi-cava-e-anelli-dormeggio-macchina-che-si-muove-fronte-tagliato-a-lastroni) | nel porto di prova | Il casotto in cima al pozzo con la pedana che sale davvero alle sue funi, la cava di ardesia con la pineta dietro, e gli anelli per salire dalla spiaggia alla banchina. |
| <a id="relitto-della-secca-nave-spezzata-con-ordinate-vere-e-pittura-che-si-scrosta"></a>[Relitto della secca: nave spezzata con ordinate vere e pittura che si scrosta](tecniche/edifici.md#relitto-della-secca-nave-spezzata-con-ordinate-vere-e-pittura-che-si-scrosta) | in prova | La nave spezzata della secca: fasciame a corsi sovrapposti, ordinate, bagli, ponte, stiva, cabina, rampa e puntelli, costruiti asse per asse sulle misure del grigio. |
| <a id="secca-del-relitto-banco-di-roccia-a-strati-su-cui-si-cammina-davvero-e-pontiletto-su-pali"></a>[Secca del relitto: banco di roccia a strati su cui si cammina davvero, e pontiletto su pali](tecniche/edifici.md#secca-del-relitto-banco-di-roccia-a-strati-su-cui-si-cammina-davvero-e-pontiletto-su-pali) | nel porto di prova | La secca dove è arenata la nave: banco, dieci scogli, quattro scogli da salire, sei pozze, ciottoli, alghe, pontiletto e pali della fune. |
| <a id="pontile-cancello-dello-scivolo-e-panca-incastri-veri-e-due-ante-disuguali"></a>[Pontile, cancello dello scivolo e panca: incastri veri e due ante disuguali](tecniche/edifici.md#pontile-cancello-dello-scivolo-e-panca-incastri-veri-e-due-ante-disuguali) | nel porto di prova | sostituisce tre pezzi grigi con costruzioni in cui si vede che cosa regge che cosa, e fa aprire davvero il cancello. |
| <a id="zattera-a-fune-e-pareti-della-banchina-che-galleggia-e-che-chiude"></a>[Zattera a fune e pareti della banchina: che galleggia e che chiude](tecniche/edifici.md#zattera-a-fune-e-pareti-della-banchina-che-galleggia-e-che-chiude) | nel porto di prova | sostituisce la zattera grigia con una di sei botti che viaggia lungo una fune tesa, e chiude con pietra vera i punti in cui si vedeva il blocco grigio della banchina. |
| <a id="discesa-agli-scogli-e-scaletta-del-montacarichi-gradini-di-tre-pietre-rupe-a-terrazze-botola-che-si-apre-da-sotto"></a>[Discesa agli scogli e scaletta del montacarichi: gradini di tre pietre, rupe a terrazze, botola che si apre da sotto](tecniche/edifici.md#discesa-agli-scogli-e-scaletta-del-montacarichi-gradini-di-tre-pietre-rupe-a-terrazze-botola-che-si-apre-da-sotto) | nel porto di prova | Le tre rampe che dal ciglio della vedetta scendono alla secca, e le tre scale a pioli dietro il montacarichi, dalla cantina al cortile della locanda. |
| <a id="cantina-sul-mare-arredi-da-approdo-e-rupe-tagliata-attorno-ai-vuoti"></a>[Cantina sul mare: arredi da approdo e rupe tagliata attorno ai vuoti](tecniche/edifici.md#cantina-sul-mare-arredi-da-approdo-e-rupe-tagliata-attorno-ai-vuoti) | nel porto di prova | La cantina sotto la locanda è il posto dove la merce arriva dal mare e sale col montacarichi: barca all'ormeggio, bitte e cime, botti su travi, sale e casse sollevati dall'umido, banco per pulire il pesce, scaffale, remi a parete, lanterne murate nella roccia. |
| <a id="ponte-di-corda-e-veleria-ciò-che-si-vede-porta-davvero-il-peso"></a>[Ponte di corda e veleria: ciò che si vede porta davvero il peso](tecniche/edifici.md#ponte-di-corda-e-veleria-ciò-che-si-vede-porta-davvero-il-peso) | nel porto di prova | Il ponte fra la locanda e il promontorio, con piloni e ancoraggi, e la veleria vista da fuori, con sportelli alzati, pennone e vela stesa. |
| <a id="massi-in-fondo-alla-spiaggia-rocce-della-riva-adattate-allimpronta-del-grigio"></a>[Massi in fondo alla spiaggia: rocce della riva adattate all'impronta del grigio](tecniche/edifici.md#massi-in-fondo-alla-spiaggia-rocce-della-riva-adattate-allimpronta-del-grigio) | nel porto di prova | i 16 massi grigi che chiudono la spiaggia sono 57 rocce finite di sei forme, con 80 sassi caduti ai piedi; due grandi uguali non stanno mai vicine con la stessa faccia in su. |
| <a id="stoviglie-diverse-sulle-mensole"></a>[Stoviglie diverse sulle mensole](tecniche/edifici.md#stoviglie-diverse-sulle-mensole) | nel porto di prova | sulle mensole della casa dei pescatori e della locanda ci sono scodelle impilate, piatti ritti, boccali, caraffe, fiaschi e vasi chiusi, al posto di 38 brocche quasi uguali. |
| <a id="corno-dallarme-uno-squillo-di-sintesi-con-la-risposta-delle-scogliere"></a>[Corno d'allarme: uno squillo di sintesi con la risposta delle scogliere](tecniche/edifici.md#corno-dallarme-uno-squillo-di-sintesi-con-la-risposta-delle-scogliere) | nel porto di prova | Dal tetto della vedetta Wren suona il corno: uno squillo di tre secondi e quattro echi sempre più sordi. |
| <a id="sacco-che-dondola-doppio-pendolo-smorzato-senza-corpo-solido"></a>[Sacco che dondola: doppio pendolo smorzato, senza corpo solido](tecniche/edifici.md#sacco-che-dondola-doppio-pendolo-smorzato-senza-corpo-solido) | nel porto di prova | I due sacchi della corderia si piegano al collo e oscillano quando Wren li colpisce o ci passa contro. |
| <a id="ritoccare-un-oggetto-in-un-modello-finito-e-finestre-con-una-stanza-finta"></a>[Ritoccare un oggetto in un modello finito, e finestre con una stanza finta](tecniche/edifici.md#ritoccare-un-oggetto-in-un-modello-finito-e-finestre-con-una-stanza-finta) | nel porto di prova | cambia un solo oggetto di un modello del porto senza muovere gli altri, anche dentro le stanze con la luce già calcolata; dà profondità alle finestre dei muri pieni. |
| <a id="vuoti-nei-muri-finiti-un-modello-solo-di-riempimenti-trovati-con-i-raggi"></a>[Vuoti nei muri finiti: un modello solo di riempimenti, trovati con i raggi](tecniche/edifici.md#vuoti-nei-muri-finiti-un-modello-solo-di-riempimenti-trovati-con-i-raggi) | nel porto di prova | chiude i punti dei muri, delle scale e degli archi del porto da cui si vedeva il cielo o il buio, senza rifare i modelli già approvati. |
| <a id="piante-da-raccogliere-negli-orti"></a>[Piante da raccogliere negli orti](tecniche/edifici.md#piante-da-raccogliere-negli-orti) | nel porto di prova | quattro piante curative con sagoma e colore diversi, riconoscibili da lontano, da raccogliere o masticare per un effetto a tempo. |
| <a id="locanda-da-fuori-intonaco-che-cade-sulla-pietra-vite-a-foglie-vere-tavole-intagliate"></a>[Locanda da fuori: intonaco che cade sulla pietra, vite a foglie vere, tavole intagliate](tecniche/edifici.md#locanda-da-fuori-intonaco-che-cade-sulla-pietra-vite-a-foglie-vere-tavole-intagliate) | nel porto di prova | L'esterno della locanda con frontone, camino, scuri, portale, pergola con la vite, due tavoli con le panche e due botti, al posto dei blocchi grigi. |
| <a id="molo-vecchio-conci-a-secco-fasce-della-marea-e-cose-che-galleggiano"></a>[Molo vecchio: conci a secco, fasce della marea e cose che galleggiano](tecniche/edifici.md#molo-vecchio-conci-a-secco-fasce-della-marea-e-cose-che-galleggiano) | nel porto di prova | il molo con il gancio (D-132, D-136), 12 m più al largo (D-146), al posto dei blocchi grigi: muro e parapetto di granito, lastricato, scala d'attracco, riparo del guardiano, segnale di fuoco, merci, breccia, massi appesi alle botti, alga che di notte si accende. |
| <a id="saline-vasche-nella-roccia-pozzo-che-si-riempie-con-la-marea-uova-che-dicono-quanto-è-salata-lacqua"></a>[Saline: vasche nella roccia, pozzo che si riempie con la marea, uova che dicono quanto è salata l'acqua](tecniche/edifici.md#saline-vasche-nella-roccia-pozzo-che-si-riempie-con-la-marea-uova-che-dicono-quanto-è-salata-lacqua) | nel porto di prova | la prima parte delle saline (D-132) al posto dei blocchi grigi: roccia, sentiero dalla spiaggia, quattro vasche, tre chiuse, pozzo di mare con la sua bocca, bilanciere, canale, mucchi di sale, rastrello, uova di terracotta. Casa del sale, aia, scala e rupe sono ancora grigie. |

### Modelli, Blender e tavole

Schede complete: [tecniche/blender.md](tecniche/blender.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="flow-code-stendardi-e-mantelli-che-ondeggiano"></a>[Flow: code, stendardi e mantelli che ondeggiano](tecniche/blender.md#flow-code-stendardi-e-mantelli-che-ondeggiano) | in prova | Fa ondeggiare code, stendardi e mantelli in Blender senza muoverli a mano. |
| <a id="dal-concept-al-modello-di-una-creatura"></a>[Dal concept al modello di una creatura](tecniche/blender.md#dal-concept-al-modello-di-una-creatura) | strumento in uso | Il percorso che porta dalla tavola di una creatura al modello finito, partendo da quattro viste. |
| <a id="isole-uv-grandi-con-xatlas"></a>[Isole UV grandi con xatlas](tecniche/blender.md#isole-uv-grandi-con-xatlas) | strumento in uso | Stende la superficie di un modello generato in pochi pezzi grandi, invece di migliaia di schegge. |
| <a id="pietre-ritagliate-una-per-una"></a>[Pietre ritagliate una per una](tecniche/blender.md#pietre-ritagliate-una-per-una) | strumento in uso | Ritaglia le pietre dalla tavola una per una e le mette in rilievo. |
| <a id="modelli-di-higgsfield-per-le-tavole"></a>[Modelli di Higgsfield per le tavole](tecniche/blender.md#modelli-di-higgsfield-per-le-tavole) | strumento in uso | Dice quale modello usare per ogni tipo di tavola e quanto costa. |
| <a id="modello-grigio-misurato-come-fonte-unica"></a>[Modello grigio misurato come fonte unica](tecniche/blender.md#modello-grigio-misurato-come-fonte-unica) | strumento in uso | Un modello semplice del porto, con le misure giuste, da cui partono scena, pianta e tavole. |
| <a id="camminata-nel-modello-grigio"></a>[Camminata nel modello grigio](tecniche/blender.md#camminata-nel-modello-grigio) | strumento in uso | Gira un video dentro il porto grigio, per provare spazi e percorsi prima di costruire. |
| <a id="scatti-del-modello-grigio-come-guida-delle-tavole"></a>[Scatti del modello grigio come guida delle tavole](tecniche/blender.md#scatti-del-modello-grigio-come-guida-delle-tavole) | strumento in uso | Dà al generatore di immagini l'inquadratura esatta da rispettare. |
| <a id="manichino-con-pose-come-guida-delle-tavole"></a>[Manichino con pose come guida delle tavole](tecniche/blender.md#manichino-con-pose-come-guida-delle-tavole) | strumento in uso | Dà al generatore di immagini la posa esatta da disegnare. |
| <a id="testo-per-tavole-di-armi-come-oggetto-di-scena"></a>[Testo per tavole di armi come oggetto di scena](tecniche/blender.md#testo-per-tavole-di-armi-come-oggetto-di-scena) | strumento in uso | Descrive un'arma come un oggetto, senza parole di combattimento, per non essere fermati dal controllo. |
| <a id="concept-di-un-luogo-in-due-tempi"></a>[Concept di un luogo in due tempi](tecniche/blender.md#concept-di-un-luogo-in-due-tempi) | strumento in uso | Prima il solo testo, poi un ritocco con un elenco numerato di modifiche. |
| <a id="ritocco-economico-di-una-tavola"></a>[Ritocco economico di una tavola](tecniche/blender.md#ritocco-economico-di-una-tavola) | strumento in uso | Corregge solo un ritaglio della tavola con il modello economico. |
| <a id="addon-e-strumenti-di-blender-non-adottati"></a>[Addon e strumenti di Blender non adottati](tecniche/blender.md#addon-e-strumenti-di-blender-non-adottati) | scartata | Elenco degli strumenti di Blender valutati e non adottati, con il motivo. |
| <a id="tavola-illustrata-sfocata-come-disposizione"></a>[Tavola illustrata sfocata come disposizione](tecniche/blender.md#tavola-illustrata-sfocata-come-disposizione) | scartata | Usava la vecchia tavola sfocata per tenere le posizioni in un nuovo stile. |
| <a id="controllo-di-una-stanza-prima-di-calcolarne-la-luce"></a>[Controllo di una stanza prima di calcolarne la luce](tecniche/blender.md#controllo-di-una-stanza-prima-di-calcolarne-la-luce) | strumento in uso | Trova da solo facce al rovescio, oggetti appesi al nulla, superfici stirate e fessure sul cielo. |

### Suono e musica

Schede complete: [tecniche/suono.md](tecniche/suono.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="un-solo-lettore-audio-per-tutte-le-tende"></a>[Un solo lettore audio per tutte le tende](tecniche/suono.md#un-solo-lettore-audio-per-tutte-le-tende) | in gioco | Il fruscio va alla tenda mossa più vicina e sfuma prima di spostarsi. |
| <a id="suono-di-una-linea-che-segue-chi-ascolta"></a>[Suono di una linea che segue chi ascolta](tecniche/suono.md#suono-di-una-linea-che-segue-chi-ascolta) | in gioco | Il suono di un crepaccio lungo sta sempre nel suo punto più vicino a Wren. |
| <a id="colpi-di-un-gesto-presi-dalla-sua-animazione"></a>[Colpi di un gesto presi dalla sua animazione](tecniche/suono.md#colpi-di-un-gesto-presi-dalla-sua-animazione) | in gioco | Il suono del martello o dell'ascia cade nel momento esatto del colpo. |
| <a id="musica-dal-filmato-delle-tavole"></a>[Musica dal filmato delle tavole](tecniche/suono.md#musica-dal-filmato-delle-tavole) | strumento in uso | Fa comporre la musica di un luogo a partire da un filmato delle sue tavole. |
| <a id="varianti-ricavate-dal-suono-che-piace"></a>[Varianti ricavate dal suono che piace](tecniche/suono.md#varianti-ricavate-dal-suono-che-piace) | strumento in uso | Crea varianti di un suono approvato senza cambiarne il carattere. |
| <a id="suoni-misurati-nel-gioco-vero"></a>[Suoni misurati nel gioco vero](tecniche/suono.md#suoni-misurati-nel-gioco-vero) | strumento in uso | Registra nel gioco quanto un gesto si sente sopra l'ambiente. |
| <a id="suono-dambiente-misurato-contro-musica-e-sottofondo"></a>[Suono d'ambiente misurato contro musica e sottofondo](tecniche/suono.md#suono-dambiente-misurato-contro-musica-e-sottofondo) | strumento in uso | Dice di quanto un suono della scena sta sopra o sotto il sottofondo. |
| <a id="suoni-del-porto-che-respirano-e-dipendono-dal-posto"></a>[Suoni del porto che respirano e dipendono dal posto](tecniche/suono.md#suoni-del-porto-che-respirano-e-dipendono-dal-posto) | nel porto di prova | nel porto si sente solo ciò che c'è vicino a Wren, e mare e vento salgono e quasi si spengono invece di restare sempre uguali. |
| <a id="passi-letti-dal-nome-del-pezzo"></a>[Passi letti dal nome del pezzo](tecniche/suono.md#passi-letti-dal-nome-del-pezzo) | nel porto di prova | i passi di Wren suonano sabbia, pietra, legno, erba, ghiaia o aghi secondo il pezzo del porto che ha sotto. |
| <a id="suono-agganciato-allonda-disegnata"></a>[Suono agganciato all'onda disegnata](tecniche/suono.md#suono-agganciato-allonda-disegnata) | nel porto di prova | contro scogli e banchine si sente ogni onda che si rompe, e sulla spiaggia la risalita sulla sabbia, quando la cresta arriva. |

### Strumenti di misura e controllo

Schede complete: [tecniche/strumenti.md](tecniche/strumenti.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="giudice-alla-cieca-contro-il-concept"></a>[Giudice alla cieca contro il concept](tecniche/strumenti.md#giudice-alla-cieca-contro-il-concept) | in prova | Un agente che non sa nulla del lavoro confronta la schermata con la tavola approvata e dice che cosa tradisce la più debole. |
| <a id="controllo-dei-pezzi-sospesi"></a>[Controllo dei pezzi sospesi](tecniche/strumenti.md#controllo-dei-pezzi-sospesi) | strumento in uso | Trova nei modelli i pezzi rimasti a mezz'aria, come le pietre staccate dei camini. |
| <a id="controllo-degli-accessi"></a>[Controllo degli accessi](tecniche/strumenti.md#controllo-degli-accessi) | strumento in uso | Controlla in ogni terra che scale, porte e pavimenti si possano davvero usare e che nessuna casa sia sospesa. |
| <a id="facce-rovesce-nei-modelli"></a>[Facce rovesce nei modelli](tecniche/strumenti.md#facce-rovesce-nei-modelli) | strumento in uso | Trova le facce girate al contrario, che in Blender si vedono e nel gioco spariscono. |
| <a id="anteprima-veloce-della-tavola"></a>[Anteprima veloce della tavola](tecniche/strumenti.md#anteprima-veloce-della-tavola) | strumento in uso | Disegna in un secondo l'inquadratura della tavola a tinte piatte, per spostare i pezzi senza aprire il gioco. |
| <a id="controllo-delle-comparse-tra-i-livelli-di-dettaglio"></a>[Controllo delle comparse tra i livelli di dettaglio](tecniche/strumenti.md#controllo-delle-comparse-tra-i-livelli-di-dettaglio) | strumento in uso | Avvicinandosi piano a un pezzo, controlla che niente compaia o cambi di colpo. |
| <a id="controllo-delle-radici-sospese"></a>[Controllo delle radici sospese](tecniche/strumenti.md#controllo-delle-radici-sospese) | strumento in uso | Trova gli alberi con le radici in aria. |
| <a id="controllo-delle-soglie-senza-aprire-la-terra"></a>[Controllo delle soglie senza aprire la terra](tecniche/strumenti.md#controllo-delle-soglie-senza-aprire-la-terra) | strumento in uso | Controlla in meno di un minuto che davanti a ogni porta ci siano pavimento e spazio. |
| <a id="controllo-delle-scale-interne"></a>[Controllo delle scale interne](tecniche/strumenti.md#controllo-delle-scale-interne) | strumento in uso | Misura pendenza, larghezza e altezza di ogni scala interna. |
| <a id="sonda-del-borgo"></a>[Sonda del borgo](tecniche/strumenti.md#sonda-del-borgo) | strumento in uso | Spegne una parte del borgo alla volta e misura quanto pesa. |
| <a id="mappa-dei-costi"></a>[Mappa dei costi](tecniche/strumenti.md#mappa-dei-costi) | strumento in uso | Fa la stessa misura di velocità in ogni terra, per poterle confrontare. |
| <a id="costo-del-porto-voce-per-voce-in-qhd"></a>[Costo del porto voce per voce, in QHD](tecniche/strumenti.md#costo-del-porto-voce-per-voce-in-qhd) | strumento in uso | dice quanti millisecondi costano ombre, luci, acqua, riflessi, Wren e il resto nei tre punti più pesanti del porto, a mezzogiorno e al tramonto, a 2560 × 1440. |
| <a id="giro-delle-misure"></a>[Giro delle misure](tecniche/strumenti.md#giro-delle-misure) | strumento in uso | lancia in fila tutte le misure pronte, ognuna sulla sua versione del gioco, con un solo comando e un solo riepilogo. |
| <a id="lente-dei-costi"></a>[Lente dei costi](tecniche/strumenti.md#lente-dei-costi) | strumento in uso | Trova gli oggetti disegnati per niente: nascosti, fuori campo o troppo fini. |
| <a id="camminata-anti-pop-in-popin_walk"></a>[Camminata anti pop-in (`popin_walk`)](tecniche/strumenti.md#camminata-anti-pop-in-popin_walk) | strumento in uso | Fa camminare Wren e segna ogni scatto e ogni comparsa improvvisa. |
| <a id="collaudatore-della-telecamera"></a>[Collaudatore della telecamera](tecniche/strumenti.md#collaudatore-della-telecamera) | strumento in uso | Misura quando la telecamera entra nei muri, sott'acqua o dentro Wren. |
| <a id="collaudatore-automatico"></a>[Collaudatore automatico](tecniche/strumenti.md#collaudatore-automatico) | strumento in uso | Gira da solo per una terra e segnala buchi, incastri e oggetti fuori posto. |
| <a id="copia-leggera-per-provare-il-codice-senza-file-pesanti"></a>[Copia leggera per provare il codice senza file pesanti](tecniche/strumenti.md#copia-leggera-per-provare-il-codice-senza-file-pesanti) | strumento in uso | prova gli script dove i file Git LFS sono solo puntatori, come nel cloud di Codex. |
| <a id="import-riusato-e-test-in-parallelo-nella-ci"></a>[Import riusato e test in parallelo nella CI](tecniche/strumenti.md#import-riusato-e-test-in-parallelo-nella-ci) | strumento in uso | Evita di reimportare i modelli non cambiati e divide i test in gruppi. |
| <a id="laboratorio-della-luce"></a>[Laboratorio della luce](tecniche/strumenti.md#laboratorio-della-luce) | strumento in uso | Prova luce e colori di una terra senza ricaricarla ogni volta. |
| <a id="film-di-godot-con-prova-di-un-secondo"></a>[Film di Godot con prova di un secondo](tecniche/strumenti.md#film-di-godot-con-prova-di-un-secondo) | strumento in uso | Gira un filmato con Godot e prima controlla con un secondo di prova che tutto funzioni. |
| <a id="collaudatore-nel-cloud-con-opengl"></a>[Collaudatore nel cloud con OpenGL](tecniche/strumenti.md#collaudatore-nel-cloud-con-opengl) | strumento in uso | Fa girare il controllo automatico delle terre nel cloud usando meno memoria. |
| <a id="oggetti-sospesi-cercati-nella-scena"></a>[Oggetti sospesi cercati nella scena](tecniche/strumenti.md#oggetti-sospesi-cercati-nella-scena) | scartata | Cercava nella terra intera gli oggetti che non toccano nulla. |
| <a id="mappa-dipinta-sulla-pianta-vera"></a>[Mappa dipinta sulla pianta vera](tecniche/strumenti.md#mappa-dipinta-sulla-pianta-vera) | nel porto di prova | Trasforma la geometria del gioco in una mappa dipinta e controlla che ogni luogo cada nel punto giusto. |

## Verdetti sull'alleggerimento

Dalle schede con il campo **Verdetto**. Perché, come funziona e prove sono nella scheda.

| Tecnica | Stato | Verdetto |
|---|---|---|
| [Acqua senza copia dello schermo](tecniche/acqua.md#acqua-senza-copia-dello-schermo) | in gioco | Non ancora giudicabile |
| [Velo bagnato solo dove serve](tecniche/acqua.md#velo-bagnato-solo-dove-serve) | nel porto di prova | Buona, guadagno trascurabile |
| [Velo bagnato solo su chi si può bagnare](tecniche/acqua.md#velo-bagnato-solo-su-chi-si-può-bagnare) | scartata | Scartata |
| [Schiuma e bagnato senza calcoli che si buttano](tecniche/acqua.md#schiuma-e-bagnato-senza-calcoli-che-si-buttano) | nel porto di prova | Buona, guadagno trascurabile |
| [Segnali della marea: cesto sull'albero e tavola nel pozzo](tecniche/acqua.md#segnali-della-marea-cesto-sullalbero-e-tavola-nel-pozzo) | nel porto di prova | Da giudicare |
| [Zattera che sale e scende con la marea](tecniche/acqua.md#zattera-che-sale-e-scende-con-la-marea) | nel porto di prova | Da giudicare |
| [Ombra del sole con metà letture](tecniche/luce.md#ombra-del-sole-con-metà-letture) | in gioco | Buona, adottata |
| [Massi e radici con ombra leggera](tecniche/luce.md#massi-e-radici-con-ombra-leggera) | in gioco | Non buona per la fluidità |
| [Ombra di un edificio affidata a forme piene](tecniche/luce.md#ombra-di-un-edificio-affidata-a-forme-piene) | nel porto di prova | Buona |
| [Sagome d'ombra con meno triangoli](tecniche/luce.md#sagome-dombra-con-meno-triangoli) | scartata | Non buona |
| [Forma semplice per l'ombra della stanza](tecniche/luce.md#forma-semplice-per-lombra-della-stanza) | nel porto di prova | Buona |
| [Ombre del sole un gradino meno morbide di giorno](tecniche/luce.md#ombre-del-sole-un-gradino-meno-morbide-di-giorno) | nel porto di prova | Buona con riserva |
| [Sabbia senza i conti che non si vedono](tecniche/superfici.md#sabbia-senza-i-conti-che-non-si-vedono) | in gioco | Buona |
| [Erba: meno lavoro per ciò che non si vede](tecniche/piante.md#erba-meno-lavoro-per-ciò-che-non-si-vede) | in gioco | Non ancora giudicabile |
| [Pini sfumati senza colorare il nascosto](tecniche/piante.md#pini-sfumati-senza-colorare-il-nascosto) | nel porto di prova | Buona |
| [Pini a bordo netto con FSR 2](tecniche/piante.md#pini-a-bordo-netto-con-fsr-2) | nel porto di prova | Buona |
| [Foglie ritagliate sulla forma](tecniche/piante.md#foglie-ritagliate-sulla-forma) | nel porto di prova | Buona |
| [Versioni per la distanza con le espressioni](tecniche/wren.md#versioni-per-la-distanza-con-le-espressioni) | in prova | Buona con riserva |
| [Solo le espressioni del viso che si usano](tecniche/wren.md#solo-le-espressioni-del-viso-che-si-usano) | nel porto di prova | Buona |
| [Immagini di spada e fodero a metà lato](tecniche/wren.md#immagini-di-spada-e-fodero-a-metà-lato) | nel porto di prova | Buona |
| [Ombra leggera per le lanterne](tecniche/wren.md#ombra-leggera-per-le-lanterne) | in prova | Non ancora giudicabile |
| [Palo di paglia che si piega sotto la spada](tecniche/fisica.md#palo-di-paglia-che-si-piega-sotto-la-spada) | nel porto di prova | Da giudicare |
| [Dissolvenza in lontananza](tecniche/fluidita.md#dissolvenza-in-lontananza) | in gioco | Buona |
| [Stesso punto di misura per i livelli di dettaglio](tecniche/fluidita.md#stesso-punto-di-misura-per-i-livelli-di-dettaglio) | in gioco | Buona come correzione di un difetto |
| [Cambio in dissolvenza fra modello vicino e lontano](tecniche/fluidita.md#cambio-in-dissolvenza-fra-modello-vicino-e-lontano) | in gioco | Buona per l'immagine, quasi neutra per i tempi |
| [Scambio di terra con le raccolte svuotate](tecniche/fluidita.md#scambio-di-terra-con-le-raccolte-svuotate) | in gioco | Buona per i file in memoria, da confermare sul PC |
| [Vernici di una terra preparate in caricamento](tecniche/fluidita.md#vernici-di-una-terra-preparate-in-caricamento) | in gioco | Buona per le vernici preparate in gioco |
| [Effetti preparati in caricamento](tecniche/fluidita.md#effetti-preparati-in-caricamento) | in gioco | Non ancora giudicabile |
| [Terreno: un passaggio dove il suolo è uniforme](tecniche/fluidita.md#terreno-un-passaggio-dove-il-suolo-è-uniforme) | in gioco | Buona, guadagno piccolo |
| [Terreno: solo gli strati che si vedono](tecniche/fluidita.md#terreno-solo-gli-strati-che-si-vedono) | in gioco | Buona |
| [Memoria del suolo](tecniche/fluidita.md#memoria-del-suolo) | in gioco | Buona con riserva, solo dall'alto |
| [Compressione BC7 delle texture dei modelli](tecniche/fluidita.md#compressione-bc7-delle-texture-dei-modelli) | in gioco | Buona per la memoria |
| [Modello leggero ricavato da quello ricco](tecniche/fluidita.md#modello-leggero-ricavato-da-quello-ricco) | in gioco | Buona per l'immagine, costa in triangoli e memoria |
| [Facce che nessuno vede](tecniche/fluidita.md#facce-che-nessuno-vede) | in gioco | Buona per l'immagine, guadagno trascurabile |
| [Atlante dei riflessi a 8 posti](tecniche/fluidita.md#atlante-dei-riflessi-a-8-posti) | nel porto di prova | Buona per la memoria, manca il numero finale |
| [Texture caricate solo quando servono](tecniche/fluidita.md#texture-caricate-solo-quando-servono) | in prova | Promettente, non ancora adottabile |
| [Regista del fotogramma](tecniche/fluidita.md#regista-del-fotogramma) | in prova | Non adottata per ora |
| [Lontananza in cartolina](tecniche/fluidita.md#lontananza-in-cartolina) | in prova | Non buona allo stato attuale |
| [Grafica automatica](tecniche/fluidita.md#grafica-automatica) | spenta | Non ancora giudicabile |
| [Bordi pieni, colori su un quarto dei punti](tecniche/fluidita.md#bordi-pieni-colori-su-un-quarto-dei-punti) | spenta | Veloce ma peggiora l'immagine, resta spenta |
| [Scelta pianta per pianta sulla scheda grafica ("setaccio")](tecniche/fluidita.md#scelta-pianta-per-pianta-sulla-scheda-grafica-setaccio) | spenta | Non ancora giudicabile |
| [Precisione di calcolo adattiva (VRS)](tecniche/fluidita.md#precisione-di-calcolo-adattiva-vrs) | scartata | Non buona |
| [Altre prove di alleggerimento](tecniche/fluidita.md#altre-prove-di-alleggerimento) | scartata | Non buone |
| [Passare a Godot 4.8 per il caricamento delle texture](tecniche/fluidita.md#passare-a-godot-48-per-il-caricamento-delle-texture) | scartata | Non buona per ora |
| [Ombre leggere delle stanze](tecniche/fluidita.md#ombre-leggere-delle-stanze) | nel porto di prova | Buona sui triangoli, da confermare in fps |
| [Il sole basso non ridisegna ciò che è già al buio](tecniche/fluidita.md#il-sole-basso-non-ridisegna-ciò-che-è-già-al-buio) | nel porto di prova | Da tenere |
| [Copie per le ombre che nessuno legge](tecniche/fluidita.md#copie-per-le-ombre-che-nessuno-legge) | nel porto di prova | Buona |
| [Muri che nascondono nel porto](tecniche/fluidita.md#muri-che-nascondono-nel-porto) | nel porto di prova | Buona |
| [Cittadina che si carica da vicino](tecniche/fluidita.md#cittadina-che-si-carica-da-vicino) | nel porto di prova | Buona, in grigio |
| [Ombre leggere delle piante basse](tecniche/fluidita.md#ombre-leggere-delle-piante-basse) | nel porto di prova | Buona, guadagno piccolo, immagine da guardare |
| [Ombra del ciuffo lontano sui ciuffi a mezza distanza](tecniche/fluidita.md#ombra-del-ciuffo-lontano-sui-ciuffi-a-mezza-distanza) | nel porto di prova | Buona |
| [Piante ferme nell'ombra delle lanterne](tecniche/fluidita.md#piante-ferme-nellombra-delle-lanterne) | nel porto di prova | Guadagno piccolo ma misurato |
| [Stanze lontane fuori dall'ombra del sole](tecniche/fluidita.md#stanze-lontane-fuori-dallombra-del-sole) | nel porto di prova | Buona |
| [Livelli di dettaglio per rocce con le UV spezzate](tecniche/fluidita.md#livelli-di-dettaglio-per-rocce-con-le-uv-spezzate) | scartata | Non buona |
| [Vento spento sulle foglie lontane](tecniche/fluidita.md#vento-spento-sulle-foglie-lontane) | nel porto di prova | Buona, ma piccola |
| [Vento delle piante con l'orologio del mare](tecniche/fluidita.md#vento-delle-piante-con-lorologio-del-mare) | nel porto di prova | Buona |
| [Fili d'erba con meno tratti](tecniche/fluidita.md#fili-derba-con-meno-tratti) | nel porto di prova | Buona |
| [FSR 2 al 67% e scheda Prestazioni](tecniche/fluidita.md#fsr-2-al-67-e-scheda-prestazioni) | in gioco | Buona, adottata |
| [Limite a 30 fotogrammi al secondo](tecniche/fluidita.md#limite-a-30-fotogrammi-al-secondo) | in gioco | Buona per chi vuole un ritmo costante |
| [Piante piccole fuori dall'ombra del cielo aperto](tecniche/fluidita.md#piante-piccole-fuori-dallombra-del-cielo-aperto) | nel porto di prova | Buona, guadagno piccolo |
| [Luci delle stanze a metà memoria e tetto per il porto](tecniche/fluidita.md#luci-delle-stanze-a-metà-memoria-e-tetto-per-il-porto) | in gioco | Buona per la memoria, da confermare in fps |
| [Ruvidità e occlusione in formato leggero](tecniche/fluidita.md#ruvidità-e-occlusione-in-formato-leggero) | in gioco | Buona per la memoria |
| [Texture intere solo da vicino](tecniche/fluidita.md#texture-intere-solo-da-vicino) | in prova | Da rivedere |
| [Stanza finta dietro le finestre](tecniche/fluidita.md#stanza-finta-dietro-le-finestre) | in gioco | Da tenere |
| [Modelli letti dal disco solo quando si vedono](tecniche/fluidita.md#modelli-letti-dal-disco-solo-quando-si-vedono) | in gioco | Buona |
| [Ardesie e ceste semplificate da lontano](tecniche/edifici.md#ardesie-e-ceste-semplificate-da-lontano) | nel porto di prova | Buona contro il tremolio; effetto sulla fluidità non misurato |
| [Un solo lettore audio per tutte le tende](tecniche/suono.md#un-solo-lettore-audio-per-tutte-le-tende) | in gioco | Non ancora giudicabile |

## Scartate

Non rifarle senza un motivo nuovo: il perché è nella scheda.

- Gradoni e sponde prefabbricati nel torrente: in [Torrente a pozze e salti](tecniche/acqua.md#torrente-a-pozze-e-salti)
- Settimo strato di ghiaia nel terreno: in [Torrente a pozze e salti](tecniche/acqua.md#torrente-a-pozze-e-salti)
- [Acqua a strati dipinti](tecniche/acqua.md#acqua-a-strati-dipinti)
- [Velo bagnato solo su chi si può bagnare](tecniche/acqua.md#velo-bagnato-solo-su-chi-si-può-bagnare)
- Striscia di nuvole cotta attorno all'orizzonte: in [Nuvole che vivono](tecniche/cielo.md#nuvole-che-vivono)
- [Sagome d'ombra con meno triangoli](tecniche/luce.md#sagome-dombra-con-meno-triangoli)
- Luce in pelle e capelli di Wren, piume e ali: in [Luce che attraversa i materiali](tecniche/luce.md#luce-che-attraversa-i-materiali)
- [Luce morbida cotta nei modelli](tecniche/luce.md#luce-morbida-cotta-nei-modelli)
- [Macchie di sole sotto le chiome](tecniche/luce.md#macchie-di-sole-sotto-le-chiome)
- [Ombre che si allargano con la distanza](tecniche/luce.md#ombre-che-si-allargano-con-la-distanza)
- [Strati di luce salvati senza schermo](tecniche/luce.md#strati-di-luce-salvati-senza-schermo)
- Coni, tessellazione e ritaglio dei bordi: in [Rilievo vero delle superfici](tecniche/superfici.md#rilievo-vero-delle-superfici)
- [Pennellate ancorate in lontananza](tecniche/superfici.md#pennellate-ancorate-in-lontananza)
- [Sfaccettature nella normale](tecniche/superfici.md#sfaccettature-nella-normale)
- [Filtro Kuwahara sulle texture](tecniche/superfici.md#filtro-kuwahara-sulle-texture)
- [Filo chiaro dipinto sugli spigoli](tecniche/superfici.md#filo-chiaro-dipinto-sugli-spigoli)
- [Corteccia da immagine generata o da scansione pura](tecniche/piante.md#corteccia-da-immagine-generata-o-da-scansione-pura)
- QuadriFlow per la testa: in [Topologia MakeHuman adattata al volto](tecniche/wren.md#topologia-makehuman-adattata-al-volto)
- DiffLocks (capelli da una foto): in [Capelli guidati dalla tavola](tecniche/wren.md#capelli-guidati-dalla-tavola)
- Pennellata d'inchiostro sui colpi: in [Memoria della posa (animazione viva)](tecniche/animazioni.md#memoria-della-posa-animazione-viva)
- Volume alle articolazioni (dual quaternion): in [Memoria della posa (animazione viva)](tecniche/animazioni.md#memoria-della-posa-animazione-viva)
- [Precisione di calcolo adattiva (VRS)](tecniche/fluidita.md#precisione-di-calcolo-adattiva-vrs)
- [Altre prove di alleggerimento](tecniche/fluidita.md#altre-prove-di-alleggerimento)
- [Passare a Godot 4.8 per il caricamento delle texture](tecniche/fluidita.md#passare-a-godot-48-per-il-caricamento-delle-texture)
- [Livelli di dettaglio per rocce con le UV spezzate](tecniche/fluidita.md#livelli-di-dettaglio-per-rocce-con-le-uv-spezzate)
- [Addon e strumenti di Blender non adottati](tecniche/blender.md#addon-e-strumenti-di-blender-non-adottati)
- HairMesh: in [Addon e strumenti di Blender non adottati](tecniche/blender.md#addon-e-strumenti-di-blender-non-adottati)
- Marionette (Animatica): in [Addon e strumenti di Blender non adottati](tecniche/blender.md#addon-e-strumenti-di-blender-non-adottati)
- Sculta: in [Addon e strumenti di Blender non adottati](tecniche/blender.md#addon-e-strumenti-di-blender-non-adottati)
- [Tavola illustrata sfocata come disposizione](tecniche/blender.md#tavola-illustrata-sfocata-come-disposizione)
- [Oggetti sospesi cercati nella scena](tecniche/strumenti.md#oggetti-sospesi-cercati-nella-scena)

<!-- indice:fine -->

## Trovate, non ancora provate

- **Tre addon di Blender per le animazioni** (Bone Animation Copy Tool, Trajectory Anim, In-Place Animation Tool), rimandati da Valerio a quando riprendono le animazioni: [schede e ordine di prova](ricerche/skill-video-e-addon/README.md#da-provare-quando-riprendono-le-animazioni).
- **Visibilità calcolata prima per le terrazze di The Narrows** (idea nostra, non provata): fuori dal gioco si calcola che cosa si vede da ogni terrazza e in gioco si spegne il resto, comprese le ombre che nessuno raccoglie. Diversa dall'occlusione del motore, che a Eight Vales non ha reso (E-74). Da misurare: millisecondi, memoria degli elenchi, nessun oggetto che sparisce a vista. Richiesta R-022.
- **Skill nostra per i prompt Higgsfield** e **script per alleggerire le basi generate** (UV nuove, cottura, confronto a schermate): [skill per Blender e Higgsfield](ricerche/skill-blender-higgsfield/README.md).
- **Accordo di fase dei piedi** al ritorno al passo e **tetto alla velocità di rotazione delle ossa** (`LimitAngularVelocityModifier3D`): [animazioni](ricerche/animazioni/README.md).
- **Cottura da alto a basso e normali pesate con forza delle facce:** [modellazione](ricerche/modellazione-blender/README.md).
- **Vento spento da lontano, pini netti con FSR 2, lanterne ferme, memoria con priorità, texture a campione:** [altre tecniche degli studi, 2/1/2027](ricerche/alleggerimento/tecniche-nuove-2027-01-02.md).
- **Ombre del porto con metà letture e stesso bordo, vento delle foglie calcolato nel mondo, ombra del cielo aperto tenuta ferma, immagini di servizio in DXT1, foglie lette meno fini:** [secondo giro, 2/1/2027](ricerche/alleggerimento/tecniche-nuove-giro-2-2027-01-02.md).
- **Dettaglio dei modelli scelto sui punti disegnati con FSR 2, materiali condivisi, sagome che nascondono e folla a tre livelli per la cittadina, programmi grafici preparati prima delle zone:** [terzo giro, 2/1/2027](ricerche/alleggerimento/tecniche-nuove-giro-3-2027-01-02.md). Ordine delle prove di tutti i giri: [scaletta](ricerche/alleggerimento/scaletta-prove.md).
- **Confronto alla cieca delle scale di disegno in QHD:** [alleggerimento](ricerche/alleggerimento/README.md).
Qui sta solo il riassunto: fonti e dettagli sono nelle ricerche.

- **Sfumatura scura alla base** di muri e rocce: [sesto giro](ricerche/video-youtube/README.md#sesto-giro-26122026-blender-con-claude-higgsfield-material-maker).
- **Dai video di YouTube** ([cinque giri](ricerche/video-youtube/README.md)): testa che guida la svolta e corpo che si inclina nei quadrupedi; limite di allungamento delle zampe; vento con due rumori; fili d'erba allargati quando sono di taglio; nemici che si danno il turno per attaccare; capelli di Wren con ossa a molla; luce ambiente morbida cotta nella texture di un paesano; Godot MCP Runtime su una copia del progetto; ombre illuminate dal cielo con rimbalzo caldo, invece del colore piatto; controllo dei valori in bianco e nero contro la tavola; composizione dei borghi con punti di riferimento e sagome che guidano; schiuma d'acqua che resta e svanisce; detriti e strati sulle pareti di roccia; vento a tre scale sugli alberi; cortecce a placche da una sola altezza per specie, con radici e rilievo nella mesh; margine di griglia nei kit modulari.
- **Poly Haven** ([addon valutati](ricerche/addon-blender/README.md)): altezza, normali e rugosità libere (CC0) come base, con il colore ridipinto da noi. L'addon non serve.
- **Particelle che rimbalzano ed erba scelta dalla scheda grafica**: [classifica con stime](tech/tecniche-nuove-rendering-2026-12.md).
- **Altre ricerche:** [tecniche Godot](tech/ricerca-tecniche-godot-2026-12.md), [salto grafico](tech/salto-grafico-godot-4.7.md), [acqua, cielo e meteo](ricerche/acqua-cielo-meteo/README.md), [castelli](ricerche/castelli-ambienti/README.md), [licenze dei modelli 3D](ricerche/licenze-modelli-3d/README.md).
