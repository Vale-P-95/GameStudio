# assets/

File sorgente grafici (file di lavoro ed export) usati dal gioco e dal marketing.

| Cartella | Contenuto |
|---|---|
| `art/2d/` | Sprite, tileset, texture, illustrazioni |
| `art/3d/` | Modelli, rig, animazioni, materiali |
| `art/concept/` | Concept art, sketch, moodboard |
| `ui/` | Icone, pulsanti, cornici, elementi HUD |
| `fonts/` | Font (con relativo file di licenza accanto) |
| `vfx/` | Particellari, shader texture, spritesheet effetti |
| `ai-generated/` | Asset generati con AI + registro `AI_ASSET_LOG.md` |

**Convenzioni di naming**: `categoria_nome_variante_vNN.ext`, minuscolo, senza spazi
(es. `char_hero_idle_v02.png`, `env_tree_oak_v01.blend`).

**Formati consigliati**
- 2D: `.png` (export), `.psd`/`.kra` (sorgenti), `.svg` per UI vettoriale.
- 3D: `.blend` (sorgente), `.glb`/`.fbx` (export per l'engine).
- Font: `.ttf`/`.otf` + licenza (`NOMEFONT_LICENSE.txt`).

I binari sono tracciati con **Git LFS** (vedi `.gitattributes`).

**Asset AI**: ogni file generato (anche parzialmente) con AI va in `ai-generated/` o registrato in
`ai-generated/AI_ASSET_LOG.md` con tool, prompt, data, licenza e modifiche manuali. Serve per la
dichiarazione dei contenuti AI richiesta da Steam al momento della pubblicazione.
