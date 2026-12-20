# Stack tool consigliato

> **Cosa è già installato e in uso** è in [SETUP_PC.md](SETUP_PC.md). Questo file resta la panoramica di tutte le opzioni; le skill e i plugin di Claude Code sono in [third-party/claude-plugins.md](third-party/claude-plugins.md).
>
> In uso: Godot 4.7.2, VS Code, Git + LFS, Blender 5.3.1 (con MCP), Krita 5.3.5, Material Maker 1.8, Claude Code, Higgsfield (piano Plus, collegato a Claude come connettore). Rimandati: ArmorPaint, motore AI di Krita.

Legenda costo: **Gratis** · **Freemium** (piano gratuito + piani a pagamento) · **Pagamento**. I prezzi non sono riportati di proposito: cambiano spesso, controllali sul sito ufficiale al momento dell'acquisto.

## Costi: si parte gratis
**Nessun abbonamento è obbligatorio.** Per creare il gioco bastano tool gratuiti: Godot (engine), VS Code, Git/GitHub, Krita, Blender, Audacity, OBS, Stable Diffusion in locale se hai una GPU.

Gli abbonamenti (Midjourney, Higgsfield, Suno, ElevenLabs...) servono solo per due motivi: generare più contenuti AI di quanti ne dia il piano gratuito, e ottenere i **diritti d'uso commerciale** degli asset, che molti servizi concedono solo ai piani a pagamento. Quindi:
- in prototipo usa i piani gratuiti e asset placeholder;
- valuta un abbonamento solo quando sai quali asset finiranno nel gioco venduto, e solo per il tool che usi davvero.

Unica spesa certa, ma più avanti: la tassa Steam Direct (100 USD per gioco) quando si pubblica.

## Regole per i contenuti generati con AI (leggere prima di usare qualunque tool AI)
1. **Leggi i termini di servizio del piano che usi**: per molti servizi i diritti d'uso commerciale dipendono dal piano (spesso solo i piani a pagamento li concedono). Salva una copia/screenshot dei termini alla data di generazione.
2. **Registro provenienza asset**: per ogni asset AI annota tool, piano, data, prompt/reference e ritocchi manuali (es. un CSV in `docs/` o accanto agli asset). Serve per la sezione "Pre-Generated" del questionario AI di Steam ([fonte](https://partner.steamgames.com/doc/gettingstarted/contentsurvey)) e in caso di contestazioni.
3. **Niente riferimenti a IP altrui**: no nomi di artisti viventi, personaggi o marchi nei prompt; no reference image di cui non hai i diritti.
4. **Diritto d'autore**: la tutela di contenuti generati interamente da AI è incerta in vari ordinamenti (*da verificare* con un legale per UE/Italia). Il ritocco/rielaborazione umana significativa rafforza la tua posizione e migliora la coerenza.
5. **Voci**: mai clonare la voce di una persona reale senza consenso scritto.

---

## Engine
| Tool | A cosa serve | Costo | Note licenza |
|---|---|---|---|
| Godot 4 (**scelto, 4.7.2**) | Engine del progetto | Gratis (MIT) | Includi la nota di licenza nei crediti. Vedi [ADR 0001](decisions/0001-engine.md) |
| Unity 6 | Alternativa (C#, Asset Store) | Freemium (Personal sotto soglia di ricavi) | Vedi ADR 0001 |
| Unreal Engine 5 | Alternativa per 3D fotorealistico | Gratis fino a soglia, poi royalty | Vedi ADR 0001 |

## Codice e AI coding
| Tool | A cosa serve | Costo | Note |
|---|---|---|---|
| Claude Code | Assistente AI che lavora nel repo: scrive/rifattorizza codice, script di build, tool di pipeline, documentazione | Pagamento (abbonamento Claude o API) | Il codice resta tuo; non incide sulla divulgazione AI di Steam (strumento di efficienza), ma rivedi sempre ciò che committi |
| Visual Studio Code | Editor (estensione Godot Tools per GDScript, C# Dev Kit per Unity) | Gratis | |
| Git + GitHub | Versionamento, issue, project board, Actions per build automatiche | Freemium | Usa **Git LFS** per asset binari (le quote di storage/banda LFS dipendono dal piano) |
| GitHub Desktop / Fork | Client Git grafico | Gratis / Freemium | |

## Arte 2D
| Tool | A cosa serve | Costo | Note |
|---|---|---|---|
| Aseprite | Pixel art e animazione sprite | Pagamento (o compilabile dal sorgente) | Licenza EULA, non open source |
| Krita | Pittura digitale, concept, illustrazioni, capsule art | Gratis (GPL) | Ciò che crei è tuo |
| GIMP / Photopea | Ritocco, compositing | Gratis / Freemium | |
| Inkscape | Vettoriale (UI, icone, logo) | Gratis | |

## Arte 3D
| Tool | A cosa serve | Costo | Note |
|---|---|---|---|
| Blender | Modellazione, rigging, animazione, render di sprite da modelli 3D | Gratis (GPL) | I tuoi asset sono tuoi, la GPL non si estende ai file prodotti |
| Material Maker / ArmorPaint | Texture procedurali / texture painting | Gratis / Pagamento | |
| Mixamo | Animazioni e rigging automatico per umanoidi | Gratis (account Adobe) | Verifica i termini d'uso nei giochi |

## Generazione immagini e video con AI
| Tool | A cosa serve | Costo | Note licenza |
|---|---|---|---|
| Midjourney | Concept art, moodboard, esplorazione stile, base per asset da ritoccare | Pagamento (abbonamento) | Diritti commerciali e visibilità pubblica delle immagini dipendono dal piano: verificare i ToS |
| Higgsfield | Generazione video/immagini AI (trailer concept, animazioni di prova, materiale social) | Freemium / crediti | Verificare nei ToS i diritti commerciali per piano e l'uso in trailer/store page |
| Stable Diffusion / ComfyUI (locale) | Generazione in locale, controllo fine (ControlNet, LoRA per stile coerente) | Gratis (serve una GPU) | La licenza varia per **modello** e per LoRA: controllare ognuno, alcuni vietano l'uso commerciale |
| Strumenti AI per sprite/texture | Tileset, texture seamless, rimozione sfondo, upscaling | Vari | Valutare caso per caso, stessa regola dei ToS |

Uso consigliato: AI per **ideazione e prime bozze**, ritocco manuale per **coerenza e qualità finale** (art bible). Gli asset che finiscono nel gioco vanno dichiarati nel questionario Steam.

## Audio
| Tool | A cosa serve | Costo | Note licenza |
|---|---|---|---|
| Suno | Musica generata da AI (bozze, temi, loop) | Freemium | Uso commerciale e titolarità dei brani dipendono dal piano: verificare i ToS. Rifinire/editare in DAW per loop puliti |
| ElevenLabs | Voci AI, narrazione, effetti sonori | Freemium | Uso commerciale dipende dal piano; non clonare voci senza consenso |
| Audacity | Editing audio rapido, taglio, normalizzazione | Gratis | |
| Reaper | DAW completa e leggera (mix, SFX, musica) | Pagamento (periodo di prova) | |
| Bitwig Studio | DAW orientata a sound design e produzione musicale | Pagamento | |
| sfxr / jsfxr / ChipTone | SFX retro generati proceduralmente | Gratis | Verifica la licenza dei suoni generati (in genere liberi) |
| Freesound | Libreria SFX | Gratis | Licenze Creative Commons per singolo file: rispetta attribuzione e divieti commerciali (CC BY-NC non è utilizzabile) |

## Gestione progetto e produttività
| Tool | A cosa serve | Costo | Note |
|---|---|---|---|
| GitHub Projects + Issues | Backlog, milestone, Kanban collegato al codice | Gratis | Consigliato: tutto in un posto |
| Obsidian / Notion | Note, devlog, ricerca di mercato | Freemium | |
| Miro / Excalidraw | Diagrammi di game design, flow, level layout | Freemium / Gratis | |
| Toggl Track (o simile) | Tracciare ore reali vs stimate | Freemium | Utile per stimare meglio le fasi successive |
| OBS Studio | Registrare gameplay per gif, trailer, devlog | Gratis | |
| DaVinci Resolve | Montaggio trailer | Freemium | |
| Discord | Community, playtest, feedback | Gratis | |

## Steam e marketing
| Tool | A cosa serve | Costo | Note |
|---|---|---|---|
| Steamworks (partner.steamgames.com) | Store page, build, achievement, statistiche, wishlist | Steam Direct fee per gioco (vedi [ROADMAP](ROADMAP.md)) | |
| SteamPipe / SteamCMD | Upload build | Gratis | Automatizzabile con GitHub Actions |
| GodotSteam / Steamworks.NET | Integrazione SDK Steam nell'engine | Gratis (open source) | Vedi ADR 0001 |
| Steam Playtest | Playtest chiusi/aperti via Steam | Gratis | |
| SteamDB / Gamalytic / VG Insights | Ricerca di mercato: comparabili, stime vendite, tag | Freemium | Le stime vendite sono approssimative |
| presskit() / pagina press kit | Press kit per stampa e creator | Gratis | |

---

## Software open source per l'RPG open world 3D (aggiornato il 20/12/2026)

Cosa installare oltre a Blender. Solo software open source usato davvero in produzione. Dove lo standard dell'industria
è un software a pagamento lo diciamo, così la scelta è consapevole.

### Da installare subito
| Software | Perché serve | Licenza |
|---|---|---|
| Godot 4.7.x (versione standard) | L'engine. La 4.7 è consigliata perché LimboAI non funziona ancora con la 4.8 e le skill di gd-agentic-skills sono scritte per la 4.7+. Si fissa con `/setup-engine` | MIT |
| Git + Git LFS | Versioni del progetto; LFS per modelli, texture e audio | GPL-2.0 / MIT |
| Python 3 + uv | Servono a Serena e al Blender MCP | PSF / MIT |
| Node.js LTS | Serve al plugin playwright e agli script di `game-bosses` | MIT |
| Visual Studio Code + estensione godot-tools | Editor del codice GDScript | MIT |

### Nel progetto Godot (dall'AssetLib, quando esiste `project.godot`)
| Addon | Perché serve | Licenza |
|---|---|---|
| Terrain3D | Terreni enormi con LOD automatico, pittura di texture, erba e oggetti sparsi. È l'addon di terreno più usato in Godot. La 1.1.0 richiede Godot 4.5 o successivo | MIT |
| LimboAI (facoltativo) | Alberi di comportamento e macchine a stati con editor visuale per le creature. Solo su Godot 4.7 finché non esce una release per la 4.8 | MIT |

### Arte e pipeline 3D
| Software | Perché serve | Licenza | Standard a pagamento |
|---|---|---|---|
| Blender 5.1+ | Modellazione, sculpt, rigging, animazione, baking, export glTF. Il Blender MCP richiede la 5.1 | GPL | Maya, ZBrush |
| Krita | Concept art e pittura di texture | GPL | Photoshop |
| Material Maker | Materiali procedurali a nodi (texture tileable per rocce, cortecce, pelli) | MIT | Substance Designer |
| Meshroom | Fotogrammetria: da foto reali a modelli e texture (rocce, tronchi, rovine) | MPL-2.0 | RealityScan |
| Inkscape | Icone, interfaccia, logo | GPL | Illustrator |

Il texture painting 3D si fa in Blender. ArmorPaint ha il codice aperto ma le versioni pronte sono a pagamento, quindi non è in lista.

### Prestazioni e debug
| Software | Perché serve | Licenza |
|---|---|---|
| RenderDoc | Analisi dei singoli frame della GPU: draw call, shader, texture. Lo usano anche gli studi AAA | MIT |

### Audio e video
| Software | Perché serve | Licenza |
|---|---|---|
| Audacity | Taglio e pulizia di effetti sonori e voci | GPL |
| OBS Studio | Registrazione di gameplay per playtest, devlog e trailer | GPL |
| Kdenlive | Montaggio di trailer e video | GPL |

Per la musica non c'è un software open source al livello delle DAW professionali (Reaper, Ableton, Bitwig, tutti a pagamento).
