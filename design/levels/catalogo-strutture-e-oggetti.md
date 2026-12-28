# Catalogo di strutture e oggetti di scena

> **Scelta di Valerio, 23/12/2026.** I lamassu sono fuori dal gioco: le mura e la grande porta (K01) si costruiscono senza di loro. Dettagli nelle schede del bestiario.

> Richiesta di Valerio (22 dicembre 2026): la casa di Hollow Plains piace come resa, ma serve varietà. Piano del set completo
> di strutture e oggetti: vialetti, mulini, castelli, montagne e il resto.
>
> **Stato: proposta.** Quantità, nomi dei pezzi e ordine sono proposte di questo documento. Le scelte di canone (chi abita
> dove, quali edifici esistono nella storia) restano a trama e level design.

**Regole di partenza:** edifici e oggetti semplici in Blender, anche via script, senza crediti (D-084, prima D-055, ora nella [PR 327](https://github.com/Vale-P-95/GameStudio/pull/327));
pezzi riutilizzabili, texture 4K, nessun contorno disegnato (D-078), confronto con il concept prima di unire. Nessuna nuova base Hunyuan per questo catalogo.
Palette e forme di ogni terra: [art-direction.md](../art/art-direction.md) §3. Per Hollow Plains le quantità e le posizioni stanno nel suo design di livello
([PR 322](https://github.com/Vale-P-95/GameStudio/pull/322), §9), che questo catalogo non ripete.

**Legenda:** P0 serve al blockout giocabile, P1 alla terra completa, P2 è rifinitura. ✓ c'è già, ◐ c'è una prova o un volume provvisorio, ○ da fare.

## 1. Come si ottiene la varietà

Una struttura non è un modello, è una **ricetta** che monta pezzi di un kit. La casa di prova (22 pezzi su griglia di 2 m) è il primo kit.

| Leva | Cosa cambia | Varianti minime per una casa |
| --- | --- | --- |
| Pianta | rettangolo corto, lungo, a L, con soppalco | 4 |
| Tetto | a due falde, a quattro falde, a una falda, con abbaino, sfondato | 3 per terra |
| Muri e aperture | pietra, intonaco, legno; porta e finestre in posti diversi; porta aperta o chiusa | 3 |
| Annessi | tettoia, legnaia, scala esterna, portico, stalletta, nessuno | 3 |
| Stato | abitata, vuota, abbandonata, in rovina | 3 |
| Tinta | 3 sfumature per materiale, assegnate per istanza nello shader | 3 |
| Vita intorno | insieme di prop (orto, panni, attrezzi, carro) | 4 |

Regole di montaggio, controllate dallo script che assembla:

1. Due edifici con la stessa ricetta non compaiono entro 60 m.
2. Due vicini differiscono in almeno due leve tra pianta, tetto, muri e annessi.
3. Ogni villaggio ha un edificio unico riconoscibile (sala, mulino, torre), visibile da lontano.
4. Rotazione libera e piccole variazioni di quota: niente file parallele, tranne dove comanda la Cancelleria.
5. Le ricette sono file di dati con un seme fisso: lo stesso villaggio si rigenera identico e si può ritoccare a mano.

**Silhouette per terra** (la varietà tra terre viene dalla forma, non solo dal colore):

| Terra | Tetti e forme | Materiali |
| --- | --- | --- |
| Stillmere | alti e spioventi, di canne, su palafitte, torri storte | legno bagnato, canne, pietra muschiata |
| Cedar Deep | lunghi e bassi, scandole, piattaforme sugli alberi | cedro, corda, pietra scura |
| Hollow Plains | zolle e paglia, bassi, muri spessi | pietra, intonaco, zolle |
| Eight Vales | a gradoni sui pendii, gronde larghe, ponti | ardesia, legno, vermiglio |
| The Narrows | a scafo rovesciato, pontili, due rive di colori diversi | legno di deriva, corallo, reti |
| The Floe | tondi e semiinterrati, paraventi | osso, pelli, legno scarso, neve |
| Scrivenhold | simmetrici, allineati, file di finestre come righe | pietra grigia, blu inchiostro, ceralacca |

### 1.1 Sagome delle case (richiesta di Valerio: forme diverse davvero)

Una sagoma cambia **pianta e sezione**, non solo tetto e materiali: si deve riconoscere come forma nera a 50 m. Le ricette del §1 si applicano dentro ogni sagoma. Un villaggio usa almeno 5 sagome.

| Id | Sagoma | Come si riconosce | Terre |
| --- | --- | --- | --- |
| F1 | Tonda | pianta circolare, tetto a cono, comignolo al centro | Hollow Plains, Floe |
| F2 | Torre stretta | tre piani su pochi metri, scala esterna | Stillmere, Scrivenhold |
| F3 | A corte | tre ali attorno a un cortile con portone | Hollow Plains, Scrivenhold |
| F4 | Sbalzata | piano alto più largo del piano terra, su mensole | Scrivenhold, Eight Vales |
| F5 | Semiinterrata | tetto di zolle che scende fino a terra, ingresso scavato | Hollow Plains, Floe |
| F6 | Addossata | una parete è la roccia o il pendio, tetto a una falda | Eight Vales, Cedar Deep |
| F7 | A campana | tetto curvo e altissimo, muri bassi | Stillmere, Cedar Deep |
| F8 | Carena rovesciata | tetto ricavato da uno scafo | The Narrows, Stillmere |
| F9 | Gemella | due corpi uniti da un passaggio coperto in alto | Eight Vales, The Narrows |
| F10 | A ballatoio | portico sotto e galleria di legno tutto intorno | Cedar Deep, Eight Vales |
| F11 | Ottagonale | otto lati, lucernario a lanterna | Eight Vales, Scrivenhold |
| F12 | Lunga a gradini | corpo che segue il pendio, tre tetti sfalsati | Cedar Deep, Hollow Plains |
| F13 | Casa-ponte | due corpi uniti sopra un arco dove si passa | Hollow Plains, Scrivenhold |
| F14 | A gradoni | volumi a tetto piano impilati, terrazze e scale a pioli | Hollow Plains |

### 1.2 Colori per terra

Partono dalle palette di [art-direction.md](../art/art-direction.md) §3; le tinte nuove sono proposte, da confermare sui concept. In un villaggio si vedono almeno 3 tinte di muro, 2 di tetto e 2 di porte e imposte. Muri e tetti a saturazione media; il colore pieno va a porte, imposte, tende e panni. Mai bianco taglio né nero censura; l'oro `#D9A441` resta riservato alle cose interagibili.

| Terra | Muri | Tetti | Porte, imposte, tende |
| --- | --- | --- | --- |
| Stillmere | `#A7B8B4` `#C9B89A` `#8A7A62` | `#C9A961` `#6E7A4E` | `#4F6B73` `#8E4B32` `#7E8F5A` |
| Cedar Deep | `#7A3E2A` `#A8794F` `#6B6A60` | `#1F3A2E` `#5A3A28` | `#C27B3A` `#3E6A55` `#E8C468` (solo tessuti) |
| Hollow Plains | `#E7D9B8` `#C98F5A` `#9C8B72` | `#D8B35A` `#7D7A45` `#B5683A` | `#4E7C8A` `#9B4A2F` `#6F7F4A` |
| Eight Vales | `#D9CDB4` `#6C7FA3` `#A65A45` | `#4A5568` `#4E9A7A` | `#C8452F` `#2F6E62` `#C79A4B` |
| The Narrows | riva A `#A9D6CF` `#5E93A0`; riva B `#E9B79A` `#C9765A` | `#8C7B65` `#3F5E66` | `#E2724A` `#2F7F86` `#C9D6E8` |
| The Floe | `#EFEFE6` (osso, con ombre azzurre) `#9FC3D3` | `#5C4A3D` `#BFE1EE` | `#1D3552` `#B0603F` `#6FE3B3` |
| Scrivenhold | `#8E8C86` `#C2B8A3` `#5B6B7A` | `#1E2A44` `#4A4A52` | `#8C2F2F` `#F0A93C` (luci) |

## 2. Kit comuni a tutte le terre

| Id | Kit | Varianti | Pri. | Stato |
| --- | --- | --- | --- | --- |
| C01 | **Vialetti e strade**: sentiero nell'erba (1,2 m), sterrata (2 m), strada carraia con solchi (4 m), acciottolato, lastricato della Cancelleria, gradoni di pietra, scale di tronchi, passerella di assi | dritto, curva, bivio, incrocio, fine che sfuma, tratto rotto | P0 | ◐ solo strati di terreno |
| C02 | **Bordi di strada**: staccionata, muretto a secco, siepe, corda su pali, fila di sassi | integro, rotto, cancello, scavalco | P0 | ◐ |
| C03 | **Segnaletica e confini**: cartelli, cippi, pietre miliari, avvisi della Cancelleria | 6 forme | P1 | ○ |
| C04 | **Ponti e guadi**: passerella, ponte di pietra a 1 e 3 arcate, ponte di legno coperto, ponte di corda, pietre nel guado | integro, rotto | P0 | ◐ ponte di corda ✓ |
| C05 | **Sosta**: fuoco di lettura, rifugio degli Unbound (cuciture e toppe), bivacco | 3 per tipo | P0 | ◐ |
| C06 | **Cancelleria**: strada dritta, posto di controllo, archivio di strada, tomba con sigillo, carro d'ispezione, gabbia di legno e filo | 3 per tipo | P1 | ○ |
| C07 | **Santuari vuoti** (dove stava un Warden): basamento, recinto, offerte | 1 per terra, stesso scheletro | P1 | ○ |
| C08 | **Sorgente di inchiostro vivo** (D-042): pozza nera, bordo d'oro, rocce intorno | piccola, grande | P0 | ○ |
| C09 | **Vita quotidiana**: casse, barili, sacchi, ceste, vasi, panche, tavoli, sgabelli, letti, scaffali, focolare, lanterne | 3 per oggetto | P0 | ◐ vasi, ceste, panca, legnaia |
| C10 | **Lavoro**: carri, carretti, aratri, attrezzi, incudine, telaio, ceppo con ascia, pozzo | integro, rotto | P1 | ◐ carro e pozzo ✓ |
| C11 | **Interni**: pavimento, parete, soffitto, scala, porta, camino | per le case in cui si entra | P1 | ○ |

## 2.1 Botteghe e strutture non abitative

Ogni bottega si riconosce da un elemento di sagoma e da un'insegna a oggetto (mai parole leggibili). Ha almeno 2 varianti per terra in cui compare.

| Id | Struttura | Si riconosce da | Pri. |
| --- | --- | --- | --- |
| B01 | Forno | cupola di mattoni esterna, pale, fumo | P0 |
| B02 | Fucina | tettoia aperta, cappa alta, incudine, ruota per affilare | P0 |
| B03 | Falegname | cavalletti, assi appoggiate, sega a telaio | P0 |
| B04 | Tintore e tessitore | tini e panni colorati stesi in alto | P0 |
| B05 | Vasaio | fornace a cono, file di vasi a essiccare | P1 |
| B06 | Erborista | mazzi appesi, orto recintato, finestra a banco | P1 |
| B07 | Locanda e taverna | due piani, insegna a botte, stalla a fianco, tavoli fuori | P0 |
| B08 | Bancarelle e mercato coperto | tende a righe, pilastri, ceste | P0 |
| B09 | Maniscalco e stalle | portone largo, fieno, abbeveratoio | P1 |
| B10 | Conciatore e cordaio | telai con pelli, lunga corsia di corde | P2 |
| B11 | Bottaio e birraio | pile di botti, camino largo | P1 |
| B12 | Affumicatoio e pescivendolo | torretta a lamelle, rastrelliere di pesce | P1 |
| B13 | Cantiere navale | scafo sull'invaso, argano | P1 |
| B14 | Cartaio e copista | fogli appesi, torchio (Stillmere, Scrivenhold) | P1 |
| B15 | Lavatoio | vasche di pietra sotto un tetto | P1 |
| B16 | Granaio rialzato e ghiacciaia | su funghi di pietra; cupola interrata | P1 |
| B17 | Torre campanaria o d'allarme | alta e sottile, campana visibile | P1 |
| B18 | Piccionaia, apiario, pollaio | piccole sagome per riempire i cortili | P2 |
| B19 | Camposanto e cappella del ricordo | muretto, lapidi, albero solo | P2 |

| B20 | Carradore | tettoia aperta, ruote appese, assi e carri | P1 |
| B21 | Bottega del tè | più piani con gronde sporgenti e banco all'ingresso | P2 |

| Terra | Botteghe e strutture |
| --- | --- |
| Stillmere | B01, B04, B07, B08, B12, B13, B14, B15 |
| Cedar Deep | B02, B03, B06, B09, B11, B16 |
| Hollow Plains | B01, B02, B05, B07, B09, B15, B16, B18, B19, B08, B20 |
| Eight Vales | B01, B04, B06, B08, B11, B17, B21 |
| The Narrows | B08, B10, B12, B13, B17 |
| The Floe | B10, B12, B16 |
| Scrivenhold | B01, B02, B05, B07, B08, B11, B14, B17 |

Per The Floe e Scrivenhold, proposte per le prossime tavole:

- **Floe:** casa lunga con centine d'osso e copertura di pelli; riparo di pietra semiinterrato con paravento; rimessa sotto uno scafo rovesciato; bottega delle slitte; rastrelliere alte per pelli e pesce; ghiacciaia; segnale di pietre con braciere; avamposto della Cancelleria, squadrato e grigio.
- **Scrivenhold:** cartaio con fogli appesi; legatoria; bottega della ceralacca e dei sigilli; lampionaio; casa del medico con la lampada alla finestra (scena 12.3); scriptorium a finestre in fila; torre dell'orologio; sala degli avvisi; ponte con chiusa; casa di schiera alta e stretta.

## 2.2 Tavole di concept (numeri per la scelta di Valerio)

Le tavole Muse sono nei file di progetto, `concept/edifici-varieta/`. Aspettano la scelta di Valerio.

| N. | Nome sulla tavola | Id |
| --- | --- | --- |
| 1-5 | Forno, Fucina, Tintoria, Vasaio, Erborista | B01, B02, B04, B05, B06 |
| 6-8 | Carradore, Locanda, Mercato coperto | B20, B07, B08 |
| 9-13 | Casa nella collina, due torri tonde, casa-torre, casa a capanna, casa a corte | F5, F1, F2, F7, F3 |
| 14-16 | Casa-ponte, casa a gradoni, tetto ondulato | F13, F14, F5 |
| 17-20 | Mulino di pietra, sala dei capifamiglia, granaio rialzato, colombaia | H03, H04, B16, B18 |
| 21-24 | Lavatoio, mulino di legno, apiario, torre in rovina | B15, H03, B18, H05 |
| 25-28 | Palafitta, bottega-barca, casa dei boscaioli, casa sull'albero | S01, F8, F01, F04 |
| 29-32 | Bottega del tè, mulino ad acqua, pescivendolo, torre delle maree | B21, V04, B12, N05 |

## 3. Montagne, rocce e acqua

Le montagne non sono un modello unico: sono terreno più moduli.

| Id | Elemento | Come si fa | Varianti | Pri. |
| --- | --- | --- | --- | --- |
| M01 | Rilievo (colline, valli, altopiani) | Terrain3D da heightmap per terra | una per terra | P0 |
| M02 | Pareti e falesie | moduli di roccia 8 e 16 m dove la pendenza supera 40° | 6 forme, tinta per terra | P0 |
| M03 | Affioramenti e massi | generatore di rocce in Blender | 12 forme, scala 0,5-6 m | P0 (◐) |
| M04 | Cime lontane | sagome a pochi triangoli, fuori dalla zona percorribile | 5 profili | P1 |
| M05 | Passi, gole, archi di roccia | composizioni di M02 | 4 | P1 |
| M06 | Grotte e ingressi | bocca di grotta più interno a moduli | 3 | P2 |
| M07 | Acqua in pendenza: ruscelli, cascate | nastro con lo shader dell'acqua (D-053) | dritto, salto, pozza | P1 |

## 4. Strutture per terra

### 4.1 Stillmere (paludi)

| Id | Struttura | Varianti | Pri. | Stato |
| --- | --- | --- | --- | --- |
| S01 | Casa su palafitte | 8 ricette | P0 | ◐ un modello |
| S02 | Molo, pontili, passerelle | dritto, curva, scala, marcio | P0 | ◐ |
| S03 | Barche: canne, da lavoro, della Cancelleria, relitto | 4 | P0 | ◐ barca di canne |
| S04 | Torre storta della lanterna (punto di riferimento) | unica | P0 | ✓ |
| S05 | Essiccatoi, nasse, reti, capanno del barcaiolo | 3 per tipo | P1 | ◐ |
| S06 | **Rocca di Wyrmcrest** (Lady Ilda): rampa allagata, porta con il motto, mura, mastio, corte, sala | castello unico | sagoma P2, visitabile P1 nel gioco completo | ○ |
| S07 | Mulino di Pulpwater (mulino ad acqua per la carta, scrivania di Neride) | unico, con interno | P1, gioco completo | ○ |
| S08 | Santuario delle ossa | unico | P1 | ◐ |

### 4.2 Cedar Deep (foresta)

| Id | Struttura | Varianti | Pri. | Stato |
| --- | --- | --- | --- | --- |
| F01 | Capanne e case dei boscaioli | 5 ricette | P0 | ○ |
| F02 | Segheria ad acqua, cataste, scivolo dei tronchi | 1 segheria, 3 cataste | P0 | ○ |
| F03 | Sala di legno del cantiere | unica | P1 | ✓ |
| F04 | Piattaforme, ponti di corda, scale sugli alberi | 4 | P0 | ✓ base |
| F05 | Posto di guardia del sasabonsam, nidi di vedetta | 3 | P1 | ○ |
| F06 | Casa del signore Halvard Fell, fortificata, in legno e pietra *(proposta: i documenti non la descrivono)* | unica | P2 | ○ |

### 4.3 Hollow Plains (altopiano)

| Id | Struttura | Varianti | Pri. | Stato |
| --- | --- | --- | --- | --- |
| H01 | Casa a porte aperte | 12 ricette | P0 | ◐ kit di prova |
| H02 | Granaio con cantina, fienile aperto | 4 | P0 | ○ |
| H03 | **Mulino a vento** | di pietra, di legno, con pale rotte | P1 | ○ |
| H04 | Sala dei capifamiglia in pietra | unica | P0 | ○ |
| H05 | **Casa-torre in rovina** sulla collina (niente castello abitato, scelta di Valerio) | unica | P2 | ○ |
| H06 | Torri di guardia di legno, recinti, stalle | 3 per tipo | P1 | ◐ |
| H07 | Cippi, spaventapasseri, covoni, altarini con campana | 3 per tipo | P1 | ○ |

### 4.4 Eight Vales (montagne)

| Id | Struttura | Varianti | Pri. | Stato |
| --- | --- | --- | --- | --- |
| V01 | Case di pendio su gradoni | 8 ricette | P0 | ○ |
| V02 | Terrazze coltivate e muri di sostegno | 5 moduli | P0 | ○ |
| V03 | Le otto porte e gli otto tini (arena di Orochi) | porta e tino ripetuti | P0 | ◐ tino e portale |
| V04 | Mulini ad acqua sui torrenti | 2 | P1 | ○ |
| V05 | Casa degli anziani, torri di segnalazione | 1 e 3 | P1 | ○ |
| V06 | Ponti alti, scalinate, lanterne di pietra | 4 | P1 | ◐ lanterna ✓ |

### 4.5 The Narrows (costa)

| Id | Struttura | Varianti | Pri. | Stato |
| --- | --- | --- | --- | --- |
| N01 | Case di pescatori, capanna su palafitte | 6 ricette per riva | P0 | ○ |
| N02 | Porto: moli, frangiflutti, argani, barche | 4 | P0 | ○ |
| N03 | Le due rupi dello stretto, scogli, barriera | uniche più M02 | P0 | ○ |
| N04 | Grandi tamburi, pentole, fuoco del banco di sabbia (scena dell'eclissi) | 3 | P0 | ○ |
| N05 | Faro o torre delle maree | unica *(proposta)* | P2 | ○ |

### 4.6 The Floe (ghiaccio)

| Id | Struttura | Varianti | Pri. | Stato |
| --- | --- | --- | --- | --- |
| G01 | Ripari e case semiinterrate | 4 ricette | P0 | ◐ sala d’osso, casa di zolle, tende, rimessa, bottega, ghiacciaia, riparo |
| G02 | Avamposto della Cancelleria | unico | P0 | ✓ esterno (`floe_outpost`) e interno (`floe_outpost_room`) |
| G03 | Lastre, creste, ponti e grotte di ghiaccio | 6 moduli | P0 | ✓ |
| G04 | Slitte, rastrelliere, segnali di osso e pietra | 3 per tipo | P1 | ✓ |

### 4.7 Scrivenhold (capitale) e Archivio

| Id | Struttura | Varianti | Pri. | Stato |
| --- | --- | --- | --- | --- |
| K01 | **Mura, torri e grande porta** dei due lamassu | mura a moduli, 3 torri, 1 porta | P0 | ○ |
| K02 | Case di città in schiera | 12 ricette, quartieri bassi e alti | P0 | ○ |
| K03 | Tetti percorribili, comignoli, passerelle (caccia al nue) | 8 moduli | P0 | ○ |
| K04 | **Palazzo della Cancelleria**: facciata, scalone, sale degli scrivani, stanza della prima pagina | unico | P0 | ○ |
| K05 | Canali, chiuse, cantine e tunnel | 6 moduli | P1 | ○ |
| K06 | Lampioni, fontane, banchi, insegne a glifi | 3 per tipo | P1 | ○ |
| A01 | L'Archivio del prologo: scaffali, leggii, pile di carta, lampade | 4 per tipo | P1 | ○ |

## 5. Natura e scatter

| Id | Elemento | Varianti | Stato |
| --- | --- | --- | --- |
| V-A | Alberi (ontano, quercia, cedro, spino, pino, alberi piegati dal vento) | 3 per specie, più ceppo e tronco caduto | ◐ diversi ✓ |
| V-B | Cespugli, canne, erba, fiori, funghi, felci | 3 per specie, per terra | ◐ |
| V-C | Rami, foglie, ciottoli, ossa, radici | 6 | ◐ |

Gli alberi monumentali unici restano forme organiche: seguono la regola delle creature (D-084), non questo catalogo.

## 6. Scala, budget e prestazioni

- Griglia di 2 m per gli edifici, mezzo passo di 1 m; porte 1,1 × 2,1 m; soglie fino a 0,35 m; pendenze percorribili fino a 40°; corridoi di combattimento larghi almeno 3 m ([stillmere-level-design.md](stillmere/stillmere-level-design.md) §5.1, valori ancora da misurare sul controller).
- **Un atlante 4K per famiglia di materiali** (una per terra più Cancelleria), così la varietà non moltiplica i materiali.
- **La casa di prova è troppo pesante per un villaggio:** 91.677 triangoli al LOD0, circa 34 mila in fili d'erba. Ventidue case farebbero 2 milioni contro un tetto di 1,5 milioni visibili. Obiettivo proposto: casa a LOD0 entro 25.000, erba del tetto come scatter o piani con alpha che sparisce con la distanza, tre LOD.
- Ogni edificio si esporta come un solo mesh (pochi draw call); i pezzi ripetuti in gran numero vanno in `MultiMesh`.
- Il tempo di frame del kit non è ancora misurato sulla GTX 1660 Super.

## 7. Ordine di lavoro

| Fase | Cosa | Si considera finita quando |
| --- | --- | --- |
| 1. Fondamenta | C01, C02, assemblatore a ricette, casa alleggerita | 8 case diverse in una scena Godot, misurate sul PC |
| 2. Hollow Plains | H01-H04 in sagome F1, F3, F5, F12, botteghe P0, C09, C10, M03 | il Villaggio Vuoto e quello Abitato non hanno due case uguali vicine |
| 3. Stillmere | S01-S05, C04, C05, C08 | The Landing dello slice è completo |
| 4. Montagne e rocce | M01-M05, V-A | prova su Cedar Deep ed Eight Vales |
| 5. Cedar Deep ed Eight Vales | F e V | per terra, con confronto col concept |
| 6. Castelli e landmark | S06, H05, S07, K01, K04 | uno alla volta, ognuno con il suo concept |
| 7. Narrows, Floe, Scrivenhold, Archivio | N, G, K, A | quando i loro livelli sono progettati |

Ogni famiglia passa per gli stessi passi: una tavola concept con più viste e dettagli (`muse_image_2_0`, 0,25 crediti; una quindicina di tavole, circa 4 crediti in tutto, da stimare al momento), kit in Blender, controllo della griglia (`kit_check` di `blender-environment-kits`), prova in Godot, confronto col concept.

## 8. Conflitti e punti aperti

- **Castelli:** la trama ne prevede uno vero a Stillmere (rocca di Wyrmcrest) e la capitale a Scrivenhold. Altri castelli abitati richiederebbero una scelta di trama.
- **Eight Vales:** esiste già un portale chiamato `torii`, mentre [world-lore.md](../../docs/world-lore.md) esclude riferimenti a culture reali. Da rivedere (art direction).
- **Lord Halvard Fell** (Cedar Deep) non ha una dimora descritta: F06 è una proposta.
- I livelli di Eight Vales, Narrows, Floe e Scrivenhold non sono ancora progettati: per loro l'elenco si basa su trama e sceneggiature, non su mappe.

Fonti: [regioni-e-creature.md](../narrative/regioni-e-creature.md), sceneggiature dell'atto II e III, [world-lore.md](../../docs/world-lore.md), design di Stillmere e Cedar Deep. Skill: `level-design`, `blender-environment-kits`.

## Concept approvati il 23/12/2026

Approvati da Valerio: si possono costruire. Le scritte che compaiono su alcune tavole sono didascalie e non vanno nel gioco. Prompt in `assets/ai-generated/prompts/concept-mancanti-2026-12-23.md`.

| Terra | Soggetto | Id | Concept |
| --- | --- | --- | --- |
| Cedar Deep | interni (casa del boscaiolo, segheria) | F01, F02 | [cedar-deep-interni-concept](../../assets/art/concept/environments/cedar-deep-interni-concept.jpg) |
| Eight Vales | interni (casa sul pendio, casa del tè) | V01, B21 | [eight-vales-interni-concept](../../assets/art/concept/environments/eight-vales-interni-concept.jpg) |
| Narrows | interni (palafitta, casa a scafo) | N01 | [narrows-interni-concept](../../assets/art/concept/environments/narrows-interni-concept.jpg) |
| Scrivenhold | interni (casa del copista, casa del medico) | K02 | [scrivenhold-interni-concept](../../assets/art/concept/environments/scrivenhold-interni-concept.jpg) |
| Scrivenhold | palazzo della Cancelleria | K04 | [scrivenhold-palazzo-cancelleria-concept](../../assets/art/concept/environments/scrivenhold-palazzo-cancelleria-concept.jpg) |
| Scrivenhold | sala degli scrivani e stanza della prima pagina | K04 | [scrivenhold-sale-cancelleria-concept](../../assets/art/concept/environments/scrivenhold-sale-cancelleria-concept.jpg) |
| Scrivenhold | mura, torri e grande porta | K01 | [scrivenhold-mura-porta-concept](../../assets/art/concept/environments/scrivenhold-mura-porta-concept.jpg) |
| Scrivenhold | tetti percorribili | K03 | [scrivenhold-tetti-concept](../../assets/art/concept/environments/scrivenhold-tetti-concept.jpg) |
| Scrivenhold | cunicoli e canali | K05 | [scrivenhold-cunicoli-concept](../../assets/art/concept/environments/scrivenhold-cunicoli-concept.jpg) |
| Narrows | banco di sabbia dell'eclissi | N03, N04 | [narrows-banco-eclissi-concept](../../assets/art/concept/environments/narrows-banco-eclissi-concept.jpg) |
| Floe | arene Wolf's Door e Knocking Ice | G03 | [floe-arene-concept](../../assets/art/concept/environments/floe-arene-concept.jpg) |
| Stillmere | rocca di Wyrmcrest | S06 | [stillmere-rocca-wyrmcrest-concept](../../assets/art/concept/environments/stillmere-rocca-wyrmcrest-concept.jpg) |
| Stillmere | mulino di Pulpwater | S07 | [stillmere-mulino-pulpwater-concept](../../assets/art/concept/environments/stillmere-mulino-pulpwater-concept.jpg) |
| tutte | strade della Cancelleria | C06 | [cancelleria-strade-sheet](../../assets/art/concept/environments/props/cancelleria-strade-sheet.jpg) |
| tutte | santuari vuoti e sorgenti di inchiostro | C07, C08 | [santuari-sorgenti-sheet](../../assets/art/concept/environments/props/santuari-sorgenti-sheet.jpg) |
| tutte | soste, segnali e bordi di strada | C02, C03, C05 | [soste-segnali-sheet](../../assets/art/concept/environments/props/soste-segnali-sheet.jpg) |
| Scrivenhold | arredo urbano | K06 | [scrivenhold-arredo-sheet](../../assets/art/concept/environments/props/scrivenhold-arredo-sheet.jpg) |
| Narrows | barche e porto | N02 | [narrows-barche-porto-sheet](../../assets/art/concept/environments/props/narrows-barche-porto-sheet.jpg) |
| Eight Vales | case di pendio e terrazze | V01, V02 | [eight-vales-case-terrazze-sheet](../../assets/art/concept/environments/eight-vales-case-terrazze-sheet.jpg) |
| Cedar Deep | case dei boscaioli e segheria ad acqua | F01, F02 | [cedar-deep-case-segheria-sheet](../../assets/art/concept/environments/cedar-deep-case-segheria-sheet.jpg) |
| Eight Vales | mulini, casa degli anziani, ponti, torri e lanterne | V04, V05, V06 | [eight-vales-mulini-ponti-sheet](../../assets/art/concept/environments/eight-vales-mulini-ponti-sheet.jpg) |
| da assegnare | luogo: radici profonde | - | [radici-profonde-concept](../../assets/art/concept/environments/radici-profonde-concept.jpg) |
| da assegnare | luogo: nido in cima tra le tempeste | - | [nido-tempesta-concept](../../assets/art/concept/environments/nido-tempesta-concept.jpg) |
| da assegnare | luogo: stretto con il gorgo | - | [stretto-gorgo-concept](../../assets/art/concept/environments/stretto-gorgo-concept.jpg) |
