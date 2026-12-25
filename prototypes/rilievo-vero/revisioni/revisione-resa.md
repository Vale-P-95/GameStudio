# Revisione indipendente della resa: rilievo vero (25/12/2026)

Giudizio dato solo sulle immagini ferme del prototipo, senza averci lavorato. I valori proposti sono **stime a occhio, da provare**: non sono stati renderizzati.

**Visto:** le quattro tavole `confronto.jpg`, circa 20 immagini singole, le 6 del gioco di oggi, la tavola rocce-terreni e il riassunto delle Pianure.
**Non visto:** i 37 concept `hollow-plains*.jpg` del repository sono tutti puntatori LFS. Il confronto con i borghi disegnati (piazza, muri, moduli) manca. Non ho visto il movimento.

## Verdetto

1. **La forma c'è.** Gronde, spigoli e tronchi scolpiti sono tridimensionalità vera, non un filtro. È la direzione che Valerio chiede.
2. **La luce e i materiali non sono ancora quelli del gioco.** Tutte le tavole usano la luce realistica, senza contorno e con sole a 20 gradi. Le tavole approvate hanno facce chiare e pulite, ombre viola leggibili, dettaglio raccolto sui bordi. Qui le facce sono macchiate, i buchi quasi neri e la grana è fotografica.
3. **Mostrare a Valerio solo lo scolpito, con i coppi.** Il resto va ritoccato prima.

## Voti (bellezza e coerenza con le tavole, non bravura tecnica)

| Tecnica | Materiale | Prima | Dopo | Si vede subito? | Difetto principale |
|---|---|---|---|---|---|
| Scolpito | coppi | 5 | **8** | sì, molto | bocche dei coppi sfrangiate e nere da vicino |
| Scolpito | tronco e ciocchi | 5 | 7 | sì, dal contorno | ombre doppie: quelle dipinte nel colore più quelle vere |
| Scolpito | pietre in malta | 6 | 7 | sullo spigolo sì, di fronte poco | ciottoli tondi e gonfi, stirati sui fianchi |
| Scolpito | basamento a secco | 5 | 6 | sì | pietre come salsicciotti, stirate sullo spigolo |
| Scolpito | scandole di cedro | 6 | 7 | poco, solo bordo e colmo | venature troppo profonde: sembrano lamiera ondulata |
| Scolpito | paglia | **5** | **4** | sì, in peggio | frange nere a denti; sembra pelliccia bagnata |
| Pixel | muro a secco | 4 | 6 (di fronte 7) | sì, molto | da vicino i fianchi stirati fanno sembrare le pietre argilla molle |
| Pixel | gronda di coppi | 3 | 6 | sì | coppi come tappi, bordo basso dritto, tegole anche sotto la falda |
| Pixel | tronco | 5 | 6 | sì | metà in ombra quasi nera, contorno a scatti |
| Pixel | selciato | 5 | 6 | poco in piedi | fughe nere e larghe, ventagli uguali fino all'orizzonte |
| Pixel | paglia | 4 | 4 | sì | buchi neri sparsi, sembrano strappi |
| Suolo S2 | ciottoli | 4 | 6 (radente 5) | radente molto, in piedi abbastanza | cuscini di cuoio stirati; troppo scuri; bordi seghettati |
| Suolo S2 | selciato di granito | - | 7 | sì | grigio-viola freddo, moderno; bordo della strada netto |
| Suolo S2 | solchi arati | - | 7 | sì | troppo rossi e regolari; ombre blu-nere |
| Suolo S2 | erba di paglia | 4 | **2** | sì, in peggio | rosette da palma nana su chiazze nere |
| Suolo S2 | terra battuta | 5 | 5 | no | sfocata, buchini neri; orma lucida come bagnata |
| Suolo S1 | insieme | 4 | 5 | poco | sassi arrotondati, fughe marroni ancora disegnate |
| Luce | muro a secco | 6 | 6 | sì | più profondo ma perde muschio e colore nelle fughe |
| Luce | ciottoli | 5 | 6 | sì | fughe nere, facce macchiate di blu |
| Luce | scandole, arenaria | 6 | 6 | quasi no | non vale come tavola da mostrare da sola |
| Luce a tre toni (`toni_*`) | muro a secco | 6 | **7** | con discrezione | **la più vicina alle tavole approvate**: fughe marroni, muschio vivo |
| Luce a tre toni (`toni_*`) | solchi | - | 6 | - | solchi giusti, ma zolle a macchie dure |

Il trattino indica che non ho confrontato una versione "prima" di quel materiale.

## Difetti comuni, dal più grave

1. **Fughe e cavità quasi nere.** Le regole di stile vogliono il fondo in seppia `#2B1D14`, mai nero. Nelle tavole la fuga è marrone caldo e l'ombra è viola. La colpa è di tre scuri sommati: colore già scuro, occlusione, ombra propria.
2. **Facce macchiate.** Le normal map sono 1,5-4 volte più ripide dell'altezza (README di `luce/`): col sole basso ogni granello diventa una chiazza blu. È ciò che più fa sembrare "sporco" il risultato, e c'è già nel "prima".
3. **Texture stirata sui fianchi.** Righe verticali su sassi, spigoli del basamento e pietre a secco. Da vicino distrugge la verosimiglianza più di quanto il rilievo la aiuti. Lo ha anche il riferimento a geometria fitta: aggiungere triangoli non lo cura.
4. **Forma gonfia.** Le tavole hanno pietre **spaccate, piatte sopra, con spigolo smussato stretto**. Qui il profilo è a cupola. Va corretto nell'altezza, non nello shader.
5. **Ripetizione.** Nelle viste larghe si riconoscono ventagli del selciato, rosette d'erba e le stesse pietre.
6. **Scala.** Pietre della casetta grandi rispetto a porta e finestra; ciuffi d'erba grandi quanto pietre.
7. **Sagome seghettate** su bordi dei ciottoli, tronco e spigolo del muro nel pixel; frange nere sulle bocche dei coppi scolpiti.

## Ritocchi, in ordine di effetto

| # | Ritocco | Valore da provare |
|---|---|---|
| 1 | Rifare tutto con la luce a tre toni del gioco, contorno e colori veri | `light_storybook`, `relief_floor` da 0,25 a **0,40** |
| 2 | Schiarire le fughe | `RELIEF_SKY_LEAST` da 0,45 a **0,65**; colore del fondo schiarito del **35%** verso `#6B4A33` (`#5A4A38` per il suolo); nessun pixel del fondo sotto `#2B1D14` |
| 3 | Addolcire la normale | xy della normal map x **0,45** su pietre, ciottoli e terra; x **0,35** su cedro e corteccia; x **0,6** sui coppi. Tenere piena la forma grande, togliere la grana |
| 4 | Fianchi non stirati | proiezione sui tre assi dove la pendenza supera **45 gradi**, piena a **60**; se costa troppo, colore medio della pietra |
| 5 | Pietre piatte e spaccate | curva dell'altezza: livellare tutto sopra **0,70**, smusso nel **15-20%** esterno della pietra |
| 6 | Profondità per materiale | tabella sotto |
| 7 | Erba: togliere il rilievo dal suolo | profondità **0-2 cm**, senza ombra propria; volume dato dai ciuffi veri che il gioco ha già, che sono belli |
| 8 | Paglia: strati grandi, non fili | profondità da 16 a **6 cm**, altezza sfocata di 2-3 cm, fondo `#8A6428`, bordo di gronda pieno |
| 9 | Corteccia: togliere le ombre dipinte | schiarire gli scuri del colore del **50%** prima di accendere quelle vere |
| 10 | Penombra più morbida | da 0,03-0,05 a **0,08** rad |
| 11 | Rompere la ripetizione | rotazione per piastrella anche sull'altezza; tinta diversa per pietra, +/- **8%** di valore; terra e paglia nel 20-30% delle fughe |
| 12 | Colori delle Pianure | ciottoli e selciato verso `#C9A66B`-`#A9825A`; solchi da rosso a `#C08A4A` |

| Materiale | Profondità ora | Proposta |
|---|---|---|
| muro a secco | 11 cm | 7 cm |
| pietre in malta | 8 cm | 5 cm |
| ciottoli | 6 cm | 3,5-4 cm |
| selciato | 5 cm | 3 cm |
| solchi | 18 cm | 14 cm |
| terra battuta | 10 cm | 6 cm, solo forma larga |
| erba di paglia | 12 cm | 0-2 cm |
| paglia del tetto | 16 cm | 6 cm |
| coppi | 11 cm | 11 cm, invariata |
| scandole di cedro | 8 cm | 5 cm, con venature x 0,35 |
| corteccia | 7 cm | 6 cm |

## Che cosa mostrare a Valerio

- **Sì, subito:** scolpito, gronda di coppi contro il cielo (`p_eave` / `c_eave`), poi lo spigolo della casa (`p_corner` / `c_corner`). Due coppie, nient'altro.
- **Sì, dopo i ritocchi 1-6:** suolo S2 con selciato e solchi, dentro la piazza vera. Oggi l'erba nera ai lati rovina l'immagine.
- **Come supporto, non come novità:** la luce del rilievo. Serve a tutte le altre ma da sola sembra solo "più contrasto": rischia la stessa risposta delle pennellate.
- **No:** paglia in entrambe le versioni, erba in rilievo, terra battuta, S1, muro a secco nel pixel a 1,5 m, viste radenti dei ciottoli.
- **Scolpito o pixel?** Scolpito per tetti, spigoli e tronchi: il contorno è più credibile. Il pixel resta un ripiego per muri lunghi visti di fronte da oltre 3-4 m.

## Dove rende di più nel gioco

1. **Tetti del borgo** (`fontana.png`, `piazza.png`): il tetto rosso presso la fontana e quello della casa a destra della piazza. La gronda contro il cielo è il guadagno maggiore. I tetti a scandole della piazza hanno già tavolette leggibili: lì il guadagno è minore.
2. **Pavimento di piazza e fontana**: oggi lastre dipinte su un piano, molto evidenti in primo piano. È il posto giusto per S2, con lastre piatte, fughe color terra e 3 cm di profondità; non i ciottoli.
3. **Strada d'ingresso** (`terreno_vicino.png`): le lastre sembrano adesivi. Meglio poche lastre che affiorano di 3-4 cm che un rilievo su tutta la terra.
4. **Muri del borgo e del mastio** (`borgo_scala.png`): le pietre sono già modellate ma con texture stirata. Qui serve prima il ritocco 4; altro rilievo sopra le farebbe solo più gonfie.
5. **Intonaco vicino** (`edificio_vicino.png`): è il primo piano peggiore di oggi, e nessuna tecnica provata lo tratta. Serve un materiale nuovo: ondulazione larga di 1 cm, scrostature con bordo di 1-2 cm, pietre a vista sotto.
6. **Campo aperto** (`vicino_corso.png`): non toccare l'erba. Eventualmente solchi solo nei campi arati.

## Prova che decide

Una sola coppia prima/dopo nella piazza vera, stessa camera ad altezza occhi, luce e contorno del gioco, ritocchi 1-6 applicati. Passa se: la differenza si vede in due secondi; nessuna fuga è nera; a 1,5 m non si vedono righe sui fianchi; accanto alla tavola delle Pianure i colori sembrano dello stesso libro. Poi un video di camminata per lo sfarfallio dei bordi e i tempi sulla GTX 1660 Super, che nessuno ha ancora misurato.
