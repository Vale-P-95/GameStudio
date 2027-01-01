# Stato del progetto in pagine brevi

Ogni pagina dice **a che punto è** un argomento e qual è il prossimo passo. Si legge solo quella che serve. In caso di differenze vincono decisioni e regole ([COORDINATION](../COORDINATION.md) §3).

> **Ramo del gioco.** Il gioco attuale è in `claude/project-thread-so3ybj`; `main` contiene ancora quello precedente. Le pagine qui sotto descrivono il ramo del gioco.

## Pagine attive

| Pagina | Contenuto |
| --- | --- |
| [narrows.md](narrows.md) | Il porto: zone, che cosa è finito, che cosa è grigio |
| [wren.md](wren.md) | Modello, mosse, difetti aperti |
| [grafica-prestazioni.md](grafica-prestazioni.md) | Fluidità misurata, interventi, prossimi passi |
| [interfaccia-audio-gioco.md](interfaccia-audio-gioco.md) | Menu, mappa, suoni, sosta |
| [combattimento.md](combattimento.md) | Che cosa esiste con la spada, che cosa manca |
| [spazio-github.md](spazio-github.md) | File pesanti e copie di sicurezza |

Come è fatta una cosa (acqua, luce, pioggia, animazioni) sta nelle [schede delle tecniche](../TECNICHE.md).

Per l'organizzazione del repository e i suoi limiti: [REPOSITORY.md](../REPOSITORY.md).

## Pagine archiviate

Fase iniziale superata (D-099): si conservano, non fanno testo, non si aggiornano. [stillmere](stillmere.md), [cedar-deep](cedar-deep.md), [hollow-plains](hollow-plains.md), [eight-vales](eight-vales.md), [floe](floe.md), [scrivenhold](scrivenhold.md), [creature](creature.md), [narrativa-concept](narrativa-concept.md), [priorita-valerio](priorita-valerio.md).

## Come si scrive una pagina

1. **In testa** data, ramo e versione a cui si riferisce.
2. **Tabella dello stato:** ogni voce è *finita*, *in gioco, da vedere*, *grigia* o *manca*. "Approvata" si usa solo per ciò che Valerio ha visto.
3. **Problemi aperti e prossimo passo**, in ordine.
4. **Link** a decisioni, tecniche e prove, senza ripeterne il contenuto.
5. **Si corregge la riga che c'è**, non se ne aggiunge una sopra. La storia resta in Git. Se la pagina supera due schermate, il dettaglio va in una scheda.

Chi finisce un lavoro aggiorna la sua pagina nella stessa pull request.

**File che esistono solo nella cartella condivisa del progetto** e non vanno cancellati: `sorgenti-creature/`, `lfs-cache/`, `notes/`, `ambienti/`, `lavoro/`, `materiali-sorgenti/`, `wren/`, `porto-narrows/`.
