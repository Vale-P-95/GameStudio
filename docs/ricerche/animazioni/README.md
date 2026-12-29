# Migliorare le animazioni di Wren e delle creature (combattimento escluso)

> Che cosa di questa ricerca è nel gioco, in prova o scartato: schede [animazioni](../../tecniche/animazioni.md) e [indice delle tecniche](../../TECNICHE.md).

Ricerca del 25/12/2026, chiesta da Valerio. **Niente installato o provato.**

## Che cosa facciamo già (letto nel codice)

- **Inerzia al posto delle dissolvenze** (`inertial_blend.gd`): la clip nuova parte subito e lo scarto si spegne senza superare.
- **Piedi piantati** (`foot_planter.gd`): raggi sotto i piedi, bacino che scende, caviglie inclinate, piede tenuto fermo nell'appoggio.
- **Ritmo delle clip** legato alla velocità; atterraggi con clip solo dove non fanno scivolare.
- **Wren si inclina nelle curve** (`player.gd`, `_update_lean`, dalla velocità di rotazione). Non risulta un'inclinazione in avanti quando parte o frena.
- **Creature:** `creature_weight.gd` dà già testa che anticipa la curva, tronco che si piega, beccheggio in accelerazione e frenata, masse con ritmi diversi.
- Aperto: scivolate brevi nell'inversione, nella capriola e dopo i salti in corsa ([stato di Wren](../../stato/wren.md)).

## Che cosa dicono le fonti

- **Molle** (Daniel Holden): smussare con `lerp(x, obiettivo, fattore)` cambia con i fotogrammi al secondo; si usa la forma esatta a tempo di dimezzamento.
  L'inerzia a molla non ha una durata fissa e può superare il bersaglio: la nostra curva non lo fa, va bene così.
- **David Rosen (GDC 2014):** prima il movimento che risponde, poi l'animazione sopra. Con poche pose: passo legato alla distanza percorsa ("ruota"), inclinazione
  con l'accelerazione, una molla (rigidezza e smorzamento) per piegarsi e assorbire l'atterraggio, anche mentre si corre.
- **Gears of War 4** (SIGGRAPH 2017): al passaggio si salva lo scarto di posa e di velocità e lo si annulla con una curva; per tornare al passo si sceglie il
  fotogramma del ciclo dalla **posizione di un piede rispetto all'altro** (accordo di fase). Costo dichiarato su Xbox One: 12 µs contro 30.
- **"The right foot in the wrong place"** (SIGGRAPH 2021): si registrano le impronte di ogni passo e a gioco si ricostruisce il percorso del piede;
  la velocità si scala senza far scivolare. Funziona bene solo se la direzione resta vicina a quella della clip.
- **Godot 4.6:** `TwoBoneIK3D`, `FABRIK3D` e altri, `BoneTwistDisperser3D` (spalma la torsione sull'arto) e `LimitAngularVelocityModifier3D` (tetto alla velocità
  di rotazione delle ossa). L'IK "deterministico" può fare rotazioni brusche, da smussare.

## Tre prove

| # | Prova | Dove | Guadagno atteso | Come si misura |
|---|---|---|---|---|
| 1 | **Accordo di fase** al ritorno dal salto, dalla capriola e dall'inversione: far ripartire il passo dal fotogramma con i piedi nella stessa posizione | `player_animator.gd` | Meno scivolate, il difetto aperto | Scivolamento del piede d'appoggio prima e dopo (misura già in wren-animazioni) |
| 2 | **Peso per Wren**: un poco di beccheggio in partenza e frenata e una molla sul bacino all'atterraggio, come già fanno le creature | `player.gd` e un modificatore dopo l'inerzia | Meno rigida, atterraggi più morbidi | Video affiancato per Valerio; i piedi non devono muoversi di più |
| 3 | **Tetto alla velocità di rotazione** delle ossa di coda, collo e ginocchia di una creatura con scatti | una creatura scelta con `creature_motion_audit` | Niente scatti di un fotogramma | Gli scatti contati dal controllo prima e dopo |

## Fonti: che cosa ho letto davvero

Lette (le parti sul tema):
- [L'IK torna in Godot 4.6](https://godotengine.org/article/inverse-kinematics-returns-to-godot-4-6/)
- [Spring-It-On](https://theorangeduck.com/page/spring-roll-call) (Holden): smorzatore e inerzia
- Video [An indie approach to procedural animation](https://www.youtube.com/watch?v=LNidsMesxSE) (David Rosen, GDC 2014: trascrizione fino a 16:45 e due fotogrammi)

Lette solo in riassunto automatico: [The right foot in the wrong place](https://history.siggraph.org/wp-content/uploads/2022/06/2021-Talks-Heuvel_The-Right-Foot-in-the-Wrong-Place.pdf)
e [Animazione in Gears of War 4](https://history.siggraph.org/wp-content/uploads/2022/09/2017-Talks-Bollo_High-Performance-Animation-in-Gears-of-War-4.pdf).

Solo trovate: [Lyra in Unreal](https://www.unrealengine.com/tech-blog/adapting-lyra-animation-to-your-ue5-game).

## Riprese vere per i movimenti di Wren

La regola dal 29/12: prima di scrivere le pose si misura una ripresa vera. Per scavalco, trazioni e risalite c'è l'archivio parkour del LAAS: fonte, licenza e misure in [scavalco](../scavalco/README.md).
