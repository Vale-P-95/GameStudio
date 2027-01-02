# Mare vivo: la fisica dell'acqua con barche, zattera, oggetti e Wren

2/1/2027. Chiesto da Valerio (chat del progetto, 15:47 UTC): galleggiamento realistico secondo frequenza e intensità delle onde, meccanismo della zattera, acqua che agisce su Wren, oggetti e barche. Il mare è il punto cruciale del gioco. **Stato: piano da approvare; barca sotto la gru, oggetti, Wren in acqua e scia sono scritti e restano spenti.**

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

- **Che cosa costa al realismo:** 11,45 m in 9 secondi sono 1,27 m/s. Con le botti di traverso servono circa 660 N (67 kg), troppo per una persona; messe per il lungo, con coefficiente 0,5, circa 330 N (34 kg): uno sforzo forte ma credibile per pochi secondi. Il resto lo danno le onde a favore. Coefficienti stimati.
- **Che cosa fa chi gioca (proposta):** tiene premuto per tirare; un colpo a tempo con l'onda che spinge dà più velocità, l'onda contraria frena; se molla, la zattera scivola e rallenta. Chi non va a tempo arriva lo stesso.
- **Richiamo:** dall'altra riva Wren tira la stessa fune e la zattera le viene incontro, con gli stessi tempi.

C resta una buona idea per un traghetto più grande nel canale aperto dei Narrows, se un giorno la corrente ci sarà.

## Piano a passi

Costi **stimati** in millisecondi di processore sul PC, salvo dove scritto; la spiaggia al tramonto è già a 58-59 fps, quindi ogni passo si misura e si spegne lontano da chi gioca.

| Passo | Che cosa | Costo |
| --- | --- | --- |
| 1. **Scritto, spento** | Barca sotto la gru: galleggiamento, cime, fondo, peso di Wren | vedi sotto |
| 2. In un lavoro a parte | Zattera tirata a mano in 8-10 secondi, che beccheggia e sente le onde | 0,05 |
| 3. **Scritto, spento** | Wren in acqua: le onde la spingono e la trattengono | nel cloud 0,003 |
| 4. **Scritto, spento** | Oggetti che galleggiano o affondano: al massimo 8 svegli insieme | nel cloud circa 0,08 per 8, senza gli urti |
| 5. **Scritto, spento** | L'acqua risponde: scia e onde di barche e oggetti su una griglia vicino a Wren | scheda video, da misurare sul PC |
| 6 | Nuotare, aggrapparsi, risalire a bordo | animazioni, non calcolo |
| 7 | Prima meccanica scelta fra le idee | da stimare |

## Passo 1: come è fatta la barca

- **Spinta:** lo scafo è diviso in 5 fette da prua a poppa, due colonne ciascuna. Ogni colonna legge l'altezza dell'onda, la stessa che si vede, e spinge quanto l'acqua che sposta. Salita, beccheggio e rollio nascono da lì.
- **Peso:** 1,4 t, quelle dell'acqua che sposta a 40 cm di pescaggio. Rolla in circa 2,2 secondi e sale e scende in 1,2 (calcolo); misure di barche vere simili: non trovate.
- **Onde:** la pendenza la spinge avanti e indietro; l'acqua la trascina di traverso più che di punta.
- **Cime:** quattro, non più due: con due sole verso la banchina la risacca la portava contro il muro. Tirano solo da tese.
- **Fondo:** chiglia e due gambe toccano la sabbia. In secca si corica da sola di circa 6 gradi verso il mare.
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

## Passi 3, 4 e 5: oggetti, Wren e acqua che risponde

**Che cosa si vede nel gioco, quando è acceso:**

| Cosa | Peso | Che cosa fa |
| --- | --- | --- |
| Botte vuota | 48 kg | Galleggia alta, rotola, va a riva |
| Botte sfondata | 48 kg | Si riempie in circa 20 secondi e resta a filo d'acqua |
| Botte di vino | 273 kg | Quasi tutta sotto |
| Botte di pesce salato, sacco di sale | 318 e 75 kg | Affondano |
| Cassa vuota | 19 kg | L'acqua entra fra i listelli e la abbassa |
| Cassa di chiodi | 140 kg | Affonda quando si riempie |
| Asse e trave | 15 e 78 kg | Piatte sull'acqua |

Pesi calcolati da misure e materiali, da rivedere con gli oggetti veri del porto.

**Wren, velocità massima con il solo passo (a terra 4,5 m/s):**

| Acqua | 10 cm | 30 cm | 50 cm | 80 cm | 100 cm | 120 cm | 140 cm |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Calcolo vero | 4,5 | 2,7 | 2,1 | 1,5 | 1,1 | 0,8 | 0,6 |
| Nel gioco (D-159) | 4,5 | 4,1 | 3,2 | 2,3 | 1,8 | 1,3 | 0,9 |

- **Ginocchia:** un'onda da 0,9 m/s non la sposta. **Petto:** la stessa acqua la porta via piano. **Dove non tocca:** galleggia con la testa fuori e va con la corrente.
- **Meno lenta del vero (D-159):** la velocità calcolata è moltiplicata per 1,55 (`EASE` in `wader_forces.gd`). Senza acqua viva, con un metro d'acqua va al 55% della velocità di terra.
- **Non torna più indietro da sola:** con l'acqua viva accesa, in acqua alta non viene riportata all'asciutto.

**Corrente:** va e viene con l'onda, porta verso riva dove l'onda rompe, corre lungo la spiaggia se l'onda arriva di traverso, entra ed esce con la marea.

**Non fatto:** vento sugli oggetti; movimento di nuoto; misura sul PC.

**Per accenderla nelle prove:** parola `acqua_viva` dopo `--` nell'avvio, come per la marea.

**Prove:** `tests/unit/levels/test_wader_forces.gd`, `tests/integration/levels/test_sea_drift.gd`. **Filmati:** `tools/godot/harbour_tide_film.tscn` con `harbour_water_film.json`.

## Che cosa galleggia nel porto e perché

[Mappa e foto della disposizione](../../../production/qa/evidence/narrows-porto/oggetti-in-mare-2027-01-02.jpg).

**Stato: disposizione approvata da Valerio (D-160), spenta.** Si accende con l'acqua viva (`HarbourSea.alive`, oppure `acqua_viva` dopo `--`). Dati: `src/levels/narrows_porto/data/cose_in_mare.json`; codice: `water/harbour_afloat.gd`, `water/sea_net.gd`.

| Cosa | Dove (x, z) | Perché sta lì | Che cosa la tiene |
| --- | --- | --- | --- |
| Botte vuota | Pontile, lato spiaggia (-4,6; 8,7) | Scorta per la zattera, che sta a galla su botti come questa | Cima di 1,9 m a un palo del pontile |
| Botte sfondata | Accanto (-2,3; 9,0) | Tolta dalla zattera, aspetta una riparazione | Cima di 2,2 m al palo vicino |
| Rete a pali, 5 m | Bagnasciuga (-9,5; da 10 a 14,6) | I pescatori la lasciano coprire dalla piena e raccolgono il pesce in secca | Tre pali |
| Gavitello della nassa | Davanti alla rete (-15; 12,5) | Segna una nassa sul fondo | Cima di 2,2 m al fondo |
| Rete calata, 6,6 m | Sotto la cengia (da 0,95 a circa -5,5; -19,4) | Si cala e si ritira dalla cengia, dove sono ceste e attrezzi | Un piolo nella roccia e un gavitello ancorato |
| Cassa vivaio | Acqua fonda ai piedi della cengia (-1,3; -13,6) | I listelli lasciano passare l'acqua: il pescato resta vivo | Cima di 3,9 m al fondo |
| Asse e trave | Angolo fra scivolo e massi (39-40; 9-11) | Legname del relitto portato dal mare | Niente: si muovono con l'alta |

**Non ci sono** sacchi di sale, botti di pesce e casse di chiodi: nessuno li lascerebbe dove arriva il mare.

- **Passaggi liberi:** zattera e pontile, barca sotto la gru, scala e scivolo sono zone da tenere sgombre. L'acqua ne allontana gli oggetti a 0,45 m/s: è un aiuto nostro, non una corrente vera. Fra pontile e rete restano circa 3 m per il guado.
- **Reti:** 55 nodi calcolati 30 volte al secondo; le maglie le disegna la scheda video. Sugheri in alto, piombi in basso, spinta di onde e corrente, Wren le sposta con il corpo. La rete a pali la ferma, quella calata no.
- **Quando la marea salta** da un'ora all'altra tutto torna al suo posto.
- **Prove:** `tests/integration/levels/test_harbour_afloat.gd` fa scendere e risalire la marea (da +0,67 a -1,47 m, più in fretta che nel gioco), vista da vicino e da lontano: niente sotto la sabbia, scagliato, sospeso o nei passaggi. `test_sea_net.gd` prova le reti da sole.
- **Filmati:** `tools/godot/harbour_tide_film.tscn` con `harbour_afloat_film.json`.
- **Limiti:** la rete non frena Wren e non si impiglia. La tensione della rete sul gavitello è quella di una cima. La nassa sul fondo non è disegnata. Fps sul PC **non misurati**.
