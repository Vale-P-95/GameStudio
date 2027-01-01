# Spazio GitHub e copie di sicurezza

Aggiornata al 30/12/2026; numeri letti il 25/12/2026, **da rileggere al prossimo controllo, 15/01/2027**. Regole di caricamento: [REGOLE](../REGOLE.md) §4.11.

## 1. Situazione

| Voce | Valore al 25/12 |
| --- | --- |
| File pesanti archiviati in tutto (Git LFS) | 30,7 GiB |
| Di cui file attuali di `main` | 16,4 GiB |
| Media di dicembre su cui GitHub fa il conto | 2,8 GiB su 10 gratuiti |
| Traffico dei controlli automatici conteggiato | 0 |

GitHub conta tutte le versioni mai caricate: **lo spazio occupato non scende mai**, nemmeno cancellando un file o un ramo. Al limite di spesa blocca i file pesanti fino al mese dopo. Con 1 GiB al giorno di nuovi caricamenti può succedere già a febbraio.

**Lettura del 01/01/2027, ore 15:37 (pagina Billing di Valerio):** traffico 0 GB su 10, spazio 0,8 GB su 10, niente da pagare. Il traffico può essere contato in ritardo: il giorno stesso sono stati scaricati 12,7 GB (E-316).

**Misura del 01/01/2027** (puntatori di tutti i rami e di tutte le PR, senza scaricare i file): **44,8 GB (41,7 GiB)** archiviati, 25.279 file. Le versioni attuali di `main` e del ramo di gioco insieme pesano 20,6 GB. Lo 0,8 della pagina è la media di gennaio dopo circa 15 ore, e torna con 41,7 GiB.

**Quando si superano i 10 GiB** ([documentazione](https://docs.github.com/en/billing/concepts/product-billing/git-lfs)): lo spazio è la somma ora per ora divisa per le ore del mese. Senza metodo di pagamento, o con budget a 0 $, LFS si blocca (si scaricano solo puntatori, non si carica): senza nuovi caricamenti, intorno all'8/01. Con metodo di pagamento si paga l'eccedenza fino al budget (circa 0,07 $ per GiB al mese). Cancellare file o rami non libera spazio: serve ricreare il repository o chiedere al supporto GitHub. Limiti e regole: [REGOLE](../REGOLE.md) §1.

## 2. Decisioni valide

- Il progetto resta pubblico.
- Lo spazio non limita la qualità: se serve, Valerio alza il limite.
- La pulizia (ripartire da un repository con la sola versione attuale) è rimandata senza data.
- I sorgenti dei materiali usciranno da GitHub insieme alla pulizia: da soli non liberano nulla.

**Da decidere entro fine gennaio:** pulizia oppure limite più alto.

## 3. Controllo periodico

1. Aprire [Fatturazione](https://github.com/settings/billing), «Metered usage», scheda «Git LFS». Serve l'account di Valerio.
2. Leggere due righe: spazio e «Git LFS bandwidth».
3. Confrontare con la tabella e aggiornarla con la data.
4. **Avvisare il coordinatore se** i caricamenti superano 1 GiB al giorno, la stima di fine mese si avvicina al limite, o il traffico non è più zero.

Ogni giro completo dei test scarica circa 11 GB. Finché il traffico è zero non si cambia nulla. Se comincia a contare, la soluzione pronta è ampliare la memoria temporanea di Actions a circa 20 GB e rimettere in `godot-ci.yml` la copia dei file LFS, salvata solo da `main`: i controlli restano identici.

## 4. Pulizia, quando si farà

1. Sessioni ferme, pull request unite o chiuse.
2. Copia delle novità su OneDrive, controllata file per file.
3. Modelli compressi con `tools/pipelines/glb_webp.py` e prova del gioco.
4. Sorgenti dei materiali fuori da GitHub.
5. Nuovo repository creato da Valerio.
6. Cancellazione del vecchio: **non si annulla**, serve il suo sì scritto dopo i controlli.

## 5. Copie esistenti

| Dove | Che cosa | Aggiornata al |
| --- | --- | --- |
| OneDrive | Progetto con tutta la storia, testi delle pull request, sorgenti di creature e materiali; ripristino provato il 23/12 | 22/12 |
| Cartella condivisa, `materiali-sorgenti/` | Sorgenti dei materiali, 283 file controllati | commit `43e14dca` |
| Cartella condivisa, `lfs-cache/` | File pesanti già scaricati, da usare al posto di GitHub | continua |

**Rischio:** la copia completa è del 22/12 e **non contiene il gioco realistico**, nato il 27/12. Va rifatta prima di qualsiasi pulizia.
