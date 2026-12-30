# Blocco 4: prompt e modelli pronti (letto il 30/12/2026)

Fonti: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices · https://code.claude.com/docs/en/best-practices · https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-6 · https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6

## Regole documentate
1. Essere specifici: file, sintomo, com'è fatto il risultato finito. Se un collega senza contesto non capirebbe, non capisce neanche Claude.
2. Dire il perché di una richiesta, non solo l'ordine.
3. Dire cosa fare, più che cosa evitare.
4. Dare un controllo da eseguire (test, script, immagine accanto al riferimento) e chiedere la prova.
5. Dire se si vuole una modifica o solo un parere.
6. Se si vuole il massimo, dirlo ("sii ambizioso"); "pensa bene" conta poco, lo sforzo si regola con /effort.
7. Per idee ancora confuse: "intervistami finché puoi scrivere la specifica".
8. Allegare file, immagine o errore invece di descriverlo.
9. Sforzo: Sonnet 5.6 e Opus 5.6 partono da "medium"; "low" per cose semplici, "high" per bug difficili, "max" quasi mai.

## Modelli pronti (nostri, costruiti sulle regole sopra)

### Codice
    Obiettivo: [cosa deve succedere in gioco] perché [motivo].
    Dove: [file o scena]. Oggi succede: [sintomo, passi per vederlo].
    Finito quando: [test o comportamento osservabile] a [misura, es. 60 fps QHD].
    Limiti: tocca solo [area]; la modifica più piccola che risolve del tutto.
    Verifica: esegui [comando], allega uscita e uno screenshot.
    Rispondi con: risultato, cosa non hai provato, PR.

### Blender
    Oggetto: [nome], serve in [luogo] per [funzione]. Chi lo usa e come ci arriva: [...].
    Riferimento: [percorso del concept], da seguire per forme, materiali, proporzioni (Wren = [altezza]).
    Specifiche: pezzi riutilizzabili, texture 4K compresse, limite triangoli [n].
    Finito quando: tavola con 4 viste accanto al concept, controllo di mesh superato, memoria video prima e dopo.
    Prima fai il grigio e fermati per il mio sì.

### Animazioni
    Movimento: [chi fa cosa], in [situazione di gioco], durata indicativa [s].
    Video vero di riferimento: [link o file]. Ricava pose, angoli e tempi da lì.
    Prima consegna: tavola delle pose chiave, fotogramma vero accanto a ogni posa. Fermati per il mio sì.
    Finito quando: video in gioco da due angoli, piedi che non scivolano, nessuno scatto al ritorno all'attesa.

### Ricerche
    Domanda: [una sola]. Mi serve per decidere [cosa].
    Fonti: prima ufficiali; comunità solo con misure, segnate. Data e link per ogni punto.
    Separa documentato, misurato, dedotto.
    Limite: [n ricerche o blocchi], salva dopo ogni blocco in [cartella].
    Rispondi con: 10 righe di conclusioni, il resto nel file.
