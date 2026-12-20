# audio/

Sorgenti ed export audio del gioco.

| Cartella | Contenuto |
|---|---|
| `music/` | Brani e loop musicali |
| `sfx/` | Effetti sonori (UI, gameplay, impatti) |
| `voice/` | Doppiaggio e voci (per lingua: `voice/it/`, `voice/en/`) |
| `ambience/` | Ambienti e loop di sottofondo |

**Convenzioni di naming**: `categoria_descrizione_variante_NN.ext`, minuscolo
(es. `sfx_jump_soft_01.wav`, `mus_menu_loop.ogg`, `amb_forest_night.ogg`).

**Formati consigliati**
- Master/sorgenti: `.wav` 48 kHz / 24 bit (o `.flac`); progetti DAW in sottocartella `_project/`.
- In gioco: `.ogg` (Vorbis) per musica e ambience, `.wav` per SFX brevi.
- Evitare `.mp3` per i loop (gap all'inizio).

**Licenze**: per audio di terze parti o generato con AI, salvare accanto un `.txt` con fonte e licenza,
e registrare gli audio AI in `assets/ai-generated/AI_ASSET_LOG.md`. File tracciati con Git LFS.
