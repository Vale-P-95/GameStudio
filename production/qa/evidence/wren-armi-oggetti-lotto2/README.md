# Prove: armi e oggetti, secondo lotto (21/12/2026)

| File | Cosa mostra |
| --- | --- |
| `01-concept-e-render.jpg` | Tavola (sopra) e modello finale in Blender (sotto), vista di fronte, luce neutra |
| `02-armi-in-mano-godot.jpg` | Falcetto e Arpione in mano a Wren in Godot 4.7.2: riposo sopra, attacco sotto |
| `03-oggetti-in-mano-godot.jpg` | Pallottole a metà del gesto d'uso e Dardi verso la fine, nella mano libera |

Godot gira in un contenitore senza GPU (renderer Compatibility): la luce del gioco sarà diversa. Oltre a questi scatti sono passati i test `tests/unit/equipment` e `tests/unit/data`.

Il controllo della pipeline sui Dardi segnala 2 coppie di triangoli complanari sovrapposti su 14.000 (nessuno sfarfallio visto negli scatti). Nella mano libera la faretra dei Dardi finisce con le punte in basso, per via della presa comune a tutti gli oggetti rapidi: come scorta di munizioni sta meglio alla cintura.

Differenze note rispetto alle tavole: le Pallottole non hanno la linguetta in cuoio sul retro; i Dardi sono in una sola fila, hanno due listelli rossi per fianco invece di uno e sul retro una fascia di cuoio larga senza borchie.

## Colori contro la tavola

Zone lette con `color_check.py` sulla vista di fronte. Soglia dello standard: ΔE00 fino a 5 buono, oltre 8 da correggere.

### sickle

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| lama | 70, 59, 55 | 74, 62, 58 | 1.5 | +1.8 | +0.6 | 0.93, 0.94, 0.95 |
| ghiera | 72, 60, 55 | 65, 54, 48 | 2.2 | -3.0 | -0.3 | 1.12, 1.12, 1.13 |
| corda | 61, 68, 30 | 46, 56, 17 | 4.3 | -5.6 | +1.3 | 1.35, 1.21, 1.74 |
| legno | 176, 127, 84 | 180, 137, 92 | 3.6 | +3.1 | -1.8 | 0.98, 0.93, 0.91 |
| cuoio | 95, 44, 28 | 99, 45, 22 | 2.5 | +0.8 | +3.9 | 0.96, 0.98, 1.26 |

### harpoon

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| punta | 61, 62, 65 | 62, 66, 69 | 1.8 | +1.6 | +0.4 | 0.97, 0.94, 0.94 |
| corda | 98, 71, 45 | 91, 70, 43 | 3.0 | -0.9 | -1.3 | 1.07, 1.01, 1.04 |
| legno | 129, 112, 95 | 131, 117, 101 | 2.6 | +1.7 | -1.9 | 0.99, 0.96, 0.93 |
| impugnatura | 42, 50, 63 | 27, 34, 52 | 5.7 | -7.0 | +3.5 | 1.55, 1.45, 1.21 |
| calcio | 109, 85, 53 | 122, 92, 50 | 4.4 | +3.5 | +6.8 | 0.89, 0.92, 1.07 |

### clay_shot

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| grigia | 183, 153, 124 | 169, 148, 127 | 4.1 | -2.5 | -6.0 | 1.08, 1.03, 0.97 |
| rossa | 168, 93, 61 | 157, 84, 56 | 3.7 | -3.7 | -1.7 | 1.07, 1.11, 1.09 |
| bruna | 94, 61, 43 | 99, 58, 35 | 2.8 | -0.1 | +5.7 | 0.95, 1.04, 1.22 |
| paglia | 169, 119, 58 | 174, 109, 40 | 4.4 | -1.8 | +8.6 | 0.97, 1.09, 1.43 |
| fascia | 120, 116, 42 | 119, 112, 34 | 1.9 | -1.3 | +1.9 | 1.01, 1.04, 1.24 |

### barbed_bolts

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| punta | 81, 71, 66 | 75, 66, 60 | 2.0 | -2.5 | -0.3 | 1.09, 1.08, 1.09 |
| filo | 142, 32, 11 | 129, 33, 13 | 2.7 | -2.7 | -6.2 | 1.11, 0.98, 0.87 |
| cuoio | 86, 50, 33 | 97, 57, 34 | 3.3 | +3.3 | +3.7 | 0.89, 0.88, 0.97 |
| bronzo | 140, 90, 50 | 128, 81, 40 | 3.8 | -4.2 | +0.1 | 1.10, 1.12, 1.27 |
| listello | 151, 51, 26 | 131, 38, 16 | 4.8 | -5.9 | -2.8 | 1.15, 1.32, 1.59 |
| asta | 159, 91, 51 | 143, 86, 47 | 3.8 | -3.3 | -4.2 | 1.11, 1.05, 1.08 |
