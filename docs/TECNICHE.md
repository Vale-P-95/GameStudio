# Know-how: tecniche trovate, provate, usate e inventate

Richiesto da Valerio il 24/12/2026, esteso il 25 e riordinato per argomento il 28/12/2026. Qui c'è l'indice di **ogni tecnica o strumento** del gioco: pioggia, acqua, vento, cielo, luce, superfici, Wren, animazioni, fisica, fluidità e il resto. Le schede complete stanno in [tecniche/](tecniche/), un file per argomento. Anche ciò che è stato scartato, così nessuno lo rifà.

Da leggere con le immagini: [pagina delle tecniche](https://claude.ai/artifact/EvPdyprey74ucHTNUNdhjf), generata dalle stesse schede.

Gli **errori e le correzioni** stanno in [ERRORI.md](ERRORI.md): qui si cita solo il numero (E-nn).

**In questa pagina:** [come si aggiorna](#quando-si-aggiorna) · [modello di scheda](#modello-di-scheda) · [indice](#indice) · [scartate](#scartate) · [trovate, da provare](#trovate-non-ancora-provate)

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

**Le misure.** "PC" è il computer di Valerio (GTX 1660 Super). "Cloud" è il disegno fatto dal processore, senza scheda grafica: vale per confrontare le immagini e contare i triangoli, **non** per i millisecondi. Le regole di misura sono in [tech/misure-prestazioni.md](tech/misure-prestazioni.md).

## Indice

<!-- indice:inizio (generato da tools/tecniche/tecniche.py) -->

| Argomento | Schede | In gioco | Nel porto di prova |
|---|---|---|---|
| [Pioggia e bagnato](#pioggia-e-bagnato) | 6 | 3 | 1 |
| [Acqua e riva](#acqua-e-riva) | 16 | 8 | 5 |
| [Vento e vita nell'aria](#vento-e-vita-nellaria) | 4 | 4 |  |
| [Cielo, nuvole e distanza](#cielo-nuvole-e-distanza) | 12 | 8 | 3 |
| [Luce e ombre](#luce-e-ombre) | 37 | 8 | 19 |
| [Nebbia, fumo e raggi](#nebbia-fumo-e-raggi) | 6 | 4 |  |
| [Superfici, suolo e sabbia](#superfici-suolo-e-sabbia) | 28 | 9 | 8 |
| [Piante](#piante) | 15 | 6 | 2 |
| [Wren: pelle, capelli, occhi e abiti](#wren-pelle-capelli-occhi-e-abiti) | 25 | 1 |  |
| [Animazioni e contatto dei piedi](#animazioni-e-contatto-dei-piedi) | 17 | 6 | 1 |
| [Fisica: corda, stoffa, galleggiamento, collisioni](#fisica-corda-stoffa-galleggiamento-collisioni) | 8 | 4 | 1 |
| [Fluidità e memoria](#fluidità-e-memoria) | 23 | 12 | 2 |
| [Telecamera](#telecamera) | 5 | 2 | 2 |
| [Edifici e oggetti](#edifici-e-oggetti) | 9 | 5 | 4 |
| [Modelli, Blender e tavole](#modelli-blender-e-tavole) | 15 |  |  |
| [Suono e musica](#suono-e-musica) | 7 | 3 |  |
| [Strumenti di misura e controllo](#strumenti-di-misura-e-controllo) | 22 |  |  |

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

### Nebbia, fumo e raggi

Schede complete: [tecniche/nebbia.md](tecniche/nebbia.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="foschia-con-la-distanza"></a>[Foschia con la distanza](tecniche/nebbia.md#foschia-con-la-distanza) | in gioco | Schiarisce le cose lontane e lascia nitido ciò che è vicino. |
| <a id="banchi-di-nebbia-bassa"></a>[Banchi di nebbia bassa](tecniche/nebbia.md#banchi-di-nebbia-bassa) | in gioco | Mette veli di nebbia sull'acqua e sul fondo del bosco. |
| <a id="fumo-dei-camini"></a>[Fumo dei camini](tecniche/nebbia.md#fumo-dei-camini) | in gioco | Fa salire dai camini un fumo che si allarga, si arriccia e piega con il vento. |
| <a id="raggi-dipinti-che-seguono-il-sole"></a>[Raggi dipinti che seguono il sole](tecniche/nebbia.md#raggi-dipinti-che-seguono-il-sole) | in gioco | Coni di luce leggeri fra gli alberi, sempre puntati verso il sole. |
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
| <a id="suoli-cuciti-dalle-tavole-approvate"></a>[Suoli cuciti dalle tavole approvate](tecniche/superfici.md#suoli-cuciti-dalle-tavole-approvate) | in gioco | Ricava i terreni che si ripetono dalle tavole approvate, senza giunte visibili. |
| <a id="sabbia-della-spiaggia-a-cinque-stati-con-orme"></a>[Sabbia della spiaggia a cinque stati, con orme](tecniche/superfici.md#sabbia-della-spiaggia-a-cinque-stati-con-orme) | nel porto di prova | Sabbia asciutta, compatta, increspata, con conchiglie e smossa, con le orme di uno stivale che l'onda cancella. |
| <a id="libreria-di-materiali-3d"></a>[Libreria di materiali 3D](tecniche/superfici.md#libreria-di-materiali-3d) | in gioco | Una raccolta di pietre, legni e suoli con rilievo, uguale per tutte le terre. |
| <a id="superfici-proprie-di-stillmere"></a>[Superfici proprie di Stillmere](tecniche/superfici.md#superfici-proprie-di-stillmere) | in gioco | Dà a Stillmere le sue superfici, diverse da quelle delle altre terre. |
| <a id="atlante-con-volume-e-rocce-della-libreria"></a>[Atlante con volume e rocce della libreria](tecniche/superfici.md#atlante-con-volume-e-rocce-della-libreria) | in gioco | Fa sporgere pietre, tavole e tegole delle case e dà grana vera alle rocce, senza toccare i modelli. |
| <a id="colle-di-zolla"></a>[Colle di zolla](tecniche/superfici.md#colle-di-zolla) | in gioco | Tiene erboso un colle ripido: la roccia esce solo dove è a picco. |
| <a id="buca-asciutta-nel-terreno-a-un-metro"></a>[Buca asciutta nel terreno a un metro](tecniche/superfici.md#buca-asciutta-nel-terreno-a-un-metro) | in gioco | Scava una fossa stretta in un terreno che ha una sola altezza per metro. |
| <a id="orme-disegnate-lungo-i-giri-dei-paesani"></a>[Orme disegnate lungo i giri dei paesani](tecniche/superfici.md#orme-disegnate-lungo-i-giri-dei-paesani) | in gioco | Disegna sulla neve le piste lasciate dai giri quotidiani dei paesani. |
| <a id="base-del-masso-che-prende-la-terra"></a>[Base del masso che prende la terra](tecniche/superfici.md#base-del-masso-che-prende-la-terra) | in gioco | La base del masso si sporca di terra e prende un'ombra dove tocca il suolo. |
| <a id="intonaco-scrostato-con-spessore"></a>[Intonaco scrostato con spessore](tecniche/superfici.md#intonaco-scrostato-con-spessore) | nel porto di prova | Dà profondità vera ai bordi dell'intonaco caduto. |
| <a id="scansioni-libere-rielaborate-per-il-porto"></a>[Scansioni libere rielaborate per il porto](tecniche/superfici.md#scansioni-libere-rielaborate-per-il-porto) | nel porto di prova | Parte da fotografie misurate di intonaco, ardesia e pietra e le avvicina alle tavole. |
| <a id="lastre-del-selciato-e-assi-del-pontile-da-scansioni-a-confronto-con-le-foto"></a>[Lastre del selciato e assi del pontile da scansioni, a confronto con le foto](tecniche/superfici.md#lastre-del-selciato-e-assi-del-pontile-da-scansioni-a-confronto-con-le-foto) | nel porto di prova | Dà al selciato del porto e al pontile una superficie propria, diversa da quella dei muri e delle travi. |
| <a id="trama-vista-due-volte"></a>[Trama vista due volte](tecniche/superfici.md#trama-vista-due-volte) | nel porto di prova | Ripete la trama più in piccolo, così la superficie resta nitida da vicino. |
| <a id="sabbie-della-spiaggia-e-orme"></a>[Sabbie della spiaggia e orme](tecniche/superfici.md#sabbie-della-spiaggia-e-orme) | in prova | Cinque sabbie che si ripetono (asciutta, compatta, increspata, con conchiglie, smossa) e le orme di Wren sull'asciutto e sul bagnato. |
| <a id="superfici-realistiche-degli-interni-un-nodo-shader-dentro-material-maker"></a>[Superfici realistiche degli interni: un nodo shader dentro Material Maker](tecniche/superfici.md#superfici-realistiche-degli-interni-un-nodo-shader-dentro-material-maker) | in prova | Crea legno, pietra e intonaco realistici per gli interni, con l'usura regolabile. |
| <a id="superfici-degli-interni-dalle-scansioni-cc0"></a>[Superfici degli interni dalle scansioni CC0](tecniche/superfici.md#superfici-degli-interni-dalle-scansioni-cc0) | in prova | Parte da fotografie misurate di materiali veri per le superfici degli interni. |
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
| <a id="capelli-mossi-da-quattro-ossa"></a>[Capelli mossi da quattro ossa](tecniche/wren.md#capelli-mossi-da-quattro-ossa) | in prova | Muove i capelli con quattro ossa, lasciando ferme le radici. |
| <a id="human-shaders-sul-volto-di-wren"></a>[Human Shaders sul volto di Wren](tecniche/wren.md#human-shaders-sul-volto-di-wren) | in prova | Materiali realistici per pelle, occhi e velo umido, presi da un progetto libero e adattati. |
| <a id="confronto-con-ottica-lunga"></a>[Confronto con ottica lunga](tecniche/wren.md#confronto-con-ottica-lunga) | strumento in uso | Confronta volto e tavola con un'ottica che non deforma i lineamenti. |
| <a id="wren-definitiva-in-godot-come-in-blender"></a>[Wren definitiva in Godot come in Blender](tecniche/wren.md#wren-definitiva-in-godot-come-in-blender) | in prova | Porta in Godot il volto, le mani e i vestiti approvati, quasi indistinguibili dal render di Blender. |
| <a id="fascia-dombra-per-il-volto"></a>[Fascia d'ombra per il volto](tecniche/wren.md#fascia-dombra-per-il-volto) | in prova | Fa tornare sul viso le ombre di capelli, naso e mento senza perdere quelle dello sfondo. |
| <a id="ombra-leggera-per-le-lanterne"></a>[Ombra leggera per le lanterne](tecniche/wren.md#ombra-leggera-per-le-lanterne) | in prova | Una copia di Wren di 27 mila triangoli che proietta soltanto l'ombra delle lanterne, al posto dei 302 mila del corpo intero. |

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
| <a id="salti-capriole-e-colpi-da-movimento-catturato"></a>[Salti, capriole e colpi da movimento catturato](tecniche/animazioni.md#salti-capriole-e-colpi-da-movimento-catturato) | in prova | Salti, capriole e colpi di spada ricavati da movimenti catturati. |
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

### Telecamera

Schede complete: [tecniche/telecamera.md](tecniche/telecamera.md)

| Tecnica | Stato | Che cosa fa |
|---|---|---|
| <a id="telecamera-che-prevede-gli-ostacoli"></a>[Telecamera che prevede gli ostacoli](tecniche/telecamera.md#telecamera-che-prevede-gli-ostacoli) | in gioco | La telecamera vede arrivare muri e soffitti e si sposta prima di toccarli. |
| <a id="dissolvenza-davanti-allobiettivo"></a>[Dissolvenza davanti all'obiettivo](tecniche/telecamera.md#dissolvenza-davanti-allobiettivo) | in gioco | Mobili e lampade si sciolgono quando stanno per coprire Wren. |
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
| <a id="import-riusato-e-test-in-parallelo-nella-ci"></a>[Import riusato e test in parallelo nella CI](tecniche/strumenti.md#import-riusato-e-test-in-parallelo-nella-ci) | strumento in uso | Evita di reimportare i modelli non cambiati e divide i test in gruppi. |
| <a id="laboratorio-della-luce"></a>[Laboratorio della luce](tecniche/strumenti.md#laboratorio-della-luce) | strumento in uso | Prova luce e colori di una terra senza ricaricarla ogni volta. |
| <a id="film-di-godot-con-prova-di-un-secondo"></a>[Film di Godot con prova di un secondo](tecniche/strumenti.md#film-di-godot-con-prova-di-un-secondo) | strumento in uso | Gira un filmato con Godot e prima controlla con un secondo di prova che tutto funzioni. |
| <a id="collaudatore-nel-cloud-con-opengl"></a>[Collaudatore nel cloud con OpenGL](tecniche/strumenti.md#collaudatore-nel-cloud-con-opengl) | strumento in uso | Fa girare il controllo automatico delle terre nel cloud usando meno memoria. |
| <a id="oggetti-sospesi-cercati-nella-scena"></a>[Oggetti sospesi cercati nella scena](tecniche/strumenti.md#oggetti-sospesi-cercati-nella-scena) | scartata | Cercava nella terra intera gli oggetti che non toccano nulla. |

## Scartate

Non rifarle senza un motivo nuovo: il perché è nella scheda.

- Gradoni e sponde prefabbricati nel torrente: in [Torrente a pozze e salti](tecniche/acqua.md#torrente-a-pozze-e-salti)
- Settimo strato di ghiaia nel terreno: in [Torrente a pozze e salti](tecniche/acqua.md#torrente-a-pozze-e-salti)
- [Acqua a strati dipinti](tecniche/acqua.md#acqua-a-strati-dipinti)
- Striscia di nuvole cotta attorno all'orizzonte: in [Nuvole che vivono](tecniche/cielo.md#nuvole-che-vivono)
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
- **Confronto alla cieca delle scale di disegno in QHD:** [alleggerimento](ricerche/alleggerimento/README.md).
Qui sta solo il riassunto: fonti e dettagli sono nelle ricerche.

- **Sfumatura scura alla base** di muri e rocce: [sesto giro](ricerche/video-youtube/README.md#sesto-giro-26122026-blender-con-claude-higgsfield-material-maker).
- **Dai video di YouTube** ([cinque giri](ricerche/video-youtube/README.md)): testa che guida la svolta e corpo che si inclina nei quadrupedi; limite di allungamento delle zampe; vento con due rumori; fili d'erba allargati quando sono di taglio; nemici che si danno il turno per attaccare; capelli di Wren con ossa a molla; luce ambiente morbida cotta nella texture di un paesano; Godot MCP Runtime su una copia del progetto; ombre illuminate dal cielo con rimbalzo caldo, invece del colore piatto; controllo dei valori in bianco e nero contro la tavola; composizione dei borghi con punti di riferimento e sagome che guidano; schiuma d'acqua che resta e svanisce; detriti e strati sulle pareti di roccia; vento a tre scale sugli alberi; cortecce a placche da una sola altezza per specie, con radici e rilievo nella mesh; margine di griglia nei kit modulari.
- **Poly Haven** ([addon valutati](ricerche/addon-blender/README.md)): altezza, normali e rugosità libere (CC0) come base, con il colore ridipinto da noi. L'addon non serve.
- **Particelle che rimbalzano ed erba scelta dalla scheda grafica**: [classifica con stime](tech/tecniche-nuove-rendering-2026-12.md).
- **Altre ricerche:** [tecniche Godot](tech/ricerca-tecniche-godot-2026-12.md), [salto grafico](tech/salto-grafico-godot-4.7.md), [acqua, cielo e meteo](ricerche/acqua-cielo-meteo/README.md), [castelli](ricerche/castelli-ambienti/README.md), [licenze dei modelli 3D](ricerche/licenze-modelli-3d/README.md).
