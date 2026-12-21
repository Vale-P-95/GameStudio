# Basajaun fedele: colori del render contro le viste (CIEDE2000)

Render: render_views.py, luce neutra (Khronos PBR Neutral, look None, sole caldo 1,2 in alto a sinistra), stessa inquadratura delle viste. Soglia ≤5.

## Vista di fronte

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| volto | 152, 101, 75 | 159, 101, 69 | 2.4 | +0.8 | +5.1 | 0.96, 1.00, 1.09 |
| barba | 90, 58, 42 | 94, 57, 33 | 3.1 | +0.1 | +5.8 | 0.95, 1.03, 1.26 |
| tunica | 82, 54, 37 | 82, 50, 27 | 3.1 | -1.3 | +5.4 | 1.00, 1.09, 1.40 |
| mantello | 84, 63, 54 | 88, 61, 46 | 3.3 | -0.3 | +5.0 | 0.96, 1.03, 1.18 |
| gambe | 62, 39, 26 | 61, 35, 17 | 2.8 | -1.4 | +4.4 | 1.01, 1.12, 1.56 |
| mano | 157, 103, 78 | 162, 103, 69 | 2.7 | +0.5 | +5.2 | 0.97, 1.00, 1.12 |

## Vista di retro

| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |
| --- | --- | --- | --- | --- | --- | --- |
| trecce | 76, 50, 36 | 78, 46, 26 | 3.3 | -1.2 | +5.6 | 0.98, 1.09, 1.40 |
| mantello_retro | 79, 52, 37 | 80, 49, 29 | 2.9 | -0.8 | +5.1 | 0.98, 1.07, 1.31 |
| gambe | 92, 65, 51 | 86, 55, 34 | 4.3 | -4.2 | +5.2 | 1.07, 1.20, 1.48 |

ΔL* negativo = render più scuro; ΔC* negativo = render meno saturo. Tutte le zone ≤5 (max 4,3, gambe dal retro). Il render è un poco più saturo nei bruni (ΔC* ≈ +5) e un poco più freddo di blu (guadagno B 1,1–1,5 sui toni scuri): resta sotto soglia, non l'ho corretto.

Zona mano: sul render la mano sta più in fuori che nella vista (geometria della base), misurata con --render-zone 0.225,0.58,0.255,0.62.
