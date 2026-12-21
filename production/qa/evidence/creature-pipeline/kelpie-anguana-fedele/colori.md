# Kelpie e anguana fedeli: colori del render contro le viste (CIEDE2000)

Render: render_views.py con la stessa inquadratura delle viste, Khronos PBR Neutral, look None, sole caldo 0,9 da sinistra in alto e mondo 0,95 (con 1,2 e 1,0 il render era 4-6 L* più chiaro delle viste, che hanno luce piatta). Soglia ≤5.

## Kelpie (vista sinistra)

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| mantello | 125, 126, 126 | 129, 130, 128 | 1.6 | +1.5 | +0.6 | 0.97, 0.97, 0.98 |
| groppa | 127, 129, 130 | 133, 134, 133 | 2.0 | +2.0 | -0.1 | 0.96, 0.96, 0.97 |
| criniera | 56, 57, 44 | 58, 62, 44 | 3.5 | +1.9 | +3.7 | 0.97, 0.92, 1.01 |
| coda | 35, 39, 28 | 45, 51, 34 | 4.1 | +5.0 | +3.0 | 0.77, 0.78, 0.82 |
| muso | 135, 134, 133 | 148, 149, 146 | 5.2 | +5.4 | +1.1 | 0.91, 0.90, 0.91 |
| stinco | 141, 140, 140 | 135, 134, 134 | 2.0 | -2.1 | -0.2 | 1.04, 1.04, 1.04 |

## Anguana (vista di fronte e retro)

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| veste | 191, 177, 161 | 196, 181, 162 | 1.3 | +1.3 | +1.3 | 0.98, 0.98, 0.99 |
| manica | 109, 94, 82 | 109, 94, 81 | 0.9 | +0.2 | +0.8 | 1.00, 0.99, 1.01 |
| cintura | 118, 84, 45 | 138, 102, 60 | 6.9 | +7.6 | +1.3 | 0.85, 0.82, 0.75 |
| volto | 130, 107, 94 | 128, 104, 88 | 1.5 | -1.2 | +1.5 | 1.01, 1.03, 1.06 |
| capelli | 51, 40, 34 | 52, 42, 35 | 0.9 | +0.8 | +0.3 | 0.97, 0.96, 0.98 |
| zoccoli | 102, 93, 90 | 75, 65, 60 | 9.7 | -11.7 | +1.8 | 1.35, 1.43, 1.51 |
| capelli_retro | 45, 33, 27 | 45, 33, 26 | 0.8 | +0.1 | +0.9 | 0.98, 1.00, 1.05 |

Fuori soglia: **muso del kelpie 5,2** (render un poco più chiaro), **cintura dell'anguana 6,9** (la corda nel render prende il bordo illuminato della vista: più chiara di 7,6 L*), **zoccoli 9,7**: la zona della vista prende il riflesso chiaro dipinto sullo zoccolo e un filo di fondo, mentre nel render lo zoccolo è opaco e scuro come da canone (#3A2E24). Le altre dieci zone stanno tra 0,8 e 4,1.

Criniera, coda, muso e stinco del kelpie e cintura dell'anguana sono misurati con --render-zone: nel render la geometria della base sta qualche pixel più in alto o più in dentro.
