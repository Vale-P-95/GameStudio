# Il nunda: boss di Scrivenhold

> **Scelta di Valerio, 23/12/2026.** Il nunda è fuori dal gioco: questa specifica non si implementa finché non c'è un nuovo boss di Scrivenhold. Dettagli nelle schede del bestiario.

21 dicembre 2026 · Specifica di design per il prototipo Godot · Stesse regole di [boss-non-letali.md](boss-non-letali.md)

Il nunda è l'ultimo scontro di Scrivenhold: nella sala senza tetto e poi nella piazza, con i lamassu che tengono chiusa la porta. Questo documento lo specifica come boss. I dati stanno in [data/incontri-nunda.json](data/incontri-nunda.json); [check_encounters.py](../../tools/balance/check_encounters.py) e [check_boss_budget.py](../../tools/balance/check_boss_budget.py) li controllano.

Fonti: la scheda del nunda in `design/bestiary/schede-dettaglio/scrivenhold.md` (Provisional) per righe, vie, segnali, parte rompibile e azione del racconto; `design/narrative/regioni-e-creature.md` per il racconto; la scala del catalogo armi. Skill usate: `game-bosses` (una riga per mossa con segnale, impegno, difese, recupero e mosse successive; cambio di fase solo a fine azione; tre domande diverse per tre fasi).

**Non dipende dalla trama.** La trama è sospesa. Lo scontro non dipende da chi apre la pagina del nunda né dalla scena che lo precede: funziona come ultimo scontro di Scrivenhold in qualunque versione della storia. Prende dalla città solo due cose che stanno nelle schede del Bestiario: le finestre accese, cioè la gente da proteggere, e i lamassu alla porta.

## 1. Le regole

- **Non letale**, come gli altri boss: sconfitto non muore, torna alla sua pagina, e questa volta la pagina è intera.
- **Resolve 960, difesa 45**: quella di un Warden della settima terra nel catalogo armi. Il nunda non è il Warden della terra (lo è il nue), ma è l'ultimo scontro e deve pesare come un Warden.
- **Tre fasi, tre domande.** Nessuna fase supera 3 minuti senza racconto, e tra una fase e l'altra ci sono 10 s di respiro: il passaggio dalla sala alla piazza è un balzo sul muro, senza danno.
- **Le case contano.** Dalla fase 2, se Wren non lo trova, il nunda si volta verso le finestre accese. Se Wren non lo richiama entro 4 s, sfonda una finestra: la Resolve risale del 10% e una casa resta vuota (`nunda_house_lost`). È l'unico prezzo che resta dopo lo scontro, e lo vedono le missioni della città.
- **Se Wren sbiadisce** si riparte dall'inizio della fase in corso. Le case già perse restano perse.

## 2. Righe della pagina

*As found*: "Devours."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | A cat larger than any animal known. | **observe**: la sua ombra sulle facciate della piazza; **deduce**: le impronte di gatto larghe come una porta + i graffi alti sui muri | `outline:nunda_plaza` |
| `never_full` | habit | seen | It eats beasts and people, and is never full. | **fight**: si volta verso le case anche durante lo scontro; **listen**: il racconto di chi fuggì dalla città chiusa nel terrore | `warn:hunger_turn`, `map_hint:lit_houses` |
| `small_cat` | tale | heard | It was a small cat once, in the house of a king. It grew every day. | **listen**: le righe dello scrivano che aveva paura; **deduce**: la ciotola minuscola e il collare nella casa del re + i segni di crescita sullo stipite | `prompt:tale_action:show_collar` |
| `youngest` | fear_respect | heard | The king's youngest went out to end it. | **listen**: una canzone della città chiusa nel terrore; **fight**: affrontarlo da solo e da vicino scrive la riga come colpo del racconto | `prompt:tale_action:youngest_alone` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `impronte_gatto_larghe_porta`: le impronte di gatto larghe come una porta
- `graffi_alti_muri`: i graffi alti sui muri
- `ciotola_minuscola_collare_casa`: la ciotola minuscola e il collare nella casa del re
- `segni_crescita_sullo_stipite`: i segni di crescita sullo stipite

## 3. Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Leggere la coda ferma e il corpo basso | nella sala senza tetto; balza e spazza; tra un balzo e l'altro gira lungo le pareti | `nu_pounce`, `nu_paw_sweep` |
| 2 | 66% di Resolve | Tenerlo lontano dalle case | sfonda nella piazza; quando non trova Wren si volta verso le finestre accese | `nu_pounce`, `nu_paw_sweep`, `nu_bite`, `nu_hunger_turn` |
| 3 | 33% di Resolve | Affrontarlo da soli e da vicino | i lamassu tengono chiusa la porta: la belva ha solo la piazza; attacca senza pause lunghe | `nu_pounce`, `nu_paw_sweep`, `nu_bite`, `nu_tail_lash` |

## 4. Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `nu_pounce` | Pounce | 1 | rosso, da schivare: si appiattisce a terra, le spalle si alzano e la coda smette di oscillare | 1.3 s | 0.5 s | 1.8 s | 28 / 55 | schivata laterale all'ultimo | nu_paw_sweep, nu_bite, pausa |
| `nu_paw_sweep` | Paw sweep | 1 | bianco, si para: la zampa anteriore si alza alta e gli artigli escono, bagliore bianco sugli artigli | 0.8 s | 0.4 s | 1.1 s | 22 / 40 | parata, schivata all'indietro | nu_bite, nu_pounce |
| `nu_bite` | Swallowing bite | 2 | rosso, da schivare: la bocca si apre e le pupille si stringono; un ringhio basso | 1.0 s | 0.4 s | 1.6 s | 26 / 50 | uscire dal muso, schivata laterale | nu_paw_sweep, pausa |
| `nu_hunger_turn` | Hunger turn | 2 | segnale di fame: annusa l'aria e gira la testa verso le finestre accese; le finestre si evidenziano | 2.0 s | 4.0 s | 1.2 s | 0 / 0 | colpirlo sul fianco, gridare (gesto Richiamo), mostrare il collare | nu_pounce |
| `nu_tail_lash` | Tail lash | 3 | bianco, si para: la coda si arrotola su se stessa e poi si tende | 0.7 s | 0.3 s | 1.0 s | 18 / 35 | parata, salto | nu_pounce, nu_bite |

Parte rompibile: `front_claws`, 120 punti: rotti, la zampata arriva a 4 m invece di 6.

## 5. Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Da soli e da vicino | nella fase 3, un colpo pesante entro 3 m subito dopo il recupero di nu_bite, senza compagni né armi a distanza | -15%, postura rotta 4.0 s | barcolla come davanti al figlio minore del re | — | riga youngest: il prompt del colpo da vicino |
| Il collare del gattino | mostrare il collare trovato nella casa del re durante nu_hunger_turn | -15%, postura rotta 5.0 s | si ferma a guardarlo e dimentica le case per un momento | — | riga small_cat: il collare tra gli oggetti |
| Gli artigli rotti | rompere gli artigli delle zampe anteriori | -10%, postura rotta 2.0 s | la zampata arriva meno lontano (portata 6 → 4 m) | — | riga shape: gli artigli evidenziati |
| Offesa: houses_reached | nu_hunger_turn arriva alla fine senza che Wren lo richiami | +10% | sfonda una finestra e mangia: la Resolve risale e una casa resta vuota | `nunda_house_lost` | — |

Il collare del gattino è una proposta mia: la riga `small_cat` dice che il nunda era un gattino nella casa di un re, e il collare nella casa è una delle sue due vie. Mostrarlo durante la fame è il modo di usare quella riga in combattimento.

## 6. Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| rewritten | Resolve a zero e formula tenuta 2 s | `nunda_page_whole=true`, `nunda_catalogued=true` | non muore: torna alla sua pagina, e la pagina è intera |
| faded | Wren sbiadisce | `nunda_retry=true` | si riparte dall'inizio della fase in corso, con le case già perse ancora perse |

## 7. Verifica dei dati

```text
nunda       via hunt  righe 4 attacchi 5 azioni del racconto 3 esiti 2

Tempo per azzerare la Resolve (Resolve tolta al secondo in uno scontro vero)
  nunda_hunt     : senza racconto  7.3 min, con racconto  2.1 min, risparmio  71%

nunda: minuti per fase senza racconto 2.5, 2.4, 2.4; riposi tra le fasi 0.3 min

Nessuna osservazione: tutte le regole rispettate.
```

```text
== nunda (terra 7, Resolve 960, difesa 45): pole 29.8 danno, 15.7 Resolve a colpo leggero, 8.7 stamina
(mantello: grado 4 atteso nella terra, con la fodera migliore per ogni mossa)
mossa           tipo      Ink %  colpi  mant.%  colpi   difesa       punizione  Resolve  stam.
nu_pounce       schiva       28      4      23      5       15       3 leggeri     47.0   26.0
nu_paw_sweep    parata       22      5      18      6        0       1 pesante     37.6   21.7
nu_bite         schiva       26      4      21      5       15       3 leggeri     47.0   26.0
nu_hunger_turn  schiva        0      0       0      0       15       1 pesante     37.6   21.7
nu_tail_lash    parata       18      6      15      7        0       1 pesante     37.6   21.7

fase  Resolve/s teorici  catena più lunga (stamina minima: solo difesa / punendo tutto)
   1              10.98  nu_pounce > nu_paw_sweep (45 / 19)
   2               8.59  nu_hunger_turn > nu_pounce > nu_paw_sweep > nu_bite (45 / 23)
   3              11.67  nu_tail_lash > nu_pounce > nu_paw_sweep > nu_bite (60 / 38)

Boss raggiungibile il 80% del tempo: teorico 8.33 Resolve/s, 1.9 min con punizioni perfette
Resolve/s nello scontro vero 2.2 = 26% del teorico

Minuti risparmiati da ogni riga (togliendo le azioni del racconto che indica)
  tutte le righe         2.1 minuti
  shape                  0.9 in più senza
  never_full             0.0 in più senza
  small_cat              1.5 in più senza
  youngest               2.8 in più senza
  nessuna riga           7.3 minuti
```

### Cosa dicono i numeri

- Nessuna mossa toglie più del 28% dell'Ink, e con il mantello di grado 4 atteso nella settima terra si scende al 23%: servono almeno 5 colpi per sbiadire.
- Solo difendendo, la stamina non scende mai sotto 45. Punendo tutto scende fino a 19 nella fase 1: chi attacca dopo ogni mossa deve scegliere.
- Senza racconto lo scontro dura circa 7 minuti, con il racconto circa 2. La riga che conta di più è `youngest` (2,8 minuti), poi `small_cat` (1,5).
- Lo scontro vero è il 26% del teorico, dentro la fascia 25-60% degli altri boss.

## 8. Test di accettazione

1. Il cambio di fase avviene solo a fine azione; il balzo dalla sala alla piazza non fa danno.
2. Durante `nu_hunger_turn`, un colpo sul fianco o il gesto Richiamo lo fanno tornare su Wren; se passano 4 s senza, scrive `nunda_house_lost` e la Resolve risale del 10%.
3. `youngest_alone` scatta solo nella fase 3, entro 3 m, subito dopo il recupero di `nu_bite`.
4. Sconfitto, scrive `nunda_page_whole` e non c'è nessuna animazione di morte.
5. `check_encounters.py --strict design/mechanics/data/incontri-nunda.json` e `check_boss_budget.py --strict` passano.

## 9. Cosa resta da fare

- **Level design**: la sala senza tetto e la piazza, con le finestre accese da proteggere.
- **Audio**: un suono per ogni segnale della colonna "Segnale", soprattutto la coda che smette di oscillare.
- **Trama**: quando riparte, decidere chi o cosa apre la pagina del nunda. Lo scontro non cambia.
- **Prototipo**: il gesto Richiamo (un grido che riporta su Wren l'attenzione di una creatura), che serve anche contro la fame del nunda.
