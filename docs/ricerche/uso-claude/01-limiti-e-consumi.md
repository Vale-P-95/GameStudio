# Blocco 1: limiti e consumi (letto il 30/12/2026)

[D] = documentato da Anthropic. [I] = dedotto da noi.

## Piano e limiti
- [D] Ultra: limite settimanale pari a 10 volte Pro, unico per tutti i modelli, più un limite settimanale a parte per Fable. Nessun limite di 5 ore se l'account è verificato (in Impostazioni > Utilizzo non c'è la barra "sessione corrente"). Numeri assoluti non pubblicati. https://support.claude.com/en/articles/17728952-what-is-the-ultra-plan
- [D] Claude, Claude Code, desktop e mobile pescano dalla stessa riserva. https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan
- [D] Promozione festività: dal 21/12 alle 11:00 PT al 3/1/2027 alle 16:00 PT (in Italia fino al 4/1 alle 01:00) l'uso conta la metà, su Pro, Max e Ultra (account creati prima del 21/12), Claude Code compreso; esclusi API e crediti extra. https://support.claude.com/en/articles/19096155-holiday-2026-usage-promotion
- [I] Con il rinnovo di venerdì 1/1 alle 10:00 ci sono circa 2 giorni e mezzo a consumo dimezzato: conviene metterci i lavori grossi.

## Cosa pesa
- [D] Lunghezza e complessità della conversazione, funzioni usate, modello, livello di ragionamento; strumenti e connettori "consumano molti token". https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work
- [D] Il ragionamento si paga come testo in uscita; si riduce abbassando lo sforzo (/effort). https://code.claude.com/docs/en/costs
- [D] Listino API per milione di token (ingresso / riuso cache / uscita): Fable 5.2 8 / 0,20 / 40; Opus 5.6 4 / 0,20 / 20; Sonnet 5.6 2 / 0,10 / 10; Haiku 5.5 fino a 100k 0,10 / 0,01 / 0,50 (oltre 100k 0,50 / 0,05 / 2,50). https://platform.claude.com/docs/en/about-claude/pricing
- [I] Anthropic non pubblica il peso dei token sul limite dell'abbonamento. Usando il listino come indizio: Sonnet circa metà di Opus, Haiku circa 20 volte meno di Sonnet.
- [D] /usage in Claude Code mostra la quota per skill, sotto-agenti, plugin e connettori, con consigli (solo dati della macchina dove gira). https://code.claude.com/docs/en/costs
