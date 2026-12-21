---
name: analisi-giochi-riferimento
description: >
  Analizza un gioco già uscito come fonte di ispirazione (mai di copia) e produce una scheda gioco,
  idee registrate in docs/IDEAS.md e una valutazione del rischio di somiglianza. Usala quando una
  sessione vuole prendere spunto da un altro gioco, quando si propone "facciamo come in X", o prima
  di adottare una meccanica nota. Non per verificare fatti su miti o libri (`verifica-fonti`).
---

# Analisi di un gioco di riferimento

Scopo: capire **perché** una scelta funziona in un altro gioco e riscriverla con i nostri pilastri
(Know before you hunt; The page is the game; Every creature has its way; Small, dense, handmade).
Si prende il principio, non la forma.

## Procedura

1. **Leggi prima i nostri documenti**: `docs/IDEAS.md` (il gioco è già schedato?), `docs/DECISIONS.md`
   (vincoli: D-022 niente livelli, D-032 niente ciclo giorno-notte, D-046 una sola forma per creatura),
   i pilastri in `design/mechanics/meccaniche-di-gioco.md` §1.
2. **Raccogli i fatti da fonti verificabili** (pagina ufficiale, Wikipedia, recensioni, postmortem, GDC).
   Per prezzi, ore e percentuali usa `docs/market-notes.md` come formato e dichiara la fonte e il limite
   (Steam non è raggiungibile dal container: i dati da aggregatori vanno marcati "non verificati").
   Applica `verifica-fonti` a ogni affermazione che userai come prova.
3. **Compila la scheda** (template sotto). Una scheda per gioco, massimo mezza pagina.
4. **Estrai da 3 a 8 idee**, ciascuna come riga di `docs/IDEAS.md`
   (ID | Idea | Fonte | Come la adattiamo | Destinataria | Priorità | Stato).
   "Come la adattiamo" deve cambiare almeno due cose tra: ambientazione, verbo del giocatore, costo,
   struttura, tono. Se cambia una sola cosa, è una copia: scartala o ripensala.
5. **Controlla il rischio di somiglianza** (checklist sotto) e aggiungi la riga alla tabella dei rischi.
6. **Controlla i conflitti** con le decisioni prese: se un'idea contraddice una D-xxx, stato "proposta,
   in conflitto con D-xxx", non decidere tu.
7. **Recapito**: PR con le righe nuove, poi `message_thread` alle sessioni destinatarie con ID e una frase
   ciascuna. Niente decisioni: sono proposte.

## Template scheda gioco

```
### <Titolo> (<studio>, <anno>)
- Cosa fa il giocatore, in una frase:
- Cosa funziona (3 punti, con la ragione):
- Cosa evitare (2 punti, con la ragione):
- Cosa ne prendiamo (principio, non forma):
- Rischio di somiglianza: basso / medio / alto, perché:
- Fonti e limiti dei dati:
```

## Checklist anti-copia

- [ ] Il nome, il disegno, il verbo principale e la struttura non coincidono con quelli del gioco?
- [ ] Un giocatore del gioco originale riconoscerebbe l'idea solo dalla descrizione? Se sì, cambia.
- [ ] L'idea serve uno dei nostri pilastri, non solo "è bella in X"?
- [ ] Non costa più di quanto il progetto può permettersi (GTX 1660 Super, 1080p60, team piccolo)?
- [ ] È coerente con le decisioni D-xxx rilevanti?
- [ ] Le fonti dei fatti citati sono verificate o dichiarate non verificate?

## Uscite

Righe in `docs/IDEAS.md`, scheda gioco nella stessa sezione, riga nella tabella rischi. Nel riepilogo
finale elenca le skill usate (questa, `verifica-fonti`, più quella di disciplina: `pacing-and-the-player-journey`,
`game-bosses`, `design-action-combat`, `worldbuilding-and-lore`).
