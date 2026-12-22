# Model lab: Godot mostra il modello come Blender?

Controllo da fare **prima di unire ogni modello 3D** (personaggi, creature, armi, prop). Nasce dal volto di Wren: in Blender era corretto, nelle foto di Godot no.

```
python3 tools/godot/model_lab/model_lab.py modello.glb --out cartella [--focus X Y Z --size M] [--yaws 0,40]
```

Scrive `confronto.jpg` (Blender e Godot, stessa camera e stessa luce neutra), `tre_luci.jpg` (mattino, ombra di mezzogiorno, tramonto) e `misure.json`. Esce con codice 1 se una misura supera il limite. Le opzioni sono nell'intestazione dello script.

| Misura | Cosa dice | Limite |
| --- | --- | --- |
| `media` | distanza media di colore, su 255 | 16 |
| `macchie` | la distanza nelle zone peggiori | 42 |

I limiti sono tarati su teste senza vestito. Colletti e cappucci fanno ombra in modo diverso nei due programmi, quindi un modello vestito può superare `macchie` senza difetti: si guarda l'immagine.

`godot_forward.sh <argomenti di Godot>` avvia qualunque scena con il renderer del gioco (Forward+), anche in cloud senza scheda grafica (serve `mesa-vulkan-drivers`).

## Cause trovate, e rimedio

| Cosa si vede in Godot | Causa | Rimedio |
| --- | --- | --- |
| Pelle bruciata, ombre a macchie dure | Foto fatte con il renderer Compatibility, che il gioco non usa | Solo Forward+: `godot_forward.sh` |
| Puntini e linee scure o chiare da lontano | Texel vuoti fuori dalle isole UV, mescolati dalle mipmap | `tools/blender/pad_textures.py` dopo ogni modifica alle texture |
| Sopracciglia e naso sporchi da lontano | Viso diviso in migliaia di isole UV minuscole | Il viso in una sola isola (`face_island.py` di Wren) |
| Pelle lucida e biancastra | `Specular Tint` a 2 nelle basi Hunyuan | Riportarlo a 1 prima dell'export |
| Pezzi neri | Colori per vertice a zero (`COLOR_0`) nelle mesh unite | Togliere quegli attributi prima dell'export |
| Macchie nere fra le dita e nelle pieghe, con ogni luce | Normal map con direzioni che puntano dentro la superficie | Correzione in fondo a `fix_hands.py` di Wren |
