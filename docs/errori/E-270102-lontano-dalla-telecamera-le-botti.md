# E-270102-lontano-dalla-telecamera-le-botti: Lontano dalla telecamera le botti del porto passavano sotto il pontile

**Data:** 02/01/2027

**Sessione:** Mettere oggetti vivi nell'acqua del porto

**Cosa è successo:** Nella prova su tutta la marea due botti legate a sud del pontile finivano sotto il piano, e da lontano continuavano a scivolare anche in secca. Una botte girata di 45 gradi risultava più alta di 14 cm.

**Causa:** Oltre 22 m, o quando gli oggetti vicini sono più di 8, un oggetto segue solo le onde e non urta niente. Inoltre l'altezza di una botte si calcolava come quella di una cassa.

**Impatto:** Oggetti d'intralcio alla zattera e possibili scatti quando Wren si avvicina. Visto solo nelle prove: l'acqua viva è spenta.

**Soluzione:** Chi segue le onde controlla che cosa ha davanti (`test_move`), resta fermo in secca e, quando torna al calcolo intero, si rimette sopra il terreno vero. L'altezza della botte non dipende più da come è rotolata.

**Regola nata:** Ciò che si semplifica da lontano va provato anche da lontano: `test_harbour_afloat.gd` ripete la marea da due punti di vista.

**Stato:** Risolto
