# Pennellate stabili

PROTOTYPE - NOT FOR PRODUCTION

Stato: concluso come prova nel cloud; da verificare sulla GTX 1660 e con MSAA 2x.

## Problema (ipotesi)

I piani lontani, velati dalla nebbia, sono campiture piatte: si perde il "libro illustrato".
Ipotesi: un solo passaggio a schermo, con pennellate ancorate alle superfici e di grandezza
quasi costante a schermo, ridà masse in luce e in ombra senza strisciare quando la camera si muove.

## Come funziona

- `foglio_pennellate.gd` dipinge all'avvio un foglio periodico 512x512: masse di ciuffi (piani
  verticali) e pennellate stese (suolo). Ogni canale ha media 0,5.
- `pennellate_effect.gd` + `pennellate.glsl`: `CompositorEffect` POST_OPAQUE. Da profondità e
  normali ricostruisce punto e normale nel mondo e campiona il foglio su piani del mondo.
- Due ottave della distanza fuse fra loro tengono il tratto di circa 30 px (a 1080 righe).
- Ogni massa ha un valore verticale (chiaro in alto) e un "fianco" volto verso il sole. Al suolo
  il disegno è ruotato secondo l'azimut del sole.
- Esce un moltiplicatore (tinta calda / viola-blu a luminanza 1): il colore non viene letto.
- Parametri esportati: inizio, salita, densità nebbia, tratto, forza, tinta, colori, sole, peso fianco.

## Fonti

Idee note, scritte da zero (nessun codice o dato copiato): coerenza frattale di Bénard e altri,
"Dynamic Solid Textures for Real-Time Coherent Stylization" (I3D 2009); Tonal Art Maps di Praun
e altri (SIGGRAPH 2001); proiezione triplanare. Citazioni a memoria, non verificate in rete.
La combinazione (masse orientate al sole, a schermo pieno, in Godot) è del prototipo.

## Come si rifà la prova

```sh
. /opt/lavapipe/use-lavapipe.sh
godot --headless --path . --import
xvfb-run -a godot --audio-driver Dummy --path . --rendering-method forward_plus -- --riprese /tmp/penn
python3 -I misura.py /tmp/penn      # numeri e confronto.jpg
```

Circa 5 minuti su CPU. `--solo` rende solo prima/dopo (circa 30 s). Dopo una modifica al
`.glsl` va rifatto l'import, altrimenti gira lo shader vecchio. Senza argomenti: vista
interattiva, spazio accende e spegne.

## Misure (cloud, lavapipe, 1280x720, senza MSAA)

Stabilità: ogni fotogramma è riproiettato sul precedente (0,1 m e 0,08 gradi), occlusioni
scartate; errore sul valore della pennellata in scala -1..1.

| | ancorate | incollate allo schermo (controllo) |
|---|---|---|
| errore medio | 0,026 | 0,150 |
| 95° percentile | 0,089 | 0,630 |
| pixel con errore > 0,25 | 1,3% | 20,0% |
| ampiezza media del disegno | 0,41 | 0,24 |
| errore medio / ampiezza | 0,06 | 0,62 |

Pixel lontani confrontati: 89%.

| immagine | fermi | dopo 22 m |
|---|---|---|
| differenza media prima/dopo (su 255) | 3,4 | 5,4 |
| pixel cambiati di oltre 4 | 25% | 37% |
| luminanza media dei lontani | 116,2 → 115,1 | 118,3 → 117,7 |
| contrasto locale dei lontani (riquadri 16 px, mediana) | 4,06 → 7,41 | 5,90 → 10,93 |

- Letture per pixel: cielo 1 (profondità); vicino 1; lontano profondità + normale + foglio
  (2 nel 91,4% dei pixel, 4 nel 7,6%, 6 nell'1%; media 2,19), cioè circa 4,2 in tutto.
  Quote di schermo: cielo 27%, vicino 10%, lontano 63%.
- Draw call 4 → 4 e primitive 2.324.000 → 2.324.000 (contatori della scena; il passaggio
  dell'effetto, un triangolo, non vi compare).
- Tempo dell'effetto: circa 80 ms su circa 1.850 ms di fotogramma, cioè circa il 4%. È un
  rapporto del cloud su CPU: **non dice nulla dei millisecondi sulla GTX 1660**.
- MSAA 4x: l'effetto agisce (differenza media 3,6/255). **MSAA 2x nel cloud: l'effetto non si
  vede (differenza 0)**, e anche l'immagine senza effetto è identica a quella senza MSAA.
  Sospetto: lavapipe non supporta 2x; non verificato su GPU vera.

## Limiti

- Il gioco in qualità alta usa MSAA 2x: è la prima cosa da provare sul PC.
- Nella nebbia chiara le masse sul versante si leggono come rilievo morbido più che come ciuffi,
  e in certi punti ricordano neve o marmo. Il contrasto va tarato sulle palette vere.
- Sulle chiome sferiche e sul suolo a media distanza si nota una maculatura; con forza alta diventa rumore.
- L'effetto non conosce i materiali: tocca allo stesso modo roccia, erba, muri e personaggi
  lontani. Servirebbe una maschera.
- Acqua e trasparenti sono disegnati dopo: non ricevono le pennellate.
- Vede il colore opaco già con la nebbia di scena: l'attenuazione (`densita_nebbia`) è
  approssimata; non segue la nebbia in profondità né la volumetrica.
- Cambiare l'azimut del sole ruota il disegno al suolo attorno all'origine: con il ciclo
  giorno/notte va tenuto fisso o cambiato a scatti con dissolvenza (non provato).
- Oggetti in movimento: il disegno è ancorato al mondo, quindi scivola su di loro.
- La stabilità è misurata sul valore del disegno, non sull'immagine finale, e solo su coppie
  vicine; non c'è prova con TAA o con scala di risoluzione.
- Solo Forward+, una vista, camera prospettica.

## Come si aggancerebbe al gioco (nessun file modificato)

- Copiare i tre file in `src/rendering/` (riscritti secondo gli standard di produzione) e
  aggiungere un `apply()` come quello di `src/rendering/contact_shadows.gd` (riga 80 circa),
  che convive con gli altri effetti del `Compositor`.
- `src/levels/stillmere/stillmere_world.gd`: dopo la creazione di `WorldEnvironment` e `Sun`
  (righe 358-368) assegnare l'effetto e `verso_sole = sun.basis.z`; accenderlo nel blocco di
  qualità alta (riga 273, dove si imposta MSAA 2x).
- `src/levels/atmosphere/day_night_cycle.gd` (riga 151): aggiornare da lì `densita_nebbia`,
  `verso_sole` e le tinte.

## Skill

Nessuna skill eseguita: lavoro diretto sul codice del prototipo.
