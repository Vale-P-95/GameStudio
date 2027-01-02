# Zone mancanti del porto: revisione critica e proposta

2/1/2027. Chiesto da Valerio (chat del progetto, 00:07 UTC): che cosa manca della mappa, revisione critica, tavole, poi modelli. Parte da D-087 e da [revisione-e-ampliamento.md](revisione-e-ampliamento.md). **Stato: tavole e progetto approvati da Valerio il 2/1/2027 (D-132).** Il grigio si percorre in una scena a parte e aspetta il suo giudizio prima dei modelli, come chiede D-087. Il punto di partenza di Wren non cambia.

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

## Il grigio percorribile (2/1/2027)

[Tredici viste dal gioco](../../../production/qa/evidence/narrows-porto/zone-grigio-2027-01-02.jpg), riprese con `tools/godot/narrows_wider_shots.tscn`.

Scena `src/levels/narrows_porto/zone/narrows_wider.tscn`: eredita da `narrows_zone.tscn`, che non cambia, e aggiunge `ampliamento_grigio.json`. Il gioco apre ancora la scena di prima.

Che cosa è cambiato rispetto alla pianta, e perché:

| Cambio | Motivo |
| --- | --- |
| Scavato il fondale attorno al molo, fino a 5,5 m | Dietro i massi della spiaggia la sabbia continuava asciutta per altri 20 m: il molo stava all'asciutto e all'attracco non c'era acqua |
| Parete in due tratti di 5,5 m, con un contrafforte sotto la sosta | La sosta era una mensola sopra la testa di chi saliva |
| Blocco caduto profondo 80 cm invece di 1,25 m | Wren scavalca fino a un metro di profondità |
| Massi del varco a -2 m, a pelo d'acqua solo verso il largo | A +0,4 m chi cadeva restava in una buca di pietra invece di tornare sul molo |
| Muretti da un metro su tutti i vuoti di scala, rampa e ciglio | Fra le rampe delle saline restavano fessure di mezzo metro con 8 m di salto |
| Corda a nodi contro la rupe, accanto a quella dei sacchi | La corda del carico pende a 1,4 m dal bordo: non ci si arriva |
| Tolti tre pini della pineta (x 69,5, 74,5 e 82) | Stavano in mezzo alla rampa. Solo in questa scena: nel modello finito la rampa si può tagliare nella roccia e tenerli |

**Senza gancio il molo riparava poco.** Le onde arrivano da ponente e la bocca del porto è a ponente. Calcolo di `ampliamento.py mare`, altezza dell'onda per ogni metro al largo:

| Punto | Com'era nella pianta | Con il gancio (D-136) |
| --- | --- | --- |
| Fuori dal molo | 1,10 | 1,10 |
| Attracco | 0,74 | 0,33 |
| Varco, lato calmo | 0,84 | 0,41 |

**Il gancio c'è (D-136, 2/1/2027).** La punta sta 16 m a nord del centro della testa, cioè circa 11 m oltre il suo bordo. [Viste dal gioco](../../../production/qa/evidence/narrows-porto/molo-gancio-2027-01-02.jpg). Che cosa porta con sé:

- **Canale dragato a 4,5 m attorno alla punta.** Fra la punta e la spiaggia c'erano meno di 3 m d'acqua: una nave che ne pesca 3,5 non sarebbe più entrata. La rotta è in `rotta`, nei dati, e una prova controlla che abbia fondo e larghezza.
- **Segnale di fuoco spostato dalla testa alla punta:** è lì che si entra.
- **Due bitte sul lato interno:** la nave, girata la punta, si tira dentro con i cavi.
- **Uno scoglio tolto dall'imbocco,** solo in questa scena.

Le tavole approvate mostrano il molo senza gancio: per la forma della testa valgono questi volumi.

## Nota di ripresa

- **Il molo è stato poi spostato 12 m più al largo (D-146):** coordinate, misure e prova con la nave in [barche-e-molo.md](barche-e-molo.md). Le quote qui sotto valgono ancora.
- **Molo vecchio modellato (2/1/2027), approvato da Valerio:** [tavola, grigio e modello](../../../production/qa/evidence/narrows-porto/molo-vecchio-2027-01-02.jpg), [come è fatto](../../../docs/tecniche/edifici.md#molo-vecchio-conci-a-secco-fasce-della-marea-e-cose-che-galleggiano). Il fondale all'attracco ora è a -5,2 m, così con la bassa marea restano 3,7 m. La scala guarda il porto e scende a -1,70. Spostati due parabordi che stavano davanti ai gradini. Rifare: `python3 tools/blender/narrows_porto/zone/molo.py assets/art/environments/narrows_porto src/levels/narrows_porto/zone`.
- **Manca al molo:** fps e memoria sul PC; i triangoli superano i tetti di questa pagina; i fiori nelle fessure (armeria e finocchio marino della tavola).
- **Saline, parte 1 modellata (2/1/2027), approvata da Valerio (D-158):** roccia, sentiero, vasche, chiuse, pozzo, bilanciere, canale, uova ([tavola, grigio e modello](../../../production/qa/evidence/narrows-porto/saline-parte-1-2027-01-02.jpg), [come è fatta](../../../docs/tecniche/edifici.md#saline-vasche-nella-roccia-pozzo-che-si-riempie-con-la-marea-uova-che-dicono-quanto-è-salata-lacqua)). Rifare: `python3 tools/blender/narrows_porto/zone/saline.py assets/art/environments/narrows_porto`.
- **Cambiato nel grigio delle saline:** sentiero a mare alzato sopra l'alta marea e largo 4,5 m invece di 3,4; vasche più strette (6,5 x 7,5 m) per lasciare 3 m di passaggio invece di 1,5; livelli d'acqua che scendono di vasca in vasca; bocca sul mare, chiuse e fossette delle uova.
- **Tetto delle saline diviso:** parte 1 fino a 110 mila triangoli (usati 67), parte 2 (casa del sale, aia, fascine, pentola, scolatoio, flora) fino a 75 mila, parte 3 (scala e rupe) con ciò che resta di 180 mila.
- **Saline, parte 2 modellata (2/1/2027), da far approvare a Valerio:** casa del sale con focolare, padella, fuoco e fumo, aia, fascine, scolatoio ([tavola, grigio e modello](../../../production/qa/evidence/narrows-porto/saline-parte-2-2027-01-02.jpg), [come è fatta](../../../docs/tecniche/edifici.md#casa-del-sale-una-stanza-aperta-con-fuoco-fumo-e-vapore)). Usati 77 mila triangoli su 75; alla parte 3 ne restano circa 36 mila. Mancano le piante.
- **Prossimo passo:** piante delle saline (salicornia e limonio nuovi), poi parte 3, poi il ciglio; misura sul PC delle due parti.
- **Rifare i dati:** `python3 tools/blender/narrows_porto/zone/ampliamento.py`, poi `... ampliamento.py mare` (rifà prima il mare di oggi e controlla che sia identico). Serve `scipy` e `shapely`.
- **Prove:** `tests/integration/levels/test_narrows_wider_walk.gd`. **Immagini:** `tools/godot/narrows_wider_shots.tscn`.
- **Manca:** il caricamento da vicino (il grigio non pesa: si fa con i primi modelli, riusando `NearTextures` della PR 1077); le foto vere di moli, saline e mulini, perché Wikimedia rifiuta le richieste (429) e Geograph e Flickr non sono fra i siti permessi; la mappa di gioco non mostra le zone nuove; il mare a levante di x 106 usa i valori del bordo della griglia (dal 2/1/2027 `ampliamento.py mare` ne toglie lo scalino, che al largo delle saline disegnava un fascio di righe).
