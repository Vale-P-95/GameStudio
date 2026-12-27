# Aria viva: stato al 27/12/2026, mattina

**Dal 27/12 la versione di Cedar Deep vive in `src/rendering/living_air/` (D-069): le correzioni si fanno lì.** Qui restano le prove, i confronti e le terre non ancora accese. Provato solo con disegno software nel cloud, sulla valle di prova, a Cedar Deep e alle Eight Vales. **Misurata sul PC la notte del 27/12: +2,3 ms in QHD, non passata; alleggerita in mattinata (che cosa e perché: scheda in `docs/TECNICHE.md`), da rimisurare con obiettivo 0,5 ms.** Gli shader di `aria/` qui sono quelli di prima: chi accende un'altra terra parte da quelli del gioco.

## Che cosa c'è

- `aria/`: tutto unito in un effetto solo (foglio: `/mnt/project-files/tecniche-grafiche/aria-viva-prova-1.jpg`).
- `flusso/` nebbia fredda che scorre, `nubi/` nuvole e distanza, `vapore/` sbuffi e granelli, `frazione/` e `volume/` i due metodi in gara,
  `riferimento/` e `metro/` per giudicare, `controlli/` rapporti indipendenti, `terra/` ponte verso il gioco.

## Metodo scelto

La formula di `aria/` senza Newton: un raggio ogni 3x3 punti, storia ogni 2x2, tratti messi con una formula chiusa e pesati con lo spessore esatto.
Letture in QHD da 135 a circa 60 milioni; stima 1-1,5 ms sulla 1660 Super, **non misurata** e da alzare: dopo la cura della grana i conti sono cresciuti. Le celle di `volume/` restano solo come confronto.
Corretti gli errori 1, 3, 4, 6 e 7 di `controlli/matematica.md`. Restano solo nelle cartelle di confronto: la storia che scivola (`frazione/`) e il salto a 160 m (`volume/`).
`controlli/matematica/frazione.gd` non gira più: cercava una riga tolta; gli stessi casi stanno in `aria/prova.gd`.

## Prova d'insieme su Cedar Deep (25/12 sera)

Villaggio al secondo giro con case tonde e bosco fitto (PR 793, 795), luce e colori (792, 796), cortecce (797) e aria accesa, nell'inquadratura della tavola 02.
- La taratura di prima, con la luce nuova, sbiadiva il villaggio. Ora le tinte dell'aria vengono dalla terra (`land_colours`): chi cura la luce decide i colori, l'aria solo quanto.
- Raggi fra le chiome anche oltre la mappa delle ombre: i vuoti del bosco si proiettano lungo il sole (`canopy_*`), fermi nel mondo.
- Niente doppi: nebbia del motore, raggi dipinti, fogli di nebbia e ombre dipinte delle nuvole si spengono con l'aria.
- Con raggi forti i vuoti fra i tronchi diventavano giallo chiaro. Ora oltre una certa distanza il bosco si chiude (`canopy_closes`) e il fondo resta blu; i raggi stanno vicino.
- `light_most` mette un tetto alla luce dell'aria: una radura al sole resta un velo e i raggi sottili restano forti.
- **26/12, villaggio del quarto giro, cedri di fondo e colori nuovi (PR 828, 830, 831):** il sole nuovo entra di più e i valori di prima riempivano il fondo di giallo invece di fare raggi. Vuoti fra le chiome piccoli e rari (`canopy_gap` 7 m, `canopy_open` 0) e sole nell'aria 2,2 volte più forte: fasci distinti da dietro la casa alta e il tronco, fondo ancora blu-viola. Visti anche gola, bosco e sera.
- **Cielo sabbia di mattina, corretto:** la forza data ai raggi illuminava anche l'aria sopra il bosco. Ora quella ha una quota sua (`canopy_above` 0,05) e il cielo resta quello del gioco.
- **Raggi della sera, corretti:** sotto i 30 gradi di sole i vuoti si misurano di traverso alla luce, altrimenti si schiacciano in fili. Di sera sono un po' di più (`gaps` nella riga dell'ora). Righe nuove alle 18:42 e alle 19 perché la luna non erediti la forza del sole.
- Attenzione: il sole a mezzogiorno di Cedar Deep è a 40 gradi, non ai 62 predefiniti.
- La foschia è alta 18 m: con 60 il cielo aperto al margine del bosco diventava color sabbia.
- Ogni volta che il bosco cambia, i `canopy_*` vanno rivisti: gli alberi veri fanno già ombra, e due ombre insieme spengono i raggi.

## Prossimi passi, in ordine

0. Se la seconda misura non basta, guardare i tempi per passaggio che ora scrive `terra/misura.gd` ("aria" e "vuoto") e lavorare solo sul più caro.
1. Misura in QHD con Wren sul PC (thread "Eliminare scatti, pop-in e lampi"): millisecondi, memoria, MSAA 2x. Comando pronto: `terra/misura.gd`.
2. Stillmere e Narrows sono tarate sulla luce nuova (foto del 26/12). Stillmere sul PC è già al limite (4443 MB, 16,95 ms): misurare memoria e millisecondi prima di unire.
3. `LocalAir.advance` fuori da GDScript (circa 1,1 ms di processore).
4. Le altre terre: una scheda in `terra/data/` per ognuna; pioggia mai guardata.
5. Per accendere un'altra terra: portare il suo file dati e i pezzi che le servono (acqua, spruzzi) in `src/rendering/living_air/`.

## Provare uno shader in secondi

1. `terra/scatta.sh gioco=1 ordini=/tmp/o.json ...` con un ordine `{"nome": "tav", "vista": "villaggio_tavola", "ora": 9.5, "registra": 1}`: scrive in una cartella tutto quello che l'aria legge in quel fotogramma. Con `registra` 10, `passo` e `gira` registra una camminata. In QHD circa un minuto e mezzo a fotogramma.
2. `terra/ripeti.sh da=/tmp/r/tav con=<cartella dell'effetto> uscita=/tmp/tav.f16 fermo=48 conta=1`: rifà solo l'aria, circa 9 secondi, e conta le letture. `assesta=32` dà l'immagine che la camminata dovrebbe avere, per misurare grana ed errore in movimento.

## Il gioco importato nel cloud

`/home/user/banco`: copia con modelli e texture a 1024, importata (Cedar Deep, Eight Vales e Pianure; escluse con `.gdignore` Narrows, Floe, Scrivenhold,
Sentina, Stillmere e paesani). Se manca si rifà con i passi "Riduci le texture" e "Import del progetto" di `.github/workflows/godot-ci.yml`: oltre un'ora.
Agenti: usare il tipo generico, quelli specialisti si fermano a 20 turni.
