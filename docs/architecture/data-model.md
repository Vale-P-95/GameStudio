# Modello dei dati di gioco

Come i dati del prototipo seguono `design/mechanics/meccaniche-di-gioco.md`. L'architettura generale è nell'[ADR 0003](../decisions/0003-architettura-gameplay.md). Tutti i numeri sono provvisori, in attesa del foglio di bilanciamento.

## Creature (`CreatureData`, `src/resources/creatures/`)

- Le creature non muoiono: hanno **Resolve** (`max_resolve`). I colpi la abbassano poco, le azioni del racconto molto, le offese la rialzano. A zero si può pronunciare la formula.
- **Postura** nascosta (`max_poise`, `poise_regen`). Quando cede la creatura resta stordita per `stun_time` secondi (3,5) e ogni colpo vale `stun_damage_scale` volte (2).
- Pelle (`skin`: morbida, coriacea, corazzata) e difesa (`defense`).
- La pagina: `page_as_found` più le righe viste (`page_lines`), testi dalla sceneggiatura del slice.
- Gli attacchi (`AttackData`) hanno numeri assoluti e il flag `parryable`: bagliore bianco se si può parare, rosso inchiostro se va schivato.

## Danno (`CombatTypes`)

`danno = base × moltiplicatore(tipo di colpo, pelle) × K / (K + difesa)`, con K = 50.

| Colpo \ Pelle | Morbida | Coriacea | Corazzata |
| --- | --- | --- | --- |
| Taglio | 2 | 1 | 0,5 |
| Punta | 1 | 2 | 1 |
| Botta | 0,5 | 1 | 2 |

La tabella è una proposta: il documento delle meccaniche fissa i valori 0,5 / 1 / 2 ma non dice quale colpo batte quale pelle.

## Armi (`src/data/weapons/`, `src/resources/weapons/`)

| Resource | Ruolo |
| --- | --- |
| `WeaponFamily` | La serie di mosse condivisa (Pole, Sling…). Le mosse sono `AttackData` con moltiplicatori |
| `WeaponPart` | Head (danno, tipo di colpo), Haft (portata, velocità, peso), Binding (postura, tenuta in parata) |
| `Graft` | Una proprietà fisica in percentuale; da 1 a 3 per arma |
| `Weapon` | Famiglia più tre pezzi più innesti. `compute_stats()` e `build_attack()` |
| `WeaponBench` | Il banco: costruisce in modo atomico, smonta restituendo tutto |

Le percentuali degli innesti si sommano per statistica e si applicano una volta sola. Nel prototipo: famiglia Pole (pertica con puntale di ferro, roncola in asta), fionda, innesto della spina dell'hodag.

## Passage (`PassageData`)

Tipo (Technique, Stride, Sense), costo in Flow, Inkweight da 1 a 3. Nel slice solo la forma Catalogued.

## Wren (`PlayerStats`)

Vita (Ink), stamina, Flow (parata, schivata all'ultimo istante, colpi), finestre di schivata (0,25 s) e parata (0,2 s), tempo della formula (2 s), due armi da mischia e una a distanza.

## Comandi

La mappa di input in `project.godot` segue la tabella dei controlli della sezione 3. Il salto basso è su A e Ctrl. Il cambio arma è su R e sulla croce in alto, quindi sul gamepad il quarto strumento rapido per ora non ha tasto.
