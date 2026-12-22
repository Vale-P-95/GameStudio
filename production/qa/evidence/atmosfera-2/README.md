# Cielo, luce e meteo: seconda serie di catture (22/12/2026)

Commit provato: `cd10d96`. GTX 1660 SUPER, Forward+, finestra 1920x1061 (la barra del
titolo toglie 19 righe). Il prato nuovo del lavoro sugli alberi **non** è presente.

## File
- `hollow_plains_*.jpg`, `stillmere_*.jpg`: sei ore del giorno.
- `clouds_on_0.jpg` / `clouds_off_0.jpg`: ombre delle nuvole accese e spente, mezzogiorno,
  camera a 45 m.
- `clouds_film.mp4`: le stesse ombre per 12 s (10 fps).
- `hollow_plains_film.mp4`, `stillmere_film.mp4`: 120 fotogrammi a 20 fps, mattina.
- `cedar_storm.jpg`: preset di pioggia. `cedar_norays.jpg` / `cedar_godrays.jpg`: senza e
  con `--god-rays`.
- `bench_hollow_plains.json`: tempo GPU al villaggio, media su 240 fotogrammi.

## Tempo GPU al villaggio di Hollow Plains

| Ora | Con atmosfera (ms) | Senza (ms) | Ombre delle nuvole (ms) |
|---|---|---|---|
| mattina | 8,85 | 8,31 | 0,08 |
| mezzogiorno | 9,13 | 9,11 | 0,32 |
| tramonto | 8,62 | 8,54 | spente |
| notte | 8,83 | 8,77 | spente |

"Senza" sostituisce cielo, acqua, nebbia e raggi come `atmosphere_bench`; le ombre delle
nuvole restano in entrambe le colonne e sono misurate a parte. La vista non guarda l'acqua.
Il costo della pioggia e di `--god-rays` non è stato misurato.

## Cosa funziona
- Ombre delle nuvole: a mezzogiorno si vedono dall'alto, scorrono senza righe né scatti e
  non toccano il cielo.
- Nessun errore di script o di shader nei log. Nessun bianco bruciato evidente.

## Cosa non va
- Ombre delle nuvole: al villaggio, ad altezza d'occhio, non si notano negli scatti.
- Hollow Plains: a mezzogiorno il cielo è lattiginoso e piatto; il tramonto è scuro e
  spento sul terreno; sera e notte sono quasi uguali.
- Stillmere: slavata, poco contrasto per la foschia; di notte l'acqua è quasi nera e le
  canne sembrano galleggiare.
- Pioggia: le pozzanghere sono chiazze chiare dai bordi netti e sembrano neve; restano
  raggi di sole caldi durante il temporale.
- `--god-rays`: differenza minima rispetto allo scatto senza.
- Cedar Deep: alberi piatti con contorno scuro e spesso, non seppia sottile.
- Restano visibili i segnaposto (aste colorate, cubo rosso).
- Avviso all'avvio: le texture `terrain_*_detail.png` sono caricate come file immagine e
  "non funzionerà nell'esportazione".
