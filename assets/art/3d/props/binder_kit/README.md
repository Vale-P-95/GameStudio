# Oggetti del rilegatore (tavole 76-79)

38 oggetti costruiti in Blender via script, senza crediti, dalle tavole approvate 76 (munizioni), 77 (cinture, borse e medicine),
78 (materiali e campo) e 79 (banco e rastrelliere). Superfici 4K condivise con le armi (`../../weapons/surfaces/`).

- **Rifarli:** `python build_binder_kit.py <cartella> [nomi]` in `../../weapons/scripts/`, poi `link_weapon_materials.py` collega i materiali.
- **Misure:** in metri, origine a terra al centro, fronte verso +Z.
- **`weapon_chest` e `weapon_chest_lid`:** la cassa lunga delle armi, con il coperchio a parte perché si apra nel gioco (cerniera in
  `WeaponSpot.HINGE`). Riusa assi, ferri e scandole della cassa delle munizioni della tavola 76.
- **Nel gioco:** `WeaponSpot` (armi da trovare e casse) e `WeaponStall` (bottega), `design/mechanics/armi-oggetti-valuta.md` §15.
- **Confronto con le tavole:** `production/qa/evidence/armi-regionali/`.
