# Audit dei livelli (23/12/2026), senza misure sul PC

Strumento: `tools/audit/audit_livelli.sh`. Stampa osservazioni, non verdetti: non fallisce la CI.

## Cosa risulta

1. **Texture non compresse (6 file 3D).** Quattro mappe di Wren (`T_Wren_BC_*`, `char_wren_v01_T_Wren_BC`) e due mappe di Hollow Plains (`interior_window_cookie`, `interior_wear_noise`) sono importate senza compressione (`compress/mode=0`). Passarle a memoria compressa riduce la VRAM di 4-6 volte, ma cambia i pixel: per la regola di Valerio serve la sua approvazione. Non le ho cambiate.
2. **Texture non misurabili da qui.** Nel checkout i file di immagine sono puntatori Git LFS: le dimensioni in pixel non si leggono senza scaricarle. La stima di VRAM per livello va fatta sul PC o dopo un `git lfs pull` mirato.
3. **Modelli creati da script senza distanza di visibilità.** Circa 19 file creano `MeshInstance3D` senza `visibility_range_end`, tra cui `stillmere_world.gd` ed `eight_vales_world.gd`. Aggiungere una distanza cambia l'aspetto a distanza (il fade può comparire come pop-in): è una modifica visiva, quindi richiede misura e immagini prima e dopo. Non l'ho fatta.
4. **Ombre accese poche.** Solo due file accendono `shadow_enabled` (`stillmere_world.gd`, `hearth_fire.gd`). Il numero di luci più alto è in `interior_room.gd` (7 luci) e in `day_night_cycle.gd` (5), ma le loro ombre non sono accese: nessun guadagno da togliere qui.
5. **Oggetti ripetuti già raggruppati.** `land_dressing.gd` (21 MultiMesh), `draw_distance.gd`, `grass_ring.gd`, `object_placer.gd` e `cliff_dressing.gd` usano già MultiMeshInstance3D per la vegetazione. Il raggruppamento è fatto.

## Cosa non ho fatto, e perché

- Nessuna modifica al gioco: i punti 1 e 3 cambiano l'aspetto e vanno approvati e misurati.
- Il punto 2 richiede dati che il checkout non ha.

## Prossimo passo

Misurare sul PC la VRAM per livello (Eight Vales, Stillmere escluso, Cedar Deep, Hollow Plains) con i monitor di Godot, e confrontare l'elenco del punto 3 con quello che si vede davvero a distanza. Solo dopo, decidere quali distanze aggiungere, con immagini prima e dopo.
