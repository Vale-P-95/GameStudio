# Strumenti per creature 3D più fedeli al riferimento Higgsfield

Ricerca del 21/12/2026, chiesta da Valerio: "migliora i dettagli delle creature, per renderli il più fedeli possibili al
riferimento Higgsfield. Usa i colori giusti e le luci giuste poi in Blender per una resa perfetta. Non voglio effetti
approssimati e posticci", e "verifica se ci sono strumenti già in Higgsfield [...] e se servono skill o software diversi
da Blender".

Solo ricerca: niente installato, niente generato. I crediti sono preventivi reali chiesti a Higgsfield (`get_cost`,
nessun job lanciato). Saldo al momento della ricerca: 2.830 crediti, piano Ultra.

Pipeline attuale: [creature-pipeline.md](creature-pipeline.md). Standard: [standard-qualita-creature-3d.md](../../design/art/standard-qualita-creature-3d.md).

## 1. Da dove vengono i difetti visti

| Difetto | Causa | Cosa lo risolve |
| --- | --- | --- |
| Barbe, pelo e rametti "dipinti" | Ogni modello image-to-3D restituisce una superficie chiusa: ciocche e rametti sottili diventano colore sulla pelle | Geometria vera per quelle parti: hair card o curve in Blender (§4.2), shell fur in Godot per il pelo corto |
| Retro e fianchi inventati, forme molli | Un solo riferimento in 3/4: il modello indovina il resto | Riferimento **multivista** (fronte, lato, retro in una tavola) e modello che accetta più viste (§3) |
| Colori sbagliati o lavati, luci "posticce" | La texture contiene già luci e ombre del riferimento; in Blender si aggiunge una seconda illuminazione sopra. Inoltre la trasformazione colore (AgX/Filmic) desatura i colori di base | Texture senza luce cotta (*delight*, PBR), vista colore che rispetta la base color, luce di Blender ricostruita da quella del concept (§4.3) |
| Striature e grana | Texture generate a bassa risoluzione e poi stirate in fase di bake | Texture 4K all'origine (Rodin HighPack, Hunyuan 3.1 PBR, Meshy 7 retexture 4K/8K) |

## 2. Cosa c'è già in Higgsfield (connettore attivo)

### Modelli image-to-3D per le creature

| Modello | Viste in ingresso | Dettaglio | Texture e luce | Crediti (preventivo) | Note |
| --- | --- | --- | --- | --- | --- |
| `hunyuan3d_v3_image_to_3d` (in uso) | 1 o più | `face_count` scelto (200k) | colore, PBR opzionale | **15** a 200k facce | Base attuale |
| `hunyuan3d_v3_1_image_to_3d` (3.1 Pro) | **fino a 8** | fino a **1,5 M** facce (default 500k) | PBR opzionale | **17** a 500k + PBR | Stesso costo di oggi, più viste e più facce: candidato principale |
| `hyper3d_rodin_v2_5_image_to_3d` (Rodin Gen-2.5) | 1-5 | fino a 2 M triangoli, tier High/Extreme-High | PBR con rimozione della luce cotta; **HighPack** = texture 4K e mesh più densa | **12,5** (High, 500k, PBR); **38** con HighPack | Il più controllabile sulle texture; `ta_pose` per i bipedi da riggare |
| `tripo_p2_image_to_3d` (Tripo P2) | 1 | adattivo | qualità texture fino a `extreme`, opzione **`delight`** che toglie la luce cotta | **40** (extreme + delight + PBR) | Caro; Tripo H3.1 era fallito nelle prove precedenti, P2 è da provare |
| `tripo_h3_1_multiview_to_3d` | 2-4 ordinate | `detailed` | PBR | **18** | Alternativa multivista |
| `meshy_v7_image_to_3d` | 1 | fino a 300k | PBR, `ultra_mode` | **38** (44 ultra) | Il controllo di sicurezza di Meshy blocca spesso le bestie non umane |
| `trellis_2_image_to_3d` (Microsoft) | 1 | risoluzione 1536 | texture 4096 | **11** | Veloce ed economico, buono per prove rapide |
| `idol_max_image_to_3d` | 1 | 30k triangoli fissi | PBR, rig e clip | n.d. | Pensato per personaggi pronti da animare, poco dettaglio |

### Strumenti di rifinitura già disponibili

| Strumento | Cosa fa | Crediti | Uso per noi |
| --- | --- | --- | --- |
| `meshy_v7_retexture` | Ridipinge un modello esistente partendo dal concept (`image_style_url`), **mantiene le UV** (`enable_original_uv`), texture 2K/4K/**8K** con PBR | **9,5** a 4K | Rifare le texture delle creature già fatte senza toccare la geometria |
| `tripo_segment` | Divide un modello in parti con nome | n.d. | Separare barba, corna, vestiti per rifarli in Blender |
| `tripo_remesh`, `hyper3d_lowpoly_mesh_to_3d` | Nuova topologia con bake della texture | n.d. | Alternativa al nostro decimate; la nostra pipeline lo fa già gratis |
| Workflow `/character-sheet` (route creatura, Seedream 1,5 crediti) | Tavola di riferimento coerente | 1,5 | Base per la tavola multivista (§3) |
| Workflow `/photo-to-3d-model` | Regole di Higgsfield sui campi giusti per ogni modello | — | Avvisa che **i campi di un altro provider vengono scartati senza errore** (per Hunyuan `face_count`, per Rodin `quality_mesh_option`, per Tripo `face_limit`) |

Non servono alle creature: `sam_3_3d` (oggetti singoli), `/monsters` (fotorealistico, fuori dal nostro stile), Scene
Builder 3D (scene e inquadrature, non asset).

## 3. Raccomandazione per la base Higgsfield

1. **Tavola multivista prima del 3D.** Una sola immagine Seedream (1,5 crediti, rispetta la regola "più viste in una
   tavola") con la creatura in posa neutra vista di fronte, di lato, da dietro e in 3/4, stessa luce piatta e morbida,
   fondo grigio neutro, niente ombre portate. Si ritaglia in viste separate (gratis, in locale). Così il retro non è
   più inventato e barba, corna e coda hanno una forma da più lati.
2. **Base con Hunyuan 3.1 Pro a 500k facce e PBR** sulle viste ritagliate: 22 crediti con 4 viste (preventivo del basajaun, job 2c3c431b), 17 con una o due viste. Con la tavola fanno circa 23,5 crediti a creatura, contro i 17-20 di prima.
3. **Rodin Gen-2.5 con HighPack (38 crediti) solo per le creature di punta** o dove Hunyuan sbaglia le texture: è
   l'unico che dà texture 4K senza luce cotta all'origine.
4. **Creature già fatte:** prima di rigenerarle, provare `meshy_v7_retexture` a 4K (9,5 crediti) con il concept come
   riferimento e le UV originali.

Prova consigliata prima di cambiare la pipeline: una creatura con barba o pelo (per esempio il basajaun) con la stessa
tavola multivista passata a Hunyuan 3.1 (22), Rodin HighPack (38) e Tripo P2 delight (40): circa **102 crediti** con la
tavola. Confronto fianco a fianco con il concept e verdetto, come già fatto per Muse e Seedream.
Va rispettata la regola del piano consumi: nessuna nuova base finché più di 2 aspettano Blender.

## 4. Oltre Higgsfield: software e tecniche

### 4.1 Texture: proiezione del concept e ritocco

| Strumento | Costo | Impatto | Verdetto |
| --- | --- | --- | --- |
| **Proiezione del concept in Blender** (camera allineata alla vista, Project from View, bake sulla texture) | Gratis | Alto: i colori del volto e dei dettagli tornano quelli del concept, pixel per pixel, invece di quelli reinterpretati dal modello | **Da fare subito**, con le viste della tavola multivista |
| **ArmorPaint 1.0** (open source, uscito a settembre 2026 dopo otto anni di accesso anticipato) | Gratis | Medio: pittura PBR su più canali in un viewport path-traced | Da valutare. `TOOLS.md` lo aveva rimandato perché le versioni pronte erano a pagamento: con la 1.0 va ricontrollato |
| **Substance 3D Painter 2026** (Steam) | **199,99 $** una tantum (aggiornamenti fino a marzo 2027), o Indie **24,99 $/mese** con Designer e Modeler | Medio-alto: smart mask, ritocco di bordi e usura, bake migliori. Ma le nostre texture vengono dall'AI e dalla proiezione, quindi serve soprattutto per ritocchi | Non indispensabile ora; utile se il ritocco manuale diventa il collo di bottiglia |
| ZBrush | Abbonamento | Basso per noi: lo sculpt di Blender basta per correggere basi AI | Non consigliato |

### 4.2 Barbe, capelli, pelo e rametti

È il punto dove l'image-to-3D non basterà mai da solo.

- **Blender, sistema hair a curve (nativo, gratis):** barba e ciocche come curve sulla superficie, poi convertite in
  **hair card** (strisce di poligoni con texture di ciocche e alfa) da esportare in Godot. Setup gratuiti:
  "Hair Cards from Curves" di Daniel Bystedt (Geometry Nodes) e GBH Tool su GitHub. A pagamento su Superhive: Fiberbake,
  Curve-BStrands, Agile Hair Cards (per Blender 5.1+), da considerare solo se quelli gratuiti non bastano.
- **Godot, shell fur** per il pelo corto e fitto (bonnacon, squonk): addon "Shell Fur" (Arnklit) e "Squiggles Fur"
  nell'Asset Library. Da verificare la compatibilità con Godot 4.7 e la licenza (Squiggles riporta sia MIT sia AGPLv3).
- **Rametti, foglie, corna sottili:** separarli dalla base (`tripo_segment` o a mano) e rifarli come mesh o card a
  parte, con la texture proiettata dal concept.

Skill già nel repo: `blender-hair-grooming` (guide, card e atlas), `blender-sculpting`, `blender-texture-baking`.

### 4.3 Colori e luci in Blender

- **Vista colore:** per confrontare con il concept usare la trasformazione *Khronos PBR Neutral* (presente in Blender
  dalla 4.2), che lascia i colori di base quasi intatti; AgX li comprime e li desatura. Va provata contro la resa `viva`
  di `style_c_render.py`.
- **Texture senza luce:** con Rodin PBR, Tripo `delight` o un passaggio di pulizia, la base color non ha ombre dipinte,
  così la luce di Blender non si somma a quella del concept.
- **Luce ricostruita dal concept:** direzione del sole, colore della luce chiave e dell'ombra presi dal riferimento
  (skill `blender-lighting-lookdev`), invece di una luce standard uguale per tutte.
- **Controllo numerico del colore:** render e concept affiancati alla stessa inquadratura, confronto dei colori medi di
  zone campione (volto, pelo, vestiti) e correzione finché la differenza è sotto soglia. Oggi nessuno script lo fa.

### 4.4 Hardware

La GTX 1660 SUPER (6 GB) regge il bake a 4K su una mesh da 500k facce, ma 1,5 M facce e texture 8K rischiano di
esaurire la memoria video: restare a 500k e 4K, e usare la CPU per i bake più pesanti (`--no-gpu`).

## 5. Skill

Le skill Blender del repo coprono già sculpt, hair, bake, materiali, luci e QA. Le due procedure che mancavano sono state
aggiunte il 21/12/2026, dopo l'approvazione di Valerio (D-051):

1. **Skill `fedelta-riferimento`** (`.claude/skills/fedelta-riferimento/`): tavola multivista, ritaglio delle viste,
   base Hunyuan 3.1, proiezione del concept sulle UV, confronto numerico dei colori, primi piani concept contro render.
2. **Modello della tavola multivista** in [guida-prompt-higgsfield.md](../../design/art/guida-prompt-higgsfield.md) §3 e §7.

## 6. Fonti

- Preventivi e parametri: connettore Higgsfield (`models_explore` tipo 3d, `generate_3d` con `get_cost`), 21/12/2026.
- [Substance 3D Painter 2026 su Steam](https://store.steampowered.com/app/4329260)
- [ArmorPaint 1.0, Creative Bloq](https://creativebloq.com/3d/3d-software/this-free-app-could-become-the-blender-of-texture-painting-software)
- [Rodin 2.5, Tripo e Hunyuan a confronto, 3D AI Studio](https://www.3daistudio.com/blog/rodin-2-5-vs-tripo-vs-hunyuan-3d-comparison)
- [Hair Cards from Curves, 80.lv](https://80.lv/articles/free-hair-cards-from-curves-setup-for-blender)
- [GBH Tool](https://www.github.com/GixoXYZ/BlenderGBHTool), [Fiberbake](https://superhivemarket.com/products/fiberbake-hair-cards), [Curve-BStrands](https://superhivemarket.com/products/curve-bstrands)
- [Squiggles Fur](https://godotassetlibrary.com/asset/oYLu0I/squiggles-fur), [Shell Fur](https://www.godotengine.org/asset-library/asset/752)
