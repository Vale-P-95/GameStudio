# I Narrows: le terrazze sopra il porto

*Estensione del livello (vedi `narrows-level-design.md`), 24 dicembre 2026. Tavole approvate: `/mnt/project-files/ambienti/narrows-estensione/*.jpg` (mappa, veduta, terrazza, osservatorio, moduli). Questo documento descrive solo i luoghi: nessuna trama e nessuna missione.*

**Sorgenti:** `gen_terraces.py` (ripiani, scale, sentieri, oggetti, luci) e `tools/blender/village_kit/coast_terraces.py` (pezzi). Coordinate in metri come nel layout: X est, Z sud; nord = -Z.

## 1. Zone

| Zona | x | z | Quota | Funzione |
| --- | --- | --- | --- | --- |
| Piede del montacarichi | 72..78 | -30..-21 | 25,6 | Il gradone alto del porto, dove si sale sulla piattaforma |
| Accesso dal promontorio | 71,6..90 | -47..-33 | 32,1 | Raccordo a piedi dal cammino della rupe |
| Terrazza delle vele | 78..96 | -34..16 | 32,1 | Veleria e arrivo del montacarichi (N13) |
| Terrazza del fumo | 104,2..121 | -30..16 | 38,6 | Affumicatoio |
| Osservatorio | 135,4..152 | -22..8 | 45,1 | Osservatorio delle maree (N14) |

## 2. Luoghi

| Luogo | Posizione (x, z) | Funzione |
| --- | --- | --- |
| Veleria | 91,6, -25 | Tettoia col banco del velaio: qui si cuciono e si riparano le vele. La stanza da visitare è nella bottega accanto (94,8, 4,6) |
| Montacarichi | 75,4, -25,5 | Tira su i carichi ed è la scorciatoia per Wren |
| Affumicatoio | 115, -18 | Si affuma il pesce: stanza di pietra, portico, rastrelliere e stuoie del sale |
| Osservatorio delle maree | 145, -11 | Torre con cupola e cannocchiale sullo stretto; si visita, con ballatoio e casa del guardiano |
| Planetario delle maree | 139,6, 1,8 | Anelli di ottone davanti all'osservatorio |
| Orti di erbe | 138..148, -18,6 | Aiuole dell'osservatorio |

Verde e angoli (tavole `narrows-dettagli` 3 e 4): `coast_terrace_flora.py` e `coast_terrace_corners.py`, posati dalla tabella `DRESSING` di `gen_terraces.py`. Sono salotto con cuscini sulla terrazza del fumo, argano a tamburo e filo dei teli sulla terrazza delle vele, e piante lungo muri e cigli.

Punti d'interesse: **N13 Sail Terraces** (86, -14, riposo) e **N14 Tide Observatory** (137, -5, vista).

## 3. Scorciatoia: il montacarichi

- Dal gradone più alto del porto (25,6 m) alla terrazza delle vele (32,1 m): 6,5 m, cioè due scale del kit.
- **Piattaforma** di 3 x 3 m, centro a (75,4, -25,5). In basso vi si arriva da ovest (sentiero `lift_walk`); in alto si scende verso est per la passerella, fino a x 79,6.
- Si deve poter **cavalcare**: Wren sale sulla piattaforma e va su o giù.
- Il porto resta percorribile anche a piedi: il montacarichi non è l'unica via.
- **Comportamento** (`src/levels/narrows/terrace_lift.gd`): Wren resta 0,8 s sulla piattaforma e questa parte, a 2 m/s di media; a ogni fermata un'area di chiamata porta al suo livello la piattaforma ferma; in discesa si arresta se qualcuno è sotto.
- Il telaio sta nel layout, che porta il blocco `lift` (x, z, quota bassa e alta); la piattaforma la crea `narrows_world.gd`.

## 4. Percorsi

| Sentiero | Da, a | Note |
| --- | --- | --- |
| `sail_terrace` | promontorio, piede della prima scala | Attraversa la terrazza delle vele |
| `lift_walk` | gradone alto del porto, montacarichi | In piano |
| `smoke_terrace` | terrazza delle vele, terrazza del fumo | Due scale a z = 12, da x 87 a 104,4 |
| `observatory_walk` | terrazza del fumo, osservatorio | Due scale a z = -2, da x 119 a 135,6 |

Ogni scala sale 3,25 m su 7,8 m, come quelle del porto. I parapetti chiudono i cigli, con varchi per scale, passerella e sentieri.

## 5. Criteri di accettazione

1. Ogni oggetto delle zone `terrace*` è in un catalogo caricato dal livello.
2. Le due fermate del montacarichi sono a filo del pavimento accanto (scarto massimo 0,1 m).
3. I quattro sentieri non superano i 45 gradi di pendenza.
4. Wren va dal porto all'osservatorio a piedi, e dal gradone a 25,6 m alla terrazza a 32,1 m col montacarichi.

I criteri 1-3 sono in `tests/unit/levels/test_narrows_terraces.gd`; il 4 si verifica in gioco.

## 6. Prossimi passi (annotati il 24/12/2026)

Controllati il 27/12/2026: i punti 1, 2 e 3 sono fatti. Resta il 4.

1. Terrazza delle vele fitta come nella tavola: fila di case e botteghe addossate alla rupe, portici e interni aperti.
2. Pini contorti dal vento al posto degli abeti vicino ai cigli.
3. Osservatorio a padiglione aperto con la ruota del cannocchiale (tavola 4), in alternativa alla torre a cupola.
4. Prova del montacarichi con Wren guidata a mano e misura delle prestazioni sul PC.
