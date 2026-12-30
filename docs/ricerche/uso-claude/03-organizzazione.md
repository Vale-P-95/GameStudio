# Blocco 3: organizzazione nei progetti (letto il 30/12/2026)

[D] documentato da Anthropic. [I] dedotto da noi.

## Istruzioni
- [D] CLAUDE.md sotto le 200 righe, solo ciò che Claude non può ricavare leggendo il repo (comandi di verifica, trappole, decisioni, errori già corretti due volte). Ciò che vale per una sola parte va in `.claude/rules/` con `paths:`; le procedure vanno in skill. https://code.claude.com/docs/en/best-practices
- [D] Una regola che non ammette eccezioni va in un hook o in un divieto, non in una frase più forte. Stessa fonte.
- [D] `/doctor` propone tagli; `/doctor prompt-audit` trova istruzioni vecchie, file inesistenti e contraddizioni. Stessa fonte.
- [D] Nei progetti claude.ai: istruzioni brevi, togliere i file non più usati. https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work
- [D] Tenere in contesto i percorsi dei file e leggerli quando servono; caricare all'inizio solo poco e stabile. https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents

## Sessioni
- [D] Un compito per sessione; /clear fra compiti diversi. Dopo due correzioni fallite, ricominciare con un prompt migliore. https://code.claude.com/docs/en/best-practices
- [D] Passaggio di consegne fra sessioni: file di avanzamento breve, git, una funzione alla volta, verifica iniziale. https://www.anthropic.com/research/effective-harnesses-for-long-running-agents
- [D] Ripartire da zero leggendo lo stato dai file può funzionare meglio della compattazione. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- [D] Per lavori grandi: scrivere prima la specifica (anche facendosi intervistare), poi costruire in una sessione nuova. https://code.claude.com/docs/en/best-practices
- [D] Lavori senza sorveglianza: fine definita, verifica eseguibile, cosa si può toccare, cosa li ferma, chi approva. Stessa fonte.

## Aiutanti e sessioni in parallelo
- [D] Gli aiutanti rendono per lavori indipendenti, uscite lunghe, revisione a mente fresca. Consumano sulla stessa riserva; chiedere risposte brevi, Haiku per lavori semplici. Stessa fonte.
- [D] Un riassunto di ritorno tipico: 1.000-2.000 token. https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- [I] Più sessioni in parallelo non fanno risparmiare: ognuna paga il proprio avvio.

## Per noi (da approvare nel blocco 6)
- [I] Sessioni corte, note di ripresa e controllo sul risultato: li facciamo già.
- [I] Da cambiare: STATO_PROGETTO.md ridotto a una pagina di stato corrente; DECISIONS.md letto per sezione; regole di Blender, animazioni e Higgsfield spostate in skill o rules, caricate solo quando servono.
