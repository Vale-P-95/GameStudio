# GameStudio

A one-person indie studio building an original **third-person action RPG**: medieval fantasy realism, a world that feels real and lived in. The goal is to release it on Steam once the game is complete.

The game has no final title yet. It is being developed in English; project documentation is mostly in Italian.

## Where the project stands (2 January 2027)

> **The playable game lives on the [`claude/project-thread-so3ybj`](https://github.com/Vale-P-95/GameStudio/tree/claude/project-thread-so3ybj) branch**, which is not merged into `main` yet. `main` does not contain the latest work.

The current focus is **a single location, brought to a professional level**: the harbour of **The Narrows**, with its protagonist **Wren** and Wren's animations. Story, dialogue, creatures, non-player characters and other lands come later. Whether the final game is an open world or a set of connected areas is still undecided.

### In the game today

- **The harbour and three surrounding areas:** a sea cellar under the inn, a quarry with a pine wood, and a reef with a wrecked ship, reached on a rope-drawn raft
- **Wren:** walking, sneaking, running, jumping, rolling, vaulting, ledge climbing, and drawing and swinging a sword (there are no enemies yet)
- **Things to do:** picking up objects and herbs, working the crank crane and the hoist, blowing the lookout horn, checking the map
- **Atmosphere:** several times of day, a storm, water, wind and weather, flowers, and lanterns lit at night
- **Sand** that digs, slides and gets wet under Wren's boots

Several animations and features are placeholders or still being refined.

### In progress

- **The sea**, which is meant to become the heart of the game and what sets it apart: tides that change the shore, waves and wet sand that follow them, boats and rafts that move with the water. The tide system is partly built and still switched off
- **A larger map**, still in separate test scenes: an old pier (already modelled), salt pans, a mill, and a market town east of the harbour (in grey-box form)
- **Wren's animations and sword handling**
- **Materials and surfaces**
- **Performance**

### Visual direction

Realistic, with no drawn outlines. Surfaces, plants, rocks, water and sky are based on real-world photos, video and scans with suitable licences. Wood, stone, leather, metal and water should react to light the way they really do.

### Performance target

A stable **60 fps at 2560 × 1440** on a GTX 1660 Super, with FSR 2 at 67% render scale, without giving up detail. It is not met in every view yet.

## Technology

| Area | Tools |
|---|---|
| Engine | Godot 4.7.2 (Forward+), GDScript ([ADR 0001](docs/decisions/0001-engine.md)) |
| 3D and art | Blender 5.3 → glTF → Godot, Krita, Material Maker |
| AI assistance | Claude Code for development, generative tools for concepts, assets and audio |
| Quality | `gdlint`, `gdformat`, GdUnit4 tests, GitHub Actions |

## Repository layout

| Folder | Contents |
|---|---|
| `src/` | Game code and scenes |
| `assets/` | Art, models, materials, and AI-generated assets with their log |
| `audio/` | Music, sound effects, voices, ambience |
| `design/` | Art direction, levels, mechanics (some older documents are archived) |
| `tests/` | Unit and integration tests |
| `tools/` | Scripts and asset pipelines |
| `production/` | Test evidence and working notes |
| `docs/` | Project overview, decisions, rules, status pages |
| `addons/` | Third-party Godot addons |
| `marketing/`, `steam/` | Reserved for the release, which is on hold |

## Getting the code

Large binary files are stored with **Git LFS**, which has a limited monthly bandwidth. To get the code and documents without downloading them:

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --branch claude/project-thread-so3ybj https://github.com/Vale-P-95/GameStudio.git
```

The game needs those binary files to run. Download only the ones you need, by path.

## Documentation

These links open the up-to-date versions on the game branch (in Italian):

- [Project overview](https://github.com/Vale-P-95/GameStudio/blob/claude/project-thread-so3ybj/docs/PROGETTO.md)
- [Status by topic](https://github.com/Vale-P-95/GameStudio/tree/claude/project-thread-so3ybj/docs/stato)
- [Decision log](https://github.com/Vale-P-95/GameStudio/blob/claude/project-thread-so3ybj/docs/DECISIONS.md)
- [Working rules](https://github.com/Vale-P-95/GameStudio/blob/claude/project-thread-so3ybj/docs/REGOLE.md)
- [Techniques tried and adopted](https://github.com/Vale-P-95/GameStudio/blob/claude/project-thread-so3ybj/docs/TECNICHE.md)
- [Roadmap](docs/ROADMAP.md)

## AI-generated content

Every AI-generated asset is recorded with its tool and prompt in [assets/ai-generated/AI_ASSET_LOG.md](assets/ai-generated/AI_ASSET_LOG.md). This supports Steam's AI content disclosure and the check of commercial usage rights.
