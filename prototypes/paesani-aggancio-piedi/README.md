# Prova: aggancio dei piedi nel passaggio da un'azione alla camminata

Scena usa e getta (22/12/2026), progetto Godot a sé: non fa parte del gioco.

- `prova.gd`: cinque clip civili di UAL2 sul manichino UAL1, con la mappa dei nomi delle ossa e le misure.
- `prova_v2.gd`: partenza dedicata `Farm_Watering` → `Walk_Carry_Loop` con piede agganciato e IK a due ossa.

Per eseguirla copia in questa cartella `manichino.glb` (`assets/art/3d/characters/mannequin/char_mannequin_ual_v01.glb`)
e `ual2.glb` (`UAL2_Standard.glb` della Universal Animation Library 2 Standard, CC0, non inclusa nel repo), poi:

    godot --path . prova_v2.tscn            # dopo
    godot --path . prova_v2.tscn -- prima   # vecchio crossfade da 0,2 s

Misure (punta del piede a terra, camminata di 4,5 s): strisciata da 77 cm a 4 cm, media da 0,13 a 0,007 m/s,
picco da 1,66 a 0,32 m/s. Nei primi 0,2 s da 36 cm a zero.

Limiti: vale per questo passaggio, con `Walk_Carry_Loop` su terreno piano. Arresto, curve, pendenze e altre pose
di partenza non sono fatti. La partenza dura 0,8 s (busto e braccia 0,6 s). `Farm_PlantSeed` scivola già dentro la clip.
