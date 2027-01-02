# 3. Navigazione in barca, in una scena di prova

> **Non partire prima che la [PR 1134](https://github.com/Vale-P-95/GameStudio/pull/1134) sia unita nel ramo del gioco** (si unisce insieme alla [1126](https://github.com/Vale-P-95/GameStudio/pull/1126)). Il galleggiamento descritto qui sta lì. Claude rilegge questa pagina in quel momento e toglie questo avviso.

**Scopo:** governare una piccola barca a vela e a remi sulle nostre onde, in una scena a parte. Deve sembrare una barca vera ed essere piacevole da guidare. Se e come entra nel gioco lo decide Valerio dopo averla vista.

| | |
| --- | --- |
| Ramo di partenza e di arrivo | `claude/project-thread-so3ybj`, dopo l'unione della 1134 |
| File che può scrivere | `src/gameplay/boat/`, `tests/unit/boat/`, `tests/integration/boat/` (tutte nuove) |
| Dipende da | compito 1 unito, PR 1134 unita |
| Controlla e unisce | Claude, nel gioco e sul PC |

## Il confine

| Di Claude: si usa, non si modifica | Di GPT |
| --- | --- |
| Onde, livello del mare, marea, correnti | Vela: forza dal vento, orientamento, ammainata |
| Galleggiamento: spinta, peso, beccheggio, rollio, resistenza dell'acqua, cime, fondo | Timone |
| Aspetto dell'acqua, schiuma, scia | Remi |
| Wren: corpo, comandi a piedi, animazioni | Vento sulla barca: vento vero e apparente |
| Vento della scena (`WindField`) | Comandi di guida e telecamera della barca |
| Inserimento nel porto | La scena di prova |

Se serve qualcosa dall'altra parte, si scrive nella PR sotto «Domande», con il caso concreto. **Non si copia e non si riscrive il galleggiamento.**

## L'interfaccia che esiste

Letta nel codice della PR 1134 il 2/1/2027. Metri, secondi, chilogrammi, newton. I punti in pianta sono `Vector2(x, z)`.

**`FloatingHull`** (`src/levels/narrows_porto/zone/floating_hull.gd`): solo conti, non è un nodo.

| Si usa | Che cosa è |
| --- | --- |
| `shape(half_beams, half_length, rise, height)`, poi `weight_at`, `gyration`, `side`, infine `float_at(draught)` | Descrive lo scafo. `float_at` va per ultima: calcola la massa dall'acqua spostata |
| `surface: Callable(column: int, at: Vector2) -> float` | Gliela dai tu: altezza assoluta dell'acqua in quel punto |
| `stream: Callable(at: Vector2) -> Vector3` | Gliela dai tu: velocità dell'acqua; `y` è la salita e discesa |
| `step(delta)` | Avanza di un passo di fisica |
| `strike(at: Vector3, blow: Vector3)` | Un colpo nel mondo, in newton per secondo. **È l'ingresso per le tue forze:** `hull.strike(punto, forza * delta)` prima di `step` |
| `place: Transform3D`, `speed`, `turning` | Posizione, velocità e rotazione (rad/s) nel mondo |
| `mass`, `wetted`, `periods()` | Massa, parte di fondo in acqua (0-1), tempi di rollio, salita e beccheggio |
| `load_at`, `load_mass` | Chi sta a bordo: punto nel mondo e peso. Wren pesa 62 kg |
| `feet`, `bed`, `bitts`, `moorings`, `lengths` | Fondo e cime: vuoti per una barca libera in acqua alta |

Nello spazio della barca l'asse lungo è **x** e le altezze partono da sotto la chiglia. Quale estremità è la prua lo scegli tu e lo dichiari: la barca sotto la gru ha la prua verso x negativa.

**Onde:** `HarbourSwell.height(at, here, time, level, size)` e `HarbourSwell.chop(at, here, time, level, wind, force)` sono funzioni statiche senza scena. `here` è il punto della mappa del mare: arrivo dell'onda (r), altezza (g), fondo (a).

**Mare della scena:** il nodo `HarbourSea` offre `level`, `swell`, `time`, `sea_at(at)`, `waves_at(at, moment)`, `waves_over(at, here, moment, wind)` e `blows()`. Un esempio di scena che lo usa è `tools/godot/harbour_water_bench.gd`. La mappa copre 256 × 256 m a partire da (-150, -150).

**Vento:** `WindField.direction()` dà il verso in cui soffia, `strength` e `WindField.strength_at(...)` un moltiplicatore (1 brezza, 2 tempesta). **Non è in m/s:** la conversione è un tuo parametro `@export`, dichiarato.

**Uso reale da imitare:** `_make_hull`, `_water_over` e `_water_goes` in `src/levels/narrows_porto/zone/tide_works.gd`.

### Limiti di oggi

- `strike` divide per la sola massa, mentre `step` conta anche l'acqua trascinata: le tue spinte danno un'accelerazione troppo forte, circa 10% in avanti e 80% di traverso, e di traverso una velocità a regime più alta di circa il 40% (calcolato con `FloatingHull` il 2/1/2027). La PR [1159](https://github.com/Vale-P-95/GameStudio/pull/1159), sopra la 1140, aggiunge l'ingresso giusto: **`push(at: Vector3, force: Vector3)`**, punto nel mondo e newton, da richiamare prima di ogni `step`; più chiamate si sommano, ognuna nel suo punto. Quando è unita usa quello per vela, timone e remi; `strike` resta per i colpi.
- Una chiamata a `strike` per ogni forza, mai sommarle prima: due spinte opposte a prua e poppa fanno ruotare lo scafo. `haul` della PR 1140 tiene una forza sola.
- `stream` si legge in un punto solo, al centro. La corrente va data dal primo passo o fatta crescere piano: se cambia di colpo, lo scafo prende subito la sua velocità.
- La resistenza laterale agisce nel centro di massa: da sola non fa ruotare lo scafo.
- In acqua ferma, da 1,5 m/s, la barca scende a 0,4 dopo 30 s e a 0,2 dopo 60: «si ferma» vuol dire questo.
- `WindField.strength_at` non comprende la tempesta (`storm`), che `WindField` aggiunge a parte.
- Lo scafo non urta muri e altre barche, non imbarca acqua e non affonda.
- La resistenza laterale c'è già (`side`, `SIDEWAYS`): la chiglia non va contata due volte.
- `HarbourSea.pushers` (onde spinte dagli scafi) oggi lo riempie e lo svuota `TideWorks`: lascialo stare.

### Che cosa cambierà

Le PR [1140](https://github.com/Vale-P-95/GameStudio/pull/1140) e [1142](https://github.com/Vale-P-95/GameStudio/pull/1142) sono ancora aperte. La prima aggiunge a `FloatingHull` una trazione continua (`haul`, `haul_at`) e rende pubbliche `TideWorks.way_of_swell` e `water_goes`; la seconda aggiunge `SeaStream.at(...)`, che dà onde, corrente e marea insieme. Usale solo se sono già nel ramo.

## Da consegnare, in due PR

**PR A, i conti.** Vela, timone, remi e vento apparente come classi senza scena. Ognuna restituisce punto e forza; una sola classe le applica allo scafo. Le prove usano `FloatingHull` e `HarbourSwell`, che girano nella copia leggera; `TideWorks` e `HarbourSea` no, perché tirano dentro tutto il porto.

**PR B, la scena.** `src/gameplay/boat/trial/boat_trial.tscn`:

- mare aperto, barca di forme semplici lunga circa 5,5 m (niente modelli nuovi), una boa da raggiungere;
- comandi da tastiera e gamepad, creati dalla scena e non in `project.godot`;
- telecamera dietro la barca che tiene l'orizzonte leggibile e non segue ogni onda;
- a schermo, solo per la prova: vento, velocità, angolo della vela; un tasto per mare calmo, di oggi e mosso;
- due regolazioni da confrontare, **realistica** e **aiutata**: sceglie Valerio.

## Fatto quando

- [ ] controvento la barca non avanza a vela; di traverso e in poppa sì, con velocità credibili per la sua misura e con la fonte citata;
- [ ] senza vento e senza remi si ferma; da ferma il timone quasi non gira;
- [ ] con il vento di lato sbanda e si raddrizza; con i parametri consegnati non si rovescia nel mare mosso;
- [ ] i remi la muovono a una velocità che una persona può dare;
- [ ] dieci minuti simulati senza valori non validi, e risultati uguali a parità di ingressi;
- [ ] nessun file fuori dalle cartelle elencate;
- [ ] nella PR: che cosa è calcolato, che cosa è stimato, che cosa resta da provare con i comandi in mano.

## Testo da incollare

```
Leggi AGENTS.md e docs/gpt/README.md, poi svolgi la PR A del compito docs/gpt/compiti/03-navigazione-barca.md.
Parti dal ramo claude/project-thread-so3ybj e controlla che esista src/levels/narrows_porto/zone/floating_hull.gd: se manca, fermati.
Confronta l'interfaccia descritta con il codice e segnala le differenze prima di scrivere. Apri una pull request verso lo stesso ramo.
```
