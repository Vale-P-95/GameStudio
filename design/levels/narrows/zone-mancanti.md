# Zone mancanti del porto: revisione critica e proposta

2/1/2027. Chiesto da Valerio (chat del progetto, 00:07 UTC): che cosa manca della mappa, revisione critica, tavole, poi modelli. Parte da D-087 e da [revisione-e-ampliamento.md](revisione-e-ampliamento.md). **Stato: tavole e progetto approvati da Valerio il 2/1/2027 (D-132).** Il grigio percorribile non è ancora nel gioco: si costruisce e si fa giudicare prima dei modelli, come chiede D-087. Il punto di partenza di Wren non cambia.

Volumi: `tools/blender/narrows_porto/zone/ampliamento.py` scrive `ampliamento_grigio.json`, un file a parte; `zone_grigio.json` e `narrows_zone.tscn` non cambiano. Pianta: `/mnt/project-files/porto-narrows/zone-mancanti/pianta-annotata.jpg`.

## Che cosa manca

Controllato nei file della scena il 2/1/2027 (nodi `replaces` contro i pezzi del grigio), non giocando.

| Stato | Luoghi |
| --- | --- |
| Mai costruiti | Molo vecchio, saline, ciglio con il mulino |
| Solo disegnato sulla mappa in gioco | Brughiera sopra la locanda e a monte della pineta: in gioco è la cima piatta della rupe, a +34, senza accesso |
| Chiusi di proposito | Interno della veleria, deposito del sale, case 1 e 3; il portone della pineta, che si apre con le saline |
| Finiti | Cantina, cava, pineta, relitto e secca, orti, corderia, vedetta, cengia, discesa, torre, ponte |

## Revisione critica del progetto del 29 dicembre

| Difetto | Prova | Correzione |
| --- | --- | --- |
| Il mulino "si vede da ovunque": falso | Linee di vista sulla pianta: in x 70, z -78 le pale (cima a 15,5 m dal prato) si vedono da 4 dei 14 luoghi misurabili | A x 53, z -66,5: da 8 su 14, fra cui testa del molo, torre, veleria, orti, zattera e ponte del relitto. Restano coperti spiaggia, banchina e locanda |
| Il molo non ripara | Scendeva quasi dritto verso sud: la spiaggia restava aperta | Piega a ponente e chiude la baia; l'attracco sta sul lato interno |
| Il molo è un vicolo cieco | 77 m all'andata e 77 al ritorno, 26 s di corsa | Ci si va per il suo lavoro: in testa c'è il fuoco che guida le barche, da accendere con le fascine; all'attracco il carico delle navi; alla breccia la riparazione in corso. Il punto di arrivo in gioco non si tocca (Valerio, 2/1/2027) |
| Sale fatto solo dal sole | La rupe, alta 28 m, sta a ponente e toglie il sole del pomeriggio; il clima è umido | Il sole addensa la salamoia, il fuoco la finisce: casa con pentola e camino |
| La brughiera non serve a nulla | | Dà il ginestrone da bruciare alle saline e il miele alla locanda (muro delle api) |
| Scontro "in piano" fra vasche e passaggi di un metro | Spada a giro 2,1 m, capriola 4 m | Aia libera di 12 x 12 m; passaggi fra le vasche di 2 m; vasche profonde 20 cm, si attraversano |
| Il grano arriva in cima senza un mezzo | | Paranco dei sacchi: la stessa corda è la scorciatoia verso la locanda |
| Troppa scala, 23 m di dislivello | Una rampa sola sarebbe lunga e uguale | Tre rampe con due ripiani; dal primo si vedono tutte le saline |

## Le tre zone

Tavole: `assets/art/concept/environments/env_narrows_{molo,saline,ciglio}_*_01.jpg`; dove tavola e grigio non coincidono vale il grigio ([elenco](../../../assets/ai-generated/prompts/zone-mancanti-porto-2027-01-02.md)). I numeri sono quelli della pianta. Tempi calcolati a 6 m/s, non provati.

| | Molo vecchio | Saline | Ciglio, mulino, brughiera |
| --- | --- | --- | --- |
| Nel mondo | Ripara la baia, dà acqua profonda alle navi; partono ardesia e sale, arriva il grano | Danno il sale alla loggia e alla locanda | Il mulino macina per la locanda |
| Nel gioco | Imparare: guardare, saltare, scavalcare | Raccogliere, combattere in piano | Arrampicata lunga, orientarsi: si vede il mare da tutti i lati |
| Percorso | 77 m, 13 s: 1 segnale, 4 attracco, 2 breccia, 3 blocco, spiaggia | 177 m, 29 s: 5 scala, 6 vasche, 7 aia, 8 casa del sale, 9 sentiero a mare | 116 m, 19 s: 10 rampa oppure 11 parete, 13 api, 12 mulino, 14 paranco |
| Mosse | Salto di 1,8 m, scavalco di 0,9 m | Nessuna obbligata | Parete di 10 m con sosta a metà, oppure rampa a piedi; discesa con la corda |
| Se si sbaglia | Nella breccia si cade in acqua: il codice riporta all'ultimo punto asciutto | Nessuna caduta alta: parapetto lungo tutta la scala | Muretto sul bordo, aperto solo al paranco |
| Giro | Collega la spiaggia alle saline | Pineta, saline, spiaggia: chiude il lato di levante | Pineta, ciglio, locanda |
| Dove finisce il mondo | Acqua profonda | Acqua profonda | Muretto e ginestroni sul ciglio |

La piattaforma delle saline misura circa 1.300 m² contro gli 800 previsti: nel grigio si stringe o si accetta.

## Tetto di peso

Obiettivi da non superare, non misure. Base: 2.756 MB contati per il porto dopo l'alleggerimento, su un tetto di 3.300 (`riprese/memoria-video-porto.md`).

| Zona | Superfici nuove | Memoria video | Triangoli da vicino | Da lontano |
| --- | --- | --- | --- | --- |
| Molo | 3 da 2K | 50 MB | 150 mila | 10 mila |
| Saline | 4 da 2K | 65 MB | 180 mila | 12 mila |
| Ciglio | 4 da 2K e un foglio di flora | 75 MB | 200 mila | 15 mila |

- Una superficie 2K (colore e normali) pesa 10,7 MB. Il resto si riusa: pietra, ardesia, legno, tela, corda, roccia viva.
- Ogni zona è una scena a parte, caricata in sottofondo quando Wren si avvicina e tolta quando si allontana. Da lontano resta solo la versione leggera. Con tutte e tre caricate: 190 MB.
- **Rischio maggiore:** dalla testa del molo si vede tutto il porto insieme, e le onde della baia vanno ricalcolate. Ogni zona si misura sul PC prima di iniziare la successiva.

## Ordine

1. Giudizio di Valerio sulle tavole: avuto il 2/1/2027.
2. Grigio in Godot, in una scena separata, con Wren che prova percorsi, salti e telecamera.
3. Modelli: molo, saline, ciglio. Una misura sul PC fra l'uno e l'altro.

## Cosa si riusa e cosa è nuovo

| Zona | Si riusa dal porto | Si modella da zero |
| --- | --- | --- |
| Molo | Pietra di banchina, ardesia, tela, corda, massi, sacchi | Blocchi di granito, fascia di marea, segnale a fuoco, bitte, pile di ardesia, casotto, carriola |
| Saline | Roccia viva, pietrame, ardesia, legno | Roccia scavata dal mare, croste di sale, vasche, bilanciere, chiuse, casa del sale, pentola |
| Ciglio | Pietrame, corda, sacchi, pini | Mulino, paranco, arnie di paglia e muro, erica, brugo, ginestroni |

I modelli si fanno in Blender, senza spendere crediti. Se un pezzo organico richiede un modello 3D a pagamento, prima si dice il costo a Valerio.

## Che cosa fanno i luoghi veri, e come lo usiamo

Regola di Valerio (2/1/2027): ciò che si inserisce è sensato, funzionale e non messo a caso. Si reinterpreta, non si copia.

| Dal vero | Nel nostro gioco |
| --- | --- |
| Il Cobb di Lyme Regis nasce con massi tondi di spiaggia, portati a galla fra botti con l'alta marea; poi blocchi squadrati, tenuti da chiavi di quercia a coda di rondine e grappe di ferro; le burrasche lo aprono più volte ([museo di Lyme Regis](https://www.lymeregismuseum.co.uk/lrm/wp-content/uploads/2021/08/sea_defences_part_one_cobb_breakwater.pdf)) | Muro di epoche diverse: massi tondi in basso, blocchi squadrati sopra, riparazioni con chiavi di quercia. Alla breccia si vede il lavoro in corso |
| Nelle saline del nord il sole addensa, il fuoco finisce; prima pentole di piombo, poi di ferro chiodato; la forza della salamoia si prova facendo galleggiare un uovo ([Historic England](https://historicengland.org.uk/images-books/publications/iha-preindustrial-salterns/heag225-pre-industrial-salterns)) | Vasche, casa del sale, pentola di ferro chiodato, uova di terracotta |
| Nicchie per arnie di 30-45 cm, a sud o a levante per il sole del mattino; d'inverno un'asse le chiude ([voce Bee bole](https://en.wikipedia.org/wiki/Bee_bole)) | Muro delle api a sud. Le nicchie si fanno da 45 a 55 cm; una ha l'asse di chiusura appoggiata accanto |
| I primi mulini a torre girano il cappello con una lunga stanga fino a terra; tela grande col vento debole, piccola col vento forte ([mulini a torre](https://brewminate.com/tower-mills-since-the-thirteenth-century/)) | Stanga legata a uno dei dieci pali; una tela di riserva più piccola arrotolata alla porta |
| In Portogallo vasi di terracotta sulle pale suonano e avvisano il mugnaio quando cambia il tempo ([Salt of Portugal](https://saltofportugal.com/tag/windmills)) | Il mulino canta |

Mancano ancora le foto vere di moli, saline e mulini: Wikimedia Commons ha rifiutato le richieste anche al terzo tentativo. Si raccolgono prima dei modelli (D-106).

## Quattro elementi con un compito

Tavola: `env_narrows_zone_elementi_01.jpg`. Nessun legame con la trama, come per Hawserwood.

| Elemento | Nel mondo | Nel gioco | Come funziona davvero |
| --- | --- | --- | --- |
| **Stone floaters**, massi appesi alle botti (molo, lato calmo della breccia) | Così i pescatori portano le pietre per chiudere il varco | Spiegano la breccia e la mostrano da lontano | Masso da 1 m, circa 850 kg in acqua. Quattro botti da 500 litri ne reggono circa 1.700: galleggiano a metà |
| **Swell wrack**, alga inventata che si accende quando l'onda la muove | I pescatori la leggono prima di uscire: più brilla, più il mare è grosso | Di notte disegna il bordo di breccia e gradini: si vede dove finisce la pietra | Parente del fuco; la luce è quella del mare fosforescente vero. Segue le stesse onde del mare del gioco. Di giorno è un'alga qualunque |
| **Brine eggs**, uova di terracotta (ogni vasca) | Il salinaio sa quando raccogliere | Mostrano quale vasca è pronta, senza scritte: tre a galla, si raccoglie | Tre densità: 1,07, 1,13 e 1,19. L'acqua di mare è 1,03, la salamoia satura 1,20 |
| **Singing mill**, vasi sulle pale | Il mugnaio sente se il vento cresce o cambia, anche dentro | Il mulino si sente da spiaggia, banchina e locanda, dove non si vede | Il vento entra nella bocca e il vaso fischia; grandi gravi, piccoli acuti. Volume e ritmo seguono il vento del gioco |

Peso previsto: nessuna superficie in più. L'alga è una variante del fuco con un'emissione nello shader, senza luci vere; i suoni del mulino sono da fare nello studio audio.

## Nota di ripresa: il grigio percorribile

- **Stato:** volumi e percorsi pronti in `ampliamento_grigio.json` (343 pezzi, tre percorsi con le quote). Nessuna scena li carica.
- **Come si fa:** una scena nuova che eredita da `narrows_zone.tscn`, con uno script che estende `NarrowsZone` e aggiunge i pezzi ai dati prima di `_build()`. `narrows_zone.tscn` non si tocca.
- **Da sistemare nell'unione:** il portone della pineta (fine del mondo a x 91) si apre; i parapetti invisibili e la cima della rupe a +34 lasciano passare rampa, parete e paranco; fondale e onde tengono conto del molo; parete del ciglio fra le `pareti` da scalare, corda del paranco fra le discese.
- **Prove:** come `test_narrows_zone_walk.gd`, Wren percorre i tre percorsi andata e ritorno, salta la breccia di 1,8 m, scavalca il masso di 0,9 m, scala la parete; caduta in acqua dalla breccia con ritorno all'asciutto.
- **Poi:** video o immagini del grigio a Valerio, e solo dopo il sì i modelli del molo.
- **Da togliere se serve:** la piattaforma delle saline misura 1.300 m² contro gli 800 previsti.
