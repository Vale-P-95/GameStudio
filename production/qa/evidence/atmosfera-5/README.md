# Verifica di acqua, raggi e tramonto: quinta serie (22/12/2026)

Commit provato: `ec90c2d4`. GTX 1660 SUPER, Forward+, 1920x1080. Solo immagini ferme, nessuna misura.

Inquadrature come in `atmosfera-4`; `hollow_plains_tramonto` è la vista del villaggio di
`day_night_shots.gd`. Mattina 8.5, mezzogiorno 12.5, tramonto 18.0. Per
`cedar_deep_strada_tramonto` non c'è lo stesso scatto in `atmosfera-4`.

## Esito
- **Acqua (Stillmere): migliorata di poco.** Un po' più scura, i riflessi di torre e case ora si
  vedono. Resta verde latte e poco specchiante rispetto al concept.
- **Raggi (Cedar Deep, mezzogiorno): quasi uguali.** Appena più netti, sottili e deboli; il
  concept ha fasci larghi e caldi.
- **Tramonto Hollow Plains: migliorato.** Meno viola, terra più calda; manca la luce radente
  dorata del concept.
- **Tramonto Stillmere: quasi uguale.** Cielo buono, terra scura e spenta.
- **Tramonto Cedar Deep: non va.** Suolo quasi nero, chiome grigio-malva.
- **Meglio anche:** contorni più sottili sui cedri, nebbia a terra meno a chiazze.

## Causa principale del tramonto spento (letta nel codice, non provata)
`DayNightCycle.light_at`: il giorno va da 6 a 18 e `fade = smoothstep(0.0, 0.2, height)`.
Alle 18.0 il sole ha energia **zero**, e a 17.8 (`cedar_dusk`) circa il 17%.

## Valori proposti (da provare)
| Dove | Oggi | Proposta |
|---|---|---|
| `light_at`, dissolvenza del sole | `smoothstep(0.0, 0.2, height)` | `smoothstep(0.0, 0.06, height)` |
| `light_at`, fine del giorno | 18.0 | 19.0 (tramonto alle 18.0 con sole basso) |
| Cedar Deep, chiave 17.8, `ambient_energy` | 0.6 | 0.85 |
| `storybook_water`, `alpha_shallow` | 0.84 | 0.90 |
| Lago, colore `shallow` | `#557A70` | `#3F625A` |
| Raggi, `intensity` | 0.26 | 0.34, con fasci circa il doppio più larghi |

Il cielo di mattina a Stillmere resta slavato: `sky_top` della chiave 8.5 da `#8FB4CC` a `#6FA0CC`.
