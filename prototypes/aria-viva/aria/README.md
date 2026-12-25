# Aria: tutta l'aria in un effetto solo

> PROTOTIPO, non va nel gioco. Stato: **funziona nelle prove**; il costo sulla GTX 1660 Super è da misurare.

**Che cosa prova.** Che foschia, raggi di sole, nebbia che scorre, ombre delle nuvole, distanze azzurre e vapore possono stare in un unico effetto leggero,
con l'ordine giusto fra chi sta davanti e chi dietro, senza velo grigio.

## Come funziona, in parole semplici

1. **Pochi raggi**: uno ogni 3×3 punti (4×4 nella leggera). Ogni raggio parte da un punto vero, che cambia a ogni fotogramma, e chiede solo "quanta luce arriva?".
2. **Una storia più fine** (ogni 2×2 punti in qualità piena) ricompone i raggi di più fotogrammi. Si butta dove la profondità non torna o la luce è cambiata troppo;
   dove manca, il filtro legge un anello di raggi in più.
3. **La nebbia si cammina solo dove c'è**: una mappa a due livelli (blocchi da 16 m e gruppi di 8×8) salta il vuoto, e il raggio si ferma quando dietro non si vede più nulla.
   Se nell'inquadratura non può essercene, gira una variante senza nebbia.
4. **L'aria di base sta in formule esatte, senza tentativi ripetuti**: 10 nodi lungo il raggio (metà distanziati a occhio, metà presi dall'inversa di un solo strato),
   i pesi esatti ai nodi e una parabola in mezzo. Ogni strato è scritto partendo dal suo capo più denso, così un raggio che scende da 500 m non perde cifre.
5. **A risoluzione piena** si moltiplica per le formule esatte, un colore alla volta: bordi netti, creste lontane azzurre, neri vicini neri.
6. La nebbia si fa ombra da sola, verso il sole e verso il cielo. L'effetto gira dopo le trasparenze.

## Come si usa

```gdscript
var air := LivingAirEffect.new()
air.quality = LivingAirEffect.Quality.MEDIUM   # FULL, MEDIUM, LIGHT (vedi Costo): prima di attach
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
./scatto.sh aria/moto.gd -- q0                    # 24 fotogrammi per metro/moto.py ("nuda", "vero", "q2")
./scatto.sh aria/misure.gd -- letture             # letture di texture per punto e in QHD, contate dagli shader
./scatto.sh aria/misure.gd -- tempo muro q=0      # tempi di ogni passaggio in disegno software
python3 aria/foglio.py                            # out/aria/foglio.jpg
```

Le prime due e `confronta.py --severo` escono con errore se qualcosa non torna. Il primo avvio fa correre la nebbia per 200 s e la salva in `out/aria/nebbia_*.bin`: se cambia `flusso/`, cancellarli.

## Misurato (disegno software, 640×360)

"Prima" è la tecnica precedente con gli stessi numeri d'aria di adesso, salvo dove è scritto altro.

**Contro il nostro giudice a 512 passi**, errore della luce medio / 95% (limite 1,5 / 5%):

| Vista | piena, prima | **piena** | media | leggera |
|---|---|---|---|---|
| muro | 2,04 / 7,1% | 2,03 / 6,7% | 2,07 / 6,9% | 2,67 / 9,1% |
| valle | 1,22 / 4,8% | 1,22 / 4,9% | 1,25 / 5,1% | 1,58 / 6,5% |
| creste | 1,10 / 5,0% | 0,76 / 3,5% | 0,76 / 3,6% | 0,90 / 4,0% |
| bosco | 0,67 / 3,3% | 0,84 / 3,7% | 0,84 / 3,8% | 0,95 / 4,3% |
| casa | 1,25 / 5,2% | 1,46 / 6,7% | 1,46 / 6,7% | 2,08 / 10,4% |

Muro e casa restano fuori limite; bosco e casa sono un po' peggio di prima. Con gli sbuffi (muro): 2,2 / 7,7%. Punti rotti: 0.

**Contro `riferimento/`** (codice di altri, aria grigia, muro): piena 0,85 / 3,2% passa; media 0,88 / 3,3% passa; leggera 1,32 / 5,1% **non passa**, di poco.

**In moto** (24 fotogrammi, muro, contro il giudice fotogramma per fotogramma: `moto.gd -- vero`):

| | piena, prima | media, prima | **piena** | media | leggera | limite |
|---|---|---|---|---|---|---|
| sfarfallio (95%) | 0,30 | 0,32 | 0,32 | 0,33 | 0,30 | 0,5 |
| scia (95%) | 2,21 | 2,85 | 2,56 | 2,75 | 3,78 | 1,0 |
| gradini | 0,72% | 0,96% | **1,65%** | 1,18% | 1,98% | 0,5% |

La scia sta fra la vecchia piena e la vecchia media; la grana ("gradini") è peggio di entrambe. Il confronto è più severo di quello usato in passato
(allora si misurava contro lo stesso effetto fermo), perciò i numeri non si paragonano con quelli vecchi. Nessuna versione rientra nel limite della scia.

**Formule** (`prova.gd`): i casi difficili di `controlli/matematica.md` (occhio a 10 m pendenza -0,05 per 1500 m; a 30 m pendenza -0,7; verticale da 470, 490, 520 e 700 m)
danno un errore di 0,000005 (limite 0,0005). **Vita** (`prova_vita.gd`): 0 byte rimasti, 0 numeri rotti, camera ferma 120 fotogrammi: deriva 0,0003.

**Resa** (`metro/resa.py`, qualità piena):

| | voluto | prima | adesso |
|---|---|---|---|
| bosco: aria al sole meno in ombra | 18-28 | 11 | 23,6 |
| bosco: raggio contro aria accanto | 3-6 | 1,8 | 3,3 |
| casa: raggio contro aria accanto | 1,8-2,5 | - | 2,3 (piede 3,2, troppo) |
| creste: aria al sole meno in ombra | 18-28 | 6 | 15,7 |
| valle: aria al sole meno in ombra | 18-28 | 10 | **7,2** (bocciato) |
| muro: aria al sole meno in ombra | 18-28 | bocciato | **6,3** (bocciato) |
| muro: raggio contro aria accanto | 3-6 | 1,4 | **1,8** (fuori) |
| neri vicini, quanto salgono | fino a 2 | 0 / 0,03 / -1,3 | uguale (bosco, muro, casa) |

In muro i riquadri del metro cadono in parte sul banco di nebbia.

## Costo

| | piena | media | leggera |
|---|---|---|---|
| un raggio ogni / storia ogni | 3×3 / 2×2 | 3×3 / 3×3 | 4×4 / 4×4 |
| passi aria + nebbia | 8 + 8 | 8 + 8 | 6 + 6 |
| letture per raggio (muro, media) | 54 | 54 | 42 |
| letture QHD: muro / valle / bosco / casa | 56 / 52 / 52 / 40 milioni | 51 / 47 / 46 / 35 | 38 / 37 / 35 / 28 |
| prima | 135 / 128 / 126 / 106 | 83 / 81 / 77 / 71 | 67 / 66 / 62 / 61 |
| tempo software muro / valle / bosco / casa | 45 / 55 / 46 / 37 ms | 34 / 32 / 26 / 18 | 22 / 22 / 20 / 15 |
| prima | 76 / 76 / 73 / 61 | 50 / 32 / 26 / 36 | 35 / 41 / 37 / 33 |
| memoria in QHD, circa | 38 MB | 21 MB | 13 MB |

I tempi sono il migliore di 2 o 3 giri alternati su processori condivisi con altri lavori: ballano anche del 50%, valgono solo come confronto.
Le letture sono contate a 640×360 e riportate in QHD. A parte: `HeavyAir` circa 10 MB; mappa delle nuvole rifatta 2 volte al secondo.

**Stima, non misura**, per 1660 Super in QHD: piena **1-1,5 ms** (era 2-3), media 0,8-1,2, leggera 0,6-0,9. Viene dalla vecchia stima ridotta secondo letture (2,4 volte meno)
e tempo software (1,4-1,7 volte meno): l'obiettivo di 1 ms è vicino, **non dimostrato**. Va misurato sul PC. Si parte da **piena**.

## Numeri scelti

`low_sigma` 0,024 1/m (visibilità circa 160 m, foschia del mattino), `sun_gain` 2,1, ombra più azzurra e scura, lobo avanti 0,72. `high_extinction` segue l'azzurro dell'aria.
`sun_fade` ora è 0: il colore del sole è già quello che arriva a terra, come negli altri pezzi del prototipo; attenuarlo di nuovo lo contava due volte (errore 6).
`take_land` non è cambiato: `terra/` tiene i propri numeri.

## Limiti

- **Muri sottili**: le celle della nebbia sono di 2 m, quindi in una stanza la nebbia entrerebbe attraverso i muri. Nelle stanze `fog_on` va spento.
- Oltre la distanza delle ombre del motore (160 m) i monti non fanno ombra nell'aria: ci arrivano solo le nuvole.
- Serve il sole con 4 cascate. Senza ombre l'aria resta, ma tutta al sole.
- Sole vicinissimo e fessure fra i tronchi: lì qualche punto è sbagliato di molto (fino a 7 volte la luce tipica). I raggi sottili escono un po' sfocati a 640×360.
- Bordi appena entrati nell'inquadratura: grana per 2-3 fotogrammi.
- La luce della nebbia usa un solo grigio per l'aria che ha davanti, non tre colori: rosso -1,6%, blu +1%.
- Gli sbuffi hanno una sola tinta "polvere" mescolata al bianco: il fumo grigio viene circa il 15% più chiaro del vero.
- La nebbia lontana, vista di striscio in qualità leggera, ha bordi un po' squadrati a guardarla ingrandita.
- `vapore/local_air.gd` cerca i suoi file in `res://vapore/`: dentro il gioco va reso relativo come qui.
- **Resa**: valle e muro restano sotto i bersagli del sole contro ombra (tabella sopra).
- `controlli/matematica/frazione.gd` si ferma a metà: provava la cura sostituendo una riga di `air_math.glslinc` che ora non c'è più. Gli stessi casi sono in `aria/prova.gd`.

## File

`living_air_effect.gd` l'effetto · `living_air_settings.gd` i numeri · `cloud_map.gd` nuvole · `gpu_kit.gd` attrezzi · `pass_*.glslinc` i passaggi (`pass_truth` è il giudice) · `misure.gd` letture e tempi ·
`air_*.glslinc` formule e luce (`air_slices` le fette) · `heavy_bind.glslinc`, `puffs_*.glslinc` agganci a `flusso/` e `vapore/`. Dagli altri, senza copiarli: `frazione/air_math.glslinc`,
`frazione/shadow_atlas.gd`, `frazione/blue_noise.png`, `flusso/aria_pesante.glslinc`, `nubi/nubi.glslinc`, `vapore/vapore.glslinc`.
