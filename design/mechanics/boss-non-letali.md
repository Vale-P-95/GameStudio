# Boss non letali di Stillmere e Cedar Deep, e bilancio di stamina e danni

21 dicembre 2026 · Specifica di design · Riprende [incontri-e-bestiario.md](incontri-e-bestiario.md) (Tarantasio) e [incontri-cedar-deep.md](incontri-cedar-deep.md) (Ḫumbaba) e aggiunge una tabella di bilancio che uno script verifica

Questo documento raccoglie in un posto solo come si affrontano i due Warden delle prime terre senza che nessuno muoia, cosa cambia per il giocatore ogni riga del Bestiario, e se la stamina e la vita di Wren reggono gli scontri. I numeri dei boss restano nei file degli incontri; i numeri di Wren e le soglie del bilancio stanno in [data/bilancio-combattimento.json](data/bilancio-combattimento.json); lo script è [tools/balance/check_boss_budget.py](../../tools/balance/check_boss_budget.py).

Fonti: `src/data/player_stats.gd` (vita, stamina, schivata, parata), le mosse dell'asta in `src/resources/weapons/moves/`, il catalogo armi (`design/mechanics/data/armi-oggetti.json`), D-022, D-046.

Skill usate: `game-bosses` (impegno, finestre di punizione, catene di mosse, cambio di fase a fine azione), già eseguita in questa sessione per le specifiche degli incontri.

**Niente qui dipende dalla Cancelleria.** Il sasabonsam di Cedar Deep e le battute su Chancery e Redactor restano fuori finché la trama non presenta le nuove macrotrame. Del sasabonsam esiste però lo scontro, senza trama: [incontro-sasabonsam.md](incontro-sasabonsam.md).

## 1. Cosa vuol dire "non letale"

1. **Nessuna creatura muore.** La barra della creatura è la **Resolve**, la sua volontà di opporsi, non la vita. A zero la creatura smette di combattere, si ferma e Wren tiene premuta la formula per 2 secondi: la creatura torna intera nella pagina. Non esiste un colpo finale né un'animazione di morte.
2. **Wren non muore, sbiadisce.** Quando l'Ink arriva a zero, Wren sbiadisce e si risveglia all'ultima sosta. La creatura torna al suo posto e recupera metà della Resolve persa. Nei sette fuochi i fuochi già spenti restano spenti, quindi si riparte dal fuoco in corso.
3. **Ogni boss ha una via che chiede pochi colpi.** Le azioni del racconto tolgono gran parte della Resolve (tabelle "minuti" sotto). Ḫumbaba ha anche una via senza nessun colpo: il patto.
4. **Nessun errore singolo decide lo scontro.** Ogni attacco toglie al massimo il 30% dell'Ink, e ne servono almeno 4 per far sbiadire Wren.
5. **Le righe non cambiano il boss** (D-046). Cambiano ciò che il giocatore vede e sa: una parte evidenziata, un luogo sulla mappa, il prompt di un'azione. Il boss è lo stesso per tutti; chi ha studiato lo legge meglio.
6. **I figli di Ḫumbaba non si combattono.** Stanno solo nella pagina.

## 2. Tarantasio (Stillmere)

Hunt in tre fasi, Resolve 480. Le mosse complete, con segnali e tempi, sono in [incontri-e-bestiario.md](incontri-e-bestiario.md) §4.

| Fase | Domanda | Segnali da leggere | Risposta |
| --- | --- | --- | --- |
| 1 *Devours* (100%) | Leggere l'acqua | Increspatura 1,2 s prima dell'affondo, bagliore bianco; la coda che esce dall'acqua dietro di lui, bagliore rosso | Parare l'affondo e il doppio morso, schivare la coda, colpire la testa nel recupero |
| 2 *Fouls the air* (66%) | Uscire dalla nebbia | Sacche del fiato che si illuminano di giallo, sibilo lungo; dentro la nebbia solo il suono dell'acqua e il sottotitolo "Water parts" | Uscire dalla nube, accendere un braciere, rompere le sacche con la fionda |
| 3 *Kill* (33%) | Portarlo dove si incaglia | Ombra sulla riva; un'onda che si alza verso Wren | Attirarlo sulle thin flats, dove si incaglia per 8 s |

### Cosa cambia ogni riga

| Riga | Cosa vede il giocatore | Fase in cui conta | Effetto misurato |
| --- | --- | --- | --- |
| `seen` | La testa evidenziata sotto lock-on dopo ogni affondo | 1 | Nessun minuto in meno: aiuta a colpire il punto giusto nel recupero |
| `breath` | Le sacche del fiato evidenziate e le zone di febbre contornate | 2 | Nessun minuto in meno: fa sopravvivere. La nebbia toglie 8 di stamina al secondo, quindi restarci 2 secondi costa più di una schivata; chi vede le zone non ci entra |
| `drain` | Le thin flats sulla mappa e il prompt delle paratie | 3 | **4,3 minuti in meno**: l'incaglio salta quasi tutta la fase 3 |

## 3. Ḫumbaba (Cedar Deep)

Prova, poi patto o forza, Resolve 1120 in sette fuochi. Le mosse complete sono in [incontri-cedar-deep.md](incontri-cedar-deep.md) §6.

**Via del patto: zero colpi.** Wren legge la pagina al cantiere e poi a Ḫumbaba. Non c'è stamina da spendere né Ink da perdere, ma servono due righe (`set_to_guard`, `felling_calls_him`) e la scelta giusta nella prova.

**Via della forza: sette fuochi.** Ogni fuoco fa una domanda sola, e il settimo le fa tutte. Tra un fuoco e l'altro ci sono 20 s di respiro in cui Ḫumbaba non attacca e non perde Resolve.

| Fuoco | Domanda | Segnale principale | Risposta |
| --- | --- | --- | --- |
| 1 | Parare | Braccio ritirato fino alla spalla, bagliore bianco sul pugno | Parata, poi un colpo pesante |
| 2 | Schivare e colpire il collo | Piede alzato, aghi che cadono, anello rosso | Schivata fuori dall'anello, colpo al collo mentre è in ginocchio |
| 3 | La voce è il diluvio | I sette fuochi si piegano verso Wren, il bosco tace | Ripararsi dietro un tronco di cedro |
| 4 | La parola è fuoco | Una parola sola, le radici si accendono | Stare fuori dalle radici |
| 5 | Il respiro è morte | Le foglie corrono verso di lui | Stare sopravvento |
| 6 | Le radici | Terra che si crepa sotto Wren | Non restare fermi più di 2 s |
| 7 | Tutto insieme | Tutte le mosse, mai due rosse di fila | Tutto ciò che hanno insegnato gli altri |

### Cosa cambia ogni riga

| Riga | Cosa vede il giocatore | Via | Effetto misurato |
| --- | --- | --- | --- |
| `set_to_guard` | Il cerchio dei cedri sulla mappa e il prompt "esci dal cerchio" | Patto e forza | Nessun minuto in meno: dà un riposo quando serve. Serve anche al patto |
| `felling_calls_him` | I luoghi del taglio e il prompt della lettura | Patto | Apre il patto: lo scontro non c'è più |
| `seven_splendours` | Gli splendori evidenziati e il conto dei fuochi rimasti | Forza | **2,5 minuti in meno** (spegnere gli splendori) |
| `king_and_companion` | Il collo evidenziato e il prompt del colpo | Forza | **4,7 minuti in meno** (colpo al collo dopo il pestone) |

## 4. Bilancio di stamina e danni

L'arma di riferimento è l'asta con la build migliore attesa per la terra, presa dal catalogo armi (tre innesti al massimo, senza i doni). Wren ha 100 di Ink e 100 di stamina, che si ricarica di 30 al secondo dopo 0,8 s; la schivata costa 15, la parata nulla, la guardia 1 di stamina per punto di danno.

Come si legge la tabella:

- **Ink %**: quanta vita toglie la mossa senza mantello.
- **mant.%**: quanta ne toglie con il mantello del grado atteso nella terra (1 a Stillmere, 2 a Cedar Deep) e la fodera migliore per quella mossa ([armi-oggetti-valuta.md](armi-oggetti-valuta.md) §13). Le soglie valgono anche senza mantello, perché il mantello si può non aggiornare.
- **colpi**: quanti colpi uguali fanno sbiadire Wren.
- **difesa**: la stamina che costa la difesa giusta.
- **punizione**: cosa entra nella finestra di recupero meno 0,35 s di reazione, cioè colpi leggeri o un pesante.
- **Resolve**: quanta Resolve vale quella finestra.

Le catene sono le sequenze più lunghe che il boss può fare in una fase. Wren parte dal 60% di stamina e la simulazione la segue due volte: difendendo soltanto, e punendo ogni finestra.

```text

== tarantasio (terra 1, Resolve 480, difesa 15): pole 14.8 danno, 11.4 Resolve a colpo leggero, 10.2 stamina
mossa           tipo      Ink %  colpi   difesa       punizione  Resolve  stam.
t_reed_lunge    parata       22      5        0       1 pesante     27.2   25.5
t_bite_pair     parata       14      8        0       1 pesante     27.2   25.5
t_tail_slap     schiva       18      6       15       1 pesante     27.2   25.5
t_fever_breath  schiva        6     17       15       1 pesante     27.2   25.5
t_fog_lunge     parata       20      5        0       1 pesante     27.2   25.5
t_shore_slam    schiva       28      4       15       1 pesante     27.2   25.5
t_tail_sweep    schiva       20      5       15       1 pesante     27.2   25.5
t_beach_charge  schiva       30      4       15       3 leggeri     34.1   30.6

fase  Resolve/s teorici  catena più lunga (stamina minima: solo difesa / punendo tutto)
   1               8.47  t_reed_lunge > t_bite_pair > t_tail_slap (60 / 34)
   2               6.62  t_fever_breath > t_fog_lunge > t_bite_pair (45 / 20)
   3               7.11  t_shore_slam > t_tail_sweep > t_beach_charge (45 / 20)

Boss raggiungibile il 60% del tempo: teorico 4.44 Resolve/s, 1.8 min con punizioni perfette
Resolve/s nello scontro vero 1.5 = 34% del teorico

Minuti risparmiati da ogni riga (togliendo le azioni del racconto che indica)
  tutte le righe         1.1 minuti
  seen                   0.0 in più senza
  breath                 0.0 in più senza
  drain                  4.3 in più senza
  nessuna riga           5.3 minuti

== humbaba (terra 2, Resolve 1120, difesa 20): pole 15.7 danno, 11.2 Resolve a colpo leggero, 11.1 stamina
mossa           tipo      Ink %  colpi   difesa       punizione  Resolve  stam.
h_fist_sweep    parata       22      5        0       1 pesante     26.9   27.6
h_backhand      parata       16      7        0       1 leggeri     11.2   11.1
h_stomp         schiva       26      4       15       1 pesante     26.9   27.6
h_flood_voice   schiva       12      9       15       1 pesante     26.9   27.6
h_fire_word     schiva       18      6       15       1 pesante     26.9   27.6
h_death_breath  schiva        5     20       15       1 pesante     26.9   27.6
h_root_grasp    schiva       14      8       15       1 pesante     26.9   27.6

fase  Resolve/s teorici  catena più lunga (stamina minima: solo difesa / punendo tutto)
   1               6.64  h_fist_sweep > h_backhand (60 / 32)
   2               6.89  h_fist_sweep > h_backhand (60 / 32)
   3               6.74  h_flood_voice > h_fist_sweep (45 / 17)
   4               6.20  h_fire_word > h_stomp (45 / 17)
   5               4.04  h_death_breath > h_backhand (45 / 17)
   6               6.34  h_root_grasp > h_flood_voice (45 / 17)
   7               5.97  h_root_grasp > h_flood_voice > h_fist_sweep (45 / 17)

Boss raggiungibile il 85% del tempo: teorico 5.20 Resolve/s, 3.6 min con punizioni perfette
Resolve/s nello scontro vero 1.6 = 31% del teorico

Minuti risparmiati da ogni riga (togliendo le azioni del racconto che indica)
  tutte le righe         4.5 minuti
  set_to_guard           0.0 in più senza
  felling_calls_him      0.0 in più senza
  seven_splendours       2.5 in più senza
  king_and_companion     4.7 in più senza
  nessuna riga          11.7 minuti

Nessuna osservazione: tutte le regole rispettate.
```

### Cosa dicono i numeri

- **Nessun colpo decide lo scontro.** Il colpo più forte è la beach charge di Tarantasio, al 30% dell'Ink, sul limite. Ogni attacco chiede almeno 4 colpi per far sbiadire Wren. Il mantello conta poco nelle prime terre, ed è voluto: a Stillmere toglie solo metà del fiato di febbre (con la fodera di corteccia), a Cedar Deep il 6% di ogni colpo. Pesa dalla quarta terra in poi, quando i colpi dei Warden crescono.
- **Difendersi non svuota mai la stamina.** Con la sola difesa la stamina non scende sotto 45 in nessuna catena. Punire ogni finestra la porta a 17-20: resta margine per una schivata, non per due. È la tensione voluta: chi attacca sempre deve scegliere quando fermarsi.
- **Il colpo pesante è la punizione migliore quasi sempre.** Tutte le mosse dei due boss lasciano una finestra abbastanza lunga per un pesante (0,49 s), tranne il manrovescio di Ḫumbaba, che vale un colpo leggero. Così i boss insegnano a caricare il pesante nel recupero.
- **Il ritmo reale è un terzo di quello perfetto.** Con punizioni perfette Tarantasio dura circa 1,8 minuti e i sette fuochi circa 3,6. Nello scontro vero il modello degli incontri conta 1,5 e 1,6 di Resolve al secondo, il 31-34% del teorico: un giocatore medio usa una finestra su tre. Il controllo chiede che il rapporto resti tra il 25% e il 60%.
- **Le righe accorciano lo scontro dove contano.** Per Tarantasio la riga che conta è `drain` (4,3 minuti), per Ḫumbaba sono `king_and_companion` e `seven_splendours` (7,2 minuti insieme). Le altre righe aiutano a sopravvivere o aprono il patto, ma non tolgono minuti alla via della forza.

## 5. Manopole

| Manopola | Dove | Valore | Effetto |
| --- | --- | --- | --- |
| `max_hit_pct_of_health` | bilancio-combattimento.json | 30 | Il colpo più forte ammesso |
| `min_hits_to_fade` | idem | 4 | I colpi minimi per far sbiadire Wren |
| `defence_only_stamina_floor` | idem | 15 | La stamina minima difendendo soltanto: deve bastare per una schivata |
| `effective_over_theoretical` | idem | 0,25-0,6 | Quanto del ritmo perfetto vale lo scontro vero |
| `exposed_fraction` | idem, per boss | 0,6 Tarantasio, 0,85 Ḫumbaba | Quanto del tempo il boss si può colpire |
| `reaction_s` | idem | 0,35 | La reazione tolta da ogni finestra di punizione |
| `effective_dps` | file degli incontri | 1,5 e 1,6 | La durata dello scontro vero |

## 6. Test di accettazione

1. A Resolve zero il boss si ferma e non subisce più danni; la formula tenuta 2 s lo riporta nella pagina. Nessuna animazione di morte.
2. Con l'Ink a zero Wren sbiadisce e riparte dalla sosta; il boss recupera metà della Resolve persa, e nei sette fuochi i fuochi spenti restano spenti.
3. Nei 20 s tra un fuoco e l'altro Ḫumbaba non attacca e la sua Resolve non scende.
4. Con la riga `drain` le thin flats compaiono sulla mappa; senza la riga l'incaglio funziona lo stesso.
5. Con la riga `king_and_companion` il collo è evidenziato sotto lock-on dopo `h_stomp`; senza la riga il colpo al collo funziona lo stesso.
6. `python3 tools/balance/check_boss_budget.py --strict` passa.

## 7. Cosa resta da fare

- **Prototipo**: misurare nel gioco il tempo reale degli scontri e correggere `effective_dps` con il dato vero; il controllo dirà subito se il rapporto col teorico esce dalla fascia.
- **Prototipo**: applicare la riduzione del mantello nel `Hurtbox` di Wren con la stessa formula del catalogo.
