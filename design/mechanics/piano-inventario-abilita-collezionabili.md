# Piano: inventario, abilità e collezionabili

22 dicembre 2026 · **Proposta**, decide Valerio (P-09 in `docs/DECISIONS.md`). Nessun codice è stato scritto.

Skill usate: `rpg`, `godot-inventory-system`, `map-systems` (metodo di scomposizione e dipendenze).

## In breve

| Area | Cosa propongo |
| --- | --- |
| Inventario | Una borsa senza peso né caselle. Si porta poco in caccia, il resto aspetta al rifugio |
| Abilità di Wren | Oltre ai Passage, 12 **Mestieri** imparati dalle persone, senza esperienza né punti |
| Collezionabili | Circa 28 per terra in quattro famiglie, ognuna con un effetto visibile |
| Ordine | Prima le fondamenta dei dati, poi raccolta e quaderno, poi un assaggio a Stillmere |

## 1. Cosa c'è già

| Sistema | Disegnato | Nel gioco |
| --- | --- | --- |
| Armi a pezzi, gradi, innesti | Sì ([armi-oggetti-valuta.md](armi-oggetti-valuta.md)) | Banco con conteggio dei pezzi |
| Consumabili, monete, materiali, mantello, ricompense di pagina | Sì, con numeri verificati da script | Solo oggetti rapidi, senza scorte vere |
| Passage, slot, Inkweight | Sì ([meccaniche](meccaniche-di-gioco.md) §5) | Solo *Bellow*, senza schermata degli slot |
| Bestiario e rifugi | Sì | Pagine, personalizzazione di Wren, punti di sosta |
| **Inventario** (borsa, raccolta, scorte) | Solo il modello dei dati | No |
| **Abilità di Wren** fuori dai Passage | No | No |
| **Collezionabili** | No, solo frammenti in `docs/IDEAS.md` | No |

## 2. Inventario

**Principio: la scelta è cosa portare a caccia, non cosa buttare.**

| Cosa | Dove sta | Limite |
| --- | --- | --- |
| Armi montate | Addosso | 2 da mischia, 1 a distanza |
| Kit del rilegatore (bende, fumo, esche, rimedi) | Addosso | Limiti del §7 delle armi, borse per alzarli |
| Altre armi, pezzi, innesti | Rastrelliera del rifugio | Nessuno |
| Materiali | Dispensa del rifugio; raccolti sul campo arrivano lì da soli | Nessuno |
| Monete | Addosso | Nessuno |
| Chiavi, lettere, oggetti di missione | Taccuino, non si gestiscono | Nessuno |
| Vestiti e accessori | Guardaroba del rifugio | Nessuno |

- **Raccogliere** è un tasto e una riga a margine, senza finestre che si aprono.
- **I punti di raccolta** tornano dopo la sosta. Tracce, doni e collezionabili sono unici.
- **Perdere una caccia** non toglie nulla di quello che si è raccolto.
- **Niente rifiuti da vendere.** Ogni materiale serve ad almeno una ricetta.
- **Schermate:** le quattro schede già accettate (I-76). *Kit* mostra cosa si porta, *Banco* la dispensa e la rastrelliera, *Pagine* le raccolte di carta.

Alternativa scartata: zaino a caselle o a peso. Aggiunge tensione di sopravvivenza, ma chiede una schermata complessa (anche col pad) e va contro la sosta breve (I-21).

## 3. Abilità di Wren

Tre strati, ognuno con una domanda diversa. I primi due esistono già.

| Strato | Domanda | Da dove viene |
| --- | --- | --- |
| Passage | Che potere porto? | Le creature riportate |
| Mosse di famiglia | Come combatto con quest'arma? | Le pagine complete (§12 delle armi) |
| **Mestieri** (nuovo) | Cosa so fare da apprendista? | Le persone del mondo |

Un Mestiere si impara una volta, con un piccolo favore o una prova, resta per sempre e non occupa slot. Aggiunge un'azione o toglie una fatica, non alza il danno. Due per terra; la prima coppia è di Stillmere.

| Mestiere | Chi lo insegna | Cosa cambia |
| --- | --- | --- |
| Passo di canneto | un barcaiolo | Ci si muove tra le canne senza farsi sentire |
| Leggere le tracce | l'uomo selvatico | Di una traccia si vede quanto è vecchia e dove va |
| Imitare il verso | un cacciatore | Si chiama una creatura già udita, senza esca |
| Presa da carpentiere | Cedar Deep | Scalate più lunghe |
| Schizzo a memoria | Cedar Deep | La pagina disegna anche se la creatura scappa presto |
| Cucire le borse | una conciatrice | Le borse del kit si fanno al banco |

Gli altri sei nascono con le loro terre (sessioni level design e trama). Nel primo dialogo ogni maestro dice cosa insegna, così niente si perde per caso; chi non l'ha imparato può tornare quando vuole.

**Attenzione:** D-022 elenca come crescita Passage, forme, equipaggiamento e vita. I Mestieri sono un quinto asse, quindi serve il tuo sì.

Alternative: **solo Passage** (nessun lavoro in più, ma Wren come persona non cresce) oppure **esperienza e albero** (la più familiare in un RPG, ma riapre D-022 e premia il combattere a ripetizione).

## 4. Collezionabili

**Regola: ogni raccolta cambia qualcosa che si vede.** Nessun contatore "x su y", nessun segnalino sulla mappa.

| Famiglia | Per terra | Dove si trova | Cosa fa |
| --- | --- | --- | --- |
| **Racconti** (voci e versioni di una storia) | 8 | persone, lapidi, registri, interni | Danno appunti e righe a margine di una pagina |
| **Schizzi dal vero** (animali, piccolo popolo, luoghi) | 6 | osservando senza farsi vedere | Riempiono i margini del libro |
| **Ricordi** (oggetti con una riga di storia) | 10 | cantine, piani alti, nidi, relitti | Vanno su una mensola della locanda; a mensola piena torna una persona e c'è un premio estetico |
| **Fogge** (vestiti, ornamenti d'arma) | 4 | bauli, incarichi, leprecauno | Cambiano l'aspetto, nessun numero |

- **Interni:** ogni edificio visitabile ha almeno una cosa leggibile (I-120). Cantine e piani alti sono il posto dei ricordi.
- **Niente perso per sempre:** se un luogo cambia con la storia, l'oggetto passa alla locanda o a un venditore.
- **La mensola è il conteggio:** i posti vuoti dicono quanto manca. Ogni posto ha un indizio di una riga.
- **Il leprecauno** vende fogge e, per chi vuole, l'indizio di un ricordo mancante. Stesse monete, nessuna seconda valuta (D-021).

I numeri sono un punto di partenza per 1,5 × 1,5 km: circa 28 cose, una ogni pochi minuti di esplorazione. Vanno provati a Stillmere prima di fissarli per le altre terre.

## 5. Sistemi e dipendenze

| # | Sistema | Dipende da | Livello |
| --- | --- | --- | --- |
| A | Scorte e salvataggio (`Stores`, `PartInstance`, `MaterialData`, `ConsumableData`) | salvataggio esistente | Fondamenta |
| B | Raccolta nel mondo e ricarica alla sosta | A | Base |
| C | Crafting al banco | A, banco esistente | Base |
| D | Collezionabili (`CollectibleData`, stato raccolto) | A, Bestiario, interni | Contenuto |
| E | Mestieri (`LessonData`) | dialoghi, A | Contenuto |
| F | Commercio e ricompense di pagina | A, monete | Contenuto |
| G | Schede Kit e Banco del quaderno, mensola | A-F | Interfaccia |

## 6. Piano di lavoro

| Fase | Cosa si fa | Finita quando |
| --- | --- | --- |
| 1. Fondamenta | A, con i dati presi da `armi-oggetti.json` | I test del §10 delle armi passano; salva e carica non perde nulla |
| 2. Raccolta e kit | B e C a Stillmere | Raccolgo erbe, faccio un rimedio, lo uso, la sosta rispetta i limiti |
| 3. Quaderno | Schede Kit e Banco | Si usa tutto con solo il pad, con screenshot salvati |
| 4. Assaggio a Stillmere | 3 racconti, 3 schizzi, 4 ricordi, 1 foggia, la mensola, 2 Mestieri | Un playtest: si trovano senza spiegazioni e si capisce a cosa servono |
| 5. Terre successive | Monete, leprecauno, artigiani, slot dei Passage, mantello, raccolte intere | `check_weapons.py` resta pulito |

Monete, artigiani e leprecauno restano fuori dal vertical slice, come dice il §9 delle meccaniche.

### Con chi si incastra

- **Idee approvate nel gioco:** equipaggiamenti salvabili (I-60) e pezzi da luoghi precisi (I-73) poggiano sulla fase 1. Le classi delle scorte vanno scritte da una sola sessione.
- **Creature di contorno** (PR 325): propone materiali nuovi (pelli, penne, carne) che vanno aggiunti al catalogo con almeno una ricetta ciascuno.
- **Level design:** interni, cantine e punti di raccolta. **Trama:** testi di racconti, ricordi e maestri.

## 7. Cosa non propongo

Livelli, esperienza, alberi a punti, peso, usura delle armi, estrazioni casuali di bottino, parti staccate dalle creature del libro, seconda valuta, segnalini dei collezionabili.

## 8. Rischi

| Rischio | Contromisura |
| --- | --- |
| Raccogliere materiali diventa un lavoro | Ricette piccole, pochi materiali per terra, dispensa automatica |
| Troppi contenuti per uno sviluppatore | Prima solo l'assaggio della fase 4; il numero per terra si taglia da lì |
| Collezionabili che distraggono dalla caccia | Due famiglie su quattro scrivono sul Bestiario; nessun premio di potenza |
| Somiglianza con altri giochi | La mensola e i margini sostituiscono il catalogo a percentuale |

## 9. Cosa decidi tu

1. **Inventario:** borsa senza peso (consigliata) o zaino con limiti.
2. **Abilità:** Mestieri (consigliati), solo Passage, o esperienza e albero.
3. **Collezionabili:** quattro famiglie, circa 28 per terra (consigliato), pochi e rari (circa 10), o molti (50 e più).
