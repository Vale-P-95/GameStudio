# Revisione indipendente della matematica (25/12/2026)

Formule derivate da capo e confrontate con il codice; prove numeriche in Python sulle mappe vere (niente Godot, nessun file del progetto toccato).
**[P]** = provato con numeri; **[D]** = dedotto dal codice, non provato.

**Esito:** nessun errore di segno, di scala o di assi. Gli errori veri sono due approssimazioni non dichiarate (tronco, quota congelata), quattro garanzie che la formula non dà, e alcune verità di riferimento che non possono smentire ciò che misurano.

## 1. Errori veri, in ordine di gravità

1. **[P] La "verità" del suolo non è una mesh da 3,9 mm.** `suolo/README.md:29`.
   La scheda dichiara 3,3 M di triangoli: con `8h² + 6h²(n−1)` torna solo h = 256, n = 8 (3 276 800). Allora i 3,9 mm valgono entro 1 m dall'eroe. Quota dei pixel per passo della griglia:

   | camera | 3,9 mm | 7,8 | 15,6 | 31 | oltre |
   |---|---|---|---|---|---|
   | gioco | **4%** | 18% | 45% | 19% | 14% |
   | radente | 46% | 38% | 8% | 4% | 4% |

   Errore di distanza lungo il raggio nella camera di gioco, contro ricerca fitta sull'altezza piena (mia simulazione, terreno piano, un materiale): ciottoli **riferimento 3,4 mm, anello + marcia 0,8 mm**; selciato 2,4 contro 0,5; sentiero 1,1 contro 0,3. Il riferimento sbaglia più della tecnica che giudica: gli 8,6/255 contengono anche il suo errore.
   Inoltre `ref_game.png` (01:32) è più vecchia del codice (`ground_pixel` 01:58, `land.gd` 01:57), e nel repository non c'è lo script che calcola la tabella.
   *Correzione:* verità con marcia a 256 passi dal punto più alto del rilievo, senza mesh; oppure griglia uniforme fitta su un riquadro. Rifare la tabella.

2. **[P] "Mesh due volte più larga perde quasi niente": alla camera di gioco non è una prova.** `suolo/README.md:35-38`.
   Con h = 64 le due mesh (156 e 131 mila triangoli) sono identiche oltre 1 m dall'eroe: cambiano il **4%** dei pixel. 8,6 contro 8,6 era obbligato. Il 45% dell'immagine ha celle da 6,25 cm, non da 1,56.
   La tesi però **regge**: camera radente, raggi sbagliati di oltre 2 cm 8,4% contro 8,5% (ciottoli). Dove la cella è da 6-12 cm salgono al 24-37%.
   *Correzione:* scrivere "1,56 cm entro 1 m", e provare con h costante in metri.

3. **[P] Tronco: la formula è del secondo ordine, non esatta.** `pixel/relief_march.gdshaderinc:99-108,140,144`; `pixel/README.md:23`.
   Esatto: `r = √(R² − 2Rcs + s²)`. Il codice tiene `R − cs + s² sin²θ/2R`; manca `+ c·sin²θ·s³/2R²`. Anche la UV avanza di `s·sinθ` invece di `R·atan(s sinθ / (R − cs))`, e la corda è `2Rc/sin²θ` invece di `2Rc`.
   Con R 0,35-0,40 m, H 5,5 cm, cosθ 0,4: quota sbagliata fino a 18-20 mm su 55, UV fino a 31-36 mm. Sulla corteccia vera, R 0,375:

   | cosθ | raggi che colpiscono, esatto / codice | punto spostato di oltre 5 mm |
   |---|---|---|
   | 0,2 | 14,8 / 15,2% | 1% |
   | 0,3 | 50,4 / 54,4% | 32% |
   | 0,4 | 79,2 / 83,9% | 42% |
   | 0,5 | 99,7 / 100% | 44% |
   | 0,7 | 100 / 100% | 10% |

   La sagoma è un po' troppo piena e il disegno scivola nella fascia vicino al bordo. **La verità a 256 passi usa la stessa formula e non può vederlo.**
   *Correzione* (con R = 1/κ): `z = z0 − (R − length(vec2(R − c·s, s·sinθ)))/H`; UV con `R·atan(s·sinθ, R − c·s)`; lunghezza `2Rc` quando il raggio esce. Esatto per raggi perpendicolari all'asse, secondo ordine negli altri.

4. **[P/D] La quota dei materiali è congelata durante la marcia.** `suolo/ground_pixel.gdshaderinc:23,32,86`.
   `Y` contiene `0,22·(quota_i − quota_max)`, ma `p.drop` si legge una volta in `v_world.xz` e resta fisso per tutto il raggio. Sul terreno di prova, senza rumore, quella quota cambia fino a **0,25-0,31 m per metro**: 5-6 mm in 2 cm, 4-5 cm su 16 cm, contro un margine di 3 mm. A camera radente (pendenza del raggio 0,1-0,3) la rampa sale quanto il raggio scende. Tocca solo le fasce fra due materiali. L'effetto sull'immagine non l'ho misurato.
   *Correzione:* due letture in più di `share_map` prima del ciclo e `drop(t) = drop0 + dot(gradiente, eye.xz)·t`; rileggere `pick_ground` nel punto trovato.

5. **[P] L'ombra scolpita sporge dalla mesh che dovrebbe proteggere.** `scolpito/scolpisci.py:494-500`.
   Il commento dice "pulled in a little so that it never shades the finer surface": falso, il rientro è 6 mm e l'errore ammesso del livello è 16. Punti in cui la mesh d'ombra sta **sopra** quella da 4 mm: muro 6,1% (max 12 mm), coppi 9,5% (max 15), paglia 13,8% (max 50). Il bias della luce può nasconderlo: va guardato con sole radente.
   *Correzione:* rientrare ogni vertice dell'errore massimo dei suoi triangoli, oppure almeno di 16 mm.

6. **[P] I livelli 4/8/16/32 mm non sono un errore massimo garantito.** `scolpito/triangola.py:140-149`, `scolpisci.py:361,365`.
   - Si controlla `|errore lungo N|/√(1+|∇h|²)`: è la distanza dal piano tangente, non dalla superficie. Lo scarto **lungo la normale liscia** vale, al 99° percentile sui livelli 4/8/16/32: muro 4,9/7,7/15/28 mm, coppi 10/12/16/32, paglia 8/12/18/30, con massimi di 16-65 mm sulla paglia. Dalla mesh alla superficie (verso mai misurato) va meglio: 99° percentile 3-6 mm al livello 4.
   - I nodi a meno di 2,2 celle (6,6 mm) dal bordo non si controllano mai (`ok`): sulla paglia il 99° percentile lì è 12/18/24/41 mm.
   - Se si arriva a `cap` (`triangola.py:180`) il ciclo finisce senza avviso. Non succede nei pezzi attuali.
   *Correzione:* dire "tolleranza", controllare anche la fascia con peso pieno, avvisare quando si arriva a `cap`.

7. **[P] Passo della paglia troppo lungo.** `pixel/materiale.gd:7-11`: "about 2-3% of wrong rays".
   Raggi che sbagliano di oltre 1 cm, con tanθ 1/2/4/6, direzioni a caso, mip 0: muro a secco 1,0/1,3/2,6/4,3; malta 0,4/0,7/1,9/3,3; coppi 0,7/1,2/2,4/3,8; selciato 0,2/1,1/2,5/2,7; corteccia 0,3/1,5/3,7/5,3; **paglia 5/13/24/37**. Di traverso ai fili anche peggio (50% a tanθ 6, mip 1); lungo la falda 0,6-13%. Le viste di prova guardano lungo la falda, per questo l'immagine sbaglia poco.
   *Correzione:* passo più corto di traverso ai fili (circa 8 mm), oppure un mip in più per la paglia.

8. **[D] Spigolo: il raggio può superare un altro lato.** `pixel/relief_march.gdshaderinc:161-164`.
   `relief_ray_edges` accorcia `len` al primo lato libero; `relief_ray_corner` poi la riallunga senza ricordarlo. Vicino a uno spigolo verticale **e** al bordo alto, la marcia continua nel vuoto oltre il muro. Tocca solo una zona larga quanto la profondità.
   *Correzione:* conservare l'uscita dagli altri lati e usarla come massimo.

9. **[P] Cielo troppo chiaro da lontano.** `luce/relief_light.gdshaderinc:57-59`.
   La media dei mip di `√(t/2)`, poi al quadrato, sottostima la tangente (Jensen): al mip 6 resta il 64-85% di quella media. `relief_softness` lo compensa per il sole, niente lo fa per `relief_sky`: muro a secco 0,876 invece di 0,795, selciato 0,964 contro 0,889, ciottoli 0,903 contro 0,840. Trascurabile fino al mip 2.
   *Correzione:* mettere il cielo medio in un canale proprio, o una piccola correzione per mip.

10. **[D] Suolo: il codice usa due materiali, la formula tutti.** `suolo/ground.gdshaderinc:49-60`, `README.md:8`. Dove il secondo e il terzo si scambiano di posto l'altezza fa uno scalino. Nel terreno di prova tre materiali non convivono quasi mai: non è provato.

## 2. Affermazioni non dimostrate

- **Pixel, "verità a 256 passi"**: è una prova di **convergenza**. Condivide con la tecnica formula del raggio, mip, bordi, dissolvenza e orizzonti. Dimostra che 5-24 passi bastano, non che il rilievo somigli alla geometria vera. Serve un confronto con mesh densa, come ha fatto `luce/`.
- **Coni, "stessa immagine, 12-16% di letture in più"**: con i file attuali non torna. `corner_12` errore 0,91 contro 0,35 e letture +22%; `eave` 0,94 contro 0,79 e +38%. Le immagini `cones` sono delle 01:47, `on` e `truth` delle 01:58, lo shader delle 01:56: vanno rifatte. Scartare i coni resta ragionevole.
- **Movimento (0,13% e 1,3%)**: i 40 fotogrammi non ci sono più, non ricontrollabile.
- **Ombre, 2,2 contro 0,6**: il riferimento è la stessa marcia con 128 letture e la stessa penombra inventata (`hard = 8`), quindi favorisce la marcia. Non dice che gli orizzonti siano peggiori.
- **Letture a schermo**: ne trovo di più (corner_1_5 4,1 e non 3,9; corner_4 2,75 e non 2,5; corner_12 2,1 e non 1,6).
- **Suolo, S2 batte S1**: il piatto non ha orizzonti e il riferimento sì; l'errore mescola forma e luce. Il README lo ammette solo per il confronto a colori.
- **Luce, "bastano i mip normali"**: con sole a 15° e mip 5-7 resta un errore medio di 0,11-0,14 su V (−0,09/−0,14 di deriva). Vero a 30°, non col sole basso.
- **Scolpito, "da un campionamento molto più fine"** (commento in `prova.py:60`): sono gli stessi nodi da 3 mm che l'algoritmo controlla. Ho provato fuori dai nodi: cambia meno di 0,5 mm, quindi il numero regge.
- **Finestra "1,5·errore + 3 mm"**: è un'euristica, non una garanzia, e il README tace il tetto di 2,8 cm (`leftover`), che nella camera di gioco taglia il 16% dei raggi sui ciottoli. In pratica funziona: sbagliano oltre 2 cm l'1,0% dei raggi in gioco e l'8,4% a camera radente.

## 3. Verificato giusto

- **Piano:** quota lungo il raggio, lunghezza, limite di tanθ, secante (nel suolo e nel pixel), pendenza del raggio rispetto al terreno, prossimità al bordo in pixel.
- **UV e assi:** gradienti e tangenti dalle derivate, con segni, UV specchiate e ruotate; direzione `−V` delle normali; assi del suolo e dei pezzi scolpiti. Rifatte le correlazioni di `assi.py`: 0,87-0,96, tornano (nel caso "sole a 0°" il segno di V è indistinguibile: 0,95 e 0,95).
- **Spigolo:** intersezione delle due facce, piega della UV, rotazione degli assi.
- **Orizzonte:** inviluppo periodico contro forza bruta anche su rumore: scarto fino a 5e-7. Decodifica, seno della differenza, peso `1/(1+t²)`. Lo smoothstep dista dal disco vero al massimo 0,039. Fra i texel la codifica sbaglia 0,006-0,015 sulla tangente (paglia 0,05). Rifatti i numeri di `verifica.py` per muro a secco e arenaria: tornano.
- **Anello:** scatto, bordo interno, geomorph completo al bordo (la distanza è sempre oltre h − 3), incastro sul metro del terreno, conteggio dei triangoli: niente fessure per costruzione.
- **Triangolazione:** predicati, flip, livelli annidati, Douglas-Peucker sui bordi, tabella comune dei giunti: niente crepe **dentro** un pezzo. Fra pezzi a livelli diversi non c'è garanzia.
- **Scale:** `tile_m`, `depth_m`, texel, mip del vertice e del pixel, densità di pixel QHD, soglia dei livelli.
- **Tabella dell'errore di `pixel/`:** rifatta sulle immagini presenti, colonne dell'errore tutte uguali al README.
