# Scrigni e nascondigli: cosa si trova e dove

> **Stato: tavole approvate da Valerio (24/12/2026), modelli fatti (`assets/art/3d/props/containers/`).** **Posati nelle sette terre (25/12/2026)**, con apertura e contenuto, provati uno per uno dal collaudatore. Dati: `src/levels/<terra>/data/<terra>_containers.json`, dove ogni riga dice nel campo `why` chi l'ha lasciato lì.
> Tavole in `assets/art/concept/containers/`, prompt in `assets/ai-generated/prompts/scrigni-ricompense-2026-12-24.md`.
> Non aggiunge trama, missioni, valute o materiali nuovi.

## Idea

**La forma dice cosa c'è dentro, il materiale dice quanto vale, la terra dice chi l'ha fatto.** Il giocatore impara le sei
sagome una volta e le riconosce in tutte le sette terre, ricostruite con i materiali del posto (tavola 00 e tavole dispari).

| Contenitore | Ricompensa (sistema già esistente) | Come si apre | Per terra |
| --- | --- | --- | --- |
| Fagotto del viandante | monete: le «borse trovate nel mondo» ([armi e valuta](armi-oggetti-valuta.md) §8, 40 per terra) | si scioglie il nodo | 4 da 10 |
| Cesta delle provviste | materiali comuni della terra, erbe, bende | si alza il coperchio | 6 |
| Cassa lunga | armi ([armi e valuta](armi-oggetti-valuta.md) §15, c'è già) | coperchio che resta aperto | 3 o 4, come oggi |
| Baule delle fogge | Fogge: vestiti e ornamenti | due fibbie | 3 |
| Cofanetto dei ricordi | Ricordi e Racconti | si gira il medaglione | 4 |
| Astuccio delle pagine | Pagine strappate e Mappe del tesoro | si rompe il sigillo di cera | 3 |

Le famiglie di collezionabili sono quelle del [piano dell'inventario](piano-inventario-abilita-collezionabili.md) §4; non tutti
i collezionabili stanno in un contenitore (persone, schizzi e incarichi restano come sono).

**Valore, leggibile da lontano:** legno e corda (comune), fasce di ferro (buono), rame battuto con un pulviscolo d'oro
`#D9A441` (unico).

## Un nascondiglio speciale per terra

Uno per terra, il premio di una Mappe del tesoro (un pezzo d'arma unico). Ognuno insegna a guardare il mondo in un modo diverso.

| Terra | Nascondiglio | Segno da lontano | Come si apre | Il giocatore impara |
| --- | --- | --- | --- | --- |
| Stillmere | nassa affondata sotto un pontile | nodo con nastro rosso sul parapetto | si tira la corda | corde e galleggianti nascondono cose |
| Cedar Deep | dispensa nel tronco cavo, su una piattaforma | tacca a forma d'ascia | la lanterna scioglie la resina | guardare in alto, usare il calore |
| Hollow Plains | fossa d'argilla sotto una lastra con zolla | cerchio d'erba corta e bastone col nastro | la pertica fa leva | leggere il terreno |
| Eight Vales | forziere appeso sotto una gronda sul vuoto | nappa e campanelli visti dalla valle | argano e contrappeso | ciò che si vede dal basso ha una via dall'alto |
| The Narrows | cassa a scafo in una fessura | galleggiante di giorno, segno chiaro sotto la luna | bassa marea, poi la ruota | marea e luna cambiano dove si arriva |
| The Floe | cassa dentro un blocco di ghiaccio, presso il relitto | ombra squadrata nel ghiaccio | la lampada a grasso scioglie | il calore apre ciò che il freddo tiene |
| Scrivenhold | cassetto segreto di uno schedario | righe d'inchiostro spezzate | tre righelli finché la linea si unisce | piccolo enigma da guardare |

## Regole

1. Nessun contenuto a caso: ogni contenitore ha il suo, scritto nei dati (I-73 in `docs/IDEAS.md`).
2. Si apre una volta sola e resta aperto, salvato.
3. Nessun segnalino sulla mappa, nessuna trappola, nessun forziere-mostro.
4. Nessuna parte di creature (D-020).
5. Niente si perde per sempre (piano dell'inventario §4).

## Farsi notare

Valerio, 27/12/2026: in gioco erano piccoli e si confondevano con l'ambiente. Forza e misure sono una proposta che può ancora cambiare: **stanno tutte in `src/resources/containers/container_look.json`** e valgono per le sette terre.

- **Grandezza:** cassa lunga, baule e astuccio × 1,3; cesta × 1,35; fagotto × 1,55; cofanetto × 1,7. I più piccoli crescono di più: il fagotto era largo 36 cm e il cofanetto 26. Cresce anche ciò contro cui Wren urta, e il fagotto ora ha un corpo.
- **Colore:** legno e metalli più chiari e meno sporchi, con la stessa tinta. Le superfici già pallide non cambiano. A Floe è il contrario: legno e metalli più scuri, perché lo sfondo è neve. Le superfici delle armi non sono toccate.
- **Luce dal coperchio:** un filo d'oro lungo il bordo e raggi morbidi che ne escono, più forti da vicino. Nel fagotto escono dal nodo.
- **Granelli:** salgono dal coperchio, larghi quanto lui.
- **Luccichio:** una stella breve sul metallo ogni 5 secondi, da 5 a 66 m, che cresce con la distanza per restare leggibile.
- **Aperto si spegne:** la luce si gonfia mentre il coperchio si alza, poi finisce per sempre, anche ricaricando la partita. Con "riduci i lampi" si spegne senza gonfiarsi.
- **I nascondigli restano com'erano**, senza luce: li tradisce solo il segno.

## Com'è a Stillmere

- 4 fagotti da 10 monete, 6 cesti di materiali, 4 casse lunghe, 4 cofanetti, 2 astucci e la nassa affondata.
- Le 40 monete della terra stanno solo nei fagotti: prima erano in due casse lunghe.
- La nassa è al pontile delle reti del villaggio, in una buca del fondale; il nodo col nastro rosso è sul palo. Dentro c'è il rampino a mulinello, che prima era in una borsa a terra: ogni arma ha una fonte sola.
- Ogni contenitore sta accanto a qualcosa che lo spiega (ceppo, tronco, ormeggio, banco, mucchio di pietre) e la nassa non ha pulviscolo: la tradisce solo il segno.
- Vuotato, resta aperto e senza niente dentro, anche riaprendo la partita.

## Com'è nelle altre terre

- In ogni terra 4 fagotti (40 monete) e 6 cesti di materiali. Floe ed Eight Vales hanno anche le loro casse lunghe col modello della terra; Cedar Deep 4 cofanetti e un astuccio, posati su ceppi diversi.
- **Eight Vales**: il forziere è appeso all'argano sopra il torrente e dà il mazzafrusto a campana, che prima era in una borsa.
- **Floe**: la cassa è nel ghiaccio davanti alla prua del relitto e dà il piccone del relitto. Sciolto il ghiaccio resta la cassa, e ci si può camminare accanto.
- **Cedar Deep**: la dispensa nel cedro cavo dà il maglio marchiatore, col quale i tagliaboschi segnavano i tronchi. Si apre da davanti all'assito.
- **Hollow Plains**: la fossa del grano dà la lama di coltro, il coltello dell'aratro lasciato indietro. Il terreno si scava per lei (`hollow` nella riga: raggio spianato e profondità) e una striscia di zolla del modello copre lo scavo.
- **Narrows**: la cassa nella fessura dà il lanciasagole, balestra fatta coi pezzi di una barca.
- **Scrivenhold**: lo schedario sotto la terrazza dà il compasso diviso, due metà diverse per le due mani.
- Un nascondiglio nuovo senza premio si tiene fuori dal gioco con `"waits": true` nella sua riga.

## Da decidere o verificare

- **Bauli delle fogge e astucci delle mappe del tesoro**: non posati, perché vestiti come premio e mappe non sono ancora nel gioco.
- Quanti contenitori per terra: a Stillmere sono 21, da 10 a 15 nelle altre.
- Bassa marea, lampada che scioglie, argano e righelli sono meccaniche da costruire. Stillmere e Hollow Plains sono le più economiche.
- La cera dei sigilli deve restare ambra: in alcune tavole esce rossa, che è il colore dei segni della Cancelleria.
