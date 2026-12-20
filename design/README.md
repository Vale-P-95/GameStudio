# design/

Documentazione di game design: tutto ciò che descrive *cosa* è il gioco, prima e durante lo sviluppo.

| Cartella | Contenuto |
|---|---|
| `art/` | Art direction, esplorazione dello stile |
| `bestiary/` | Bestiario del progetto: schede delle creature, piano, note interne sulle fonti |
| `concept/` | Pitch, one-pager, pillar del gioco, reference e moodboard testuali |
| `levels/` | Layout dei livelli, schizzi di mappe, flussi di progressione |
| `mechanics/` | Regole di gioco, sistemi, bilanciamento (tabelle, curve) |
| `narrative/` | Lore, personaggi, dialoghi, script narrativi |
| `registry/` | Registro dei fatti del mondo che compaiono in più documenti (`entities.yaml`) |
| `ui-ux/` | Wireframe, flussi dei menu, HUD, accessibilità |

**Convenzioni**
- Nomi file in minuscolo con trattini: `level-01-foresta.md`, `combat-system.md`.
- Testo in Markdown (`.md`); tabelle di bilanciamento in `.csv` (leggibili da git e dall'engine).
- Immagini di supporto leggere in `.png`; sorgenti pesanti (`.psd`, `.kra`) in `assets/art/concept/`.
- Diagrammi preferibilmente in Mermaid dentro i `.md`, così restano versionabili.
- Un documento = un argomento; collegare i documenti tra loro con link relativi.

Chi possiede ogni cartella e quale documento vince in caso di conflitto: [docs/COORDINATION.md](../docs/COORDINATION.md).
