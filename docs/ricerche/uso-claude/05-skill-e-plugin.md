# Blocco 5: skill, plugin e strumenti (letto il 30/12/2026)

Nulla è stato installato. [D] documentato da Anthropic, [C] misura o dato non di Anthropic.

## Consigliati (tutti già dentro Claude Code, costo proprio nullo)
| Strumento | A cosa serve |
|---|---|
| /usage | quota consumata per skill, sotto-agenti, plugin e connettori, con consigli [D] https://code.claude.com/docs/en/costs |
| /context | cosa è caricato e quanto pesa [D] stessa fonte |
| /doctor e /skill-doctor | peso dell'elenco delle skill, skill mai usate, tagli a CLAUDE.md [D] https://code.claude.com/docs/en/skills |
| skillOverrides | tiene una skill col solo nome, o la spegne, senza cancellarla [D] stessa fonte |
| Hook che filtra log e test | entra in conversazione solo ciò che serve [D] https://code.claude.com/docs/en/costs |
| Prezzo "Every turn" nel marketplace ufficiale | da guardare prima di installare un plugin [D] https://code.claude.com/docs/en/discover-plugins |

## Scartati o rimandati
| Strumento | Licenza | Perché |
|---|---|---|
| rtk (comprime l'uscita dei comandi) https://github.com/rtk-ai/rtk | non verificata | [C] JetBrains, 86 compiti: costo +7,6% a sforzo basso, +0,1% a sforzo alto, qualità uguale. https://blog.jetbrains.com/ai/2026/07/rtk-claude-code-token-savings/ |
| Caveman (risposte telegrafiche) | non verificata | [C] JetBrains: promesso 65%, misurato 8,5% sui token in uscita. https://blog.jetbrains.com/ai/2026/07/speak-to-ai-agents-like-cavemen-tosave-tokens/ |
| context-mode https://github.com/mksglu/context-mode | Elastic License 2.0 | [C] 6 hook e 11 strumenti in più; il 98% è dichiarato dall'autore, senza misura indipendente trovata; salva i dati di sessione in locale e offre un cruscotto ospitato |
| Serena https://github.com/oraios/serena | GPL-3.0 | [C] nessuna misura di risparmio; aggiunge un server; resa su GDScript non verificata |
| repowise https://github.com/repowise-dev/repowise | AGPL-3.0 | [C] risparmi misurati solo dal produttore |
| Context7 https://github.com/upstash/context7 | MIT, servizio privato | [C] solo documentazione di librerie; abbiamo già docs/engine-reference |
| ccusage https://github.com/ryoppippi/ccusage | MIT | [C] legge solo i dati del computer dove gira: non vede le sessioni in cloud. Al massimo sul PC |

Dati di confronto di terzi: https://repowise.dev/blog/comparisons/best-tools-reduce-claude-code-token-usage (scritto dall'autore di repowise).

## Nota su una skill che abbiamo
stay-within-limits si affida a `npx -y ccusage@latest`: non vede il limite del piano nelle sessioni in cloud e scarica ogni volta l'ultima versione. [dedotto] Da non usare come controllo dei consumi.
