# Volto: quattro versioni dei materiali

Prova a sé, fuori dal gioco: lo stesso volto di Wren con materiali normali di Godot, pelle realistica di Godot, Human Shaders originale e la nostra copia corretta.

- `prova.gd` ha tre modi, dopo `--`: `foto`, `misura`, `video`.
- `intero.tscn` prova il personaggio intero con scheletro, con i capelli a parte: `foto` o `misura`. Il modello si esporta con `tools/blender/wren/corpo/esporta_intero.py`; il pacchetto completo è nei file del progetto, `wren/volto-materiali/intero/` (quattro parti da unire in `p.zip`).
- `nostri/` contiene i nostri materiali. `wren_pelle_viva` e `wren_occhio_vivo` derivano da [Human Shaders](https://github.com/matmadness/humanshaders) di MatMADNESS, licenza MIT ([testo](nostri/LICENSE-HumanShaders)): la nota va conservata.
- Mancano di proposito la cartella `HumanShaders/` originale e la testa con le texture (`testa/`): stanno nei file del progetto, `wren/volto-materiali/`. La scansione Digital Emily del pacchetto non va usata: licenza non chiara.
