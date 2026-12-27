# Aria: tutta l'aria in un effetto solo

> PROTOTIPO, non va nel gioco. Stato: **funziona nelle prove**; il costo sulla GTX 1660 Super è da misurare.

**Che cosa prova.** Che foschia, raggi di sole, nebbia che scorre, ombre delle nuvole, distanze azzurre e vapore possono stare in un unico effetto leggero,
con l'ordine giusto fra chi sta davanti e chi dietro, senza velo grigio.

## Come funziona, in parole semplici

1. **Pochi raggi**: uno ogni 3×3 punti (4×4 nella leggera). Ogni raggio parte da un punto vero, che cambia a ogni fotogramma, e chiede solo "quanta luce arriva?".
2. **Una storia più fine** (ogni 2×2 punti in qualità piena) ricompone i raggi di più fotogrammi. Si butta dove la profondità non torna o la luce è cambiata troppo;
   dove manca, il filtro legge un anello di raggi in più. **In moto** ogni punto usa la media di 16 raggi in 4 letture (invece di 4 raggi in 4 letture),
   e tiene meno passato quanto più il vicino e il lontano dello stesso raggio si spostano in modo diverso (da 10 a 3 fotogrammi).
3. **La nebbia si cammina solo dove c'è**: una mappa a due livelli (blocchi da 16 m e gruppi di 8×8) salta il vuoto, e il raggio si ferma quando dietro non si vede più nulla.
   Se nell'inquadratura non può essercene, gira una variante senza nebbia.
   L'ombra cambia in fretta e si guarda 16 volte per l'aria e due volte a passo per la nebbia; nuvole e vortici, più morbidi, si leggono una volta ogni pochi metri.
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
./scatto.sh aria/moto.gd -- q0 way=corsa seed=1   # 24 fotogrammi ("nuda", "vero", "ferme", "q2"); way: cammina, corsa, gira, taglio, fermo; zoom=4
python3 metro/moto.py ... ; python3 metro/grana.py ...  # sfarfallio e gradini; grana separata da sfocatura e scia (stessa corsa con più seed)
python3 aria/foglio_moto.py                       # out/aria/moto_foglio.jpg: prima, adesso, giudice
./scatto.sh aria/misure.gd -- letture [moto]      # letture di texture per punto e in QHD, contate dagli shader
./scatto.sh aria/misure.gd -- tempo muro q=0      # tempi di ogni passaggio in disegno software
python3 aria/foglio.py                            # out/aria/foglio.jpg
```

Le prime due e `confronta.py --severo` escono con errore se qualcosa non torna. Il primo avvio fa correre la nebbia per 200 s e la salva in `out/aria/nebbia_*.bin`: se cambia `flusso/`, cancellarli.

## Misurato (disegno software, 640×360)

"Prima" è la tecnica precedente con gli stessi numeri d'aria di adesso, salvo dove è scritto altro.

**Contro il nostro giudice a 512 passi**, errore della luce medio / 95% (limite 1,5 / 5%):

| Vista | piena, prima | **piena** | media | leggera |
|---|---|---|---|---|
| muro | 2,03 / 6,7% | 1,99 / 6,8% | 2,04 / 7,0% | 2,56 / 8,9% |
| valle | 1,22 / 4,9% | 1,15 / 5,0% | 1,17 / 5,1% | 1,47 / 6,6% |
| creste | 0,76 / 3,5% | 0,63 / 2,9% | 0,64 / 2,9% | 0,73 / 3,3% |
| bosco | 0,84 / 3,7% | 0,85 / 3,6% | 0,85 / 3,6% | 0,91 / 4,0% |
| casa | 1,46 / 6,7% | 1,07 / 5,4% | 1,10 / 5,6% | 1,36 / 6,0% |

Qui e nelle tabelle del moto "prima" è la versione precedente alla cura della grana. Muro e casa restano fuori limite. Con gli sbuffi (muro): 2,2 / 7,7%, uguale. Punti rotti: 0.

**Contro `riferimento/`** (codice di altri, aria grigia, muro): piena 0,87 / 3,3% passa; media 0,91 / 3,5% passa; leggera 1,32 / 5,2% **non passa**, di poco.

**In moto** (muro, 24 fotogrammi, contro il giudice fotogramma per fotogramma; prima → adesso, qualità piena, media di due corse con rumore diverso):

| | gradini (limite 0,5%) | grana, 95% (L) | sfarfallio, 95% (limite 0,5) | errore totale, 95% (L) |
|---|---|---|---|---|
| camminata (0,12 m e 0,25° a fotogramma) | 1,64 → **0,42%** | 1,00 → 0,42 | 0,32 → 0,21 | 2,54 → 2,67 |
| la stessa, ritaglio con i punti di QHD (`zoom=4`) | 10,8 → **0,99%** | 1,27 → 0,66 | 0,73 → 0,60 | 3,40 → 2,72 |
| corsa (0,24 m) | 0,75 → 0,49% | 0,92 → 0,36 | 0,19 → 0,12 | 2,84 → 2,97 |
| camera che gira (2° a fotogramma) | 0,49 → 0,30% | 0,78 → 0,32 | 0,94 → 0,85 | 1,89 → 1,96 |
| primo fotogramma dopo un taglio | 1,46 → 0,61% | 1,52 → 0,90 | - | 1,82 → 1,74 |
| camera ferma, nebbia che scorre | 1,06 → 0,60% | 0,64 → 0,36 | 0,10 → 0,07 | 1,90 → 1,82 |

Media: gradini 0,20%, `scia_p95` 2,92. Leggera: 0,24%, 4,02.

**Da dove veniva la grana** (camminata, una causa tolta alla volta):

| prova | grana | gradini | errore fisso |
|---|---|---|---|
| com'era | 1,00 | 1,64% | 2,38 |
| 64 tratti invece di 8 | **0,29** | **0,01%** | 2,37 |
| storia senza limiti / limiti stretti | 0,90 / 1,40 | 1,44 / 2,56% | 2,35 / 2,46 |
| storia riportata dalla superficie invece che dall'aria | 1,00 | 1,54% | 2,47 |
| in QHD, storia di 3 fotogrammi (già con la cura, che da sola dà 3,35) | 0,64 | 1,93% | **2,59** |

1. La grana è quasi tutta il **caso con cui 8 tratti colpiscono o mancano i raggi sottili**. Limiti troppo stretti la riportavano dentro la storia.
2. La scia in QHD è la **distanza unica**: lungo un raggio l'aria vicina e la lontana scorrono diversamente. Accorciare la storia lì la toglie.
3. La "scia" di `moto.py` contro il giudice **non misura solo la scia**: anche a camera ferma vale 1,8, perché il giudice ha raggi larghi un punto che una griglia di 2×2 non tiene.
   Il limite di 1,0 così non si può raggiungere. `grana.py --fermi` separa le parti: quello che aggiunge il moto è 1,60 → 1,68 a 640×360 e 2,66 → **1,93** in QHD.

Provati e lasciati: tratti sfalsati fra raggi vicini (gradini 1,71%), storia letta con filtro nitido a 5 letture (+13% di letture, quasi nessun effetto),
distanza pesata sulla sola luce del sole (uguale), 8 tratti con due sguardi (meno conti, ma casa 1,8 / 10,4% da ferma).

**Formule** (`prova.gd`): i casi difficili di `controlli/matematica.md` (occhio a 10 m pendenza -0,05 per 1500 m; a 30 m pendenza -0,7; verticale da 470, 490, 520 e 700 m)
danno un errore di 0,000005 (limite 0,0005). **Vita** (`prova_vita.gd`): 0 byte rimasti, 0 numeri rotti, camera ferma 120 fotogrammi: deriva 0,0003.

**Resa** (`metro/resa.py`, qualità piena, misurata prima della cura della grana):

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
| passi aria + nebbia (la nebbia guarda l'ombra 2 volte a passo) | 16 + 8 | 16 + 8 | 12 + 6 |
| letture QHD da fermi: muro / valle / bosco / casa | 60 / 58 / 55 / 44 milioni | 55 / 53 / 49 / 39 | 40 / 39 / 37 / 30 |
| in moto | 61 / 59 / 54 / 47 | 56 / 53 / 48 / 38 | 40 / 39 / 37 / 30 |
| prima, da fermi | 55 / 52 / 51 / 40 | 51 / 47 / 46 / 35 | 38 / 37 / 35 / 28 |
| tempo software, muro in moto | 48-54 ms (prima 37-42) | - | - |
| memoria in QHD, circa | 38 MB | 21 MB | 13 MB |

Le letture salgono del 9% in muro e fino al 12% altrove (nei primi 8 fotogrammi dopo un taglio al massimo circa 70 in muro), ma i **conti** crescono di più: il primo passaggio
da circa 19 a 30 ms in software, per i 16 tratti. I tempi sono di 2 giri su processori condivisi con altri lavori: ballano anche del 50%, valgono solo come confronto.
Le letture sono contate a 640×360 e riportate in QHD. A parte: `HeavyAir` circa 10 MB; mappa delle nuvole rifatta 2 volte al secondo.

**Stima, non misura**, per 1660 Super in QHD: piena **1-1,5 ms** (era 2-3), media 0,8-1,2, leggera 0,6-0,9. Viene dalla vecchia stima ridotta secondo letture (2,4 volte meno)
e tempo software (1,4-1,7 volte meno): l'obiettivo di 1 ms è vicino, **non dimostrato**. Va misurato sul PC. Si parte da **piena**. Fatta prima della cura della grana: ora va
alzata, di quanto lo dice solo la scheda.

## Numeri scelti

`low_sigma` 0,024 1/m (visibilità circa 160 m, foschia del mattino), `sun_gain` 2,1, ombra più azzurra e scura, lobo avanti 0,72. `high_extinction` segue l'azzurro dell'aria.
`sun_fade` ora è 0: il colore del sole è già quello che arriva a terra, come negli altri pezzi del prototipo; attenuarlo di nuovo lo contava due volte (errore 6).
`take_land` non è cambiato: `terra/` tiene i propri numeri.

**Chiome** (`canopy_height`, `canopy_open`, `canopy_gap`; altezza 0 = spente). Gli alberi disegnati hanno poche foglie grandi, e oltre 160 m non fanno ombra nell'aria.
Un disegno di vuoti, fermo nel mondo e portato giù lungo il sole, lascia passare solo una parte della luce sotto l'altezza data: raggi fra i tronchi e aria in ombra nel fondo.
`canopy_open` 0 non chiude tutto: restano i vuoti più rari. Pochi vuoti piccoli e un sole più forte fanno fasci distinti; tanti vuoti si sommano lungo lo sguardo in un velo solo.
`canopy_above` è la quota di `sun_gain` per l'aria sopra le chiome: senza, un sole forte per i raggi tinge tutto il cielo.
Con il sole sotto i 30 gradi i vuoti si misurano di traverso alla luce, così i raggi della sera non diventano fili.
`canopy_closes` (da, a, in metri dall'occhio) chiude il bosco in lontananza: senza, un raggio lungo somma sole fino a farsi giallo chiaro.
`light_most` è la luce più forte che l'aria può mandare all'occhio (0 = nessun tetto); la tinta non cambia.
Non segue i singoli alberi: è una media del bosco, da usare solo dove il bosco è fitto.

## Limiti

- **Muri sottili**: le celle della nebbia sono di 2 m, quindi in una stanza la nebbia entrerebbe attraverso i muri. Nelle stanze `fog_on` va spento.
- Oltre la distanza delle ombre del motore (160 m) i monti non fanno ombra nell'aria: ci arrivano solo le nuvole.
- Serve il sole con 4 cascate. Senza ombre l'aria resta, ma tutta al sole.
- Sole vicinissimo e fessure fra i tronchi: lì qualche punto è sbagliato di molto (fino a 7 volte la luce tipica). I raggi sottili escono un po' sfocati a 640×360.
- Bordi appena entrati nell'inquadratura e cime del bosco contro il cielo: resta un po' di grana per 3-5 fotogrammi.
- In moto i raggi più sottili si sciolgono in fasci morbidi e tornano nitidi in circa 10 fotogrammi da fermi: è il prezzo della grana tolta.
- La luce della nebbia usa un solo grigio per l'aria che ha davanti, non tre colori: rosso -1,6%, blu +1%.
- Gli sbuffi hanno una sola tinta "polvere" mescolata al bianco: il fumo grigio viene circa il 15% più chiaro del vero.
- La nebbia lontana, vista di striscio in qualità leggera, ha bordi un po' squadrati a guardarla ingrandita.
- `vapore/local_air.gd` cerca i suoi file in `res://vapore/`: dentro il gioco va reso relativo come qui.
- **Resa**: valle e muro restano sotto i bersagli del sole contro ombra (tabella sopra).
- `controlli/matematica/frazione.gd` si ferma a metà: provava la cura sostituendo una riga di `air_math.glslinc` che ora non c'è più. Gli stessi casi sono in `aria/prova.gd`.

## File

`living_air_effect.gd` l'effetto · `living_air_settings.gd` i numeri · `cloud_map.gd` nuvole · `gpu_kit.gd` attrezzi · `pass_*.glslinc` i passaggi (`pass_truth` è il giudice) · `misure.gd` letture e tempi · `moto.gd` fotogrammi in moto ·
`air_*.glslinc` formule e luce (`air_slices` le fette) · `heavy_bind.glslinc`, `puffs_*.glslinc` agganci a `flusso/` e `vapore/`. Dagli altri, senza copiarli: `frazione/air_math.glslinc`,
`frazione/shadow_atlas.gd`, `frazione/blue_noise.png`, `flusso/aria_pesante.glslinc`, `nubi/nubi.glslinc`, `vapore/vapore.glslinc`.
