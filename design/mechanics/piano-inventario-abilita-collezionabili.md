# Piano: inventario, abilità e collezionabili

22 dicembre 2026 · **Approvato** da Valerio con l'albero senza livelli (D-057).

Skill usate: `rpg`, `godot-inventory-system`, `map-systems` (metodo di scomposizione e dipendenze).

## In breve

| Area | Cosa propongo |
| --- | --- |
| Inventario | Una borsa senza peso né caselle. Si porta poco in caccia, il resto aspetta al rifugio |
| Abilità di Wren | Un **albero a quattro rami** con abilità attive e passive; i punti vengono da pagine, boss, incarichi e raccolte |
| Collezionabili | Sette famiglie, fino a 57 per terra, con premi per ogni raccolta |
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

## 3. Abilità di Wren: l'albero

Quattro rami, come nei giochi di ruolo più noti. The Witcher 3 ha quattro categorie, punti per livello e per luogo di potere, e abilità da equipaggiare in dodici spazi ([guida](https://www.gamepressure.com/thewitcher3/skill-points/zc788e)); Horizon Forbidden West ha sei rami ([guida](https://www.looper.com/772613/horizon-forbidden-wests-skill-tree-explained/)). Ne prendiamo il principio, non nomi né schermate.

**Regole**

- **Punti senza livelli.** Arrivano da ciò che si fa nel mondo (tabella sotto). Ricombattere non ne dà.
- **Tre gradini per ramo.** Gradino 1: 5 nodi da 1 punto. Gradino 2: 4 nodi da 2 punti, dopo 4 punti nel ramo. Gradino 3: 3 nodi da 3 punti, dopo 10 punti nel ramo. In tutto 48 nodi e 88 punti.
- **Passive e attive.** Le passive valgono sempre. Le attive (**A**) costano Flusso e se ne portano due, cambiabili alla sosta.
- **Ripensarci è gratis** alla sosta.
- **I bonus numerici restano piccoli** e dentro i tetti delle armi.

| Ramo | Gradino 1 (1 punto) | Gradino 2 (2 punti) | Gradino 3 (3 punti) |
| --- | --- | --- | --- |
| **Caccia** | Passo di canneto · Leggere le tracce · Schizzo a memoria · Occhio ai punti deboli · Sottovento | Imitare il verso (**A**) · Segno sulla preda (**A**) · Colpo di sorpresa · Seconda lettura (un appunto in più per osservazione) | Senso del territorio (la tana da lontano) · Colpo della pagina (**A**, sul punto scritto) · Quiete (la creatura si allarma più tardi) |
| **Combattimento** | Parata ampia · Schivata economica · Combo lunga · Braccio saldo (postura) · Mira ferma (fionda) | Affondo caricato (**A**) · Contrattacco · Spazzata (**A**) · Fiato lungo (stamina) | Colpo che atterra (**A**) · Danza d'inchiostro (**A**, schivate a catena) · Ultimo respiro (una volta per sosta si resta in piedi) |
| **Alchimia e mestiere** | Mani svelte (bende) · Cucire le borse · Occhio da erbolaio · Esche forti · Fumo denso | Rimedi migliori · Munizioni speciali · Terzo innesto · Laccio robusto | Olio per la lama (**A**) · Grande esca (**A**) · Maestro di banco (grado 4 dei pezzi) |
| **Esplorazione** | Presa da carpentiere · Nuoto saldo · Passo leggero nel fango · Borsa dell'occhio (raccolta doppia) · Buon orecchio (collezionabili vicini) | Scivolata lunga · Voce affabile (sconti e dialoghi) · Caduta morbida · Fiuto del cartografo | Camminare sotto la pioggia (Inkweight ridotto) · Rampino (**A**) · Vie nascoste |

I Mestieri della prima proposta sono confluiti qui: alcuni nodi chiedono anche di aver conosciuto il maestro giusto. Passage e mosse di famiglia restano fuori dall'albero.

**Da dove vengono i punti** (stima sul gioco intero)

| Fonte | Punti |
| --- | --- |
| Pagina catalogata (circa 30) | 30 |
| Pagina completa (circa 20) | +20 |
| Warden (7, 2 punti extra) | 14 |
| Incarichi principali (2 per terra) | 14 |
| Raccolte di racconti e schizzi complete | 14 |
| **Totale** | **92** |

Chi fa quasi tutto riempie l'albero; chi tira dritto ne apre circa due terzi e deve scegliere. A Stillmere circa 10 punti.

**Alternativa: esperienza e livelli.** Ogni scontro dà esperienza e ogni livello un punto. È la più familiare, ma riapre D-022, chiede di bilanciare le creature sui livelli e spinge a ripetere i combattimenti.

**Rispetto a D-022:** niente livelli resta valido; l'albero è un quinto modo di crescere (D-057).

## 4. Collezionabili

**Regola: ogni raccolta dà qualcosa che si vede o si usa.** Nessun segnalino automatico sulla mappa.

| Famiglia | Per terra | Dove | Premio |
| --- | --- | --- | --- |
| **Racconti** | 10 | persone, lapidi, registri | righe del Bestiario; raccolta completa: 1 punto e una caccia leggendaria |
| **Schizzi dal vero** | 10 | animali, piccolo popolo, panorami | tavola illustrata della terra; raccolta completa: 1 punto |
| **Ricordi** | 14 | cantine, piani alti, nidi, relitti | mensola della locanda: a 5, 10 e 14 torna una persona, apre una merce e un vestito unico |
| **Fogge** | 8 | bauli, incarichi, leprecauno | vestiti e ornamenti; completo della terra |
| **Ricette** | 6 | erboriste, cuochi, quaderni | nuovi rimedi, esche, piatti e tinte |
| **Pagine strappate** | 6 | luoghi difficili, dietro un Passage | un capitolo nascosto di storia e un'arma con nome |
| **Mappe del tesoro** | 3 | indizi disegnati, senza segnalino | un pezzo d'arma unico |

- **Il quaderno ha una pagina per terra** con i posti vuoti, ognuno con un indizio di una riga.
- **Niente perso per sempre:** se un luogo cambia, l'oggetto passa alla locanda o al leprecauno.
- **Il leprecauno** vende alcune fogge e gli indizi, con le stesse monete (D-021).

Sono 57 cose per terra, circa 400 nel gioco intero: è un tetto ambizioso per uno sviluppatore. Si provano a Stillmere con circa 25 e il numero finale si fissa dopo il playtest.

## 5. Sistemi e dipendenze

| # | Sistema | Dipende da | Livello |
| --- | --- | --- | --- |
| A | Scorte e salvataggio (`Stores`, `PartInstance`, `MaterialData`, `ConsumableData`) | salvataggio esistente | Fondamenta |
| B | Raccolta nel mondo e ricarica alla sosta | A | Base |
| C | Crafting al banco | A, banco esistente | Base |
| D | Collezionabili (`CollectibleData`, stato raccolto) | A, Bestiario, interni | Contenuto |
| E | Albero delle abilità (`SkillNode`, punti spesi) | salvataggio, Bestiario | Contenuto |
| F | Commercio e ricompense di pagina | A, monete | Contenuto |
| G | Schede Kit e Banco del quaderno, mensola | A-F | Interfaccia |

## 6. Piano di lavoro

| Fase | Cosa si fa | Finita quando |
| --- | --- | --- |
| 1. Fondamenta | A, con i dati presi da `armi-oggetti.json` | I test del §10 delle armi passano; salva e carica non perde nulla |
| 2. Raccolta e kit | B e C a Stillmere | Raccolgo erbe, faccio un rimedio, lo uso, la sosta rispetta i limiti |
| 3. Quaderno | Schede Kit e Banco | Si usa tutto con solo il pad, con screenshot salvati |
| 4. Assaggio a Stillmere | circa 25 collezionabili, la mensola, il primo gradino dell'albero | Un playtest: si trovano senza spiegazioni e si capisce a cosa servono |
| 5. Terre successive | Monete, leprecauno, artigiani, slot dei Passage, mantello, raccolte intere | `check_weapons.py` resta pulito |

Monete, artigiani e leprecauno restano fuori dal vertical slice, come dice il §9 delle meccaniche.

### Con chi si incastra

- **Idee approvate nel gioco:** equipaggiamenti salvabili (I-60) e pezzi da luoghi precisi (I-73) poggiano sulla fase 1. Le classi delle scorte vanno scritte da una sola sessione.
- **Creature di contorno** (PR 325): propone materiali nuovi (pelli, penne, carne) che vanno aggiunti al catalogo con almeno una ricetta ciascuno.
- **Level design:** interni, cantine e punti di raccolta. **Trama:** testi di racconti, ricordi e maestri.

### Oggetti interattivi negli interni (richiesta di Valerio, 22/12/2026)

Un solo sistema per tutto ciò che si tocca: l'oggetto puntato si evidenzia con il suo nome e si può **raccogliere** (finisce nelle scorte), **prendere in mano, spostare e posare** con la fisica, o **esaminare da vicino**. Le posizioni cambiate e le cose raccolte si salvano. Si prova prima nella locanda; il thread "Arredare gli interni degli edifici" prepara gli oggetti (nodo `Props` sotto ogni `InteriorRoom`), questo thread scrive il componente.

## 7. Cosa non propongo

Livelli, esperienza, peso, usura delle armi, estrazioni casuali di bottino, parti staccate dalle creature del libro, seconda valuta, segnalini dei collezionabili.

## 8. Rischi

| Rischio | Contromisura |
| --- | --- |
| Raccogliere materiali diventa un lavoro | Ricette piccole, pochi materiali per terra, dispensa automatica |
| Troppi contenuti per uno sviluppatore | Prima solo l'assaggio della fase 4; il numero per terra si taglia da lì |
| Collezionabili che distraggono dalla caccia | I premi sono soprattutto storia, aspetto e varietà; pochi punti abilità |
| Somiglianza con altri giochi | La mensola e i margini sostituiscono il catalogo a percentuale |
