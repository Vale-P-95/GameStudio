# Aria: tutta l'aria in un effetto solo

> PROTOTIPO, non va nel gioco. Stato: **funziona nelle prove**; il costo sulla GTX 1660 Super è da misurare.

**Che cosa prova.** Che foschia, raggi di sole, nebbia che scorre, ombre delle nuvole, distanze azzurre e vapore possono stare in un unico effetto leggero,
con l'ordine giusto fra chi sta davanti e chi dietro, senza velo grigio.

## Come funziona, in parole semplici

1. **A risoluzione piccola** (metà, un terzo o un quarto) si chiede solo "quanta della luce arriva?". Prima si cammina nella nebbia, e solo dove c'è: una mappa di
   quadrati da 16 m dice subito dove il raggio passa sopra la nebbia. Poi si cammina negli sbuffi, poi nell'aria di base. Ognuno sa quanta roba ha davanti.
2. **A risoluzione piena** si moltiplica per formule esatte, un colore alla volta: per questo i bordi restano netti e le creste lontane diventano azzurre.
3. L'aria di base **cresce con la distanza**: vicino all'occhio non c'è, così i neri restano neri. Anche questo tratto ha una formula esatta.
4. La nebbia si fa ombra da sola: verso il sole e verso il cielo. Cima chiara, ventre blu.
5. Gira dopo le trasparenze: acqua, contorni e materiali "senza nebbia" ricevono l'aria come il resto.

## Come si usa

```gdscript
var air := LivingAirEffect.new()
air.quality = LivingAirEffect.Quality.MEDIUM   # FULL 1/2, MEDIUM 1/3, LIGHT 1/4: prima di attach
air.heavy = heavy_air                          # HeavyAir già pronta, o null
air.local = local_air                          # LocalAir, o null: prima di attach
air.attach(world_environment.compositor, sun)
air.settings.take({"low_sigma": 0.02, "sun_gain": 1.2})   # quando si vuole, anche ogni fotogramma
air.settings.time += delta
air.detach(world_environment.compositor)       # spegne e libera tutto
```

- Da `terra/`: `air.heavy = flow.air`; `air.settings.take_land(settings.read(world))` riempie sole, tinte, densità e vento; poi `take` per i ritocchi.
- `show(false)` nelle stanze, `cut()` dopo un taglio di scena ravvicinato (i salti oltre 6 m si riconoscono da soli).
- **Nuvole**: `cloud_on_ground` fa l'ombra sul suolo con la stessa mappa dell'aria, solo dove il sole batte. Va acceso (0,75) quando si nasconde `CloudShadows`,
  mai insieme. `cloud_state()` dà la mappa a chi la vuole leggere nei propri materiali.
- Tutti i numeri, con unità e spiegazione: `living_air_settings.gd`. Le tinte sono luce lineare.
- `HeavyAir` e `LocalAir` si muovono da chi le possiede (`drive`, `advance`); l'effetto le legge e basta.

## Prove

```
./scatto.sh aria/prova.gd                         # formule e nuvole
SIZE=320x180 ./scatto.sh aria/prova_vita.gd       # accendi, spegni, finestra, MSAA, salti, memoria
./scatto.sh aria/prova_riferimento.gd -- muro     # contro riferimento/, 512 passi; poi metro/confronta.py ... --severo
./scatto.sh aria/foto.gd -- muro misura           # foto; "senza", "vero=512", "q=2", "msaa=4", "sbuffi"
./scatto.sh aria/moto.gd -- q0                    # 24 fotogrammi per metro/moto.py ("nuda", "ferme", "q2")
python3 aria/foglio.py                            # out/aria/foglio.jpg
```

Le prime due e `confronta.py --severo` escono con errore se qualcosa non torna. Il primo avvio fa correre la nebbia per 200 s e la salva in `out/aria/nebbia_*.bin`: se cambia `flusso/`, cancellarli.

## Misurato (disegno software, 640×360)

**Contro `riferimento/`** (codice di altri, 512 passi, stessa aria grigia con nebbia e raggi, vista muro). Errore medio e al 95% dei punti:

| Qualità | Luce | Trasmittanza | Chiarezza vista (0-100) | Limiti di `metro/` |
|---|---|---|---|---|
| piena 1/2 | 0,8% / 3,2% | 0,002 / 0,007 | 0,14 / 0,56 | passa |
| media 1/3 | 1,2% / 4,9% | 0,003 / 0,012 | 0,20 / 0,84 | passa |
| leggera 1/4 | 1,8% / 7,2% | 0,004 / 0,018 | 0,30 / 1,21 | **non passa** (di poco) |

**Contro il nostro giudice a 512 passi** (aria finale, a colori, con nuvole e ricci), errore della luce medio / 95%:

| Vista | piena | media | leggera |
|---|---|---|---|
| muro | 1,6 / 6,1% | 2,2 / 8,1% | 2,8 / 10,4% |
| valle | 1,3 / 5,0% | 1,7 / 6,3% | 2,0 / 8,3% |
| creste | 1,2 / 5,2% | 1,4 / 6,4% | 1,5 / 6,5% |
| bosco | 0,6 / 3,0% | 0,7 / 3,4% | 0,8 / 3,5% |
| casa | 1,2 / 5,2% | 1,7 / 7,8% | 1,9 / 9,0% |

Il limite è 1,5 / 5%: con la qualità piena muro lo supera su entrambi, creste e casa di un soffio sul secondo. Con gli sbuffi (muro): 2,0 / 7,8%.

**In moto** (24 fotogrammi, vista muro):

| | piena | leggera | limite |
|---|---|---|---|
| sfarfallio (95%) | 0,17 | 0,20 | 0,5 |
| scia (95%) | 0,94 | 2,08 | 1,0 |
| gradini | 0,32% | 0,64% | 0,5% |

La scia si misura contro la stessa camera lasciata assestare in qualità piena: per la leggera il numero contiene anche la sua minore finezza.

**Altro**: strato in formula esatta contro 8192 passi, errore 0,0001; nuvole con una lettura contro le quattro di `nubi/`, 0,012 col sole a 14° e 0,002 a 44°;
accesa e spenta sei volte, con finestre e MSAA diversi: **0 byte** rimasti sulla scheda, nessun numero rotto. Nero vicino: bosco +0,0, muro +0,03, casa -1,3.

## Costo

Letture di texture per punto, contate nel codice (massimo con nebbia vicina; "senza nebbia" fra parentesi):

| | piena 1/2 | media 1/3 | leggera 1/4 |
|---|---|---|---|
| passi aria + nebbia | 10 + 10 | 8 + 8 | 8 + 6 |
| marcia, per punto piccolo | 80 + 38 + fino a 40 quadrati (39) | 64 + 37 + quadrati (38) | 48 + 44 + quadrati (45) |
| filtro e storia, per punto piccolo | 31 (63 se nuovo) | 36 | 43 |
| finale, per punto pieno | 9, più 3 con le nuvole sul suolo | uguale | uguale |
| memoria in QHD | 46 MB | 21 MB | 13 MB |

A parte: `HeavyAir` circa 10 MB; mappa delle nuvole rifatta 2 volte al secondo (5 milioni di letture in quel fotogramma, da spalmare se si vede un picco).

**Stima, non misura**, per 1660 Super in QHD: piena 2-3 ms, media 1-1,7 ms, leggera 0,8-1,3 ms. Quindi l'obiettivo di 1 ms lo sfiora solo la leggera;
la proposta è **media** come partenza e la misura vera sul PC prima di scegliere.

## Limiti

- **Muri sottili**: le celle della nebbia sono di 2 m, quindi in una stanza la nebbia entrerebbe attraverso i muri. Nelle stanze `fog_on` va spento.
- Oltre la distanza delle ombre del motore (160 m) i monti non fanno ombra nell'aria: ci arrivano solo le nuvole.
- Serve il sole con 4 cascate. Senza ombre l'aria resta, ma tutta al sole.
- Sole vicinissimo e fessure fra i tronchi: lì qualche punto è sbagliato di molto (errore massimo fino a 4 volte la luce tipica). A occhio non si nota.
- Gli sbuffi hanno una sola tinta "polvere" mescolata al bianco: il fumo grigio viene circa il 15% più chiaro del vero.
- La nebbia lontana, vista di striscio in qualità leggera, ha bordi un po' squadrati a guardarla ingrandita.
- `vapore/local_air.gd` cerca i suoi file in `res://vapore/`: dentro il gioco va reso relativo come qui.
- **Bersagli di resa** (`metro/resa.py`) non tutti centrati. Differenza fra aria al sole e in ombra, voluta 18-28: bosco 11, valle 10, creste 6, muro bocciato;
  raggio contro aria accanto, voluto 3-6: bosco 1,9, muro 1,4. In muro e creste i riquadri cadono sul banco di nebbia (creste: "nero vicino" +24 per questo),
  ma i raggi sono davvero più tenui del bersaglio. Si tara con `sun_gain`, `lit_ambient`, `shade_ambient`.

## File

`living_air_effect.gd` l'effetto · `living_air_settings.gd` i numeri · `cloud_map.gd` nuvole · `gpu_kit.gd` attrezzi · `pass_*.glslinc` i passaggi (`pass_truth` è il giudice) ·
`air_*.glslinc` formule e luce · `heavy_bind.glslinc`, `puffs_*.glslinc` agganci a `flusso/` e `vapore/`. Dagli altri, senza copiarli: `frazione/air_math.glslinc`,
`frazione/shadow_atlas.gd`, `frazione/blue_noise.png`, `flusso/aria_pesante.glslinc`, `nubi/nubi.glslinc`, `vapore/vapore.glslinc`.
