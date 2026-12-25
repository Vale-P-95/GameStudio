# Scrigni e nascondigli

56 modelli costruiti in Blender via script, senza crediti, dalle 15 tavole approvate (`assets/art/concept/containers/`):
per ognuna delle sette terre i sei contenitori, il nascondiglio e il segno che lo tradisce da lontano.
Superfici 4K condivise con le armi, importate compresse (BC7) con mipmap; nessuna texture propria. Progetto: `design/mechanics/scrigni-e-ricompense.md`.

- **Rifarli:** `python build.py <cartella> [nomi]` in `tools/blender/containers/` (serve `bpy` 5.3), poi
  `link_weapon_materials.py`. Anteprima senza Godot: `preview.py`. Nel motore: `tools/godot/container_shots.gd`.
- **Nomi:** `prop_<terra>_<bundle|basket|long_case|trunk|casket|page_case|cache|cache_sign>.glb`.
- **Misure:** in metri, origine a terra al centro, fronte verso +Z.
- **Nel gioco:** `ContainerModel.create("stillmere_trunk", &"iron")`, poi `open()` (o `open(true)` se già aperto nel salvataggio).
  Le parti `Tier_iron` e `Tier_copper` sono il segno di valore. Le parti `Coins`, `Goods` e `Pages` sono il contenuto: spariscono quando Wren le prende. I punti stanno in `src/levels/<terra>/data/<terra>_containers.json`.
- **Controllo:** `production/qa/evidence/contenitori/`.

## Per chi li posa

- `stillmere_cache`: l'origine è il pelo dell'acqua; da chiusa la nassa sta 0,95 m sotto. `stillmere_cache_sign` va in (-0,90, 0,40, 0) rispetto a lei.
- `eight_vales_cache`: porta il suo palo, la trave e la gronda; il forziere scende all'origine; l'argano è a circa 1,25 m verso -X.
- `eight_vales_long_case`: aperta, la lancia sporge di circa 0,35 m oltre il lato +X.
- `floe_cache`: l'origine è dove resta la cassa sciolto il ghiaccio; la lampada di Wren non è inclusa.

## Differenze dalle tavole

- Sigilli ambra o scuri, mai rossi. Niente pesci nel cesto di Floe (nessuna parte di creature).
- Il segno del cassetto di Scrivenhold (righe d'inchiostro, cartellini, righello) non ha una tavola propria.
- Il pezzo d'arma unico dei nascondigli non è modellato: resta da scegliere (documento, «Da decidere»).
