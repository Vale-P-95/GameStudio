# Texture solo quando servono: stato al 25/12/2026, 15:45 UTC

Lavoro in pausa per i consumi. Codice in `prototypes/flusso-texture/` (ramo `claude/project-thread-supmeb`), **spento nel gioco**. Nessuna pull request aperta: mancano primo piano, controllo indipendente e scheda.

## Cedar Deep con Wren e le armi: prima parte riuscita
Cloud, 960x540, stesso fotogramma fermo, tetto 1024 MB ([tavola](../../prototypes/flusso-texture/terra-vera/confronto.jpg): a sinistra tutto caricato, a destra con il flusso).

| Vista | Texture | Tutta la memoria video | Differenza massima (0-255) |
|---|---|---|---|
| Strada del villaggio, Wren di spalle | 2692 → 1451 MB (-46%) | 3333 → 2092 MB | 6, nessun punto sopra 8 |
| Masso con radici | 2692 → 1448 MB | 3333 → 2089 MB | 2 |
| Masso da vicino | 2692 → 1384 MB | 3333 → 2025 MB | 0 |

- La parte che il flusso governa (173 texture) scende da 1724 a 416-483 MB. 33 texture non sono riconosciute e restano intere.
- **Non misurati:** millisecondi sulla GTX 1660 Super, memoria in QHD (serviranno livelli più fini, quindi più memoria), cammino a 5 m/s su questa terra. Il primo conteggio degli oggetti dura 24 s nel cloud: per il gioco va fatto a pezzi o in caricamento.
- I numeri dei giri del 24-25/12 (3933 → 3232 MB) non valgono: contenevano immagini non compresse.

## Trovato per strada (segnalato alla sessione "Correggere bug e crash di memoria video")
1. **Solo su una copia nuova (cloud, CI):** al primo import sei `.glb` di Wren e delle armi chiudono dentro 46 immagini non compresse, circa 2 GB. Sul PC di Valerio non succede (controllate le dimensioni). Rimedio provato: dopo `pack_textures` e un import, cancellare i `.md5` dei sei `.glb`, fare `touch` sui `.glb`, rilanciare l'import.
2. **Anche sul PC:** 32 texture in BC7 senza mipmap (22 di Cedar Deep, 10 di Wren): sfarfallano in lontananza e il flusso non può alleggerirle.

## Godot 4.8: conclusione
**Restare alla 4.7.2 e tenere la nostra tecnica.** Dettagli e misure in `prototypes/flusso-texture/godot-48/README.md`. La scelta è di Valerio.
- Lo streaming della 4.8 è sperimentale e arriva in ritardo: a 9 m/s 57 fotogrammi sfocati su 466, contro 1 del nostro; con tetto 256 MB arriva a 273.
- **Shader:** 28 su 94 non nominano `UV` e vanno controllati; quelli in coordinate del mondo vogliono una riga che la 4.7 non accetta.
- **Terreno:** gli array di texture di Terrain3D non sono seguiti; il disegno di Terrain3D sulla 4.8 non è stato verificato.
- **Addon:** LimboAI 1.8.1 è dichiarata fino alla 4.7, serve la 1.9. Tutte le texture vanno reimportate.
- **Insieme:** ha senso solo se un giorno si passa alla 4.8 per altri motivi. Il motore potrebbe allora sostituire `livelli/` per gli oggetti; terreno e pagine oltre il 4K resterebbero nostri.

## Prossimi passi
1. **Primo piano con più dettaglio.** Il masso 8K (2K di oggi + due livelli calcolati) è già scritto: `terra-vera/beyond_4k.sh make` (7 minuti, risultato in `/tmp`, da rifare se il contenitore è nuovo), poi `on`, poi `run.sh shots cedar_deep <cartella> masso_vicino`, poi `off`. **`on` e `off` non sono mai stati eseguiti.** Le viste vanno ritoccate: in `masso_wren` Wren non si vede, in `masso_vicino` la camera va avvicinata alla pietra. Limite noto: il dettaglio calcolato non si ripete ai bordi della piastrella da 3,4 m, si può vedere una giunta.
2. Una o due viste a 2560x1440 e il cammino (`run.sh walk`).
3. Controllo indipendente della resa, scheda e riga in `docs/TECNICHE.md`, pull request, risultato a Valerio con una sola tavola.
4. Solo per la versione finale: misura in QHD sul PC, da chiedere alla sessione "Eliminare scatti, pop-in e lampi".

## Per ripartire
- `run.sh list|shots|walk cedar_deep <cartella> [viste] [MB]`, poi `compare.py <cartella> cedar_deep`. Un giro di tre viste dura circa 9 minuti.
- Contenitore nuovo: `python3 tools/pipelines/lfs_cache.py prendi 'assets/art/3d/**' 'assets/art/environments/**' 'assets/art/creatures/leshy/**' 'assets/art/textures/**' 'assets/ui/**'`, `git lfs checkout 'assets/**'`, import, BC7 con `pack_textures.gd` sulle sole texture elencate da `list`, poi il rimedio del punto 1. `.gdignore` temporanei nelle altre terre e in `library3d` accorciano l'import. Comprimere le texture 4K richiede circa mezz'ora.
- I `.import` cambiati dall'importazione non vanno in git.
- Prove passate oggi: `livelli/tests/test_policy.gd`, `bisogno/test_fixes.gd`, `test_scene.gd`, `test_bound.gd`.
