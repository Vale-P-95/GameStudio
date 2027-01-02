# Zone mancanti del porto: revisione critica e proposta

2/1/2027. Chiesto da Valerio (chat del progetto, 00:07 UTC): che cosa manca della mappa, revisione critica, tavole, poi modelli. Parte da D-087 e da [revisione-e-ampliamento.md](revisione-e-ampliamento.md). **Stato: proposta.** Il grigio non è ancora nel gioco e aspetta il sì di Valerio, come chiede D-087.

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
| Il molo è un vicolo cieco | 77 m all'andata e 77 al ritorno | Diventa l'arrivo: Wren sbarca in testa e lo percorre una volta. Se l'inizio resta sulla spiaggia il difetto torna. **Scelta di Valerio** |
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

1. Giudizio di Valerio sulle tavole.
2. Grigio in Godot, in una scena separata, con Wren che prova percorsi, salti e telecamera.
3. Modelli: molo, saline, ciglio. Una misura sul PC fra l'uno e l'altro.

## Cosa si riusa e cosa è nuovo

| Zona | Si riusa dal porto | Si modella da zero |
| --- | --- | --- |
| Molo | Pietra di banchina, ardesia, tela, corda, massi, sacchi | Blocchi di granito, fascia di marea, segnale a fuoco, bitte, pile di ardesia, casotto, carriola |
| Saline | Roccia viva, pietrame, ardesia, legno | Roccia scavata dal mare, croste di sale, vasche, bilanciere, chiuse, casa del sale, pentola |
| Ciglio | Pietrame, corda, sacchi, pini | Mulino, paranco, arnie di paglia e muro, erica, brugo, ginestroni |

I modelli si fanno in Blender, senza spendere crediti. Se un pezzo organico richiede un modello 3D a pagamento, prima si dice il costo a Valerio.
