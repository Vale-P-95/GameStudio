# Blocco 2: sprechi (letto il 30/12/2026)

[D] = documentato da Anthropic. [M] = misurato da noi. [I] = dedotto da noi.
Fonti principali: costi https://code.claude.com/docs/en/costs · cache https://code.claude.com/docs/en/prompt-caching · cosa si carica https://code.claude.com/docs/en/features-overview · istruzioni https://code.claude.com/docs/en/memory · skill https://code.claude.com/docs/en/skills · immagini https://platform.claude.com/docs/en/build-with-claude/vision · consigli https://claude.com/ja/resources/articles/maximizing-the-value-of-your-claude-code-sessions

## Conversazioni lunghe e cache
- [D] A ogni richiesta si rimanda tutta la conversazione, anche per ogni uso di strumento. Il riuso dalla cache costa poco ma non zero.
- [D] Con l'abbonamento la cache della conversazione principale dura 1 ora (sotto-agenti: 5 minuti). Dopo una pausa più lunga, il primo messaggio rielabora tutto a prezzo pieno.
- [D] Cambiare modello azzera la cache. Cambiare sforzo no, su Opus 5.5+, Sonnet 5.5+, Fable 5.1+, Haiku 5.5 con abbonamento.
- [D] Messaggi fra sessioni e attività pianificate risvegliano la sessione e rimandano tutto il contesto.
- [D] /compact costa una richiesta grande; /clear (o una sessione nuova) non costa nulla. /rewind riusa la cache.

## File e istruzioni
- [D] CLAUDE.md sotto le 200 righe; i file richiamati con @ si caricano comunque tutti all'avvio e non fanno risparmiare. Ciò che serve solo a volte va in skill o in .claude/rules/ con `paths:`.
- [D] Filtrare log e uscite dei comandi (anche con un hook) prima che entrino in conversazione.
- [M] Nel repo GameStudio: CLAUDE.md più i 3 file richiamati = circa 20.000 caratteri automatici. Le regole chiedono poi REGOLE (15.600), COORDINATION (21.300), DECISIONS (38.200), STATO_PROGETTO (47.800); SKILLS.md è altri 15.200. In tutto circa 158.000 caratteri.
- [I] Sono circa 40-45 mila token per sessione solo per orientarsi, riletti dalla cache a ogni passo.

## Skill, sotto-agenti, connettori
- [D] Di ogni skill si caricano nome e descrizione; l'elenco ha un tetto dell'1% della finestra di contesto. Si riduce con `skillOverrides` ("name-only" o "off") o `disable-model-invocation: true`.
- [M] Nel repo: 187 descrizioni di skill (circa 47.000 caratteri) e 49 aiutanti (circa 6.400), oltre alle skill dei plugin. Da verificare nel blocco 5 quanto ne arriva davvero in contesto (/context, /doctor).
- [D] Degli strumenti dei connettori si caricano all'avvio solo i nomi e le istruzioni del server; il peso vero arriva quando si usano.
- [M] In questa sessione ElevenLabs e Higgsfield risultano collegati due volte ciascuno.
- [D] Ogni sotto-agente ha contesto proprio e consuma a sé; serve per isolare uscite lunghe, non per risparmiare in assoluto. Le squadre di agenti consumano circa 7 volte una sessione normale (in modalità piano).

## Immagini
- [D] Costo = blocchi di 28x28 pixel: 1000x1000 = 1.296 token; 1920x1080 = 2.691; fino a 4.784 per le più grandi (QHD 2560x1440 compreso). Restano in conversazione e si ripagano a ogni passo. https://platform.claude.com/docs/en/build-with-claude/vision
- [I] Una tavola ridotta a 960x540 costa circa 700 token, un quarto del Full HD.
