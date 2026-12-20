# ADR 0001 — Scelta dell'engine

- **Stato:** Accettata (20/12/2026)
- **Data proposta:** 2026-12-20
- **Decisore:** Valerio
- **Da chiudere entro:** fine fase 2 (vertical slice), vedi [ROADMAP](../ROADMAP.md)

## Contesto
Studio di una sola persona, primo titolo commerciale, obiettivo Steam (Windows, eventualmente Linux/Steam Deck e macOS). Forte uso di AI: assistenti di codice (Claude Code) e generazione di asset. Il concept non è ancora scelto (fase 1): il tipo di gioco (2D/3D, stile visivo) può cambiare la risposta.

Criteri: costo e licenza, curva di apprendimento, adatto a solo dev in 2D e 3D, quanto bene lavorano gli assistenti AI con l'engine, export e integrazione Steamworks.

## Opzioni considerate

### Licenze e royalty (verificate il 20/12/2026)

| | Godot 4 | Unity 6 | Unreal Engine 5 |
|---|---|---|---|
| Licenza | Open source **MIT**: gratuito, nessuna royalty, il gioco è interamente tuo. Obbligo: includere la nota di copyright/licenza dell'engine (es. nei crediti) | Proprietaria. **Unity Personal** gratuito sotto **200.000 USD** di ricavi/finanziamenti annui; oltre serve **Pro** (sul sito: 210 USD/mese con fatturazione mensile, "da 2.310 USD/anno"). **Runtime Fee cancellata** (set. 2024). Splash "Made with Unity" **opzionale** in Personal con Unity 6 | Proprietaria, sorgente disponibile. **Royalty 5%** sui ricavi lordi a vita oltre **1 milione USD** per prodotto UE; vendite su Epic Games Store esenti. Programma **Launch Everywhere with Epic** (dal 1/1/2025): royalty ridotta al 3,5% se il gioco esce su Epic Games Store prima o insieme agli altri store |
| Fonte | [godotengine.org/license](https://godotengine.org/license/) | [Unity pricing](https://unity.com/products/pricing-updates), [blog set. 2024](https://unity.com/blog/news/plan-pricing-and-packaging-updates) | [UE license](https://www.unrealengine.com/license), [Unreal Fest 2024](https://www.unrealengine.com/blog/catch-up-on-the-big-news-from-unreal-fest-seattle-2024) |

### Confronto pratico

| Criterio | Godot 4 | Unity 6 | Unreal Engine 5 |
|---|---|---|---|
| Curva di apprendimento | Bassa. Editor leggero, GDScript simile a Python, scene/nodi intuitivi | Media. C#, ecosistema enorme ma molte API/pacchetti alternativi da scegliere | Alta. C++ e Blueprint, editor pesante, molti sistemi complessi |
| 2D | Ottimo, 2D nativo (pixel-perfect, tilemap, animazione) | Buono, maturo | Debole: non pensato per il 2D (Paper2D poco curato) |
| 3D | Buono per 3D stilizzato/low-poly; meno adatto al fotorealismo | Buono, flessibile (URP/HDRP) | Eccellente, fotorealismo (Nanite, Lumen) |
| Adatto a solo dev | Sì: progetto piccolo, iterazione rapida, nessun costo | Sì, molto usato dagli indie; Asset Store accelera | Possibile, ma lo scope tende ad esplodere; macchina potente richiesta |
| Assistenti AI di codice | Buono. Progetto in file di testo (`.tscn`, `.gd`) leggibili e modificabili dall'AI; attenzione che i modelli confondono a volte API di Godot 3 e 4 | Molto buono: C# e moltissimo materiale online. Scene/prefab in YAML meno comodi da editare a mano | Medio: C++ verboso, Blueprint visuali non editabili come testo dall'AI |
| Integrazione Steamworks | [GodotSteam](https://github.com/GodotSteam/GodotSteam) (GDExtension o build custom dell'editor, gratuito, open source) | [Steamworks.NET](https://github.com/rlabrecque/Steamworks.NET) (wrapper C#, open source) o Facepunch.Steamworks | Online Subsystem Steam integrato nell'engine |
| Export | Windows, Linux, macOS (Steam Deck via Linux/Proton) | Windows, Linux, macOS e console | Windows, Linux, macOS e console |
| Console (futuro) | Possibile solo tramite porting di terze parti | Supporto ufficiale (con accordi console) | Supporto ufficiale (con accordi console) |
| Peso/hardware | Leggerissimo | Medio | Pesante (disco, GPU, tempi di compilazione) |

## Raccomandazione
**Godot 4** per il primo titolo da solo dev: costo zero e nessuna royalty, apprendimento veloce, 2D eccellente e 3D stilizzato sufficiente, file di progetto testuali che si prestano al lavoro con Claude Code, integrazione Steam collaudata con GodotSteam.

Eccezioni:
- Concept che richiede **3D fotorealistico** o grande mondo 3D → **Unreal Engine 5**.
- Bisogno forte di asset/plugin pronti (Asset Store), o di porting console ufficiale a breve → valutare **Unity 6**.

Test prima di decidere: durante la fase 1 fare almeno un prototipo da 1 settimana in Godot e verificare (a) velocità di iterazione con Claude Code, (b) build Windows funzionante, (c) GodotSteam inizializzato con l'App ID di test 480 (Spacewar).

## Decisione
- **Engine scelto:** Godot 4 (GDScript)
- **Versione:** 4.7.2, renderer Forward+ (`project.godot` alla radice del repo)
- **Motivazione:** gratuito e senza royalty, file di progetto testuali adatti al lavoro con Claude Code, 3D stilizzato sufficiente per il gioco scelto ([ADR 0002](0002-direzione-gioco.md)), addon gratuiti per terreno open world (Terrain3D) e IA delle creature (LimboAI).
- **Data:** 20/12/2026

## Conseguenze
- Il codice è in GDScript; lint e formattazione con gdtoolkit, test con GdUnit4, CI in GitHub Actions (`docs/third-party/dev-tools.md`).
- Addon installati in `addons/`: GdUnit4, Dialogue Manager, Phantom Camera, Aseprite Wizard (spento), LimboAI, Terrain3D (`docs/third-party/godot-addons.md`).
- **Vincolo di versione:** LimboAI 1.8.1 non funziona con Godot 4.8. Restare su 4.7.x finché non esce LimboAI 1.9.
- Pipeline 3D: Blender → glTF → Godot. Texture con Material Maker; Blender collegato a Claude Code con l'MCP ufficiale.
- Integrazione Steam (GodotSteam) rimandata, come tutta la fase di pubblicazione.
