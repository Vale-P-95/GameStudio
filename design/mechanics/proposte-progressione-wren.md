# Proposta: progressione di Wren (pagine, Passage, armi)

Stato: **proposta della sessione Ispirazioni per la sessione Meccaniche**. Non è una decisione. Parte da
`design/mechanics/meccaniche-di-gioco.md` §6 (quattro assi di crescita), §3 (armi), §4 (pagine) e lo estende
senza contraddirlo. Vincoli rispettati: D-022 niente livelli, D-020 e D-046 niente parti staccate e una sola forma
per creatura, D-023 armi modulari, D-037 bestiario arricchito in più modi, D-039 luoghi sbloccati dalla conoscenza.
Idee collegate in `docs/IDEAS.md`: I-01, I-34, I-35, I-58 (pezzi rodati), I-47..I-61.
Skill usate: `analisi-giochi-riferimento` (principi, non forme), `rpg`, `balance-check` (da eseguire a numeri definiti),
`pacing-and-the-player-journey`.

## 1. Idea in una frase

**Wren non diventa più forte: diventa più informato, e l'informazione si trasforma in cose da fare.**
Ogni crescita è una riga scritta sulla pagina di una creatura, e ogni riga sblocca un'azione, un pezzo o un luogo.
Così il pilastro *Know before you hunt* è anche la curva di progressione.

## 2. Cosa cresce e da cosa dipende

| Asse (§6) | Cosa fa | Proposta nuova | Legame con pagine e armi |
| --- | --- | --- | --- |
| Ampiezza | Più Passage e slot | Gli slot si aprono con le **pagine complete di una terra** (non con i punti) | Una pagina completa = tutte le righe viste e udite scritte |
| Profondità | Forma dei Passage | La forma si sceglie per **via usata** su quella pagina (Caccia, Prova, Patto, Inseguimento) | La via ricorda come hai vinto: il Passage ha il carattere di quella via |
| Equipaggiamento | Pezzi e innesti | Ogni **riga** può "far compatibile" un tipo di pezzo (vedi §4) | Righe di battaglia sbloccano innesti da tracce; righe di patto sbloccano doni |
| Resistenza | Segmenti vita e stamina | Invariato: un segmento per Warden, uno per santuario | Nessun cambio |

Nessun nuovo numero che salga: i valori restano quelli di §6 (circa +60% di danno in tutto il gioco, 7+7 segmenti).

## 3. Le righe come moneta di sblocco

Una riga scritta ha un **tipo** (visto, udito, di battaglia, dedotta) e un **campo** (dove sta, cosa teme, punto debole,
abitudine, racconto). Il tipo e il campo decidono cosa sblocca:

| Campo della riga | Cosa sblocca per Wren | Esempio (hodag) |
| --- | --- | --- |
| Dove sta | Il luogo compare sulla mappa (D-039) e il percorso si apre | La tana nel bosco tagliato |
| Cosa teme o rispetta | Un'**azione sociale**: esca, inchino, canto; sblocca le vie Prova e Patto | Teme chi taglia gli alberi: lasciare l'ascia |
| Punto debole | Una **mossa mirata** nel combattimento (colpo sulla parte giusta) e il tipo di colpo ideale | Spine del dorso: la botta le spezza |
| Abitudine | Una **finestra** di caccia o di inseguimento (ora, luogo, percorso) | Esce al crepuscolo scriptato della scena |
| Racconto intero | Il Passage nella sua forma finale (atto III) | Il verso dell'hodag |

Regola: **ogni creatura sblocca al massimo una cosa per campo**, mai due, per non gonfiare la scelta. Il giocatore vede
nel taccuino cosa darebbe una riga mancante solo come categoria (coerente con le righe mancanti di §4).

## 4. Armi: il banco legge la pagina

Le armi restano modulari (D-023). Aggiunta proposta, in tre regole:

1. **Compatibilità per riga.** Un innesto ricavato da una creatura è montabile solo se Wren ha scritto la riga corrispondente
   sulla pagina (la spina dell'hodag richiede la riga sulle spine). Non è un blocco arbitrario: il banco "non sa a cosa serve"
   un pezzo di cui il libro non parla.
2. **Pezzi rodati legati alle righe.** I pezzi rodati (I-58) annotano una riga *sul pezzo*; proponiamo che la riga del pezzo
   conti come riga di battaglia sulla pagina della creatura che l'ha provata. Un'arma usata contro Tarantasio impara qualcosa su Tarantasio.
3. **Una mossa speciale per famiglia, sbloccata dal tipo di riga.** Pole e Sling (slice) hanno la mossa dall'inizio; le altre famiglie la
   ottengono con la prima pagina completa di una creatura che le richiede (Maul: prima creatura corazzata; Hook and line: prima creatura
   che vola o nuota). Il punto: la mossa arriva con una storia, non da un menu.

## 5. Ritmo per atto (da validare con `pacing-and-the-player-journey`)

| Atto | Cosa deve sentire il giocatore | Cosa si apre | Segnale che funziona |
| --- | --- | --- | --- |
| I | "Capisco di più ogni creatura" | Righe viste, primo slot, Pole, Sling, primi innesti da tracce | A fine Stillmere ha scritto almeno 2 pagine complete |
| II | "Scelgo come affrontarle" | Righe udite come margin notes, vie Prova e Patto, famiglie Blade, Twin tools, Maul, Flail | Almeno due vie diverse usate sulle prime 6 creature |
| III | "Riscrivo, non solo catalogo" | Racconto intero, Passage in forma finale, Hook and line, Crossbow | Il giocatore completa una pagina scegliendo una versione |

Regola anti-sag: ogni terra nuova porta **una** novità di sblocco (non due) e una famiglia di armi o una via per volta.

## 6. Formule (da tarare, non vincolanti)

- Righe per pagina: 3-5 (§4). Pagina completa = tutte scritte.
- Slot Passage: `slot = 1 + floor(pagine_complete / 4)`, massimo 6. Con circa 25 creature corrette (§6) il massimo si raggiunge verso l'atto III.
- Inchiostro: resta il vincolo di §6 (circa 75 gocce contro circa 110 desiderate). **Questa proposta non aggiunge costi di inchiostro**, per non rompere
  quel bilancio; aggiunge solo condizioni di sblocco.
- Danno: `danno = base_testa × moltiplicatore_pelle × (1 + bonus_tratti)`, con `bonus_tratti ≤ 0,15` per arma (limite per non superare il +60% globale).

## 7. Manopole (tuning knobs)

`righe_per_slot`, `slot_massimi`, `tetto_bonus_tratti`, `righe_per_pezzo_rodato`, quante famiglie si aprono per atto,
quante creature richiede la prima mossa speciale di ogni famiglia.

## 8. Rischi e domande aperte per Meccaniche

1. **Troppa dipendenza dalle righe**: chi non ama scrivere pagine resta indietro. Mitigazione: ogni riga ha almeno due vie (I-35) e il
   combattimento ne scrive una (I-34).
2. **Collisione con D-032**: nessun ciclo giorno-notte; "abitudine" usa finestre scriptate per scena, non l'ora del mondo.
3. **Compatibilità per riga vs libertà di costruire** (D-023): la regola 1 limita solo gli innesti da creatura, non teste, corpi e legature.
   Se Meccaniche la ritiene troppo restrittiva, si tiene solo la regola 2.
4. **Verifica numerica**: serve `/balance-check` su slot, danno e inchiostro quando ci saranno le creature delle terre 2-3.
5. **Wren e personalizzazione** (vestiti, oggetti): proposta di tenerla estetica o di piccole resistenze (mantello, §6), non di nuove statistiche.

## 9. Cosa NON propone

Nessun livello, nessuna esperienza, nessun albero di abilità a punti, nessuna parte staccata dalle creature, nessun nuovo costo di inchiostro.
