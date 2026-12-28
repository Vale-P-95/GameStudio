# Proporzioni di personaggi e creature

Richiesta di Valerio (22/12/2026): le fisicità di creature e personaggi devono essere coerenti tra loro, con altezza e peso nel bestiario.

## Regole

1. **Wren è il metro**: 1,80 m per il nuovo Wren e per il porto rifatto (D-080, 28/12/2026). Il modello e le terre ancora nel gioco, e le misure qui sotto, sono su 1,70 m, testa (mento-cima) circa 0,30 m.
2. **La taglia di una creatura è quella della sua scheda** in `design/bestiary/schede-dettaglio/`; altezza e peso sono ripetuti nel [bestiario](../bestiary/bestiario.md). Eccezione: se Valerio ha chiesto una taglia diversa (Ḫumbaba, 7 m).
3. **Teste umane**: la testa di un bambino non è mai più grande di quella di un adulto. Pim, circa 1,25 m, ha la testa ridotta al 78%.
4. **Mani umane**: le mani dei quattro uomini sono ridotte all'85%, vicine a quelle di Wren e delle donne. Gli attrezzi restano della loro misura.
5. **Creature**: proporzioni interne insolite (teste grandi del piccolo popolo, braccia dell'aigamuxa, colli) sono volute quando la scheda o il concept le descrivono.
6. **Un modello nuovo entra nel gioco già in scala**: si confronta con Wren prima di unire, e si scala il nodo del modello nella scena, senza ricaricare il file.

## Cosa è stato corretto nel gioco

| Chi | Prima | Dopo | Dove |
| --- | --- | --- | --- |
| Pim | 1,34 m, testa 0,47 × 0,47 m (ciocche comprese) | 1,25 m, testa al 78% | `villagers.json` (`head_scale`) |
| Barcaiolo, boscaiolo, pastore, canneggiatore | mani grandi | mani all'85% | `villagers.json` (`hand_scale`) |
| Kappa | 1,70 m, alto come Wren (la collisione era già 1,10 m) | 1,10 m | `kappa.tscn` |

## Scala da usare quando questi modelli entreranno nel gioco

| Modello | Scala del nodo | Risultato |
| --- | --- | --- |
| Volpe a nove code | 0,70 | 0,7 m di corpo |
| Squonk | 1,5 | circa 0,5 m |
| Haetae | 1,3 | 2,5 m di lunghezza |
| Kelpie | 1,2 | 1,6 m al garrese |
| Altri modelli di `assets/art/creatures/` | 1 | già coerenti con la scheda |

## Hodag e Tarantasio: vale la taglia del gioco

Scelta di Valerio (22/12/2026): restano come nel gioco, perché collisioni, attacchi e arene sono tarati su queste misure. Bestiario e scheda di dettaglio sono allineati.

| Creatura | Misure | Scala del nodo |
| --- | --- | --- |
| Hodag | 1,36 m con le spine, 3,5 m di lunghezza | 0,555 |
| Tarantasio | 5,3 m con la testa alzata (4,2 m a riposo), 18 m di lunghezza | 0,93 (base nuova del 22/12) |

I prompt di concept in `stillmere.md` citano ancora le misure più grandi: descrivono le immagini già generate.

## Tavole

`production/qa/evidence/proporzioni/`: `tavola-prima.jpg`, `tavola-dopo.jpg` (rese in Blender dai modelli leggeri, in posa di riposo) e `godot-paesani-kappa.png` (in Godot, con le animazioni). Nella tavola "dopo" la volpe, lo squonk, l'haetae e il kelpie sono mostrati con la scala della seconda tabella.
