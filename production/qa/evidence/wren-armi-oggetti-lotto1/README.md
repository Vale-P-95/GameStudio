# Prove: armi e oggetti, primo lotto (21/12/2026)

| File | Cosa mostra |
| --- | --- |
| `01-armi-concept-e-render.jpg` | Tavola (sopra) e modello finale in Blender (sotto), vista di fronte, luce neutra |
| `02-oggetti-concept-e-render.jpg` | Lo stesso per i quattro consumabili |
| `03-armi-in-mano-godot.jpg` | Le quattro armi in mano a Wren in Godot 4.7.2: riposo sopra, attacco sotto |
| `04-oggetti-in-mano-godot.jpg` | I quattro oggetti nella mano libera, a metà del gesto d'uso |

Godot gira in un contenitore senza GPU (renderer Compatibility): la luce del gioco sarà diversa. Oltre a questi scatti sono passati i test `tests/unit/equipment` e `tests/unit/data`.

## Colori contro la tavola

Zone lette con `color_check.py` sulla vista di fronte. Soglia dello standard: ΔE00 fino a 5 buono, oltre 8 da correggere.

### serpent_blade

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| lama | 138, 153, 160 | 144, 159, 164 | 1.8 | +2.0 | -0.4 | 0.96, 0.97, 0.98 |
| legatura | 156, 127, 101 | 182, 149, 119 | 7.8 | +8.7 | +2.4 | 0.86, 0.85, 0.85 |

### marsh_fork

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| manico | 149, 96, 58 | 154, 104, 61 | 3.5 | +2.7 | +0.5 | 0.97, 0.92, 0.96 |
| legatura | 116, 56, 37 | 104, 45, 27 | 3.6 | -4.7 | +0.5 | 1.12, 1.26, 1.38 |
| ferro | 92, 80, 76 | 90, 77, 75 | 1.3 | -1.0 | -0.3 | 1.03, 1.03, 1.01 |

### mill_pestle

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| legno_sx | 119, 51, 35 | 105, 40, 28 | 3.9 | -4.9 | -1.1 | 1.13, 1.29, 1.25 |
| legno_dx | 103, 44, 29 | 111, 44, 31 | 1.9 | +1.5 | +2.8 | 0.93, 0.99, 0.93 |
| manico | 148, 93, 57 | 133, 86, 48 | 4.2 | -3.9 | -1.8 | 1.11, 1.08, 1.18 |
| cuoio | 87, 50, 36 | 95, 40, 31 | 5.6 | -1.4 | +8.1 | 0.92, 1.26, 1.16 |

### needle_cutter

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| ago | 182, 180, 180 | 179, 177, 177 | 0.8 | -1.1 | +0.1 | 1.02, 1.02, 1.02 |
| avorio | 232, 206, 171 | 234, 207, 170 | 0.6 | +0.3 | +1.1 | 0.99, 1.00, 1.01 |

### herb_remedy

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| smalto | 82, 79, 43 | 99, 100, 56 | 7.1 | +8.0 | +3.2 | 0.83, 0.80, 0.76 |
| tela | 217, 185, 149 | 200, 179, 157 | 5.2 | -3.1 | -8.5 | 1.09, 1.04, 0.96 |
| foglia | 108, 121, 52 | 108, 122, 54 | 0.4 | +0.2 | -0.2 | 1.00, 0.99, 0.97 |

### snare

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| paletto | 111, 51, 28 | 112, 57, 29 | 2.5 | +1.4 | -1.1 | 0.99, 0.90, 0.97 |
| corda | 147, 102, 65 | 143, 95, 45 | 4.4 | -2.5 | +7.2 | 1.03, 1.07, 1.44 |
| cuoio | 90, 41, 25 | 90, 35, 14 | 2.5 | -1.6 | +5.3 | 1.00, 1.19, 1.72 |
| testa | 99, 82, 72 | 107, 89, 80 | 2.8 | +3.1 | -0.5 | 0.93, 0.92, 0.89 |

### colour_pellets

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| sacca | 176, 99, 47 | 167, 98, 39 | 3.4 | -1.7 | -0.3 | 1.06, 1.01, 1.21 |
| rossa | 222, 84, 45 | 222, 89, 32 | 3.8 | +0.8 | +3.2 | 1.00, 0.95, 1.42 |

### hot_broth

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| feltro | 69, 73, 83 | 62, 74, 85 | 3.7 | -0.2 | +1.6 | 1.11, 0.99, 0.98 |
| lana | 240, 210, 164 | 229, 207, 171 | 3.4 | -1.5 | -6.4 | 1.05, 1.01, 0.96 |
| rame | 205, 124, 75 | 211, 133, 76 | 3.4 | +2.8 | +1.4 | 0.97, 0.93, 0.99 |
| onda | 63, 120, 98 | 37, 116, 92 | 3.6 | -2.4 | +5.6 | 1.71, 1.03, 1.07 |
