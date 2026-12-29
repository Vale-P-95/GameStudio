# Giro delle misure

| Misura | Esito | Commit | Driver | Durata | Scheda prima e dopo |
|---|---|---|---|---|---|
| Occlusion culling, piante basse, pini e ombre meno morbide, QHD | riuscita | d881713b1 | 621.47 | 686 s | 34 → 51 °C |
| Porto di oggi, QHD | riuscita | d881713b1 | 621.47 | 136 s | 45 → 71 °C |
| Porto di oggi senza i danni della PR 932, QHD | riuscita | f81826544 | 621.47 | 150 s | 52 → 70 °C |
| Porto di oggi, Full HD | riuscita | d881713b1 | 621.47 | 91 s | 52 → 74 °C |

---

## Costo del porto a 2560 × 1440

Scheda: NVIDIA GeForce GTX 1660 SUPER. Qualità alta, Wren con le armi.
Driver: NVIDIA 32.0.16.2147. V-sync: spento. Limite di fps: 0. Scala 3D 100% dove non è scritto altro.
Scheda a fine misura: al più 81 °C, mai sotto 1815 MHz. Pause per raffreddarla: 124 s.
Voci che nel porto non ci sono: nessuna.

### Mezzogiorno, x-12.0_y23.0_z-52.0_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 32.14 | – | 32.31 | 33.79 | 6.24 | 3005 | 2560 × 1440 |
| senza bordi sfumati dei pini | 23.98 | 8.16 | 24.16 | 25.41 | 6.24 | 3005 | 2560 × 1440 |
| senza ombre un po' meno morbide | 28.16 | 3.97 | 28.34 | 29.99 | 6.24 | 3005 | 2560 × 1440 |
| senza ombre dei pini | 31.72 | 0.41 | 31.90 | 32.98 | 6.19 | 3005 | 2560 × 1440 |
| senza occlusion culling | 32.18 | -0.05 | 32.35 | 33.33 | 6.40 | 3005 | 2560 × 1440 |
| senza ombre intere delle piante basse | 32.35 | -0.21 | 32.53 | 33.34 | 7.37 | 3005 | 2560 × 1440 |

### Mezzogiorno, x3.9_y23.0_z-52.1_verso93

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 21.63 | – | 21.81 | 23.59 | 3.60 | 3005 | 2560 × 1440 |
| senza bordi sfumati dei pini | 15.90 | 5.74 | 16.06 | 17.16 | 3.60 | 3002 | 2560 × 1440 |
| senza ombre un po' meno morbide | 19.14 | 2.49 | 19.32 | 20.40 | 3.60 | 3002 | 2560 × 1440 |
| senza ombre dei pini | 21.64 | -0.01 | 21.78 | 23.96 | 3.54 | 3002 | 2560 × 1440 |
| senza occlusion culling | 21.80 | -0.16 | 21.97 | 23.22 | 3.71 | 3005 | 2560 × 1440 |
| senza ombre intere delle piante basse | 21.82 | -0.19 | 21.99 | 23.33 | 3.92 | 3002 | 2560 × 1440 |

### Mezzogiorno, x25.5_y5.0_z-12.9_verso180

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 16.53 | – | 16.70 | 17.17 | 4.98 | 3002 | 2560 × 1440 |
| senza ombre un po' meno morbide | 15.06 | 1.47 | 15.22 | 16.52 | 4.98 | 3002 | 2560 × 1440 |
| senza bordi sfumati dei pini | 16.52 | 0.01 | 16.70 | 17.12 | 4.98 | 3002 | 2560 × 1440 |
| senza ombre dei pini | 16.56 | -0.03 | 16.73 | 17.85 | 4.98 | 3002 | 2560 × 1440 |
| senza ombre intere delle piante basse | 16.58 | -0.05 | 16.75 | 17.09 | 4.98 | 3002 | 2560 × 1440 |
| senza occlusion culling | 17.31 | -0.78 | 17.47 | 18.34 | 5.82 | 3002 | 2560 × 1440 |

### Mezzogiorno, x19.0_y3.5_z-4.2_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 16.85 | – | 17.02 | 18.09 | 4.36 | 3002 | 2560 × 1440 |
| senza ombre un po' meno morbide | 15.36 | 1.49 | 15.52 | 16.91 | 4.36 | 3002 | 2560 × 1440 |
| senza ombre dei pini | 16.83 | 0.02 | 16.99 | 17.60 | 4.35 | 3002 | 2560 × 1440 |
| senza ombre intere delle piante basse | 16.84 | 0.01 | 17.01 | 18.03 | 4.39 | 3002 | 2560 × 1440 |
| senza bordi sfumati dei pini | 16.84 | 0.01 | 17.01 | 17.92 | 4.36 | 3002 | 2560 × 1440 |
| senza occlusion culling | 17.53 | -0.68 | 17.70 | 18.53 | 5.11 | 3002 | 2560 × 1440 |

### Mezzogiorno, x17.3_y10.5_z-29.8_verso0

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 18.43 | – | 18.66 | 19.98 | 4.97 | 3008 | 2560 × 1440 |
| senza ombre un po' meno morbide | 16.97 | 1.46 | 17.20 | 18.21 | 4.97 | 3010 | 2560 × 1440 |
| senza ombre dei pini | 18.31 | 0.12 | 18.55 | 19.47 | 4.85 | 3010 | 2560 × 1440 |
| senza bordi sfumati dei pini | 18.39 | 0.03 | 18.62 | 19.86 | 4.97 | 3010 | 2560 × 1440 |
| senza ombre intere delle piante basse | 18.76 | -0.33 | 19.00 | 20.06 | 5.99 | 3010 | 2560 × 1440 |
| senza occlusion culling | 18.96 | -0.54 | 19.25 | 20.52 | 5.62 | 3010 | 2560 × 1440 |

### Mezzogiorno, x34.0_y3.5_z-14.5_verso0

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 18.54 | – | 18.75 | 20.13 | 6.34 | 3016 | 2560 × 1440 |
| senza ombre un po' meno morbide | 17.02 | 1.52 | 17.27 | 18.42 | 6.34 | 3016 | 2560 × 1440 |
| senza ombre dei pini | 18.42 | 0.12 | 18.65 | 19.86 | 6.26 | 3016 | 2560 × 1440 |
| senza bordi sfumati dei pini | 18.66 | -0.12 | 18.89 | 20.13 | 6.34 | 3016 | 2560 × 1440 |
| senza ombre intere delle piante basse | 18.94 | -0.40 | 19.22 | 24.75 | 7.41 | 3016 | 2560 × 1440 |
| senza occlusion culling | 19.35 | -0.81 | 19.60 | 20.79 | 7.31 | 3016 | 2560 × 1440 |

### Mezzogiorno, x16.5_y3.5_z-14.0_verso0

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 16.57 | – | 16.74 | 17.29 | 6.11 | 3016 | 2560 × 1440 |
| senza ombre un po' meno morbide | 15.03 | 1.54 | 15.20 | 16.70 | 6.09 | 3016 | 2560 × 1440 |
| senza ombre dei pini | 16.35 | 0.22 | 16.52 | 18.79 | 6.03 | 3016 | 2560 × 1440 |
| senza bordi sfumati dei pini | 16.53 | 0.04 | 16.70 | 17.01 | 6.09 | 3016 | 2560 × 1440 |
| senza ombre intere delle piante basse | 16.86 | -0.28 | 17.02 | 17.87 | 7.22 | 3016 | 2560 × 1440 |
| senza occlusion culling | 17.76 | -1.18 | 18.00 | 19.27 | 7.41 | 3016 | 2560 × 1440 |

### Mezzogiorno, x18.0_y23.0_z-59.5_verso0

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 17.76 | – | 17.92 | 19.20 | 6.40 | 3016 | 2560 × 1440 |
| senza ombre un po' meno morbide | 16.25 | 1.51 | 16.41 | 17.47 | 6.40 | 3016 | 2560 × 1440 |
| senza ombre dei pini | 17.55 | 0.21 | 17.72 | 18.74 | 6.34 | 3016 | 2560 × 1440 |
| senza ombre intere delle piante basse | 17.62 | 0.14 | 17.79 | 18.68 | 6.41 | 3016 | 2560 × 1440 |
| senza bordi sfumati dei pini | 17.69 | 0.07 | 17.86 | 19.16 | 6.40 | 3016 | 2560 × 1440 |
| senza occlusion culling | 17.84 | -0.08 | 18.01 | 19.10 | 6.43 | 3016 | 2560 × 1440 |

### Tramonto, x-12.0_y23.0_z-52.0_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 36.33 | – | 36.51 | 37.77 | 8.51 | 3016 | 2560 × 1440 |
| senza bordi sfumati dei pini | 26.74 | 9.60 | 26.92 | 29.63 | 8.51 | 3016 | 2560 × 1440 |
| senza ombre un po' meno morbide | 31.66 | 4.68 | 31.83 | 32.83 | 8.51 | 3016 | 2560 × 1440 |
| senza ombre dei pini | 35.99 | 0.34 | 36.15 | 39.95 | 8.42 | 3016 | 2560 × 1440 |
| senza occlusion culling | 36.53 | -0.20 | 36.71 | 37.86 | 8.66 | 3016 | 2560 × 1440 |
| senza ombre intere delle piante basse | 37.22 | -0.88 | 37.39 | 39.51 | 10.78 | 3016 | 2560 × 1440 |

### Tramonto, x3.9_y23.0_z-52.1_verso93

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 24.40 | – | 24.57 | 26.21 | 4.55 | 3016 | 2560 × 1440 |
| senza bordi sfumati dei pini | 17.46 | 6.94 | 17.63 | 18.73 | 4.55 | 3016 | 2560 × 1440 |
| senza ombre un po' meno morbide | 21.64 | 2.75 | 21.78 | 24.80 | 4.55 | 3016 | 2560 × 1440 |
| senza ombre dei pini | 24.18 | 0.21 | 24.34 | 25.89 | 4.44 | 3016 | 2560 × 1440 |
| senza occlusion culling | 24.49 | -0.09 | 24.66 | 26.10 | 4.66 | 3016 | 2560 × 1440 |
| senza ombre intere delle piante basse | 24.66 | -0.26 | 24.83 | 26.30 | 5.26 | 3016 | 2560 × 1440 |

### Tramonto, x25.5_y5.0_z-12.9_verso180

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 23.92 | – | 24.09 | 25.34 | 17.68 | 3038 | 2560 × 1440 |
| senza ombre un po' meno morbide | 22.23 | 1.68 | 22.40 | 23.63 | 17.68 | 3038 | 2560 × 1440 |
| senza bordi sfumati dei pini | 23.97 | -0.05 | 24.13 | 25.79 | 17.68 | 3038 | 2560 × 1440 |
| senza ombre dei pini | 24.00 | -0.09 | 24.16 | 25.53 | 17.61 | 3038 | 2560 × 1440 |
| senza ombre intere delle piante basse | 24.48 | -0.56 | 24.64 | 25.92 | 18.90 | 3038 | 2560 × 1440 |
| senza occlusion culling | 24.78 | -0.86 | 24.96 | 26.36 | 18.52 | 3038 | 2560 × 1440 |

### Tramonto, x19.0_y3.5_z-4.2_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 19.44 | – | 19.61 | 21.14 | 5.99 | 3038 | 2560 × 1440 |
| senza ombre un po' meno morbide | 17.88 | 1.56 | 18.05 | 19.10 | 5.99 | 3038 | 2560 × 1440 |
| senza ombre dei pini | 19.33 | 0.11 | 19.50 | 20.68 | 5.99 | 3038 | 2560 × 1440 |
| senza bordi sfumati dei pini | 19.40 | 0.04 | 19.58 | 20.76 | 5.99 | 3038 | 2560 × 1440 |
| senza ombre intere delle piante basse | 19.49 | -0.05 | 19.66 | 21.04 | 6.06 | 3038 | 2560 × 1440 |
| senza occlusion culling | 20.27 | -0.83 | 20.57 | 35.56 | 6.74 | 3038 | 2560 × 1440 |

### Tramonto, x17.3_y10.5_z-29.8_verso0

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 14.77 | – | 15.00 | 16.52 | 4.14 | 3038 | 2560 × 1440 |
| senza ombre un po' meno morbide | 14.54 | 0.23 | 14.77 | 16.12 | 4.14 | 3038 | 2560 × 1440 |
| senza ombre dei pini | 14.60 | 0.17 | 14.81 | 16.27 | 4.08 | 3038 | 2560 × 1440 |
| senza bordi sfumati dei pini | 14.70 | 0.07 | 14.93 | 16.41 | 4.14 | 3038 | 2560 × 1440 |
| senza ombre intere delle piante basse | 14.88 | -0.11 | 15.13 | 16.88 | 4.70 | 3038 | 2560 × 1440 |
| senza occlusion culling | 15.26 | -0.49 | 15.50 | 17.80 | 4.80 | 3038 | 2560 × 1440 |

### Tramonto, x34.0_y3.5_z-14.5_verso0

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 16.47 | – | 16.71 | 17.72 | 5.86 | 3038 | 2560 × 1440 |
| senza ombre un po' meno morbide | 16.31 | 0.16 | 16.53 | 17.55 | 5.86 | 3038 | 2560 × 1440 |
| senza ombre dei pini | 16.35 | 0.12 | 16.58 | 17.83 | 5.83 | 3038 | 2560 × 1440 |
| senza bordi sfumati dei pini | 16.48 | -0.02 | 16.71 | 17.67 | 5.86 | 3038 | 2560 × 1440 |
| senza ombre intere delle piante basse | 16.54 | -0.07 | 16.77 | 17.24 | 6.42 | 3038 | 2560 × 1440 |
| senza occlusion culling | 17.15 | -0.68 | 17.40 | 18.52 | 6.83 | 3038 | 2560 × 1440 |

### Tramonto, x16.5_y3.5_z-14.0_verso0

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 16.28 | – | 16.45 | 17.84 | 8.10 | 3038 | 2560 × 1440 |
| senza ombre dei pini | 16.05 | 0.24 | 16.21 | 17.72 | 8.08 | 3038 | 2560 × 1440 |
| senza ombre un po' meno morbide | 16.09 | 0.19 | 16.27 | 17.52 | 8.10 | 3038 | 2560 × 1440 |
| senza bordi sfumati dei pini | 16.26 | 0.03 | 16.42 | 17.56 | 8.11 | 3038 | 2560 × 1440 |
| senza ombre intere delle piante basse | 16.37 | -0.09 | 16.54 | 17.71 | 8.70 | 3038 | 2560 × 1440 |
| senza occlusion culling | 17.42 | -1.14 | 17.66 | 18.83 | 9.43 | 3038 | 2560 × 1440 |

### Tramonto, x18.0_y23.0_z-59.5_verso0

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 14.09 | – | 14.27 | 15.84 | 5.80 | 3038 | 2560 × 1440 |
| senza ombre un po' meno morbide | 13.88 | 0.22 | 14.05 | 15.56 | 5.80 | 3038 | 2560 × 1440 |
| senza ombre dei pini | 13.97 | 0.12 | 14.14 | 15.70 | 5.76 | 3038 | 2560 × 1440 |
| senza bordi sfumati dei pini | 14.03 | 0.07 | 14.19 | 15.60 | 5.80 | 3038 | 2560 × 1440 |
| senza ombre intere delle piante basse | 14.04 | 0.05 | 14.21 | 15.93 | 5.81 | 3038 | 2560 × 1440 |
| senza occlusion culling | 14.07 | 0.02 | 14.24 | 15.59 | 5.83 | 3038 | 2560 × 1440 |

---

## Costo del porto a 2560 × 1440

Scheda: NVIDIA GeForce GTX 1660 SUPER. Qualità alta, Wren con le armi.
Driver: NVIDIA 32.0.16.2147. V-sync: spento. Limite di fps: 0. Scala 3D 100% dove non è scritto altro.
Scheda a fine misura: al più 79 °C, mai sotto 1845 MHz. Pause per raffreddarla: 16 s.
Voci che nel porto non ci sono: nessuna.

### Mezzogiorno, x-12.0_y23.0_z-52.0_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 32.75 | – | 32.93 | 36.06 | 6.24 | 3005 | 2560 × 1440 |

### Mezzogiorno, x3.9_y23.0_z-52.1_verso93

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 21.92 | – | 22.09 | 24.47 | 3.60 | 3005 | 2560 × 1440 |

### Mezzogiorno, x25.5_y5.0_z-12.9_verso180

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 16.62 | – | 16.79 | 18.74 | 4.98 | 3005 | 2560 × 1440 |

### Mezzogiorno, x19.0_y3.5_z-4.2_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 16.83 | – | 17.00 | 18.40 | 4.36 | 3005 | 2560 × 1440 |

### Tramonto, x-12.0_y23.0_z-52.0_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 36.12 | – | 36.29 | 38.31 | 9.25 | 3002 | 2560 × 1440 |

### Tramonto, x3.9_y23.0_z-52.1_verso93

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 24.43 | – | 24.60 | 26.67 | 5.30 | 3002 | 2560 × 1440 |

### Tramonto, x25.5_y5.0_z-12.9_verso180

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 24.88 | – | 25.06 | 27.82 | 21.31 | 3032 | 2560 × 1440 |

### Tramonto, x19.0_y3.5_z-4.2_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 19.75 | – | 19.91 | 21.88 | 7.43 | 3032 | 2560 × 1440 |

---

## Costo del porto a 2560 × 1440

Scheda: NVIDIA GeForce GTX 1660 SUPER. Qualità alta, Wren con le armi.
Driver: NVIDIA 32.0.16.2147. V-sync: spento. Limite di fps: 0. Scala 3D 100% dove non è scritto altro.
Scheda a fine misura: al più 79 °C, mai sotto 1845 MHz. Pause per raffreddarla: 30 s.
Voci che nel porto non ci sono: nessuna.

### Mezzogiorno, x-12.0_y23.0_z-52.0_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 33.03 | – | 33.20 | 34.60 | 6.24 | 3003 | 2560 × 1440 |

### Mezzogiorno, x3.9_y23.0_z-52.1_verso93

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 21.93 | – | 22.10 | 23.88 | 3.60 | 3003 | 2560 × 1440 |

### Mezzogiorno, x25.5_y5.0_z-12.9_verso180

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 16.54 | – | 16.71 | 17.52 | 4.94 | 3003 | 2560 × 1440 |

### Mezzogiorno, x19.0_y3.5_z-4.2_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 16.97 | – | 17.14 | 18.10 | 4.36 | 3003 | 2560 × 1440 |

### Tramonto, x-12.0_y23.0_z-52.0_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 36.12 | – | 36.29 | 38.03 | 9.25 | 3001 | 2560 × 1440 |

### Tramonto, x3.9_y23.0_z-52.1_verso93

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 24.36 | – | 24.52 | 26.11 | 5.30 | 3001 | 2560 × 1440 |

### Tramonto, x25.5_y5.0_z-12.9_verso180

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 24.82 | – | 24.98 | 27.23 | 21.09 | 3031 | 2560 × 1440 |

### Tramonto, x19.0_y3.5_z-4.2_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 19.76 | – | 19.92 | 21.14 | 7.43 | 3031 | 2560 × 1440 |

---

## Costo del porto a 1920 × 1080

Scheda: NVIDIA GeForce GTX 1660 SUPER. Qualità alta, Wren con le armi.
Driver: NVIDIA 32.0.16.2147. V-sync: spento. Limite di fps: 0. Scala 3D 100% dove non è scritto altro.
Scheda a fine misura: al più 79 °C, mai sotto 1845 MHz. Pause per raffreddarla: 4 s.
Voci che nel porto non ci sono: nessuna.

### Mezzogiorno, x-12.0_y23.0_z-52.0_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 22.06 | – | 22.22 | 23.98 | 5.92 | 2857 | 1920 × 1080 |

### Mezzogiorno, x3.9_y23.0_z-52.1_verso93

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 14.30 | – | 14.46 | 16.31 | 3.28 | 2857 | 1920 × 1080 |

### Mezzogiorno, x25.5_y5.0_z-12.9_verso180

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 11.00 | – | 11.16 | 13.21 | 4.52 | 2857 | 1920 × 1080 |

### Mezzogiorno, x19.0_y3.5_z-4.2_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 11.32 | – | 11.48 | 13.46 | 3.96 | 2857 | 1920 × 1080 |

### Tramonto, x-12.0_y23.0_z-52.0_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 24.31 | – | 24.48 | 26.18 | 8.77 | 2854 | 1920 × 1080 |

### Tramonto, x3.9_y23.0_z-52.1_verso93

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 15.88 | – | 16.03 | 17.66 | 4.81 | 2854 | 1920 × 1080 |

### Tramonto, x25.5_y5.0_z-12.9_verso180

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 17.27 | – | 17.43 | 18.67 | 19.32 | 2884 | 1920 × 1080 |

### Tramonto, x19.0_y3.5_z-4.2_verso90

| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |
|---|---|---|---|---|---|---|---|
| tutto acceso | 13.22 | – | 13.37 | 15.13 | 6.35 | 2884 | 1920 × 1080 |
