# GameStudio in cinque minuti, per ChatGPT

Scritto il 2/1/2027. È una guida di ingresso: se un documento collegato dice altro, vale quello. Le regole pratiche sono in [AGENTS.md](../../AGENTS.md).

## Il gioco

Un RPG d'azione originale in terza persona, di realismo fantasy, in ambientazione medievale. Per PC, in inglese. **Oggi si lavora su un solo luogo, il porto di The Narrows, con un solo personaggio, Wren.** L'obiettivo è portarlo a livello professionale prima di allargarsi.

- **Il mare è il cuore del gioco** e ciò che deve distinguerlo: maree che cambiano la costa, onde vere, barche e zattere che si muovono con l'acqua.
- **Tutto deve poter funzionare anche nella realtà**, nei limiti del possibile (D-126): forze, pesi e misure credibili.
- **Traguardo:** 60 fps stabili a 2560 × 1440 su una GTX 1660 Super (D-086), senza perdere resa visiva.

Il quadro completo è in [PROGETTO.md](../PROGETTO.md), parte 1.

## Come ci siamo arrivati

| Quando | Che cosa |
| --- | --- |
| 20-27/12/2026 | Prima fase, fantasy illustrato: più terre, creature, trama. **Superata** (D-099): non si usa come regola |
| 27/12 | Si riparte da The Narrows in stile realistico |
| 28-30/12 | Mappa, Wren nuovo, torre, cantina, cava, prime mosse; porto giocabile |
| 1/1/2027 | Nave nera, zattera, corpo e vestiti nuovi di Wren, passo furtivo |
| 2/1 | Memoria e fps migliorati, sabbia che si scava, molo vecchio, cittadina in grigio, maree e galleggiamento |

**Attenzione alle cartelle della prima fase:** `design/narrative/`, `design/bestiary/`, `design/mechanics/`, `docs/world-lore.md` e le altre terre in `src/levels/` esistono ancora ma non fanno testo.

## Dove siamo oggi

Il gioco è nel ramo `claude/project-thread-so3ybj`, non in `main`.

| Nel gioco | Costruito ma spento, o in una scena a parte | In PR aperte il 2/1 |
| --- | --- | --- |
| Porto, cantina, cava e pineta, secca con la nave | Marea (altezze approvate, spenta) | Barca che galleggia davvero ([1134](https://github.com/Vale-P-95/GameStudio/pull/1134), sopra la [1126](https://github.com/Vale-P-95/GameStudio/pull/1126)) |
| Wren: cammina, corre, salta, si arrampica, passo furtivo, spada | Molo vecchio (`narrows_wider.tscn`) | Zattera tirata a mano ([1140](https://github.com/Vale-P-95/GameStudio/pull/1140)) |
| Presa di oggetti, gru, montacarichi, erbe, mappa | Cittadina di levante in grigio (`narrows_town.tscn`) | Oggetti e Wren che reagiscono all'acqua ([1142](https://github.com/Vale-P-95/GameStudio/pull/1142)) |
| Luci del giorno, meteo, sabbia che reagisce | | Presa della spada, onde con la marea, alleggerimenti |

**Non ci sono ancora:** nemici, personaggi, trama, progressione, salvataggio definitivo, barche da guidare. L'elenco delle PR cambia ogni giorno: guarda quelle aperte prima di iniziare.

## Decisioni che contano per te

Si cercano per numero in [DECISIONS.md](../DECISIONS.md), nel ramo del gioco.

| | |
| --- | --- |
| D-001 | Godot 4.7.x, GDScript, Forward+ |
| D-004 | Gioco in inglese, documenti in italiano |
| D-086 | 60 fps in QHD |
| D-099 | La prima fase è superata |
| D-114 | Limiti di Git LFS |
| D-126 | Le cose devono funzionare anche nella realtà |
| D-141, D-148 | Marea media di 2,1 m e sue altezze |
| D-157 | Questa collaborazione |

La mappa di oggi (D-079) non prevede barche da guidare. La navigazione nasce quindi in una scena di prova; se e come entra nel gioco lo decide Valerio dopo averla vista.

## Errori già fatti, da non ripetere

- **Partire da `main`** e lavorare sul gioco vecchio.
- **Scaricare tutti i file LFS:** un filtro vuoto ne ha presi 12,7 GB in una volta (E-316).
- **Dire «finito» senza averlo visto nel gioco**, o dichiarare un guadagno di fps non misurato.
- **Presentare come decisa una scelta che Valerio non ha fatto.**
- **Numeri a occhio:** misure e forze si calcolano o si citano, e le stime si chiamano stime.
- **Cose sospese, forate o rovesciate nei modelli:** sono i difetti che Valerio trova più spesso.
- **Un effetto preparato al primo uso** blocca l'immagine: si prepara all'avvio.

Il registro è in `docs/errori/`: `grep -ril "parola" docs/errori/`.

## Dove trovare il resto

| Cerchi | Guarda |
| --- | --- |
| Stato di un argomento | [docs/stato/](../stato/README.md) |
| Regole di qualità | [REGOLE.md](../REGOLE.md), solo il capitolo che serve |
| Tecniche provate e scartate | [TECNICHE.md](../TECNICHE.md) |
| Maree e mare vivo | `design/levels/narrows/maree.md` e, con la PR 1134, `mare-vivo.md` |
| Regole di codice | `.claude/rules/` |
| Chi fa che cosa | [COORDINATION.md](../COORDINATION.md) §2 e §11 |

## I compiti

Uno alla volta, in quest'ordine. Il testo da incollare è in fondo a ciascuno.

| | Compito | Quando parte |
| --- | --- | --- |
| 0 | [Prova dei file pesanti](compiti/00-prova-file-pesanti.md), in un repository minuscolo | prima di collegare GameStudio |
| 1 | [Prova del giro](compiti/01-prova-del-giro.md) | se la prova 0 è andata bene |
| 2 | [Addon di Blender: controllo prima della consegna](compiti/02-addon-controllo-consegna.md) | dopo il compito 1 e la scelta sulla licenza |
| 3 | [Navigazione in barca, in una scena di prova](compiti/03-navigazione-barca.md) | **solo dopo l'unione della PR 1134** |
