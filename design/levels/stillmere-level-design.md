
## Paesaggio delle tavole 82-87 (23/12/2026)

Diciotto pezzi in `tools/blender/village_kit/scenery.py` (roccia con croce, lastre di guado, torba tagliata, pietra eretta, ceppo cavo, tronco-passerella, albero secco, salcerella, tronco con funghi, chiusa di rami, arco in rovina, tetto sprofondato, scheletro di barca, pali spezzati, portello, stuoia di canne, argine di vimini, materiale da sentiero). La posa è in `scenery_pieces()` di `gen_layout.py`: gruppi asciutti e in acqua lungo le strade dello slice, mai sul sentiero, nei POI, nel villaggio (x -250..-100, z 30..150) o attorno al ponte S02. I pezzi piccoli smettono di essere disegnati oltre la distanza in `StillmereLevels.SEEN_UNTIL`.

## Lumi, segnali e offerte (tavole 92-94, 23/12/2026)

Quattordici pezzi in `tools/blender/village_kit/signs.py`: due lumi, zattera con candela, braciere, palo delle piene, totem dell'airone, campana di conchiglie, paline del guado, bricola, cesta e barchette delle offerte, cassetta, ometto di sassi, salice dei desideri. In `gen_layout.py`: `SIGN_ROAD` alterna i segnali ogni 26 m lungo le strade, `SIGN_SPOTS` mette le offerte al santuario e all'approdo, `SIGN_CLEAR` lascia libero il ponte S02.

## Oggetti del villaggio (tavole 88-91 e 95, 23/12/2026)

Sedici pezzi in `tools/blender/village_kit/crafts_marsh.py` (banco del pesce, pentolone, rastrelliera delle anguille, telaio della rete, filo dei panni, ceste, tavolo su botti, conserve, attrezzi, banco di lavoro, erbe, cassapanca, mantello, zaino, culla, stuoie). `village_crafts()` in `gen_layout.py` li posa in 32 punti asciutti fra le case, lontano da porte, strade e punti di gioco; `StillmereLevels.YARDS` calpesta il terreno attorno perché l'erba alta non li nasconda.
