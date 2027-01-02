# Maree del porto: misure e piano

2/1/2027. Chiesto da Valerio (chat del progetto, 11:44, 11:46 e 11:52 UTC): progettare le maree durante la giornata, con video in grigio, mappe e misure; verificare che cosa finisce sott'acqua; calcolare l'entità in modo realistico. **Stato: ampiezza media (2,1 m) scelta da Valerio il 2/1/2027 alle 12:42 UTC, D-141. Il passo 2 è nel gioco, spento:** ogni passo entra spento finché Valerio non lo approva.

**In breve:** marea di 2,1 m nei giorni di marea viva e 1,2 m in quelli di marea morta, misurata su uno stretto vero. Il porto la regge quasi com'è: vanno spostate poche cose, nessuna stanza finita si allaga.

- Mappe: [marea-mappe](../../../production/qa/evidence/narrows-porto/marea-mappe-2027-01-02.jpg). Sezioni: [marea-sezioni](../../../production/qa/evidence/narrows-porto/marea-sezioni-2027-01-02.jpg). Orari: [marea-orari](../../../production/qa/evidence/narrows-porto/marea-orari-2027-01-02.jpg). Fotogrammi: [marea-video](../../../production/qa/evidence/narrows-porto/marea-video-2027-01-02.jpg).
- Video in grigio: `/mnt/project-files/porto-narrows/maree/`. Si rigirano da [prototypes/maree](../../../prototypes/maree/README.md).
- Misure: `python3 tools/blender/narrows_porto/zone/marea.py CARTELLA`.

## Quanto è grande

La marea non dipende dal porto ma dal mare che ha intorno, e sulle coste atlantiche va da meno di un metro a oltre dodici. Perciò non si calcola dalla nostra mappa: si prende da un posto vero che le somiglia. Le ampiezze sono misure dei mareografi; l'escursione viva è 2 × (luna + sole), la morta 2 × (luna - sole).

| Luogo vero | Perché somiglia | Luna (M2) | Sole (S2) | Viva | Morta |
| --- | --- | --- | --- | --- | --- |
| Swanage, Dorset | Baia sotto le scogliere | 0,37 m | 0,19 m | 1,1 m | 0,4 m |
| Lerwick, Shetland | Isola atlantica con uno stretto davanti al porto | - | - | 1,6 m | 0,8 m |
| **Lymington, stretto di Wight** | **Stretto fra un'isola e la costa** | **0,82 m** | **0,25 m** | **2,1 m** | **1,2 m** |
| West Bay, Dorset | Vicino a Lyme Regis, modello del nostro molo | 1,14 m | 0,50 m | 3,3 m | 1,3 m |
| Port Isaac, Cornovaglia | Porto di pescatori che va in secca | 2,46 m | 0,88 m | 6,7 m | 3,2 m |

Fonti: [Channel Coastal Observatory, tavole 2026](https://coastalmonitoring.org/realtimedata/TidePredictions2026.pdf) per tutti tranne Lerwick; [porto di Lerwick](https://www.lerwick-harbour.co.uk/operations/navigation). Periodi: fra due alte passano 12 ore e 25 minuti, il giorno di marea dura 24 ore e 50 ([NOAA](https://oceanservice.noaa.gov/education/tutorial_tides/tides05_lunarday.html)).

**Scelta proposta: Lymington, con le sue ampiezze vere.** Oltre alla somiglianza lo dicono due prove indipendenti già nel porto:

1. **I segni sulla roccia.** Alghe e balani sono già disegnati fino a +0,52 m sui massi e +0,92 m sul muro in ombra. Con Lymington l'alta va da +0,18 a +0,67 m: quei segni sono dove devono stare. Con West Bay l'alta viva arriverebbe a circa +1,2 m e andrebbero rifatti.
2. **La cantina e la stiva.** I pavimenti sono a +0,80 e +0,81 m: chi li ha costruiti li ha messi appena sopra l'alta viva.

La quota media è nostra: -0,40 m, 10 cm sotto il mare fermo di oggi (-0,30). Così l'alta viva resta 13 cm sotto la cantina. Semplificazione: la curva vera di Lymington è deformata dai bassi fondali; noi usiamo solo luna e sole.

| Mare | Quota | Profondità sulla spiaggia | Terra asciutta a bassa quota |
| --- | --- | --- | --- |
| Alta viva | +0,67 m | circa 60 cm | 710 m² |
| Alta morta | +0,18 m | circa 13 cm | 1.600 m² |
| Oggi, fermo | -0,30 m | asciutta | 4.800 m² |
| Bassa morta | -0,98 m | asciutta | 6.000 m² |
| Bassa viva | -1,47 m | asciutta | 6.700 m² |

Aree dentro la mappa delle tavole, fra -2,5 e +2,2 m.

## La nave, la barca, il guado

**La nave.** Una marea di tutti i giorni non la solleva: sott'acqua ci finisce solo la roccia, di 17 cm. La chiglia è circa a -0,9 m; vuota una nave così pesca 2,5-3 m (stima), quindi serve il mare a +1,6…+2,1 m: un'alta viva d'equinozio più una mareggiata che spinge l'acqua in alto di circa un metro. È arrivata così, una notte sola, e nessuna marea normale se la riprende. È il motivo per cui è ancora lì.

**La barca sotto la gru.** La gru solleva la cesta dalla stiva, non la barca: quindi la barca deve arrivarci da sola, e oggi non può. Pesa circa 1,5 t con il carico (stima) e poggia su puntelli a 36 cm da terra: galleggia solo con il mare a +0,76 m, che non arriva mai. **Abbassata di 30 cm**, con la chiglia sulla sabbia e i puntelli fissati ai fianchi come fanno le barche vere, galleggia da +0,46 m: entra con l'alta viva, si posa quando l'acqua scende, la gru la scarica all'asciutto, riparte con l'alta dopo. Nei giorni di marea morta resta ferma a terra, come nei porti veri.

**Il guado.** È la scoperta più utile per il gioco. Fra spiaggia e nave il punto più fondo è a -1,60 m. Con il mare sotto -0,40 si passa a piedi; la zattera pesca 40 cm e galleggia con il mare sopra -0,45. **Uno dei due passaggi è sempre aperto:** guado per metà del tempo, zattera per poco più di metà, mai nessuno dei due. Sulla secca si sale a piedi dalla punta a sud della prua (x -36, z 13), dove nessun gradino supera 30 cm; altrove il bordo è una parete di circa 1,8 m. Da provare con Wren e con le onde.

## Che cosa finisce sott'acqua

Controllati tutti i modelli finiti e le piante seminate fra il mare di oggi e l'alta viva. Nessuna pianta di terra sta sotto +0,65 m.

### Va bene che si bagni

| Cosa | Con l'alta viva | Perché va bene |
| --- | --- | --- |
| Spiaggia, circa 2.400 m² | 60 cm d'acqua | È sabbia di marea. Wren cammina piano; si esce da scala e scivolo |
| Roccia della secca, pozze, alghe | 17 cm | Le alghe sono già nella fascia giusta; le pozze si riempiono davvero |
| Fianchi della nave, timone, campo fra i due pezzi | 15-20 cm alla base | Lo scafo è fatto per stare in acqua |
| Cengia fra banchina e cantina | 17 cm | Si passa con i piedi a bagno; sotto ci sono 3-9 m, quindi con mare grosso diventa pericolosa |
| Muro della banchina, base della torre, scivolo, scala sull'acqua | 70 cm in più | Pietra di mare; la scala ha i gradini che scendono sotto |
| Massi e ciottoli della spiaggia | fino a metà | Hanno già alghe e patelle |
| Barca della cantina | sale con l'acqua | Va fatta galleggiare |
| Pali della fune e anelli d'ormeggio | la fune resta fuori | Gli anelli, da +1,16 m, servono proprio a questo |

### Va spostato o cambiato

| Cosa | Problema | Proposta |
| --- | --- | --- |
| Barca a vela sotto la gru | Mezza sommersa ma ferma: sembra un errore | Abbassarla di 30 cm e farla galleggiare; la gru segue il fondo della stiva |
| Pontiletto sulla spiaggia (piano a +0,26 m) | 41 cm sott'acqua | Alzare il piano a circa +0,95 m, con due gradini verso la sabbia |
| Approdo della zattera sulla secca (+0,50 m) | 17 cm sott'acqua | Alzarlo a circa +0,95 m, con un gradino verso la roccia |
| Zattera e comandi per chiamarla | Oggi a quota fissa (+0,30 m) | Sale e scende con il mare, da +0,15 a +1,27 m; scaletta corta sui due approdi per le basse |
| Punto di partenza «Spiaggia» | Con l'alta viva Wren comincia con l'acqua alle cosce | Si parte con la bassa, oppure in cima alla scala. Il punto di partenza di trama resta aperto |

### Al limite, da guardare con le onde

| Cosa | Margine sull'alta viva | Proposta |
| --- | --- | --- |
| Pavimento della cantina (+0,80 m): sale, casse, botti | 13 cm | Nessuno spostamento; il sale sta già in fondo. Controllare l'onda alla bocca |
| Pavimento della stiva (+0,81 m): botti, nasse, sacchi di sale | 14 cm | Alzare i sacchi di sale su un'asse: costa poco ed è ciò che farebbe un pescatore |
| Ceste, reti e attrezzi sulla cengia (+0,50 m) | 17 cm sotto | Solo gli appoggi si bagnano (0,2 m²): si lascia |

### Zone ancora da costruire

- **Molo:** piano a +2,6 m, sempre asciutto. All'attracco il fondo è a -4,9 m e sulla rotta a -4,5: una nave che pesca 3,5 m entra per il 79% del tempo e deve aspettare l'acqua nelle basse, come nei porti veri. All'attracco con la bassa viva restano 3,43 m: **scavare 30 cm in più**, prima dei modelli.
- **Saline:** le vasche sono a +1,2 m, sopra ogni alta. L'acqua entra con l'alta viva in un bacino con la chiusa a circa +0,4 m e si solleva con il bilanciere già previsto. La marea dà senso a chiuse e bilanciere.
- **Mulino:** nessun effetto.

## Le ore del giorno

Il livello è una formula della data e dell'ora: niente da salvare, e dopo un riposo il mare è già giusto.

`mare = -0,40 + 0,822 cos(2π t / 12,42) + 0,245 cos(2π t / 12)`, con `t` in ore dalle 18:45 del giorno 0.

| Giorno | Alba | Mezzogiorno | Tramonto | Notte |
| --- | --- | --- | --- | --- |
| 0, marea viva | alta 6:25 | **bassa 12:35** | **alta 18:45** | bassa |
| 3 | alta 8:25 | bassa 14:35 | alta 20:45 | bassa 2:15 |
| 7, marea morta | bassa 5:40 | alta 12:00 | bassa 18:15 | alta |
| 11 | alta 3:45 | bassa 10:00 | alta 16:10 | bassa 22:25 |

In un porto vero le grandi maree cadono sempre circa alla stessa ora: la somma luna più sole lo fa da sola. Qui la regola è **le grandi secche a mezzogiorno, l'acqua piena al tramonto**: le due luci che il porto ha già mostrano i due estremi.

**Quanto dura.** Il ciclo giorno e notte nel gioco finale non è deciso (D-103). La marea funziona comunque:

| Se… | La marea… |
| --- | --- |
| le ore restano ferme | è fissa per ogni luce: mezzogiorno in secca, tramonto pieno |
| il tempo passa quando si riposa | cambia a ogni riposo |
| le ore scorrono, giorno di 24 minuti | da alta a bassa in 6 minuti; al massimo 9 mm al secondo |
| le ore scorrono, giorno di 48 minuti (consigliato) | da alta a bassa in 12 minuti; al massimo 4,5 mm al secondo |

La spiaggia è quasi piana: l'acqua la copre tutta in pochi minuti. Va resa leggibile prima che arrivi: i rivoli che tornano, il suono, la riga bagnata.

## A che cosa serve nel gioco

- **Esplorare:** con la bassa si arriva alla nave a piedi e si scoprono circa 1.900 m² in più di oggi.
- **Scegliere l'ora:** la barca si scarica in secca, la nave arriva al molo con l'acqua piena. Un avviso naturale è la riga bagnata sul muro.
- **Combattere:** con l'acqua oltre 55 cm non si corre. Con l'alta la spiaggia cambia gioco senza cambiare mappa.
- **Mai punire:** nessuno resta chiuso fuori. L'acqua sale al massimo di 54 cm per ora di gioco e da ogni punto si esce a piedi, in zattera o dalle scale.

## Che cosa va reso mobile nel codice

| Parte | Oggi | Serve |
| --- | --- | --- |
| Livello del mare | Scritto una volta in ogni materiale da `HarbourSea.tell()`; costante `data["mare"]` in `narrows_porto.gd`, copia in `harbour_rain.gd` | Un valore unico per tutti gli shader, cambiato da un solo nodo |
| Caduta in acqua e ultimo punto asciutto | Da `data["mare"]` | Dal livello vero; il punto asciutto va ricontrollato quando l'acqua sale |
| Onde (`zone_mare.bin`: arrivo, altezza, rottura) | Calcolate per un solo livello, con la spiaggia piana a 0 | Cinque mappe a livelli diversi, mescolate ogni pochi secondi in una sola immagine: per punto non si legge niente in più. Circa 2,5 MB. La spiaggia va letta dal modello vero |
| Distanza dalle pareti (`zone_sponde.bin`) | Un livello | Stesse cinque quote |
| Mano d'acqua sulle pietre (`HarbourSea.wet()`) | Data all'avvio a ciò che il mare di oggi raggiunge | Data a ciò che l'alta viva raggiunge, accesa solo vicino al pelo dell'acqua. **Rischio maggiore:** è già la parte più cara dell'acqua, 1,8-5,9 ms |
| Sabbia e roccia scoperte | Asciugano in 17 secondi dopo l'onda | Secondo bagnato, lento, dalla stessa formula: da quanto tempo il mare è sceso sotto quel punto |
| Barche, zattera, fune | Ferme o a quota fissa; `carry()` regge quattro cose | Corpi che salgono e si posano; la gru prende da lì il fondo della stiva |
| Suoni delle onde | Posti fissi | Seguono la riva |
| Ombre precalcolate del sole | Non leggono il mare | Niente, salvo togliere barca e zattera dalle cose ferme |

Il livello da solo non costa. Gli fps vanno misurati alla spiaggia e alla secca in alta e in bassa; non li ho stimati.

## Piano

Ogni passo si può fermare lì, e il gioco resta intero.

1. **Ampiezza:** scelta, D-141. Fatto.
2. **Fatto, spento ([come si prova](#passo-2-come-si-prova)). Livello unico e marea ferma per ogni luce**, spenta finché Valerio non dice di accenderla: mezzogiorno in secca, tramonto pieno. Caduta, guado, piogge e suoni seguono il livello. Prove: un passaggio sempre aperto fra spiaggia e nave, cantina e stiva asciutte, nessun luogo di partenza sott'acqua.
3. **Fatto, spento ([come è fatto](#passo-3-che-cosa-segue-lacqua)). Cose che galleggiano e approdi:** barca sotto la gru, zattera con la sua fune, pontiletto e approdo più alti. Restano la barca della cantina e l'asse sotto i sacchi di sale.
4. **Prossimo passo. Onde e bagnato a ogni livello:** cinque mappe, mano d'acqua solo dove serve, sabbia che asciuga piano. Confronto con foto vere di una riva in secca. Misura sul PC prima e dopo: se gli fps calano si alleggerisce prima di andare avanti.
5. **Marea che si muove:** con le ore, oppure con il riposo, secondo la scelta sul giorno e la notte.
6. **Segni di vita:** rivoli, granchi e uccelli sulla secca, pescatori che lavorano con la bassa, saline e navi che seguono l'acqua.

I passi 2 e 3 sono lavori piccoli, il 4 è il più grande. Lo scavo di 30 cm all'attracco va fatto **prima** dei modelli del molo.

## Passo 2: come si prova

[Immagini](../../../production/qa/evidence/narrows-porto/marea-nel-gioco-2027-01-02.jpg): spiaggia, guado e nave, oggi e con la marea.

- **Nel gioco:** tasto **Y** per accendere e spegnere, **H** per cambiare luce. Da riga di comando `-- tide=1`, con qualunque strumento che apre il porto. Viste per le misure: `tools/godot/harbour_tide_views.json`.
- **Chi muove il mare:** `TideKeeper` (`tide_keeper.gd`) è l'unico che scrive `HarbourSea.level`; gli shader leggono il valore globale `sea_level`. Quote e luci stanno solo in `harbour_tide.json`. Con le ore che scorrono (J) il mare resta quello dell'ultima luce scelta: lo muove il passo 5.
- **Se l'acqua sale** dove Wren è stata, il punto in cui torna dopo una caduta passa al luogo asciutto più vicino. Un luogo con più di 20 cm d'acqua non si usa per partire: si va al più vicino all'asciutto.
- **Suoni:** onde e risacca si spostano dove arriva il mare. Con la piena la sabbia è tutta coperta e la risacca tace: restano le onde contro i muri.

Provato con Wren e i suoi comandi veri (`tests/integration/levels/test_harbour_tide_walk.gd`):

| Prova | Esito |
| --- | --- |
| Guado con la bassa, andata e ritorno | Si passa, con meno di 40 cm d'acqua. Per salire sulla secca serve un salto o un passo alto: nel tratto diretto (z 11,5) la roccia sale di circa 70 cm in mezzo metro |
| Guado fino a quando galleggia la zattera | Si passa ancora con il mare a -0,42, accanto all'approdo della zattera (z 3,8), dove il fondo è a -1,58. Fuori da lì ci sono buche fino a -1,7: chi ci finisce torna all'ultimo punto asciutto |
| Zattera con la piena | Attraversa, ma a quota fissa: il piano è 37 cm sott'acqua, da rifare nel passo 3 |
| Cantina e stiva con la piena | Pavimenti asciutti, con più di 10 cm di margine sul mare fermo |
| Luoghi di partenza, nelle due luci | Nessuno con più di 20 cm d'acqua; Cengia, Bocca della cantina, Secca e Relitto hanno 17 cm |

Dalle immagini, per i passi dopo: con la piena la barca sotto la gru e il pontiletto sono sommersi e fermi (passo 3); la schiuma fa righe parallele su tutta la spiaggia e la sabbia scoperta dalla bassa è subito asciutta (passo 4).

## Passo 3: che cosa segue l'acqua

**Dal 2/1/2027 la barca galleggia con il suo peso e quattro cime:** [mare-vivo.md](mare-vivo.md).

Si accende con la marea (Y, oppure `tide=1`); spenta, il porto è quello di sempre, con la barca sui cavalletti e gli approdi bassi. Codice in `zone/tide_works.gd`, modelli da `zone/marea_pezzi.py`.

| Cosa | Con la secca | Con la piena |
| --- | --- | --- |
| Barca sotto la gru | Chiglia sulla sabbia, coricata di 6 gradi sulla gamba verso il mare. Le gambe imbullonate ai fianchi sostituiscono i cavalletti, che l'acqua porterebbe via | Da +0,42 m galleggia dritta, con 40 cm di pescaggio; due cime la tengono all'anello del muro e a un piolo |
| Gru | La cesta scende fino alle assi della stiva, 30 cm più in basso di prima | Il fondo sale con la barca |
| Zattera | Sotto -0,45 m posa sul fondo e non parte: il guado è aperto | Ponte sempre 60 cm sopra l'acqua |
| Fune della zattera | Passa su una ruota in cima a ogni palo e finisce in una pietra appesa: la lunghezza è sempre la stessa, la tengono tesa le pietre | Uguale: le pietre salgono o scendono |
| Pontiletto e approdo | Fissi, piano a +0,95 m. Verso la zattera metà testata è scala: c'è un gradino ogni 20 cm, da +0,35 | Il piano resta 28 cm sopra il mare |

Gli approdi **non** galleggiano: sotto il pontiletto la sabbia è a 20-60 cm, e le botti di un pontile galleggiante poserebbero sul fondo per quasi tutta la marea.

## Passo 4: da dove si riparte

Altezze approvate da Valerio (D-148). Niente di questo passo è stato ancora scritto: qui sotto c'è ciò che si è letto nel codice, non ancora provato.

- **Obiettivo:** meno righe di schiuma con la piena; con la bassa, sabbia appena scoperta ancora bagnata.
- **Schiuma, causa probabile:** `mare.py` calcola la mappa del mare (arrivo dell'onda, altezza, quanto frange) una volta sola, per il mare a -0,30. Quando il livello cambia, `harbour_waves.gdshaderinc` corregge solo la profondità: le onde frangono dove frangevano prima, anche se ora lì l'acqua è fonda. Rimedio del piano: una mappa per ogni livello. Prima si prova con una sola, quella della piena. Attenzione: la mappa serve anche a Wren nell'acqua e ai suoni (`HarbourSea`).
- **Sabbia, causa probabile:** in `sabbia.gdshader` e `harbour_shore.gdshaderinc` il bagnato viene solo dall'ultima onda e dall'altezza sul mare di adesso. Manca il ricordo della piena: serve una fascia fra il livello di adesso e quello dell'ultima piena, più scura in basso e asciutta in alto, che a marea spenta valga zero. Foto vere di una riva in secca prima di scegliere i valori.
- **Lavori vicini:** la PR 1122 («Rendere viva la sabbia») cambia `sabbia.gdshader`, `harbour_sand.gd` e `narrows_porto.gd`: partire da lì o aspettare che sia unita. Il passo 3 (barche) parte dal ramo della PR 1120. Il molo si sposta (D-146) e chi lo fa rigenera `ampliamento_mare.bin` e `ampliamento_sponde.bin`: le mappe per livello dell'ampliamento si fanno dopo.
- **Prove:** stesse viste di `tools/godot/harbour_tide_views.json`, prima e dopo, con e senza `tide=1`; a marea spenta l'immagine non deve cambiare. Fps sul PC prima e dopo.

## Non verificato

- Onda su cantina, stiva e cengia: con le onde a ogni livello, passo 4.
- Peso della barca e pescaggio della nave: stime.
- Nessuna misura di fps.
