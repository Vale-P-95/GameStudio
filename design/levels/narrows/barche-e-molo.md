# Barche e molo vecchio: quanto spazio c'è

2/1/2027. Valerio, 13:59 UTC: lo spazio interno al molo è dove entrano le barche? Sembra poco. **Stato: scelta la C, molo 12 m più al largo (Valerio, 14:12 UTC, D-146). Molo spostato e modello rigenerato lo stesso giorno, approvato da Valerio (15:45 UTC).**

**In breve:** sì, si entra lì. Il primo modello faceva passare solo barche fino a 14 m; con il molo 12 m più al largo (C) entra anche una cocca di 23 m.

[Tavola con le quattro piante](../../../production/qa/evidence/narrows-porto/spazio-barche-molo-2027-01-02.jpg). È del confronto fra le proposte: il codice che la disegnava è nella storia di `spazio_barche.py` (commit 3e5fde4d). Le misure di adesso si rifanno con `python3 tools/blender/narrows_porto/zone/spazio_barche.py CARTELLA`.

## Misure prima dello spostamento

| Che cosa | Misura |
| --- | --- |
| Imbocco, fra la punta del gancio e i massi | 11,7 m |
| Cerchio libero dentro, per una nave che pesca 1 m | 14 m con la bassa viva, 16 a metà marea, 20 con l'alta viva |
| Canale dragato, quota -4,5 m | 3,0 m d'acqua con la bassa viva (-1,47), 5,2 con l'alta viva (+0,67) |
| Attracco, quota -5,2 m | 3,7 m con la bassa viva, 5,9 con l'alta viva |

Due difetti trovati:

- **I due massi appesi alle botti occupano metà dell'attracco.** È per questo che una nave di 16 m non accosta, anche se entra.
- **La prova in gioco non se ne accorgeva:** `test_ships_can_go_around_the_point_of_the_mole` fa passare una sfera, non uno scafo lungo che deve girare. Va rifatta con lo scafo.

La nave da 3,5 m di pescaggio era una nostra ipotesi, troppo grande per questo porto: non entra in nessuna delle tre proposte.

## Le barche del porto

| Barca | Serve a | Misure | Modello vero |
| --- | --- | --- | --- |
| Da pesca | pesce | 11,2 x 2,5 m, pesca 0,5 | Skuldelev 6 |
| Di costa | ardesia e sale a piccoli carichi, circa 4 t | 14 x 3,7 m, pesca 0,9 (stima, presa da Skuldelev 3) | Magor Pill, 1240, portava minerale di ferro |
| Piccola nave da carico | ardesia, sale, grano | 16 x 4,8 m, pesca 1,0 | Skuldelev 1 |
| Cocca | grano, carichi grandi, 90-130 t | 23,3 x 7,6 m, pesca 2,3 (stima) | Cocca di Brema, 1380 |

Per confronto, il porto vero di Mousehole, in Cornovaglia, ha un imbocco di 11 m ed è un porto di barche piccole.

## Proposte

Lo scafo in scala si muove a remi o a cavi, gira anche sul posto, con 0,5 m d'aria per lato e 0,3 m sotto la chiglia: è il caso più favorevole. Onde da `ampliamento.py mare`, per ogni metro al largo.

| | Oggi | A. Solo barche piccole | B. Gancio di 8 m | C. 12 m più al largo |
| --- | --- | --- | --- | --- |
| Imbocco | 11,7 m | 11,7 m | 19,7 m | 23,7 m |
| Cerchio libero, metà marea | 16 m | 18 m | 18 m | 29 m |
| Nave da 16 m | no | sempre | sempre | sempre |
| Cocca | no | no | 86% del tempo | sempre |
| La cocca si gira dentro | no | no | no | con l'alta |
| Onda all'attracco | 0,33 | 0,33 | 0,55 | 0,33 |
| Onda al varco, lato calmo | 0,40 | 0,40 | 0,70 | 0,53 |
| Posti in più | | | | due barche da pesca contro la radice |

- **A:** il modello resta. Si draga il canale più largo e si spostano i due massi oltre il varco. Le cocche restano all'ancora a levante del molo (onda circa 0,7-0,8) e si scaricano con le barche: non si vede mai una nave al molo.
- **B:** si rifanno gancio e segnale. Riduce il riparo scelto con D-136.
- **C:** la radice si allunga di 12 m, tutto il resto si sposta uguale. Circa 2 secondi di corsa in più. La cocca entra di prua e, con l'acqua bassa, esce di poppa tirata dai cavi.

Provate e scartate: senza gancio (onda 0,73 all'attracco); 8 m più al largo (la cocca passa solo con 0,5 m d'aria).

**Quanto è solido il risultato per la cocca**, il cui pescaggio è una stima: con 1,5 m d'aria per lato e 2,7 m di pescaggio insieme, in C attracca ancora sempre, in B solo con l'acqua alta.

## Com'è adesso

La radice è più lunga di 12 m; braccio, testa e gancio sono gli stessi. I due massi appesi alle botti stanno oltre il varco, contro la radice. Misure rifatte sui dati nuovi:

| Che cosa | Misura |
| --- | --- |
| Imbocco | 23,7 m |
| Onda all'attracco, per ogni metro al largo | 0,33, come prima |
| Onda al varco, lato calmo | 0,53 (era 0,40) |
| Cocca all'attracco | sempre, anche con la bassa viva |
| Cocca che si gira dentro | con l'alta morta (+0,18) e oltre; con meno acqua esce di poppa, tirata dai cavi |
| Dalla spiaggia alla punta | 101 m, 17 s di corsa, circa 2 in più |

**La prova in gioco ora usa lo scafo.** `spazio_barche.py CARTELLA rotta` scrive in `rotta_navi.json` le pose della cocca: entrata con la bassa viva, giro e uscita di prua con l'alta viva. `test_narrows_wider_walk.gd` porta per quelle pose lo scafo intero (`cog_hull.gd`, 23,3 x 7,6 m, pesca 2,3) e guarda urti e fondo. Una prova a parte controlla che lo scafo messo di traverso sul molo o sulla spiaggia venga fermato.

Se cambia `ampliamento.py`: dati, `mare`, `molo.py`, `spazio_barche.py CARTELLA` e poi `... CARTELLA rotta`.

**Manca:** fps e memoria sul PC; le due barche da pesca contro la radice, per cui lo spazio c'è ma che non sono nel gioco.

## Verifica delle fonti (2/1/2027)

| Affermazione | Esito | Fonte (titolo e indirizzo) | Nota o correzione |
| --- | --- | --- | --- |
| Magor Pill: 14 x 3,7 m, 1239/40, minerale di ferro, fino a 3,75 t | confermato | [Living Levels](https://www.livinglevels.org.uk/stories/2020/4/27/the-magor-pill-boat) | Il pescaggio non c'è: 1,2 m è l'altezza dello scafo |
| Skuldelev 3: 14 x 3,3 m, pesca 0,9, 4,6 t | confermato | [Museo di Roskilde](https://vikingeskibsmuseet.dk/en/visit-the-museum/exhibitions/the-five-viking-ships/skuldelev-3) | |
| Skuldelev 6: 11,2 x 2,5 m, pesca 0,5 | confermato | [Museo di Roskilde](https://www.vikingeskibsmuseet.dk/en/visit-the-museum/exhibitions/the-five-viking-ships/skuldelev-6) | |
| Skuldelev 1: 16 x 4,8 m, pesca 1,0 | confermato | [Wikipedia](https://en.wikipedia.org/wiki/Skuldelev_ships) | |
| Cocca di Brema: 23,3 x 7,6 m, 90-130 t | confermato | [Wikipedia](https://en.wikipedia.org/wiki/Bremen_cog) | |
| Cocca di Brema: pesca 2,3 m a carico | non verificato | | Stima nostra, da non usare come fatto |
| Le cocche si posavano in secca e si scaricavano con la bassa | confermato | [Wikipedia](https://en.wikipedia.org/wiki/Kogge) | |
| Mousehole: imbocco di 11 m | confermato | [eOceanic](https://api.eoceanic.com/sailing/harbours/568/mousehole) | |
| Per girare una nave serve un cerchio da 1,2 a 2 volte la lunghezza | confermato | [Turning basin](https://en.wikipedia.org/wiki/Turning_basin) | Regole moderne: una cocca di 23 m vuole almeno 28 m |
