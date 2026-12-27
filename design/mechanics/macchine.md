# Le grandi macchine delle terre

> Proposta della sessione ambienti (24/12/2026), su richiesta di Valerio: le macchine delle tavole 222-223 devono avere una
> funzione legata alla loro terra, senza trama o missioni nuove. Il documento delle meccaniche resta di chi le cura:
> valori e scelte qui sono da confermare.

Ogni macchina si aziona col tasto di interazione. Modelli: `tools/blender/village_kit/machines.py`.
Codice: `src/levels/machines/` (`Machine.create(tipo, chiave)`; numeri in `machines.json`).

| Terra | Macchina (`tipo`) | Cosa fa | Meccanica riusata |
|---|---|---|---|
| Otto Valli | Ponte a bilico (`mountain_tip_bridge`) | La leva abbassa la campata e apre il passaggio. Resta abbassata. | leva della Sentina, stato salvato |
| Scrivenhold | Macchina correttrice (`hold_correcting_engine`) | Il carrello scorre e il muro a sbarre nere sparisce: passaggio aperto, una volta sola. | leva, stato salvato |
| Scrivenhold | Archivio girevole (`hold_archive_carousel`) | Ogni pedalata gira il tamburo; alla terza un cassetto dà 4 carte, una volta. | materiali del banco |
| Scrivenhold | Montacarichi dei libri (`hold_arch_bookhoist`) | Porta Wren tra il chiostro e il mercato dei libri; si chiama dai due capi. | piattaforma, stato salvato |
| Banchisa | Casa slitta (`floe_sledge_house`) | È un punto di sosta: la porta si apre a chi si avvicina. | sosta e banco |
| Foresta dei cedri | Orecchio di cedro (`forest_listening_horn`) | La tromba si volta verso l'oggetto da collezione più vicino ancora da trovare e ne dice la distanza in passi. | oggetti da collezione |
| Narrows | Specchio della luna (`coast_moon_mirror`) | Di notte fa luce e rende visibile ciò che è nascosto entro 40 m (gruppo `moon_hidden`). | ciclo giorno e notte |
| Stillmere | Trampoliere da pesca (`marsh_stilt_dredger`) | Si sale per la scala; la manovella cala il mestolo e tira su 3 argille. Di nuovo dopo una sosta. | scala del kit, raccolta, sosta |
| Hollow Plains | Carro a vela (`field_wind_wagon`) | Porta chi è a bordo da un capo all'altro di una pista dritta e torna. | piattaforma mobile |

## Da decidere nei livelli
- **Posa:** la fa o la concorda la sessione di ciascuna terra, con una chiave unica per macchina.
- **Ponte:** l'origine è sul fondo del salto; le due rive stanno a 2,3 m sopra l'origine, a 4,45-5,4 m dal centro.
- **Carro:** il livello imposta `destination` (metri, lungo l'asse X del carro) su una pista piana e libera.
- **Specchio:** il livello mette in `moon_hidden` cosa far apparire.
- **Casa slitta:** la chiave della sosta per il viaggio è `sledge_house`, quindi una sola per gioco finché non si aggiungono nomi.
