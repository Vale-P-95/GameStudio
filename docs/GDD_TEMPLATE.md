# GDD — [Titolo del gioco]

> Copia questo file in `docs/GDD.md` (o `docs/<nome-gioco>/GDD.md`) e compilalo. Documento vivo: aggiornalo quando cambiano le decisioni. Tienilo breve: se una sezione non serve, scrivi "N/A" e perché.

- **Versione:** 0.1
- **Ultimo aggiornamento:** AAAA-MM-GG
- **Engine:** (vedi [ADR 0001](decisions/0001-engine.md))
- **Piattaforme:** Windows (Steam) / Linux / Steam Deck / macOS
- **Stato:** Concept / Prototipo / Pre-produzione / Produzione / Beta

---

## 1. Pitch in una frase
> "[Titolo] è un [genere] in cui [giocatore fa X] per [obiettivo], con [twist unico]."

**Elevator pitch (3 righe):**

**Hook (perché qualcuno dovrebbe cliccare sulla pagina Steam):**

## 2. Pilastri di design
3 principi che guidano ogni decisione. Se una feature non serve almeno un pilastro, si taglia.
1.
2.
3.

## 3. Target
- **Giocatore tipo:** (età, giochi che ama, quanto tempo gioca a sessione)
- **Tag Steam principali (5–10):**
- **Durata di gioco prevista:** (ore per finire / rigiocabilità)
- **Rating contenuti previsto:**

## 4. Riferimenti
| Gioco | Cosa prendiamo | Cosa evitiamo | Prezzo | N. recensioni Steam |
|---|---|---|---|---|
| | | | | |

Riferimenti visivi/audio: link a moodboard (`art/moodboard/` o simile).

## 5. Core loop
Descrivi il ciclo base in 3–5 passi (secondi), il loop di sessione (minuti) e il meta-loop (ore).
```
[Azione] → [Ricompensa] → [Potenziamento] → [Sfida più difficile] → ...
```
- **Loop da 30 secondi:**
- **Loop di sessione:**
- **Meta-loop:**

## 6. Meccaniche
| Meccanica | Descrizione | Pilastro servito | Priorità (Must/Should/Could) |
|---|---|---|---|
| | | | |

Regole, stati di vittoria/sconfitta, risorse, sistemi (combattimento, crafting, economia…).

## 7. Progressione
- **Curva di difficoltà:**
- **Sblocchi / upgrade:**
- **Economia (valute, costi, fonti):**
- **Salvataggi:** (automatici / manuali / checkpoint; Steam Cloud sì/no)

## 8. Controlli
| Azione | Tastiera/mouse | Controller | Note |
|---|---|---|---|
| | | | |

Requisiti: rebinding, supporto controller completo (Steam Deck), accessibilità.

## 9. Livelli / contenuti
- **Struttura:** (livelli lineari / hub / procedurale / mondo aperto)
- **Lista livelli o biomi:**

| # | Nome | Meccanica introdotta | Durata | Stato |
|---|---|---|---|---|
| | | | | |

## 10. Narrativa
- **Premessa (3 righe):**
- **Personaggi principali:**
- **Come viene raccontata:** (dialoghi, ambiente, testi, nessuna narrativa)
- **Volume di testo stimato (parole):** (impatta il costo della localizzazione)

## 11. Art direction
- **Stile:** (pixel art 16/32 px, low-poly, disegnato a mano…)
- **Risoluzione base / camera:**
- **Palette:**
- **Riferimenti:**
- **Pipeline:** quali asset sono fatti a mano, quali con AI + ritocco, quali acquistati. Registrare la provenienza di ogni asset (serve per la divulgazione AI su Steam e per le licenze).
- **Art bible:** link al documento.

## 12. Audio
- **Musica:** (stile, numero tracce, loop, adattiva sì/no)
- **SFX:** (lista categorie)
- **Voce:** (nessuna / gibberish / doppiaggio; AI sì/no e licenza)
- **Fonte:** composta / AI / libreria (indicare licenza)

## 13. UI / UX
- **Schermate:** menu principale, opzioni, pausa, HUD, inventario, game over, crediti
- **Onboarding/tutorial:**
- **Opzioni obbligatorie:** volume separato musica/SFX, risoluzione/fullscreen, rebinding, lingua
- **Accessibilità:** dimensione testo, sottotitoli, daltonismo, screen shake on/off

## 14. Monetizzazione e prezzo
- **Modello:** premium (prezzo unico) / free demo + gioco a pagamento
- **Prezzo previsto e sconto lancio:** (confrontare con i riferimenti della sezione 4)
- **DLC / soundtrack:** sì/no

## 15. Scope e rischi
- **Scope:** ore di gioco, numero contenuti, tempo di sviluppo stimato.
- **Lista tagli possibili (in ordine):**

| Rischio | Probabilità | Impatto | Mitigazione |
|---|---|---|---|
| Scope troppo grande | | | |
| Stile AI incoerente | | | |
| Licenze asset AI poco chiare | | | |
| Burnout solo dev | | | |

## 16. Piano Steam
- **Data apertura pagina Coming Soon:**
- **Capsule art e trailer:** responsabile/scadenza
- **Demo:** contenuto, durata, data
- **Next Fest scelta:** (ogni gioco può partecipare a una sola edizione)
- **Data lancio target:**
- **Obiettivo wishlist al lancio:**
- **Divulgazione AI (questionario contenuti):** elenco contenuti Pre-Generated / Live-Generated
- **Lingue:**
- **Feature Steam:** achievement, cloud save, Steam Deck verified, controller

Vedi [ROADMAP.md](ROADMAP.md) → Steamworks checklist.
