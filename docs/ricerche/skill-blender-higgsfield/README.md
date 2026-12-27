# Skill di Claude per Blender e Higgsfield

Ricerca del 25/12/2026, chiesta da Valerio. **Niente installato o provato.** Gli addon e le skill già valutati sono in
[skill, video e addon](../skill-video-e-addon/README.md) e [addon per Blender](../addon-blender/README.md): qui non si ripetono.

## Che cosa abbiamo

- Molte skill per Blender in `.claude/skills/` (`blender-*`, `keyframe-coach`), mappate in [SKILLS.md](../../SKILLS.md). Blender lo guidiamo con script senza finestra.
- **Nessuna skill nostra per Higgsfield**: le regole stanno in [guida-prompt-higgsfield.md](../../../design/art/guida-prompt-higgsfield.md) e in CLAUDE.md, e ogni sessione deve ricordarsele.

## Che cosa c'è fuori

| Cosa | Che cosa fa | Per noi |
|---|---|---|
| Connettore ufficiale Blender di Claude (Blender Lab) | Claude comanda la scena aperta con Python; chiede Claude Desktop sulla stessa macchina | Non serve ora. La pagina di Blender avverte che esegue il codice senza protezioni contro cancellazioni o invio di dati |
| [Skill ufficiali di Higgsfield](https://higgsfield.ai/skills) | generazione (anche 3D), "Soul" per volti coerenti, foto prodotto, giochi nel browser e altro | Usano il programma a riga di comando di Higgsfield, da installare e collegare; noi usiamo il connettore. Licenza non indicata nella pagina. Il "Soul" per volti potrebbe interessare per i personaggi, ma non è verificato sul nostro stile |
| Video: maglia generata da 1,8 milioni di triangoli resa usabile (Building Aeon) | La sola decimazione rovina le texture. Claude ha copiato il modello, rifatto le UV, cotto dall'alto al basso e controllato con schermate in più giri (circa 28 minuti, 39 mila triangoli), poi ha scritto uno script per le altre otto case | Il metodo (cuocere, guardare, ripetere, poi scriverlo come script) si applica a noi. Le sue texture da 8K per noi sono troppo: BC7 e 4K |
| Video: artista 3D prova Claude Opus 5.6 in Blender | Risultati d'effetto da un'immagine, ma forme spesso solo somiglianti, riflessi e topologia deboli | Conferma la nostra regola: forme organiche da base image-to-3D, non da zero |

## Come si fa una skill che funziona (guida di Anthropic)

- La descrizione dice **che cosa fa e quando usarla**, in terza persona: è ciò che la fa scegliere.
- File principale sotto le 500 righe, dettagli in file a un solo livello; le operazioni fragili in **script** pronti, non riscritti ogni volta.
- Controllo, correzione, nuovo controllo; per i modelli, guardare le immagini.
- **Prima le prove, poi il testo:** tre casi di prova, confronto con e senza skill.

## Tre prove

| # | Prova | Dove | Guadagno atteso | Come si misura |
|---|---|---|---|---|
| 1 | **Skill nostra per i prompt Higgsfield**: scheda e concept da leggere, modello giusto, stima dei crediti, riserva di 60, registro in `AI_ASSET_LOG.md` | `.claude/skills/` | Meno regole dimenticate e meno crediti sprecati | Tre richieste di prova: quante regole rispettate con e senza |
| 2 | **Script unico per alleggerire una base generata** (copia, UV nuove, cottura, schermate di confronto) | una base già in casa, senza crediti | Lavoro ripetibile, confronto oggettivo | Triangoli, memoria, immagini affiancate con l'originale |
| 3 | **Tre casi di prova per `blender-image-to-3d` e `fedelta-riferimento`** | le due skill | Si capisce se una modifica le migliora o le peggiora | Punteggio sui tre casi |

## Fonti: che cosa ho letto davvero

- [Come si scrivono le skill](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) (Anthropic): per intero
- [Connettore Blender in Claude](https://academy.claude.com/tutorials/using-the-blender-connector-in-claude) e [annuncio del server MCP di Blender](https://www.blender.org/?p=96198): riassunto automatico
- [Skill di Higgsfield](https://higgsfield.ai/skills) e [scheda su DeepWiki](https://deepwiki.com/higgsfield-ai/skills): riassunto automatico; il codice non l'ho letto
- Video [Claude e le risorse per i giochi](https://www.youtube.com/watch?v=YwoPuZa8N_g) (Building Aeon: parte centrale della trascrizione e un fotogramma)
- Video [artista 3D con Claude in Blender](https://www.youtube.com/watch?v=cvrT57Z8f1Q) (inizio e fine della trascrizione, senza fotogrammi)
