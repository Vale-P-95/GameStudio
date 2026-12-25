# Luoghi con una funzione

> Sessione ambienti, 25/12/2026, punto E delle priorità approvate da Valerio: dare una funzione ai luoghi nuovi che erano solo
> scenografia, riusando sistemi esistenti. Numeri nei dati, da ritoccare liberamente.

Codice: `src/levels/services/` (`LandServices` legge `<terra>_services.json` e costruisce tutto). Prezzi: `src/levels/services/prices.json`,
uguali a `design/mechanics/data/armi-oggetti.json` (una prova automatica lo controlla).

| Terra | Luogo | Cosa fa | Sistema riusato |
|---|---|---|---|
| Scrivenhold | Torre degli Indici | Dal ballatoio in cima alla scala esterna si segnano sulla mappa dieci luoghi della città | mappa (`MapKnowledge`) |
| Scrivenhold | Chiostro dei copisti | Sosta: riposo, salvataggio, viaggio (K11) | soste |
| Scrivenhold | Montacarichi dei libri | Porta Wren dal chiostro (8,0 m) al mercato (12,8 m) e torna; si chiama da sopra e da sotto; se Wren è sotto, aspetta | grandi macchine |
| Scrivenhold | Mercato dei libri | Un banco vende carta, inchiostro, filo cerato, colla e lino; l'altro compra i materiali: 4 pezzi al prezzo di 1 | monete, materiali |
| Scrivenhold | Fonderia di cere e sigilli | Al banco delle colate si fanno 4 palle di colore o 4 quadrelli uncinati per volta, con meno materiale che al banco da campo; la cera versata brucia (6 danni al secondo) | oggetti, danni |
| Scrivenhold | Ingressi | Arco sul viale, arco sulla piazza, postierla di fronte alla posta, due gradinate tra le terrazze | pianta |
| Floe | Sorgente calda | Sosta e pentola: brodo caldo a 6 monete | soste, oggetti |
| Floe | Cacciatori di foche | Tre lenze nei buchi del ghiaccio: 1 cibo secco ciascuna, di nuovo dopo una sosta | raccolta |
| Floe | Faro | Riparo dove riposare; il faro segnava già la mappa | soste |

## Regole
- **Vendita:** solo materiali con un prezzo, in lotti da 4, a un quarto del valore (`sell_ratio` 0,25). Comprare per rivendere perde sempre.
- **Lotti della fonderia:** 4 palle di colore = 1 cera d'api + 2 inchiostro comune; 4 quadrelli uncinati = 3 frassino + 6 ferro
  (al banco da campo: 4 argilla + 4 inchiostro; 4 frassino + 8 ferro). Si risparmia almeno un quarto dei materiali, in cambio della strada e della cera calda.
- **Montacarichi:** 6 secondi a corsa; la posizione resta nel salvataggio.
- **Vedetta:** conta la quota, non basta passare ai piedi della torre.

## Dove si regola
`scrivenhold_services.json`, `floe_services.json` (posti, merci, ricette, danno), `machines.json` (montacarichi).

## Come si prova
`tests/unit/levels/test_land_services.gd` e `tools/godot/verify_scrivenhold_services.tscn`: Wren sale la torre, prende il montacarichi, tocca la cera e arriva ai banchi.
