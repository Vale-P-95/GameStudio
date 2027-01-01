# Il relitto della secca

Grigio percorribile, seconda misura: Valerio ha chiesto la nave più grande del 25% e meno legno monocromo (28/12/2026, 16:25). Misure in `tools/blender/narrows_porto/zone/relitto.py`, disegni con `disegna_relitto.py`, fonti in [relitti e cocche](../../../docs/ricerche/relitti-e-cocche/README.md). Skill usata: `level-design`.

**Modello finito, a passi (1/1/2027):** 1 scafo, ponte, stiva e cabina: fatto, aspetta il parere di Valerio; 2 albero, corde, argano, carico e arredi; 3 roccia della secca e pontiletto: fatti e approvati (1/1/2027, 19:55 UTC); sabbia aggiunta nella quantità chiesta da lui. Script: `tools/blender/narrows_porto/zone/relitto_nave.py`, `secca_rupe.py`, `secca_pontiletto.py`.

## Nave nera (D-118, supera gli aspetti descritti sotto)
Script: `relitto_nave.py` (scafo) e `relitto_poppa.py` (poppa e cio' che sporge). Tavole: [prima e dopo](../../../production/qa/evidence/narrows-porto/nave-nera-prima-dopo-2027-01-01.jpg), [misure](../../../production/qa/evidence/narrows-porto/nave-nera-misure-2027-01-01.jpg).

| Misura | Prima | Ora | Navi vere |
|---|---|---|---|
| Scafo | 28,8 x 9,0 m (3,2 a 1) | 28,8 x 8,25 m (3,5 a 1) + 1,4 m di sbalzo | Mayflower II 27 x 7,8 m; Golden Hinde 31,1 x 7,0 m |
| Specchio a terra / al dragante | 5,2 / 7,2 m | 4,2 / 6,7 m | stretto in basso, largo sopra |
| Cabina | alta 3,3, lunga 5,1 m | alta 2,9, lunga 6,5 m | alta circa 2 m (stima) |
| Porta segata | 1,75 x 2,7 m | 1,3 x 2,7 m | - |

Cabina e stiva restano piu' alte del vero per la telecamera. **Ogni pezzo ha un motivo:** le cinte legano lo scafo; la mensola allarga le sartie e i suoi ferri scaricano sulla seconda cinta; l'albero pende verso il porto, quindi le sartie di ponente sono tese e quelle di levante pendono; gli sportelli danno aria e luce alla stiva; il timone e' girato verso il mare e libera la porta; le tavole dello specchio sono oblique come nelle poppe quadre; l'ariete dello stemma e' quello della polena. Niente cannoni, niente fasce dipinte.
**Colori:** pece su fianchi e cinte, pece consumata con il rovere che affiora sui fianchi della cabina, spigoli delle cinte piu' chiari perche' si leggano in ombra, legno nudo negli intagli, ruggine solo sotto i ferri.
**Foto di riferimento** (Flickr, CC BY 2.0): HMS Surprise, tiarescott e Port of San Diego; Mayflower II, Jeff Egnaczyk; USS Constitution, Abi Skipp; Vasa, Derek Morrison.
**Seconda tappa: prua, ponte, argano, albero** (`relitto_prua.py`, `relitto_alberatura.py`; [prima e dopo](../../../production/qa/evidence/narrows-porto/nave-nera-prua-prima-dopo-2027-01-01.jpg), [misure](../../../production/qa/evidence/narrows-porto/nave-nera-prua-misure-2027-01-01.jpg)).

| Misura | Modello | Navi vere |
|---|---|---|
| Albero, dalla chiglia alla rottura | circa 20 m, 62 cm in basso | regola: 2,5 volte la larghezza, 20,6 m; circa 57 cm (stima) |
| Bompresso | circa 11,5 m, spezzato | regola: come l'albero di prua, 18 m intero |
| Sperone oltre la ruota | 4,4 m | 4-6 m (stima dalle foto) |
| Ancora | 2,7 m | 2,5-3,5 m (stima) |
| Parapetto di prua | circa 0,9 m | circa 1 m (stima) |

La regola e' quella riportata da [Jonas Moore](https://distantreader.org/stacks/earlyprint/txt/A50859.txt), che la da' come indicativa. **Perche' ogni pezzo e' li':** il bompresso e' legato allo sperone con la trinca; l'ancora di levante e' rimasta appesa alla gru, a ponente pende solo la gomena; il corrimano alto di ponente si e' rotto nell'urto; la coffa sta dove finiscono le sartie; la fune dell'argano va dritta al bozzello dell'albero, e quando la cima si alza il modello cambia con lei. L'argano resta orizzontale perche' la fune lo prende di fronte; quello della foto di HMS Victory e' verticale.
**Foto di riferimento** (Flickr, CC BY 2.0): CaptMikey9, Roser Goula, Ian Dick, Forsaken Fotos, xiquinhosilva, Port of San Diego.
**Terza tappa: stiva e cabina** (`relitto_dentro.py`, modello a parte `relitto_dentro.glb`, nodo `RelittoDentro`; [prima e dopo con le misure](../../../production/qa/evidence/narrows-porto/nave-nera-interni-prima-dopo-2027-01-01.jpg)).

| Misura | Modello | Navi vere |
|---|---|---|
| Stiva, larga a 1,5 m da terra | 5,5 m a poppa, 6,8 m al centro | Mayflower, ponte di batteria: circa 7,3 m ([mayflowerhistory.com](https://mayflowerhistory.com/cross-section)) |
| Stiva, alta | 3,8-5,1 m | Mayflower, ponte di batteria: circa 1,7 m; qui e' piu' alta per la telecamera |
| Cabina | alta 2,9, larga 5,7-6,9, lunga 6,3 m | alta circa 2 m (stima) |
| Botte grande / macina / cuccetta | 94 x 72 cm / 124 x 29 cm / 170 x 90 cm | dalle foto e d'uso comune (stima) |

**Perche' ogni cosa e' li'.** La nave e' naufragata da anni e i pescatori la usano.
- *Della nave:* la ghiaia e' la zavorra e tiene ferme le botti; la calce teneva la stiva chiara e asciutta, ed e' caduta dove batte l'acqua; braccioli e puntali reggono il ponte sopra le macine; la paratia a listelli divideva le botti dal carico e lascia passare l'aria; il paranco serviva a muovere le macine. In cabina restano i pannelli (mancano dove piove dal tetto), il tavolo con la carta, la credenza quasi vuota, la tela dipinta a scacchi, che l'acqua ha sollevato sull'orlo.
- *Dei pescatori:* nasse, banco per ripararle, remi, sacchi di sale, badile e cesta accanto alla ghiaia spalata; in cabina il focolare rimesso in uso, le ciotole, la coperta sulla cuccetta e un pagliericcio per chi resta bloccato dal mare. Le lanterne di corno si accendono la sera.

La grata aperta mette le due ante una sull'altra verso il porto, perche' dall'altra parte c'e' la credenza. Niente cannoni ne' polvere. Parete della cabina e assi che pendono dal tetto non sono state toccate.
**Foto di riferimento** (Flickr, CC BY 2.0): HMS Victory, Ian Dick e Jon Connell; HMS Trincomalee, virtusincertus; Shtandart, Carl Christian Grøndahl.
**Mancano:** roccia e pontiletto sono descritti qui sotto.

## La secca
[Tavola, prima e dopo](../../../production/qa/evidence/narrows-porto/secca-relitto-2027-01-01.jpg). **Ogni pezzo ha un motivo:** gli strati pendono tutti verso il mare, come in una secca vera, e le fratture li tagliano in blocchi; la roccia è spianata dove la nave poggia, dove si passa e dove Wren compare; le pozze stanno nei punti bassi, lontano dai percorsi; le alghe crescono solo nella fascia che la marea bagna. La sabbia ([prima e dopo](../../../production/qa/evidence/narrows-porto/secca-sabbia-2027-01-01.jpg)) sta dove il mare la lascia: conche riparate, fianco della nave verso il porto, fondo delle pozze, attorno al pontiletto; a ponente, dove batte l'onda, e dove Wren compare la roccia resta nuda. Il pontiletto è fisso: assi inchiodate su tre travi, due dormienti fermati alla roccia con perni di ferro, una traversa con bulloni passanti su due pali piantati in acqua. I due pali della fune stanno fuori dal passaggio, a quota 1,70, con il solco consumato a 1,15 dove corre la fune della zattera.

## La nave
Nave da carico di 29 m, un albero di 19 m, cabina sotto il cassero. **Proposta, non ancora trama:** portava macine da mulino. Una mareggiata l'ha posata su due denti di roccia; il peso delle macine, al centro, l'ha spezzata a metà. La poppa è rimasta dritta, la prua è bassa. I pescatori hanno segato una porta nel fasciame, preso vele e cordame, e tengono in stiva le nasse. Stavano sollevando la cima dell'albero con l'argano di prua: la fune è ancora tesa.

## Il giro
1. Dalla scala si arriva a poppa. Porta segata nel fasciame; sopra, una finestra della cabina.
2. Stiva: dalla grata nel soffitto scende la luce della cabina, ma da sotto non si apre.
3. Fuori dalla spaccatura c'è il campo fra i due pezzi, con l'unico scontro. Dal ponte lo si vede prima. Una macina rotolata fuori fa da riparo.
4. Tre modi per salire sul ponte: la rampa del ponte crollato; gli scogli a ponente, per chi li nota; la scala della grata, una volta aperta.
5. La porta della cabina è chiusa dalla cima dell'albero caduta. Una fune porta l'occhio fino all'argano di prua.
6. Strada alta: tre salti di 2,2 m su due scogli fino alla prua. Chi cade è nel campo e risale.
7. L'argano solleva la cima. In cabina la cassa sta al sole, sotto il tetto crollato; il focolare è contro la parete.
8. Dalla cabina si apre la grata: cala una scala, e stiva e ponte restano collegati. Finché la grata è chiusa la scala è appesa sotto i bagli con due cime, e si vede fra i listelli; aperta, sta agganciata con due ferri alla battuta di prua. Un piolo è rifatto e uno è fermato con la canapa. La scala sta sul bordo di prua della botola, lunga 2,25 m verso poppa: quando Wren comincia a scendere la vista le gira dietro in mezzo secondo e passa dalla botola con lei.
9. Le tavole del tetto cadute dentro fanno da rampa fino alla vedetta, facoltativa; le assi spezzate che pendono dal bordo la fermano in cima alla rampa, dove si arrampica. Dal ponte la vedetta non si raggiunge: una prova automatica lo controlla, perché altrimenti si salterebbe l'argano.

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
