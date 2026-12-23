
## Paesaggio delle tavole 82-87 (23/12/2026)

Diciotto pezzi in `tools/blender/village_kit/scenery.py` (roccia con croce, lastre di guado, torba tagliata, pietra eretta, ceppo cavo, tronco-passerella, albero secco, salcerella, tronco con funghi, chiusa di rami, arco in rovina, tetto sprofondato, scheletro di barca, pali spezzati, portello, stuoia di canne, argine di vimini, materiale da sentiero). La posa è in `scenery_pieces()` di `gen_layout.py`: gruppi asciutti e in acqua lungo le strade dello slice, mai sul sentiero, nei POI, nel villaggio (x -250..-100, z 30..150) o attorno al ponte S02. I pezzi piccoli smettono di essere disegnati oltre la distanza in `StillmereLevels.SEEN_UNTIL`.
