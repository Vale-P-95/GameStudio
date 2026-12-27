# Controllo della matematica dell'aria (25/12/2026)

Formule ricavate da capo e confrontate con il codice vero, eseguito in disegno software (llvmpipe). Script in `controlli/matematica/`, si lanciano con
`./scatto.sh controlli/matematica/<nome>.gd`; `formule.py` con `python3`. Nessun codice altrui è stato toccato.
`flusso/` e `nubi/` sono cambiati mentre controllavo: le righe sono quelle delle 02:55. Niente è stato provato su una scheda video vera.

## Errori veri, dal più grave

1. **La nebbia diventa alta 131 m quando l'occhio cambia quota di oltre 80 m** — `flusso/heavy_air.gd:192`, con `heavy_flow.glslinc:130`.
   `follow` cambia la quota di riferimento e poi riempie le celle nuove leggendo la mappa larga, che ha ancora le cime rispetto alla quota vecchia.
   Piana con 3 m di nebbia: occhio da (0,0,0) a (600,100,0) → strato vicino 131 m; a (24,81,0) → 67 m nella striscia nuova; a (24,-90,0) → 0 m.
   Capita con uno spostamento rapido, un volo o una discesa. *Correzione provata*: dopo `_reference = anchor`, se `_placed`, `_read(Level.FAR, true)`
   prima dei `_move`. Risultato: 3,00 m in tutti e quattro i casi. (`flusso_finestra.gd`)

2. **I fasci di `frazione/` scivolano da soli con la camera ferma** — `frazione/pass_resolve.glslinc:51`.
   La storia si legge dal centro del pixel scelto, non dal centro del punto piccolo: 0,25 punti di scarto a ogni fotogramma, che si sommano.
   Dopo 120 fotogrammi fermi una striscia di luce si è spostata di 3,4 pixel con scala 2 e di 6,5 con scala 4; la cima scende da 0,98 a 0,86 e 0,71.
   *Correzione provata*: aggiungere ad `at` `vec2(texel) - ((vec2(pixel) + 0.5) / float(SCALE) - 0.5)`. Spostamento 0,00; cima 0,95 e 0,91. (`deriva.gd`)

3. **L'inversa di Newton non converge nei raggi che finiscono molto sotto `y_ref`** — `frazione/air_math.glslinc:29`.
   La concavità dichiarata è vera (in su concava, in giù convessa), ma in giù si parte da `t_max` e si avanza di circa un'altezza di scala a passo: 7 non bastano.
   In più `air_layers` si ferma a e^12 mentre `air_tau` no, quindi sotto i 96 m la pendenza non corrisponde più.
   Con i numeri di fabbrica: occhio 10 m sopra `y_ref`, pendenza -0,05, 1500 m (cielo sotto l'orizzonte) → 253 bersagli su 256 sbagliati, errore di T fino a 0,998;
   occhio a 30 m, pendenza -0,7, suolo a 130 m → 221 su 256, errore 0,38. Le letture del sole cadono in fondo al raggio invece che vicino: luce presa dal posto sbagliato.
   *Correzione provata* (errore sotto 0,0005 in tutti i 14 casi, sempre 7 passi): in giù partire dal minore fra `t_max` e l'inversa di ciascuno strato da solo,
   `log(1 + goal*k/a)/k` con `k = -b*dy`, che è sempre un limite superiore. (`frazione.gd`, "hard cases")

4. **Da oltre 480 m sopra `y_ref` la nebbia bassa sparisce** — `frazione/air_math.glslinc:21` (il limite `-60`) e `:14` (il limite `-80`).
   Raggio verticale da 490 m: profondità 0,153 invece di 0,278; da 520 m: 0,103. Fino a 470 m è esatto. Con altezza di scala 4 m succede già da 240 m.
   *Correzione provata*: partire dal capo più denso, come fa già bene `far_depth` in `nubi/lontano.glslinc`: esatto fino a 700 m.

5. **A 160 m la luce non si raccorda fra `volume/` e `nubi/lontano`** — `volume/air_volume.gd:37,41,43` contro `nubi/lontano.glslinc:51` e `nubi/comune.gd` (`air_light`).
   Il raccordo provato in `nubi/prova.gd` è con un volume finto. Quello vero non usa `far_near_weight` né la foschia lontana, e ha fase 0,72 / -0,2 / 0,3 con ottave e guadagno 1,7,
   contro 0,62 / -0,2 / 0,3 e guadagno 1,2. A parità di densità la luce del sole nel volume è 1,83 volte quella oltre i 160 m verso il sole, 1,57 di lato, 1,37 alle spalle.
   *Proposta*: una sola fase e un solo guadagno in un file comune, e applicare davvero le due righe scritte in `lontano.glslinc:60-61`.

6. **`frazione/` e gli altri pezzi non calcolano la stessa aria** — `frazione/air_march.glslinc` (`air_sun_left`).
   Solo `frazione/` spegne il sole attraversando l'aria soprastante: con i numeri di fabbrica al suolo ne resta 0,50 con seno 0,4 e 0,25 con seno 0,2.
   `volume/`, `lontano` e `riferimento/` non lo fanno (il volume ha solo l'ombra della nebbia pesante su 42 m). La formula è giusta; la scelta va presa una volta per tutti,
   altrimenti il confronto con il riferimento misura questo e non la tecnica. Per confrontare ora: `sun_fade = 0`.
   Anche i lobi sono quattro diversi (0,68 / 0,72 / 0,62 / 0,75 in avanti): verso il sole vanno da 0,64 a 1,46.

7. **Brandelli di nebbia al sole ombreggiati troppo poco** — `flusso/aria_pesante.glslinc:162`.
   Il corpo ora si divide per `wet`, ma la profondità restituita per l'ombra usa ancora la densità media. Con il 20% d'acqua il brandello è denso circa come prima
   e la sua ombra vale un quinto. Ricavato leggendo la formula, non misurato in immagine. *Proposta*: `above / max(wet, 0.12)` dove il brandello esiste.

## Errori piccoli

- `heavy_flow.glslinc:365`: la mappa letta è a 16 bit e la media nel tempo si ferma prima dell'arrivo: cima sbagliata fino a 3 cm con suolo 40 m sotto il riferimento, 6 cm a 70 m.
- `heavy_flow.glslinc:229`: la velocità imposta dai corpi arriva dopo il limite di 7,5 m/s. Oltre 30 m/s la lettura all'indietro esce dal vettore `near[9]`.
  Con 400 m/s qui niente NaN e massa conservata, ma il comportamento non è garantito. Basta ripetere il limite dopo i `mix`.
- `layer_from_wider`: da una mappa larga vuota nasce aria fredda senza acqua dove il terreno è spezzato (gobbe di 12 m ogni 25 m: fino a 2,2 m). Sulla valle di prova è trascurabile (0,1 m).
- Con `directional_shadow_max_distance = 0` le tre ricostruzioni delle cascate danno tagli nulli. Raro.
- `riferimento/marcia.glslinc:29` taglia le ombre di netto alla fine; `volume/` le sfuma da 0,8 e `frazione/` da 0,85. Oltre 128 m il riferimento non è la verità degli altri due.
- `volume/air_light.glslinc:14`: tre passi da 6, 12 e 24 m sono grossi per strati di 1,5-3 m: luce sbagliata fino a 0,13 (media +0,02-0,05).
- `flusso/marcia.glslinc:35`: la fase non ha 1/(4π), contro il contratto. È solo la demo, ma le sue luci non si confrontano con le altre.
- Penombra delle nuvole: è un cerchio. Con il sole a 14° l'orma vera è un'ellisse lunga 4 volte: scarto quadratico 0,05-0,09. A 52° è 0,005-0,02, bene.
- Un muro largo 0,4 m passa la prova con mappa a 0,5 m, ma su una mappa a 2 m campionata nei soli centri la nebbia lo attraversa: la mappa delle cime deve essere fatta per eccesso.

## Trovato e già corretto dall'autore durante il controllo

- Velocità a 16 bit in `flusso/`: su un pendio del 2% si fermava a 0,125 m/s invece di 0,237 (a 240 s), sullo 0,5% a 0,031 invece di 0,062. A 32 bit ora coincide a 0,0001.
- `nubi/prova.gd`: il raccordo falliva perché la misura confrontava raggi diversi. Ora misura ogni raggio e passa.

## Prove esistenti

| Prova | Esito | Quanto vale |
|---|---|---|
| `frazione/prova.gd` | passa tutta | **debole**: non esegue nessuno dei tre passaggi veri |
| `flusso/prove.gd` | versione di partenza: falliti conca, muro, pendio (2). Versione attuale: passano tutte e 14, lanciate a gruppi | buona sulla massa, debole su finestre e quota |
| `nubi/prova.gd` | prima 2 falliti, ora passa tutta | buona sulla formula lontana, debole sulla penombra |
| `riferimento/verifica.gd` | passa tutta | buona, con due buchi |

Tutte in una volta, le prove di `flusso/` superano i 5 minuti e il limite di `scatto.sh` le interrompe: vanno lanciate per nome.

Ho rotto apposta il codice in copie temporanee:

| Guasto messo | Vista? |
|---|---|
| Newton con 3 passi | sì (2 falliti) |
| `air_sun_left` senza dividere per l'altezza di scala | **no**: la "verità" usa la stessa funzione |
| direzione del raggio rovesciata e luce dimezzata in `pass_compose` | **no** |
| `sun_through` tolto dal riferimento | **no**: le arie di prova valgono 1, o 0,5 ma a sole spento |
| `sky_through` tolto dal riferimento | **no** |
| penombra delle nuvole tre volte più larga | **no** (limite 0,2) |
| fase tolta da `lontano` | sì (6 falliti) |

Da aggiungere: camera ferma per 120 fotogrammi su `pass_resolve`; raggi sotto `y_ref` e occhio oltre 480 m; cambio di quota di 100 m in `finestra`;
una nuvola a mezza luce con il sole acceso nel riferimento; penombra contro un disco; raccordo a 160 m con il volume vero.
Inoltre "muro da 40 cm" in `flusso/prove.gd` è largo 72 cm lungo x (con 40 cm veri passa lo stesso).

## Che cosa è giusto

- **Due strati, forma chiusa**: errore sotto 0,0001 nel campo normale. Serie per x piccolo: 8e-6.
- **Stimatore a trasmittanza uguale**: non distorto anche dopo la correzione di densità. 12 letture, 64 scatti, strati pesanti di 1,5-3 m a 0,02-0,3 per metro:
  errore medio di 1-T fino a 0,002, peggiore 0,007; luce media entro 0,001. Il prezzo è il rumore per fotogramma (deviazione di `extra` fino a 0,74 con nebbia molto densa).
- **Newton in su e in giù** nel campo normale, anche densità 0,5 e raggi quasi orizzontali: errore di T fino a 0,004. Nessun NaN.
- **Fase**: tutte normalizzate a 1 (tranne la demo di `flusso/`), segno giusto, anche con le ottave.
- **Sole = energia × π**: coerente con le superfici di Godot in tutti i pezzi; i guadagni 1,7 e 1,2 sono scelte.
- **Profondità invertita e distanza lungo il raggio**: errore 2e-7 in float32; il volume moltiplica luce ed estinzione per l'allungamento, come deve.
- **Cascate**: le tre scritture coincidono su 12000 punti; in 6 lo scarto è uno scatto della griglia (arrotondamento). Tutti nel loro quarto, profondità crescente verso il sole.
- **Riferimento**: aria omogenea, fornace bianca, strati e muro tornano entro 0,0005.
- **Massa e acqua**: 5e-8 dopo 3000 passi; limite di svuotamento e schema a monte corretti, mai negativi. Attrito e gravità coincidono con la soluzione esatta.
- **Indirizzamento toroidale e bordo fra le griglie**: celle identiche al bit; i margini coprono la cucitura.
- **Profilo**: integrale 1, derivata e formula coincidono; con i grumi la massa media resta: 0,83 a 1 m, 0,98 a 3 m, 1,07 a 8 m; 0,96-1,02 quando si strappa.
- **Foschia lontana**: `far_depth` esatta; 12 tratti contro 4096: luce media 1,1% e peggiore 8,5% con nuvole. A 160 m valore e pendenza continui (lo scatto di pendenza svanisce con il passo).
