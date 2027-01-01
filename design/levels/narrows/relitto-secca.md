# Il relitto della secca

Grigio percorribile, seconda misura: Valerio ha chiesto la nave più grande del 25% e meno legno monocromo (28/12/2026, 16:25). Misure in `tools/blender/narrows_porto/zone/relitto.py`, disegni con `disegna_relitto.py`, fonti in [relitti e cocche](../../../docs/ricerche/relitti-e-cocche/README.md). Skill usata: `level-design`.

**Modello finito, a passi (1/1/2027):** 1 scafo, ponte, stiva e cabina: fatto, aspetta il parere di Valerio; 2 albero, corde, argano, carico e arredi; 3 roccia della secca e pontiletto. Script: `tools/blender/narrows_porto/zone/relitto_nave.py`.

## La nave
Cocca da carico di 29 m per 9, un albero di 19 m, cabina sotto il cassero. **Proposta, non ancora trama:** portava macine da mulino. Una mareggiata l'ha posata su due denti di roccia; il peso delle macine, al centro, l'ha spezzata a metà. La poppa è rimasta dritta, la prua è bassa. I pescatori hanno segato una porta nel fasciame, preso vele e cordame, e tengono in stiva le nasse. Stavano sollevando la cima dell'albero con l'argano di prua: la fune è ancora tesa.

## Il giro
1. Dalla scala si arriva a poppa. Porta segata nel fasciame; sopra, una finestra della cabina.
2. Stiva: dalla grata nel soffitto scende la luce della cabina, ma da sotto non si apre.
3. Fuori dalla spaccatura c'è il campo fra i due pezzi, con l'unico scontro. Dal ponte lo si vede prima. Una macina rotolata fuori fa da riparo.
4. Tre modi per salire sul ponte: la rampa del ponte crollato; gli scogli a ponente, per chi li nota; la scala della grata, una volta aperta.
5. La porta della cabina è chiusa dalla cima dell'albero caduta. Una fune porta l'occhio fino all'argano di prua.
6. Strada alta: tre salti di 2,2 m su due scogli fino alla prua. Chi cade è nel campo e risale.
7. L'argano solleva la cima. In cabina la cassa sta al sole, sotto il tetto crollato; il focolare è contro la parete.
8. Dalla cabina si apre la grata: cala una scala, e stiva e ponte restano collegati. La scala sta sul bordo di prua della botola, lunga 2,25 m verso poppa: quando Wren comincia a scendere la vista le gira dietro in mezzo secondo e passa dalla botola con lei.
9. Le tavole del tetto cadute dentro fanno da rampa fino alla vedetta, facoltativa. Dal ponte la vedetta non si raggiunge: una prova automatica lo controlla, perché altrimenti si salterebbe l'argano.

## Misure
Ponte a 6 gradi in lungo, prua a 9,6, salti sotto 2,5 m, un solo scontro. Stiva alta 4,3 m, larga 5,3-6,1 m a terra; cabina alta 3,1 m, larga 7,4; campo 11 x 14 m. La secca si è allargata di 1-3 m per lato: intorno alla nave si passa ovunque.
`NAVE=23 python3 zone.py` rifà la nave piccola.

## Materiali e colori
Ogni colore ha una causa, così chi modella sa dove metterlo.

| Dove | Che cosa si vede | Perché |
|---|---|---|
| Ponte, cassero, murate al sole | rovere grigio argento, vena aperta | sole e vento |
| Tavole alte sotto gli aggetti, lato porto, interno della cabina | resti di ocra rossa e ocra gialla, a scaglie | dove la pioggia non batte |
| Opera viva | catrame di pino bruno chiaro, sbiadito, mai nero, toppe quadrate di piombo grigio | riparazioni sotto la linea d'acqua |
| Giunti del fasciame | muschio verde bruno sotto listelli, grappe di ferro | calafataggio delle cocche |
| Sotto chiodi, cardini del timone, staffe | colature di ruggine arancio, solo verso il basso | ferro e sale |
| Pulegge dei bozzelli, piastra della cassa | bronzo verde chiaro | sale |
| Piede dello scafo, solo lato mare, fino a 1 m | alghe verdi, cirripedi chiari, cozze | mareggiate |
| Bordi alti orizzontali | licheni arancio e grigio chiaro | spruzzi senza sommersione |
| Rotture | rovere grigio, scheggiato ma smussato, appena più chiaro del fasciame | il naufragio è vecchio di anni: anche le rotture hanno preso sole e sale |
| Stiva | macine crema, sale bianco sui corsi alti, corsi bassi umidi | ombra e umidità |
| Fra i due pezzi | ciottoli chiari di zavorra | usciti dalla rottura |
| Pennone | due strisce di tela ocra | troppo in alto per chi l'ha recuperata |
| Cabina | focolare di mattoni rossi su sabbia | la cucina di bordo |

I licheni neri della fascia bassa, veri in natura, non si usano: sembrerebbero inchiostro.

## Scelte
Approvate con le tavole il 28/12/2026, 16:56:
- nave di 29 m che portava macine da mulino (l'origine resta fuori dalla trama finché non se ne parla);
- testa d'ariete intagliata in cima al dritto di prua, per riconoscere la nave da lontano: le cocche vere non l'avevano;
- ricompensa nella cassa: il lanciasagole, che serviva a tirare una fune dalla barca alla rupe. Oggi sta nella fessura della riva vecchia ([scrigni](../../mechanics/scrigni-e-ricompense.md)): si sposta quando si costruisce la secca.

## Mancano
Interazione vera con l'argano (nel grigio basta avvicinarsi), nemici, misura sul PC.
