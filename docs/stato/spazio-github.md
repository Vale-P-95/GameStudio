# Spazio GitHub e copie di sicurezza

Stato al 25/12/2026, ore 16 (Italia). Regole di caricamento: `docs/REGOLE.md`, regola 11.

## Decisioni di Valerio

- **25/12:** il progetto resta **pubblico**.
- **25/12:** la pulizia prevista per il 29/12 (ripartire da un progetto GitHub nuovo con la sola versione attuale) è **rimandata**, senza data. I lavori non si fermano e resta tutta la storia.
- **24/12:** budget Git LFS di 5 $ al mese, da usare il meno possibile.
- **24/12:** sì a togliere da GitHub i sorgenti dei materiali. Si farà insieme alla pulizia: da solo non libera spazio. Fino ad allora restano anche su `main`.
- **25/12:** lo spazio non deve limitare qualità del gioco e resa grafica; se serve Valerio alza il budget.

**Soglia di avviso:** 1 GiB al giorno per tutte le sessioni insieme. Non è un blocco: un lavoro finito si carica subito a piena qualità.

## Controllo del 01/01/2027

**Lettura del 01/01/2027, ore 15:37 (pagina Billing di Valerio):** traffico 0 GB su 10, spazio 0,8 GB su 10, niente da pagare. Il traffico può essere contato in ritardo: il giorno stesso sono stati scaricati 12,7 GB (E-316).

**Misura del 01/01/2027** (puntatori di tutti i rami e di tutte le PR, senza scaricare i file): **44,8 GB (41,7 GiB)** archiviati, 25.279 file. Le versioni attuali di `main` e del ramo di gioco insieme pesano 20,6 GB. Lo 0,8 della pagina è la media di gennaio dopo circa 15 ore, e torna con 41,7 GiB.

**Quando si superano i 10 GiB** ([documentazione](https://docs.github.com/en/billing/concepts/product-billing/git-lfs)): lo spazio è la somma ora per ora divisa per le ore del mese. Senza metodo di pagamento, o con budget a 0 $, LFS si blocca (si scaricano solo puntatori, non si carica): senza nuovi caricamenti, intorno all'8/01. Con metodo di pagamento si paga l'eccedenza fino al budget (circa 0,07 $ per GiB al mese). Cancellare file o rami non libera spazio: serve ricreare il repository o chiedere al supporto GitHub. Limiti e regole: [REGOLE](../REGOLE.md) §1, punto 11.

Il budget deciso il 24/12 è di 5 $: le stime sotto sono del 25/12.

## Numeri

GitHub conta tutte le versioni mai caricate e ne fa la media sul mese: 10 GiB gratuiti, poi circa 0,07 $ per GiB al mese (cifra da due fonti terze, non dalla pagina di GitHub).

| Voce | Valore |
| --- | --- |
| Archiviati in tutto | 30,7 GiB |
| Di cui file attuali di `main` | 16,4 GiB |
| Media di dicembre finora | 2,8 GiB su 10 |

Stime, senza pulizia:

| Nuovi caricamenti | Fine dicembre | Costo di gennaio |
| --- | --- | --- |
| Nessuno | 9,1 GiB su 10 | 1,45 $ |
| **1 GiB al giorno (soglia di avviso)** | 9,7 GiB su 10 | circa 3 $ |
| 2 GiB al giorno | 10,4 GiB (pochi centesimi) | circa 4,50 $ |

Il costo sale ogni mese, perché lo spazio occupato non scende mai. Arrivati al budget di 5 $ GitHub blocca i file pesanti fino al mese dopo: con 1 GiB al giorno può succedere già a febbraio, quindi entro fine gennaio va decisa la pulizia o un budget più alto.

Prossimo controllo: 15/01/2027. Si guarda anche la riga del traffico. Il coordinatore va avvisato se la stima di fine mese si avvicina a 5 $.

## Traffico dei controlli automatici

- Ogni giro che esegue i test scarica circa 11 GB di file LFS. La guida di GitHub dice che questi download contano (10 GiB gratuiti al mese, poi circa 0,0875 $ per GiB), ma **finora non vengono contati**: il 25/12 alle 15:42 la pagina segnava 0 GB di traffico e 0,19 $ lordi, cioè solo i 2,7 GB di spazio.
- Le stime qui sopra non comprendono il traffico. Se un giorno contasse, bastano 5-6 giri per finire i GiB gratuiti e i 5 $, e GitHub bloccherebbe i file pesanti.
- **Dove si guarda:** [Fatturazione](https://github.com/settings/billing), «Metered usage», scheda «Git LFS», riga «Git LFS bandwidth». Finché è 0 non si cambia nulla.
- **Se supera 0 (proposta pronta, non applicata):** Valerio alza il limite della cache di Actions a circa 20 GB (circa 0,70 $ al mese) e in `godot-ci.yml` si rimette la cache LFS divisa per cartelle, salvata solo da `main`. Si scaricano solo i file nuovi e i controlli restano identici. Senza alzare il limite non basta: i 10 GB valgono per il totale e la cache di import ne occupa già 5,5.

## Quando si farà la pulizia

1. Sessioni ferme, PR unite o chiuse.
2. Copia delle novità su OneDrive, controllata file per file (quella attuale è del 22/12).
3. Modelli compressi con `tools/pipelines/glb_webp.py` e prova del gioco.
4. Sorgenti dei materiali fuori da GitHub.
5. Progetto nuovo pubblico: lo crea Valerio.
6. Cancellazione del vecchio: **non si annulla**, serve un sì scritto di Valerio dopo i controlli.

## Copie esistenti

- **OneDrive**, `Desktop\progetto\GameStudio-backup`: progetto con tutta la storia fino al 22/12 (ripristino completo provato il 23/12), testi di PR e issue, sorgenti delle creature, sorgenti dei materiali. Istruzioni in `LEGGIMI.txt`.
- **Cartella del progetto**, `materiali-sorgenti/`: seconda copia dei sorgenti dei materiali, 283 file controllati, al commit `43e14dca`.
- **Cartella del progetto**, `lfs-cache/`: file pesanti già scaricati, da usare al posto di GitHub.
