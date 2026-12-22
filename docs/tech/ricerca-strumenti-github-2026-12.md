# Strumenti su GitHub e prova di Universal Animation Library 2 (22/12/2026)

Richiesta di Valerio. Segue [ricerca-tecniche-godot-2026-12.md](ricerca-tecniche-godot-2026-12.md). Il gioco non è stato modificato.

## Prova di Universal Animation Library 2

Versione Standard gratuita (CC0), da [OpenGameArt](https://opengameart.org/content/universal-animation-library-2): `universal_animation_library_2standard.zip`, 9,8 MB. Sul PC in `progetto\_librerie\UAL2\`. Non è nel repo del gioco.

- **Contenuto:** 43 clip e 65 ossa. Tra le clip civili: semina, raccolta, annaffiatura, camminata con carico, taglio legna, braccia conserte, lanterna, ringhiera. Ci sono anche colpi di spada, scudo, scivolata, arrampicata di 1 m.
- **Scheletro:** i nomi delle ossa sono diversi dal nostro manichino (`pelvis` invece di `DEF-hips`), ma le 53 ossa del manichino hanno tutte una corrispondente con stessa gerarchia e posa di riposo (scarto sotto 0,04°). Basta rinominare.
- **Prova:** manichino come controfigura (nel gioco non c'è ancora un modello di paesano), Godot 4.7.2, transizioni di 0,2 s.

| Criterio ([guida](../../design/art/guida-animazioni.md)) | Risultato |
|---|---|
| Rotazione massima in 1/60 s (limite 100°) | 17,1°: passa |
| Piedi nelle clip da fermo | scivolamento medio fino a 0,016 m/s; la semina arriva a 0,14 di media, da riguardare |
| Camminata con carico (0,66 m/s) | media 0,075 m/s, picchi fino a 0,72 |
| Da annaffiatura a camminata | i piedi strisciano per circa 36 cm in 0,2 s: **non passa** |

Prima di usarla nel gioco serve una clip di partenza oppure un aggancio dei piedi.

## Strumenti su GitHub, in ordine di valore

| Strumento | Cosa migliora da noi | Licenza, ultimo aggiornamento, compatibilità | Nota |
|---|---|---|---|
| [hi-godot/godot-ai](https://github.com/hi-godot/godot-ai) | Le sessioni sul PC guidano l'editor Godot (scene, controlli, errori) | MIT; 21/12/2026; Godot 4.7+, serve `uv` | Non richiede .NET, che era il motivo per cui Godot-MCP era rimandato ([claude-plugins.md](../third-party/claude-plugins.md)). Invia telemetria: spegnerla con `GODOT_AI_DISABLE_TELEMETRY=true`. Esegue codice di terzi sul PC: installarlo solo col sì di Valerio |
| [Maaack Input Remapping](https://godotengine.org/asset-library/asset/4051) | Schermata di rimappatura con impostazioni salvate, per l'idea accettata I-101; non ho trovato una schermata così in `src/` | MIT; versione 1.8.1 (pagina datata 09/12/2026); indicata per Godot 4.4 | Da provare su 4.7 e adattare al nostro stile |
| [DmitriySalnikov/godot_debug_draw_3d](https://github.com/DmitriySalnikov/godot_debug_draw_3d) | Vedere hitbox, raggi e percorsi delle creature mentre si gioca | MIT secondo l'Asset Library; versione 1.7.3 (04/04/2026); indicata per 4.4.1+ | Solo sviluppo; è compilato (GDExtension), da provare su 4.7.2 |

## Valutati e non proposti

- **[godot-material-footsteps](https://godotengine.org/asset-library/asset/4122)** (MIT): `player_sounds.gd` sceglie già il passo per superficie.
- **[shomykohai/quest-system](https://github.com/shomykohai/quest-system)** e **pandora** (MIT): missioni e dati di gioco sono già nostri; cambiarli costerebbe più di quanto dà.
- **[dreadpon/godot_spatial_gardener](https://github.com/dreadpon/godot_spatial_gardener)** (MIT, fermo da marzo 2025): la vegetazione ha già `src/levels/dressing` e l'instancer di Terrain3D.
- **[wojtekpil/Godot-Octahedral-Impostors](https://github.com/wojtekpil/Godot-Octahedral-Impostors)** (MIT): fermo dal 2021.
- **[Mwni/blender-animation-retargeting](https://github.com/Mwni/blender-animation-retargeting)**: GitHub non rileva una licenza; per UAL2 basta rinominare le ossa.
- **Skill Blender di EL4CTEO:** già installate.
- **Terrain3D, Jolt, Effekseer:** già decisi (D-054).

## Limiti

Ricerca per parole chiave con l'API di GitHub (repository aggiornati dopo marzo o aprile 2026, con filtri sulle stelle) e pagine web. Non ho provato nessuno degli strumenti della tabella e non ho letto il loro codice. Non ho controllato se gli add-on già installati hanno versioni nuove.

## Verifica delle fonti (22/12/2026)

| Affermazione | Esito | Fonte (titolo e indirizzo) | Nota o correzione |
| --- | --- | --- | --- |
| Godot AI: MIT, Godot 4.7+, senza .NET, telemetria disattivabile | confermato | [README](https://github.com/hi-godot/godot-ai) | |
| Maaack Input Remapping: MIT, 1.8.1 | confermato | [Asset Library](https://godotengine.org/asset-library/asset/4051) | |
| Debug Draw 3D: MIT, 1.7.3 | confermato | [Asset Library](https://godotengine.org/asset-library/asset/1766) | GitHub non riconosce in automatico la licenza |
| Footsteps: MIT, 2.5.0 | confermato | [Asset Library](https://godotengine.org/asset-library/asset/4122) | |
| Licenze e date degli altri | confermato | API di ricerca di GitHub | Metadati del repository |
| UAL2: file, licenza, clip, misure | confermato | File scaricato e prova sul PC di Valerio | Misure della prova, non ripetute |

---

# Secondo giro: cielo, acqua, vento, foschia, fluidità e skill (22/12/2026)

Richiesta di Valerio. **Solo lettura:** non ho installato, eseguito né misurato niente. Ho letto pagine web, documentazione, metadati di GitHub e il nostro codice.

## Cielo, acqua, vento e foschia (per "Curare cielo, luce, acqua e vento")

Base di partenza: cielo, acqua e vento sono già shader nostri (`assets/art/shaders/`). Le [ultime catture](../../production/qa/evidence/atmosfera-4/README.md) dicono cosa stona: nuvole assenti o lisce, riflessi deboli, nebbia a chiazze.

| Proposta | Cosa risolve | Licenza e compatibilità | Cosa ho letto |
|---|---|---|---|
| **Nuvole a pennellata dentro `storybook_sky`**: texture di rumore dipinta con pennellate oblique e deformazione lenta lungo il vento, poi ritaratura della copertura a mezzogiorno | Nuvole che a Hollow Plains non si leggono | Nostro codice, nessuna dipendenza | Lo shader attuale |
| [gdquest-demos/godot-4-stylized-sky](https://github.com/gdquest-demos/godot-4-stylized-sky), solo come riferimento | Come animare nuvole stilizzate | Codice MIT; **texture e modelli CC BY-NC-SA 4.0: non copiarli** (vietano l'uso commerciale). Godot 4 | README e LICENSE |
| [Stylized Sky di Gotibo](https://godotshaders.com/shader/stylized-sky) | Nuvole con volume | MIT, Godot 4. Usa raymarching: più caro del nostro, sconsigliato | Pagina dello shader |
| **Riflesso planare solo sul lago**, a risoluzione ridotta e con maschera di culling: [KipJM/smart_planar_reflector](https://github.com/KipJM/smart_planar_reflector) | Torre e case che non si specchiano (il riflesso a schermo vede solo ciò che è in inquadratura) | **Licenza da controllare:** GitHub e scheda dicono MIT, il fondo della [scheda](https://godotassetlibrary.com/asset/shUkrr/smart-planar-reflector) dice AGPLv3. Dichiara Godot 4.0; non provato su 4.7.2. Disegna la scena una seconda volta: costo da misurare (oggi l'acqua prende 2,8 ms) | Scheda e metadati |
| **Vento anche per foschia, foglie che cadono e fumo** | `storybook_mist`, `vfx_leaf`, `vfx_fog_card` e `hearth_smoke` non leggono il vento comune `wind_field` | Nostro codice | Ricerca nel codice |
| **Nebbia in quota integrata** (`fog_height`, `fog_height_density` dell'Environment) al posto di parte delle card | Chiazze staccate dal terreno a Cedar Deep | Funzione di Godot; in `src/` non è usata ([Environment](https://docs.godotengine.org/en/4.7/classes/class_environment.html)). Effetto da provare | Ricerca nel codice |

## Fluidità (per "Migliorare grafica di alberi e terreni")

Il valore di 16-26 ms a Cedar Deep mi è stato riferito; non l'ho misurato e non l'ho trovato nei documenti. Le catture dell'atmosfera danno 10-11 ms su due viste, quindi il resto va cercato con il Visual Profiler di Godot prima di cambiare qualcosa.

Per gli scatti al primo effetto, dalla [documentazione di Godot](https://github.com/godotengine/godot-docs/blob/f2605221a4dac1b7dad3a6c363f192418552f4b6/tutorials/performance/pipeline_compilations.rst) (testo letto nella versione 4.4):

1. **Effetti creati al momento** (`GPUParticles3D.new()` in `combat_feedback.gd`, `hearth_fire.gd`, `interior_room.gd`, `rain_weather.gd`) possono scattare la prima volta. Rimedio: istanziarne una copia nascosta durante il caricamento. Non ho trovato nel codice un riscaldamento di questo tipo.
2. **Gli interni accendono la SSAO** (`interior_room.gd`), che è tra le funzioni che fanno compilare nuove pipeline se compaiono a gioco avviato. Anche `ReflectionProbe` e il cambio di MSAA lo sono: vanno presenti già nel primo caricamento.
3. **Controllo:** nel debugger guardare i contatori `Surface` e `Draw` mentre si entra in una casa e al primo colpo.
4. **Shader Baker** quando ci sarà un preset di esportazione.

[gamespice-platform/profiler](https://github.com/gamespice-platform/profiler) (MIT, 3 stelle) registra gli scatti e può girare senza finestra. È molto poco usato: prima basta il profiler di Godot.

## Skill per Claude

Niente da aggiungere adesso. GodotPrompter è [già valutato](../third-party/claude-plugins.md) e le skill utili sono copiate (ora dichiara di aver controllato gli esempi su 4.7.2). Le skill Blender di EL4CTEO sono installate; [arjun988/blender-skills](https://github.com/arjun988/blender-skills) (MIT) copre gli stessi temi. [effekseer-vfx-skill](https://github.com/kanaworksai-hue/effekseer-vfx-skill) (MIT) serve solo se si adotta Effekseer, oggi non installato (D-054).

## Limiti del secondo giro

Ricerca per parole chiave; non ho letto il codice dei progetti citati. Le date e le stelle vengono dall'API di ricerca di GitHub del 22/12/2026.

## Verifica delle fonti del secondo giro (22/12/2026)

| Affermazione | Esito | Fonte (titolo e indirizzo) | Nota o correzione |
| --- | --- | --- | --- |
| Cielo GDQuest: codice MIT, grafica CC BY-NC-SA 4.0 | confermato | [LICENSE](https://github.com/gdquest-demos/godot-4-stylized-sky/blob/main/LICENSE) | |
| Stylized Sky: MIT, raymarching | confermato | [godotshaders](https://godotshaders.com/shader/stylized-sky) | |
| Riflettore planare: MIT | variante | [scheda](https://godotassetlibrary.com/asset/shUkrr/smart-planar-reflector), API di GitHub | La scheda cita anche AGPLv3: non usarlo finché non è chiarito |
| SSAO, ReflectionProbe, MSAA ed effetti istanziati tardi possono causare scatti | confermato | [sorgente della documentazione](https://github.com/godotengine/godot-docs/blob/f2605221a4dac1b7dad3a6c363f192418552f4b6/tutorials/performance/pipeline_compilations.rst) | Testo 4.4; la pagina 4.7 non si è caricata |
| Profiler GameSpice: MIT | confermato | API di ricerca di GitHub | Funzioni dalla sola descrizione |


---

# Terzo giro: skill di Claude e software open source (22/12/2026)

Richiesta di Valerio. Solo lettura di schede e README: non ho installato né provato niente di quanto segue. Il movimento da video ha un documento suo: [mocap-da-video-2026-12.md](mocap-da-video-2026-12.md). Spazio su disco: per le skill sono pochi MB di testo; per gli altri non dichiarato salvo dove indicato.

| Candidato | Cosa risolve | Licenza | Godot 4.7.2 | Giudizio |
| --- | --- | --- | --- | --- |
| [uzairdeveloper223/mixabridge](https://github.com/uzairdeveloper223/mixabridge) | retargeting in blocco di clip Mixamo dentro l'editor | MIT | dichiara 4.4+, da provare | utile solo se si usano clip Mixamo (termini Mixamo da controllare) |
| [michaltomczykowski/godot-ai-animation-toolkit](https://github.com/michaltomczykowski/godot-ai-animation-toolkit) | creare e correggere clip e AnimationTree con un agente | MIT | richiede Godot AI, non installato | da valutare insieme a Godot AI, se Valerio lo approva |
| [atelico/gdstyle](https://github.com/atelico/gdstyle) | lint e formattazione GDScript in un solo binario, più veloce da installare | MIT | 4.x | non serve: `gdscript-lint.yml` c'è già |
| [ndragun92/gamedev-craft](https://github.com/ndragun92/gamedev-craft) | skill di revisione, con 60 lezioni da due giochi da browser | MIT | non specifica per Godot | solo la skill di audit è interessante, da leggere prima di copiarla |
| [bgrenat/godot-game-dev-studio](https://github.com/bgrenat/godot-game-dev-studio) | raccolta di skill Godot 4.7 | LGPL-3.0 | 4.7+ | no: raccoglie skill che abbiamo già |
| [Glade-tool/glade-mcp](https://github.com/Glade-tool/glade-mcp) | guida l'editor Godot via MCP | MIT, con servizio cloud | 4.3+ | no: Godot AI è la scelta più semplice se serve |
| [hdrsniped/octahedral-impostor-lod-godot](https://github.com/hdrsniped/octahedral-impostor-lod-godot) | impostor per alberi lontani | nessuna licenza rilevata | da controllare | non usare senza licenza |

**Controlli più rapidi senza installare nulla:** la CI importa le texture ridotte (`tools/ci/shrink_textures.gd`). Lo stesso trucco va usato nelle prove locali: l'import a piena risoluzione senza scheda video supera l'ora.

## Verifica delle fonti del terzo giro (22/12/2026)

| Affermazione | Esito | Fonte (titolo e indirizzo) | Nota o correzione |
| --- | --- | --- | --- |
| Licenze dei repository in tabella | confermato | API di ricerca di GitHub | metadati, non letti i file di licenza |
| Funzioni dichiarate | confermato | README di ciascun repository, collegati sopra | dichiarazioni degli autori, non provate |

Skill usate: `verifica-fonti`.
