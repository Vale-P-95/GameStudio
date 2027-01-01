---
paths:
  - "src/**"
  - "tests/**"
  - "tools/**"
---

# Regole comuni del codice

- Commenti di documentazione sulle API pubbliche; identificatori e commenti in inglese.
- I valori di gioco stanno in file di dati, non scritti nel codice.
- Il codice si deve poter provare: dipendenze passate dall'esterno, non singleton.
- Una modifica che si vede si avvia e si guarda: l'immagine resta in `production/qa/evidence/`.
- Non si disattiva né si salta una prova per avere i controlli verdi.
- Commit in formato Conventional Commits.
- Standard completi: `.claude/docs/coding-standards.md`.
