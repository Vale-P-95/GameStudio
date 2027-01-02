# Contribuire a GameStudio

Studio indie di una persona, che lavora con sessioni di Claude. Questa pagina dice in breve come si lavora oggi; le regole complete sono in [docs/REGOLE.md](docs/REGOLE.md) e [docs/COORDINATION.md](docs/COORDINATION.md), che vincono se qualcosa non coincide.

## Come si lavora

1. **Un lavoro per sessione**, assegnato nel progetto. Non serve aprire prima un'issue.
2. **Ramo di partenza.** Il gioco sta nel ramo `claude/project-thread-so3ybj`, non ancora unito a `main`: i lavori sul gioco partono da lì e ci tornano con una PR. Il ramo di lavoro è quello assegnato alla sessione (`claude/project-thread-…`).
3. **Prima di iniziare:** pagina di stato in [docs/stato/](docs/stato/README.md), decisioni in [docs/DECISIONS.md](docs/DECISIONS.md), skill in [docs/SKILLS.md](docs/SKILLS.md).
4. **Pull Request** in italiano semplice: che cosa cambia, come si prova, skill usate, che cosa resta. Per le modifiche visive servono riferimento, prima e dopo dalla stessa inquadratura.
5. **Unione** a controlli verdi. Claude unisce le proprie PR senza chiedere, salvo quelle che aspettano una misura sul PC o un sì di Valerio.
6. **Documenti** aggiornati nella stessa PR: stato, decisioni, regole, tecniche, errori, idee, secondo il caso.

## Prove

```bash
tools/ci/run_tests.sh                    # test GdUnit4, come in CI
gdlint src tests && gdformat --check src tests
python3 -m unittest discover -s tests/tecniche && python3 tools/tecniche/tecniche.py controlla
```

Un test disattivato o saltato non conta come verde.

## Convenzione commit

[Conventional Commits](https://www.conventionalcommits.org/it/), descrizione in italiano all'imperativo:

```
<tipo>(<ambito opzionale>): <descrizione>

feat(player): aggiungi dash con cooldown
fix(save): evita corruzione del file su chiusura forzata
asset(ui): aggiungi icone inventario
docs(adr): scelta engine
chore(lfs): traccia file .wav e .blend
```

Tipi: `feat`, `fix`, `asset`, `docs`, `refactor`, `perf`, `test`, `chore`, `build`.

## Naming file asset

Formato: `<prefisso>_<nome>_<variante>_<NN>.<ext>` — minuscolo, `snake_case`, niente spazi né accenti, numerazione a due cifre.

| Prefisso | Tipo                 | Esempio                          |
|----------|----------------------|----------------------------------|
| `chr_`   | personaggi           | `chr_hero_idle_01.png`           |
| `env_`   | ambienti / tileset   | `env_forest_tileset_01.png`      |
| `prop_`  | oggetti di scena     | `prop_barrel_broken_01.png`      |
| `ui_`    | interfaccia / icone  | `ui_icon_sword_01.png`           |
| `vfx_`   | effetti visivi       | `vfx_explosion_small_01.png`     |
| `mdl_`   | modelli 3D           | `mdl_chest_01.glb`               |
| `tex_`   | texture / materiali  | `tex_stone_albedo_01.png`        |
| `anim_`  | animazioni           | `anim_hero_run_01.anim`          |
| `mus_`   | musica               | `mus_main_theme_01.ogg`          |
| `sfx_`   | effetti sonori       | `sfx_footstep_grass_03.wav`      |
| `vo_`    | voce                 | `vo_npc_merchant_greet_01.ogg`   |
| `mkt_`   | marketing / Steam    | `mkt_capsule_main_616x353.png`   |

- I file sorgente (`.psd`, `.kra`, `.blend`, progetti audio) stanno accanto all'export con lo stesso nome base.
- Le versioni si gestiscono con Git, non con suffissi tipo `_final_v2`.

## Asset generati con AI

- Salvali in `assets/ai-generated/` (o spostali nella cartella finale dopo la rifinitura).
- **Registra ogni asset** in `assets/ai-generated/AI_ASSET_LOG.md`: file, tool e modello, prompt, data, licenza/termini, eventuali modifiche manuali.
- Usa solo tool i cui termini consentono l'uso commerciale; tieni traccia per la disclosure AI richiesta da Steam.

## File grandi e Git LFS

- Immagini, audio, video, modelli 3D e file sorgente pesanti vanno su **Git LFS** (vedi `.gitattributes`).
- Prima di committare un nuovo tipo di file binario, verifica che sia tracciato: `git lfs track "*.ext"`.
- Niente build, cache dell'engine o export temporanei nel repo (vedi `.gitignore`).
- Il traffico LFS è limitato: si scaricano solo i file che servono, scritti per nome. Leggi [REGOLE](docs/REGOLE.md) §1.15 prima di scaricare.

## Repository pubblico

Niente dati personali, percorsi del PC, crediti o spese nei documenti.
