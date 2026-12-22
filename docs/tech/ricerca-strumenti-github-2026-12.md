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
