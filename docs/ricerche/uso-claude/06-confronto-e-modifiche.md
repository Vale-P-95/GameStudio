# Blocco 6: confronto con il nostro metodo (30/12/2026)

[M] misurato nel repo, [I] stima nostra. Nessuna modifica è stata fatta: sono proposte.

## Cosa facciamo già bene
- Sessioni corte con nota di ripresa; aiutanti solo dove servono; niente controlli ripetuti; letture mirate; immagini in una tavola sola; Sonnet dove basta.

## Dove si spreca
- [M] Avvio: circa 20.000 caratteri automatici (CLAUDE.md e 3 file richiamati), più REGOLE 15.600, COORDINATION 21.300, DECISIONS 38.200, STATO_PROGETTO 47.800, SKILLS 15.200 se letti interi. [I] Circa 40-45 mila token.
- [M] 187 descrizioni di skill (circa 47.000 caratteri), 49 aiutanti; fra questi 10 di Unity e Unreal, che non usiamo.
- [M] ElevenLabs e Higgsfield collegati due volte.
- [I] Le istruzioni del progetto claude.ai ripetono in parte docs/REGOLE.md.

## Modifiche da approvare
| N | Modifica | Effetto [I] | Chi |
|---|---|---|---|
| 1 | STATO_PROGETTO.md ridotto a una pagina (circa 8.000 caratteri), il resto nello storico | circa 10 mila token in meno per sessione | Claude |
| 2 | DECISIONS e COORDINATION letti solo per la sezione che serve, con un indice in testa; correggere la frase in CLAUDE.md | fino a 15 mila | Claude |
| 3 | Togliere i 3 richiami @ da CLAUDE.md; le regole di codice in .claude/rules/ con paths: src/** | circa 3 mila | Claude |
| 4 | Istruzioni del progetto: tenere le regole valide per tutti; Blender, animazioni, audio e misure sul PC restano in docs/REGOLE.md, lette per quel lavoro | alcune migliaia per sessione | Valerio incolla il testo preparato da Claude |
| 5 | skillOverrides "off" per generi non usati (carte, torri, visual novel, puzzle, roguelike, sparatutto, platform, jam, sopravvivenza) e "name-only" per pubblicazione e lancio; via gli aiutanti Unity e Unreal | alcune migliaia | Claude |
| 6 | Staccare i due connettori doppi in claude.ai, Impostazioni > Connettori | pochi token, meno confusione | Valerio |
| 7 | Prova di Haiku 5.5 per ricerche nei file e filtro dei log, con confronto di qualità | listino 20 volte sotto Sonnet | Claude |

Dopo 1-3 l'avvio scenderebbe a circa 15 mila token [I]. Verifica: /context in una sessione nuova, prima e dopo.
