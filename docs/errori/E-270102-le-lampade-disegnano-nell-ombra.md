# E-270102-le-lampade-disegnano-nell-ombra: Le lampade disegnano nell'ombra anche i livelli che non si vedono

**Data:** 02/01/2027

**Sessione:** Trovare altri sprechi, dalle ombre al tramonto

**Cosa è successo:** Con le felci della PR 1073 la banchina al tramonto è passata da 12 a 16 milioni di triangoli e da 60 a 55 fps, pur essendo piante piccole e lontane.

**Causa:** Nel codice di Godot 4.7.2 (`_light_instance_update_shadow`) le lampade a punto non guardano `visibility_range`: disegnano tutti i livelli insieme. E un solo materiale con `TIME` nel cubo attorno alla lampada la fa ridisegnare per intero a ogni fotogramma.

**Impatto:** 4,5 milioni di triangoli a fotogramma alla banchina, 6 alla porta.

**Soluzione:** `LanternShade`: le piante nel raggio prestano alle lanterne una sola sagoma ferma. Senza, il test `test_narrows_lantern_shade.gd` fallisce.

**Regola nata:** Vicino a una lampada con ombra niente materiali con `TIME` nella sua ombra, e un solo livello per oggetto. Il raggio è un cubo, non una sfera.

**Stato:** Risolto
