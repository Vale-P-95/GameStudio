# Mare vivo: la fisica dell'acqua con barche, zattera, oggetti e Wren

2/1/2027. Chiesto da Valerio (chat del progetto, 15:47 UTC): galleggiamento realistico secondo frequenza e intensità delle onde, meccanismo della zattera, acqua che agisce su Wren, oggetti e barche. Il mare è il punto cruciale del gioco. **Stato: piano da approvare; i passi 1 (barca sotto la gru) e 2 (zattera tirata a mano) sono scritti e restano spenti insieme alla marea.**

Si appoggia su [maree.md](maree.md) e sulle schede [acqua](../../../docs/tecniche/acqua.md) e [fisica](../../../docs/tecniche/fisica.md).

## Che cosa manca rispetto all'acqua vera

| Cosa | Nel gioco prima di oggi | Nel mare vero |
| --- | --- | --- |
| Barca | Su e giù di metà dell'onda nel suo centro; sempre dritta | Peso e spinta su tutto lo scafo: sale, beccheggia, rolla, va avanti e indietro, batte sul fondo |
| Cime | Solo disegno | Lente finché la barca è vicina, tese e con uno strappo quando si allontana |
| Zattera | Scivola in piano a 2 m/s, nessuno la tira | Va tirata; rallenta con il peso e con le onde |
| Wren nell'acqua | Cammina più piano, fa cerchi e spruzzi | L'onda la spinge e la trattiene; oltre il petto si nuota |
| Wren a bordo | La barca non la sente | La barca si inclina dalla sua parte e cede quando salta dentro |
| Oggetti | Fermi | Una botte vuota galleggia, un sacco di sale affonda, la marea li porta e li lascia in secca |
| Wren che nuota | Non c'è: in acqua alta torna all'ultimo punto asciutto | Nuota, si aggrappa, risale |

## Che cosa fanno gli altri giochi

| Gioco o fonte | Che cosa fa | Che cosa prendiamo |
| --- | --- | --- |
| [Modello per barche di Jacques Kerner](https://gamedeveloper.com/programming/water-interaction-model-for-boats-in-video-games) (letto) | Somma la spinta dell'acqua sui triangoli immersi dello scafo; sotto 1 ms a barca; senza smorzamento la barca rimbalza come una molla | Lo stesso principio con 10 colonne al posto dei triangoli: molto meno calcolo, stessa stabilità al rollio |
| [Assassin's Creed III](https://www.gamedeveloper.com/design/q-a-making-waves-in-i-assassin-s-creed-iii-i-) (letto) | L'inclinazione data dall'onda cambia la gittata dei cannoni | L'onda come scelta di tempo, non come sfondo |
| [Sea of Thieves](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf) (letto) | Mare a spettro; cime disegnate con la curva esatta, non simulate | Le cime restano disegnate fra due punti, ma ora **tirano** |
| [Tide Table](https://alongtrackgames.com/) (letto il sito; demo su Steam, uscita prevista nel primo trimestre 2027) | Simula maree, correnti, onde e sabbia di una costa | È un gioco di costruzione con la sabbia, senza un personaggio: conferma che le maree interessano |

**Che cosa non ho trovato:** un gioco d'azione in terza persona in cui marea, onde, scafi, oggetti e peso di chi gioca entrano nello stesso calcolo, e in cui quel calcolo decide dove si può andare. Ricerca breve: non è una prova che non esista.

## Le idee: il mare come meccanica

Da scegliere con Valerio. Nessuna è decisa.

1. **La marea solleva per te.** Con la bassa Wren lega botti vuote a una cosa pesante sul fondo; quando l'acqua sale, la solleva. Recuperi, varchi da aprire, relitti da spostare. È la spinta di Archimede vera: una botte da 225 litri regge circa 200 kg. Si lega ai massi appesi alle botti già approvati per il molo.
2. **L'onda giusta.** Le onde arrivano a gruppi, alcune più alte. Si salta dal molo alla barca sulla cresta; si passa la cengia fra due onde. Si impara guardando il mare, senza icone.
3. **La barca sente quello che fai.** Il carico e Wren la inclinano: messo male pesca di più, prende acqua dal bordo, tocca il fondo prima. Caricare bene diventa un gioco.
4. **Il mare porta e restituisce.** Ciò che cade in acqua va dove lo portano onde e marea e resta sulla riga dell'alta. Si trovano cose diverse a ogni secca; un oggetto perso si può ritrovare.
5. **Mareggiata.** Una notte rara con il mare molto più alto rimette a galla ciò che le maree normali non muovono. È già la spiegazione del relitto.

Consiglio di partire da 1 e 2: usano ciò che c'è e si capiscono da sole.

## La zattera: tre meccanismi veri

Oggi nessuno la tira: parte da sola e fa 11,45 m a 2 m/s. Con circa 0,8 m² di botti sott'acqua servirebbero circa 1.600 N, come sollevare 165 kg: **non è realistico**. Forza = ½ × densità × area × velocità², coefficiente 1 (stima).

| | A. Fune tirata a mano | B. Argano a manovella | C. Traghetto a corrente |
| --- | --- | --- | --- |
| Come funziona | La fune è fissa fra i due pali; chi è a bordo la tira, una bracciata alla volta. Dalla riva la si richiama con una seconda cima | Un tamburo con manovella avvolge la fune | Lo scafo si mette di traverso e la corrente lo spinge lungo la fune |
| Esempio vero | Traghetti a fune, dal [XIII secolo a Hampton](https://en.wikipedia.org/wiki/Cable_ferry); alcuni oggi ancora a mano | [Saugatuck, Michigan](https://en.wikipedia.org/wiki/Cable_ferry): una persona, circa 0,3 m/s | [Imbersago sull'Adda](https://www.ilpost.it/2026/05/15/traghetto-leonardo-imbersago-adda/), detto di Leonardo |
| Traversata | Circa 19 s con 150 N, 15 s con 250 N | Circa 38 s | Dipende dalla corrente |
| Qui è credibile? | **Sì.** Le botti, la fune e gli anelli ci sono già | Sì, ma ferro e ingranaggi sono troppi per una zattera fatta con le botti di un relitto | **No.** Fra spiaggia e secca la marea muove l'acqua a pochi centimetri al secondo (stima) |
| Nel gioco | Tieni il comando e tiri: senti il peso, l'onda ti frena o ti aiuta, puoi fermarti a metà | Lento, sempre uguale | Solo aspettare |
| Che cosa serve | Movimento delle braccia di Wren (video: costo e sì a parte); cima di richiamo | Modello nuovo, movimento della manovella | Corrente vera |

**Scelta di Valerio: A, ma più veloce (D-152):** 15-20 secondi sarebbero noiosi. Obiettivo 8-10 secondi, da provare.

[Com'è fatta, comandi, forze e tempi misurati](#passo-2-la-zattera-tirata-a-mano).

C resta una buona idea per un traghetto più grande nel canale aperto dei Narrows, se un giorno la corrente ci sarà.

## Piano a passi

Costi **stimati** in millisecondi di processore sul PC, salvo dove scritto; la spiaggia al tramonto è già a 58-59 fps, quindi ogni passo si misura e si spegne lontano da chi gioca.

| Passo | Che cosa | Costo |
| --- | --- | --- |
| 1. **Scritto, spento** | Barca sotto la gru: galleggiamento, cime, fondo, peso di Wren | vedi sotto |
| 2. **Scritto, spento** | Zattera tirata a mano in 8-10 secondi, che beccheggia e sente le onde | 0,035 nel cloud; sul PC non misurato |
| 3 | Wren in acqua: le onde la spingono e la trattengono | 0,02 |
| 4 | Oggetti che galleggiano o affondano (botti, casse, remi): al massimo 8 svegli insieme | 0,2 |
| 5 | L'acqua risponde: scia e onde di barche e oggetti su una griglia vicino a Wren | 0,3-0,5 di scheda video: il più caro, prima una prova |
| 6 | Nuotare, aggrapparsi, risalire a bordo | animazioni, non calcolo |
| 7 | Prima meccanica scelta fra le idee | da stimare |

## Passo 2: la zattera tirata a mano

Scritta e **spenta con la marea**: senza marea la zattera si muove ancora come prima. Scheda breve (D-152). **Movimento e tempi approvati da Valerio sul video il 2/1/2027 (17:43 UTC);** mancano gli fps sul PC, i suoni e il gesto vero delle braccia.

**Che cosa fa chi gioca**

| Dove | Comando | Che cosa succede |
| --- | --- | --- |
| A bordo | Tenere premuto il tasto d'azione | Wren va alla fune e tira una bracciata dopo l'altra verso l'altra riva. Arriva sempre |
| A bordo | Ripremere mentre l'onda spinge | La bracciata dopo è con tutto il peso: vale di più. Contro l'onda vale meno di quella normale |
| A bordo | Lasciare | La zattera scivola, rallenta e resta dov'è, in balia delle onde. Wren è libera; se riprende, riparte verso dove guarda |
| Dalla riva | Tenere premuto in testa all'approdo | La tira a sé con una cima più sottile, legata alla zattera e girata attorno al palo. Stessi comandi |
| Ovunque | Saltare o schivare | Lascia la fune |

**Come è fatta**

- **Le botti sono già per il lungo** (controllato sul modello: due file da 2,78 m lungo la fune). Non serve cambiare il modello approvato.
- **Peso:** 790 kg vuota, quelli dell'acqua che sposta; con Wren pesca 2 cm in più e si inclina verso di lei di circa 1 grado.
- **Acqua:** davanti oppone 0,385 m², coefficiente 0,8 (stimato dai cilindri lunghi). Onde e acqua che va e viene la alzano, la inclinano, la spingono e la frenano: è lo stesso calcolo della barca (`FloatingHull`).
- **Tiro di Wren** (valori medi di una bracciata di 0,9 s, modificabili in `raft_ferry.gd`): normale 470 N (48 kg), a tempo fino a 680 N (69 kg, più del suo peso: dura una bracciata), contro l'onda 320 N (33 kg).
- **Arrivo:** le mani frenano la fune (al massimo 700 N), poi un gancio la tiene all'approdo.

**Quanto è vero.** La stima precedente (34 kg per 9 secondi) contava solo la velocità media, non lo sforzo per mettere in moto 850 kg. Per stare in 8-10 secondi servono circa 48 kg di media: il tiro di una persona molto forte con i piedi puntati, credibile per dieci secondi e non per un minuto (stima, nessuna misura di tiro trovata o cercata). Con 30 kg la traversata dura circa 12 secondi.

**Tempi misurati** nel porto con la piena (nel cloud, otto traversate per riga, metà per verso, in momenti diversi dell'onda; secondi dalla presa della fune all'arrivo):

| Mare | Che cosa fa chi gioca | Più veloce | Media | Più lenta |
| --- | --- | --- | --- | --- |
| Di oggi (onda di 22 cm al largo) | Tiene premuto | 9,2 | **9,6** | 10,0 |
| Di oggi | A tempo con l'onda | 7,8 | **8,8** | 9,5 |
| Di oggi | Richiamo dalla riva, tiene premuto | 8,9 | 9,6 | 10,0 |
| Mosso (45 cm) | Tiene premuto | 7,4 | 9,3 | 10,6 |
| Mosso | A tempo con l'onda | 6,8 | 8,8 | 9,4 |
| Mosso | Richiamo dalla riva, tiene premuto | 8,0 | 9,3 | 10,8 |

Premere di continuo senza guardare l'onda sta nel mezzo (8,3-10,1 secondi in otto traversate con valori quasi uguali): le bracciate contro valgono meno. **Il richiamo dura quanto una traversata:** chi trova la zattera dall'altra parte tira due volte.

**Segnaposto:** il corpo di Wren usa il movimento della manovella della gru, con le mani portate sulla fune. Le braccia che si alternano sulla fune chiedono un video vero (costo e sì a parte).

**Non fatto:** suono proprio della fune nell'acqua e dell'urto all'approdo (oggi lo stesso scricchiolio di prima); la cima di richiamo avanzata non fa un mucchio sul pontile.

**Codice:** `zone/raft_ferry.gd`; `ZoneCarrier` resta uguale per il montacarichi e ha solo un modo in più, `driven`. **Prove:** `tests/unit/levels/test_raft_ferry.gd`, `tests/integration/levels/test_tide_works.gd`. **Ripresa:** `harbour_tide_film.json`, riprese `tiro_*`.

## Passo 1: come è fatta la barca

- **Spinta:** lo scafo è diviso in 5 fette da prua a poppa, due colonne ciascuna. Ogni colonna legge l'altezza dell'onda, la stessa che si vede, e spinge quanto l'acqua che sposta. Salita, beccheggio e rollio nascono da lì.
- **Peso:** 1,4 t, quelle dell'acqua che sposta a 40 cm di pescaggio. Rolla in circa 2,2 secondi e sale e scende in 1,2 (calcolo); misure di barche vere simili: non trovate.
- **Onde:** la pendenza la spinge avanti e indietro; l'acqua la trascina di traverso più che di punta.
- **Cime:** quattro, non più due: con due sole verso la banchina la risacca la portava contro il muro. Tirano solo da tese.
- **Fondo:** chiglia e due gambe toccano la sabbia. In secca si corica da sola di circa 6 gradi verso il mare.
- **Forze che durano** (vela, remi, timone): `push(at, force)`, con il punto nel mondo e la forza in newton. Vale per un solo passo, quindi chi spinge la richiama prima di ogni `step`; più spinte si sommano, ognuna nel suo punto. Come `haul`, mette in moto anche l'acqua trascinata (di lato l'80% del peso); `strike` resta per i colpi secchi. Oggi nel gioco non la usa ancora nessuno.
- **Wren:** 62 kg dove sta in piedi. Sul fianco la barca si inclina di circa 2 gradi; se salta dentro, riceve il colpo.
- **Risparmio:** in secca e ferma non calcola niente; oltre 110 m dalla telecamera sta dove la metterebbe il mare fermo.
- **Misurato nel porto con la piena** (40 secondi simulati nel cloud, onde di [maree.md](maree.md) passo 4):

  | Mare | Su e giù | Beccheggio | Rollio | Tiro più forte di una cima |
  | --- | --- | --- | --- | --- |
  | Di oggi (onda di 22 cm al largo) | 25 cm | da -3 a +4 gradi | da -4 a +3 gradi | circa 210 kg |
  | Mosso (45 cm) | 46 cm | da -10 a +7 gradi | da -9 a +9 gradi | circa 250 kg; negli incavi la chiglia tocca la sabbia |

- **Costo:** 0,034 ms per passo di fisica nel cloud; sul PC non misurato.
- **Prove:** `tests/unit/levels/test_floating_hull.gd` e `tests/integration/levels/test_tide_works.gd`: Wren sale, resta a bordo 10 secondi con il mare mosso e scende.
- **Non fatto:** la barca non imbarca acqua, non affonda e non urta i muri. Le onde alte della prova «mosso» non sono un tempo del gioco: servono a vedere la differenza.
- **Codice:** `zone/floating_hull.gd` (i conti, senza scena) e `zone/tide_works.gd`. Lo stesso scafo servirà per zattera, botti e barca della cantina.
