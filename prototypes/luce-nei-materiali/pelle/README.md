# Luce nella pelle (prototipo)

PROTOTYPE - NOT FOR PRODUCTION. Spento nel gioco. Stato: concluso.

**Ipotesi.** La luce che cammina nella carne, calcolata, dà più volume dell'avvolgimento dipinto. **Esito:** sì nei primi piani e
sulle membrane delle creature, poco sul viso a distanza di gioco, nulla sulle orecchie di Wren.

**Problema.** Oggi la pelle di Wren usa un avvolgimento uguale per i tre colori (`wrap` 0,35) e un rossore scelto a mano
(`blush_edge`), che dopo la conversione in lineare vale circa lo 0,6%: non si vede. Orecchie e membrane non lasciano passare luce.

**Come funziona.**

1. *Diffusione.* Rosso, verde e blu camminano nella carne 3,7 / 1,4 / 0,7 mm (misure di Jensen). Su una superficie che curva il
   rosso gira oltre il bordo dell'ombra: più la forma è stretta (naso, dita), più si vede. Una formula chiusa, nessuna tabella.
2. *Bordo delle ombre portate.* Il rosso occupa tutta la sfumatura della mappa d'ombra, verde e blu solo la loro parte.
3. *Parti sottili.* Per ogni vertice si lanciano raggi dentro il modello e si salvano, nello spazio tangente, da dove entra la luce
   dall'altro lato e quanti millimetri di carne attraversa. Il rosso esce dalla formula di Burley, non da un colore scelto.
4. *Ossa.* Se i due estremi di un raggio seguono ossa diverse, lo spessore congelato mentirebbe: quel contributo si scarta e il
   punto risulta spesso, cioè buio. Mai una luce falsa in una piega.
5. *Tre toni.* L'ombra dipinta lavora sulla quantità di luce; il colore della diffusione si aggiunge dopo, o l'ombra lo coprirebbe.

**Quattro byte per vertice** (`CUSTOM0`, RGBA8): `xy` direzione di ingresso, `z` profondità, `w` curvatura. Nessuna lettura di texture in più.

**Regolazioni.** `flesh_scale` 1,8: la luce cammina 1,8 volte più che nella pelle vera (scelta di stile; 1 = vero, 2,5 = macchie rosa).
`thin` 0,12 per le creature: una membrana modellata a 1 cm vale 1,2 mm. `shadow_edge`: larghezza della sfumatura d'ombra, in mm.

## Provare

```
godot --path . -- art=<assets/art con i file LFS> subject=wren|camazotz|forms scale=1.8 out=<cartella>
python3 tests/confronto.py <cartella>
python3 tests/test_light.py
godot --headless --path . -s tests/test_bake.gd
```

La prima volta cuoce i vertici (Wren 65.000 punti: 2-3 minuti su 4 core occupati) e tiene il risultato in `user://`.
`shaders/before` è la copia dello shader di oggi, `shaders/after` il nuovo.

## Numeri

| Prova | Esito |
|---|---|
| Errore contro la sfera esatta (rms massimo) | formula nostra 0,007; gaussiane sferiche 0,027; `wrap` di oggi 0,16 |
| Energia media | 1/4 entro l'1%; mai sopra 1 |
| Lastra di 1 / 3 / 6 mm contro Burley | errore 1,5% / 0,1% / 1,2% |
| Curvatura di sfere da 10 e 25 mm | errore sotto l'1% |
| Lastra tra due ossa diverse | 0 |
| Forma dei byte sulle parti sottili di Wren | lobo 33% di errore rms, profondità lineare `c0 + c.w` 42%: scelto il lobo |
| Luminosità del viso a mezzogiorno / in ombra piena | -4,3% / uguale |

Nelle foto le gaussiane differiscono dalla formula al massimo di 4/255: costano di più e non si vedono.
La sfocatura in spazio schermo non è stata costruita: il viso non ha normal map, quindi non c'è rilievo fine da sfocare.

## Limiti

- Sul viso a distanza di gioco la differenza è piccola; si vede nei primi piani (dialoghi, personalizzazione).
- Le orecchie di Wren non si accendono: dietro hanno il guscio dei capelli e la mesh è aperta. Le dita sono nere d'inchiostro.
- Il viso è il 4% più scuro perché il vecchio avvolgimento aggiungeva luce.
- Il corno del Camazotz è nero: la trasmissione del corno è provata solo sul cono di prova, con i valori della pelle (nessuna misura trovata).
- Su spigoli vivi e facce piatte la curvatura cotta fa un bordo chiaro (vedi `forms beside`).
- Con lo scheletro in movimento non è stato provato in immagine, solo la prova numerica del giunto.
