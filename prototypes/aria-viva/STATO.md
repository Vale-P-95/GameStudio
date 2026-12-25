# Aria viva: stato al 25/12/2026, 18:10 (ora italiana)

Prototipo, spento: nessun file del gioco è toccato. Provato solo con disegno software nel cloud, sulla valle di prova, a Cedar Deep e alle Eight Vales. **Nessun millisecondo misurato.**

## Che cosa c'è

- `aria/`: tutto unito in un effetto solo (foglio: `/mnt/project-files/tecniche-grafiche/aria-viva-prova-1.jpg`).
- `flusso/` nebbia fredda che scorre, `nubi/` nuvole e distanza, `vapore/` sbuffi e granelli, `frazione/` e `volume/` i due metodi in gara,
  `riferimento/` e `metro/` per giudicare, `controlli/` rapporti indipendenti, `terra/` ponte verso il gioco.

## Metodo scelto

La formula di `aria/` senza Newton: un raggio ogni 3x3 punti, storia ogni 2x2, tratti messi con una formula chiusa e pesati con lo spessore esatto.
Letture in QHD da 135 a 56 milioni; stima 1-1,5 ms sulla 1660 Super, **non misurata**. Le celle di `volume/` restano solo come confronto.
Corretti gli errori 1, 3, 4, 6 e 7 di `controlli/matematica.md`. Restano solo nelle cartelle di confronto: la storia che scivola (`frazione/`) e il salto a 160 m (`volume/`).
`controlli/matematica/frazione.gd` non gira più: cercava una riga tolta; gli stessi casi stanno in `aria/prova.gd`.

## Prossimi passi, in ordine

1. Misura in QHD con Wren sul PC (thread "Eliminare scatti, pop-in e lampi"): millisecondi, memoria, MSAA 2x.
2. Scia e grana in movimento, ancora sopra il limite di `metro/moto.py`.
3. `LocalAir.advance` fuori da GDScript (circa 1,1 ms di processore).
4. Le altre terre: una scheda in `terra/data/` per ognuna; pioggia mai guardata.
5. Prima di accenderla nel gioco: D-026 e D-053 escludono la volumetrica, serve la decisione di Valerio.

## Il gioco importato nel cloud

`/home/user/banco`: copia con modelli e texture a 1024, importata (Cedar Deep, Eight Vales e Pianure; escluse con `.gdignore` Narrows, Floe, Scrivenhold,
Sentina, Stillmere e paesani). Se manca si rifà con i passi "Riduci le texture" e "Import del progetto" di `.github/workflows/godot-ci.yml`: oltre un'ora.
Agenti: usare il tipo generico, quelli specialisti si fermano a 20 turni.
