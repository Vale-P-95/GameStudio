<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# Pagine: texture virtuale

**Ipotesi:** una texture 16K si può disegnare tenendo in memoria solo i quadratini visibili, senza differenze visibili dalla texture intera.
**Stato:** concluso nel cloud. **Immagine e memoria: sì.** Movimento: bene camminando, sfocature brevi correndo a QHD o girandosi di scatto. **Costo sulla scheda video: non misurato.**

![confronto](confronto.jpg)

## Come funziona
1. `vt_page_file.gd`: file di pagine da 128 pixel più 8 di bordo per lato. Ogni pagina ha dentro anche la sua metà. Colore+ruvidità BC7, normali BC5.
2. `vt_page_tree.gd` (CPU) oppure `vt_feedback.gd` (disegno piccolo riletto): quali pagine servono.
3. `vt_streamer.gd`: legge su thread, carica entro un tetto per fotogramma, le più grossolane prima. `vt_lru.gd` libera quelle ferme da più tempo. Le pagine chieste in anticipo occupano solo posti che nessun altro vuole e cedono sempre il loro a quelle visibili; contano nel calcolo dello spazio e perdono dettaglio per prime (`later_bias`).
4. `vt_pool.gd`: memoria fissa, una texture array con una pagina per strato. `vt_indirection.gd`: tabella che dice dove sta ogni pagina; se manca, indica quella più grossolana già presente. L'ultima è sempre in memoria: sfocato, mai vuoto.
5. `virtual_texture.gdshaderinc`: `vt_locate` una volta, `vt_read` per ogni mappa.

**Perché l'array e non `texture_copy`:** `texture_update` riscrive uno strato intero, che qui è proprio una pagina. Provate entrambe: byte identici, 15-19 µs a mappa contro 22-23. Limite: circa 2048 strati su molte schede.
**Bordo:** con anisotropia N la lettura esce di N texel dal quadratino, più 2 per il filtro sulla metà interna. Con 8x si arrivava a 10 (11 in diagonale) contro un bordo di 8. Due cure:
- bordo 16: pagine da 160, **+23% di memoria e disco**;
- anisotropia **6** (scelta): nessun byte in più. Costa fino a 0,4 livelli di nitidezza, solo dove un pixel copre più di 6 texel in lungo per uno in largo. 6 + 2 = 8.

Lo shader calcola i due assi veri dell'impronta (`vt_axes`) e li passa alla scheda, così livello e lunghezza non dipendono dalla sua regola. Il progetto può restare a 8x o 16x.
**Dissolvenza:** una pagina nuova parte dalla propria metà interna, cioè da ciò che si vedeva prima, e diventa nitida in 0,15 s. L'ora d'arrivo sta nel terzo byte della tabella: **nessuna lettura in più**.
**Quale livello serve:** con densità `s1 >= s2` e inclinazione `t`, `rho >= max(s2, sqrt((s1² + (s2 / cos t)²) / 2) / N)` per metro coperto da un pixel. È la formula di `bisogno/`; prima c'era `s1 / (cos t · N)`, che non è un limite inferiore. Vale sia con gli assi veri sia con la regola di Vulkan. Le scale diverse sui tre assi e oblique sono comprese.

## Uso
```
cd prototypes/flusso-texture/pagine; G=../../../tools/godot/model_lab/godot_forward.sh
SCREEN=960x540 bash $G --path . bake/bake.tscn      # una volta: 2,7 GB in /tmp/vt/data
godot --headless --path . -s res://tests/run_tests.gd   # 63 controlli, 0 falliti
SCREEN=960x540 bash $G --path . measure.tscn -- one     # full | 4k | one | two | fade | upload | motion | qhd
python3 -B compare.py                                   # dopo full, 4k, one e two: numeri e confronto.jpg
```

## Misure
Pavimento e muro di 16 m con la stessa 16K, sfera con una 4K, due mappe ciascuna. Lavapipe, macchina condivisa: i tempi sono CPU, indicativi.

| Memoria | MiB |
|---|---|
| Texture intere (16K + 4K, due mappe) | 725,3 |
| Solo il muro ridotto a 4K, due mappe | 42,7 |
| Pagine: 1024 posti + tabelle (91 KiB) | **50,6** |
| Pagine: 2048 posti, per QHD | 101 |

**Immagine**, 960x540, contro la 16K intera **con lo stesso filtro** (PSNR in dB, più alto è meglio; sopra 50 non si vede)

| Vista | Tutta | Solo bordi pagina | Pixel con errore > 8 su 255 | Con la 4K normale |
|---|---|---|---|---|
| Generale | 80,0 | 72,1 | 0 | 88 (uguale) |
| Pavimento radente | 70,2 | 62,5 | 1 | 37,1 |
| Muro radente | 72,4 | 67,3 | 1 | 31,2 |
| Muro a 0,8 m | 72,0 | 72,2 | 0 | 35,3 |
| Sfera | 77,9 | 73,6 | 1 | 72 (uguale) |

- **Giunte:** nessuna riga, neppure di striscio. Resta al massimo 1 pixel su 518.400 (errore massimo 15; con la regola vecchia 9 pixel e 33).
- **Costo dell'anisotropia 6:** la 16K intera letta a 6x sta a 42,6-51 dB da quella a 8x della scheda (prima, con lo stesso confronto a 8x, 43,7-51,5).
- **Arrivo in ritardo**, muro a 0,3 m, 43 pagine insieme: il salto più grande fra due fotogrammi scende da 4,73 a 0,76 su 255 (scarto quadratico medio di tutta l'immagine).
- **Passaggi di livello:** compresi nelle viste radenti, nessuno stacco quando le pagine ci sono.
- **Bordo 4, senza metà interna** (36,1 MiB, 3x, due tabelle e due pagine): 40-58 dB contro la 6x. Una parte dell'errore è il filtro 3x, non le giunte. Niente dissolvenza.
- Il 16K serve **solo da vicino**: nella vista generale la 4K è identica.

**Letture nello shader**, con due mappe: texture normale 2; pagine **3** (1 tabella + 1 a mappa); variante a bordo 4: 6.

**Pagine per vista** (generale / pavimento / muro radente / muro vicino / sfera)

| | Chieste dalla CPU | Davvero visibili |
|---|---|---|
| 960x540 | 406 / 391 / 441 / 295 / 615 | - |
| 2560x1440 | 1960 / 1077 / 1664 / 295 / 2091 | 1220 / 594 / 824 / 158 / 1013 |

**Movimento a 2560x1440**, 2048 posti, disco simulato con almeno 2 fotogrammi di ritardo. Percentuale di pixel più sfocati del dovuto, media (peggiore), quasi sempre di 1-1,5 livelli:

| | CPU, 16 pagine a fotogramma | CPU con anticipo, 32 | Rilettura, 16 |
|---|---|---|---|
| Camminare 1,8 m/s | 3,1 (4,4) | 0,1 (0,2) | 3,3 (5,0) |
| Correre 6 m/s lungo il muro | 36,7 (45,1) | **10,1 (17,1)** | 37,3 (44,7) |
| Mezzo giro in 0,5 s | 71,5 (98,5) | **41,5 (80,4)** | 67,2 (94,2) |
| Teletrasporto | 77,5 (100) | **49,6 (100)** | 68,3 (100) |

Correndo i numeri sono **peggiori di prima** (erano 27,9 e 3,1). La causa più probabile: gli assi veri chiedono un livello più fine dove l'impronta è obliqua, quindi in alcune viste servono fino al 35% di pagine in più, e il tetto di 32 a fotogramma è pieno. Si guadagna nitidezza da fermi, si paga in corsa: il tetto è la manopola.

La seconda colonna cambia due cose, anticipo e tetto. A 960x540 nel mezzo giro l'anticipo da solo non è servito (25,7% con e senza); passare a 32 pagine sì (15,6%). A quella misura, con 32, tutto torna nitido circa 5 fotogrammi dopo il giro e 7 dopo il teletrasporto; a QHD circa 20 dopo il teletrasporto e più di 30 dopo il giro.

| Tempo sul thread principale | |
|---|---|
| Copiare una pagina nella memoria (2 mappe) | 30-38 µs |
| Pagina completa, con tabella e posto da liberare | circa 40-70 µs |
| Rinfrescare la tabella | 40-120 µs a fotogramma |
| Trovare le pagine, CPU | 1-1,4 ms a 960x540; **2-5 ms a QHD** (circa il doppio con anticipo) |
| Leggere la rilettura; poi ordinare le richieste | 0,5-0,8 + 0,2-1 ms a 960x540; 4-8 + 1-3 ms a QHD |

## Consiglio: analisi sulla CPU
- **Non salta nulla:** 0% dei pixel fuori dalle richieste (0,03% quando la memoria è piena e abbassa il dettaglio), contro 1,6-16% della rilettura in movimento a un ottavo di misura.
- Nessun disegno in più e nessun ritardo; può prevedere. Dà lo stesso risultato su un thread, provato.
- **Prezzo:** chiede circa il doppio delle pagine visibili, perché non vede ciò che è coperto e abbonda. Chiedere un quarto di livello in meno ne toglie fino al 26% e lascia sfocato al massimo il 4,8% dei pixel.
- **Provato anche il difficile** (28.000 punti a caso per caso, 2560x1440): UV stirate 4 e 10 volte in vista radente, scale diverse sui tre assi, oblique, specchiate. Pixel senza la loro pagina: **0**. Con la formula vecchia: 10-11% con UV stirate 4x, fino al 51% con scala (1, 1, 0,25). Il prezzo è chiedere di più: 816 pagine a vista invece di 309 nel caso stirato 4x.
- La rilettura serve per mesh deformate, UV calcolate nello shader o scene con molti muri che si coprono.
- **Prima del gioco:** ricerca e ordinamento vanno spostati su un thread o in C++. In GDScript sul principale, a QHD, mangiano fino a 8 ms su 16,7 (oltre 10 con l'anticipo). Teletrasporti e cambi scena: caricare prima di mostrare.

## Errori trovati
- **Tabella letta male:** Godot mostra una `R8G8` via `Texture2DRD` come grigio + alfa, quindi `.rg` ripete il primo valore. Si leggeva `.ra`; ora la tabella è `R8G8B8A8` e il problema non c'è più. Prima della correzione l'immagine era a 10-14 dB, coi dati in memoria giusti.
- **Lavapipe ignora l'anisotropia in `textureGrad`:** anche la texture intera letta così perde (28-32 dB nelle viste radenti). Con lo shader vero, qui le pagine danno 33-38 dB contro `texture()`. Per confrontare le pagine e non il filtro, entrambe le immagini usano un filtro anisotropo scritto nello shader (`VT_SHADER_PROBES`), che contro `texture()` sta a 43-51 dB.

## Limiti
- **Da provare sulla GTX 1660 Super:** costo di `textureGrad`, giunte col filtro della scheda, tempi di copia e disco vero. Il percorso `textureGrad` anisotropo qui non è verificabile.
- A QHD ho contato le pagine, non confrontato le immagini. La sfera chiede 2091 pagine: più dei 2048 posti. Lo streamer allora abbassa un po' il dettaglio per tutti.
- La dissolvenza copre **un livello**. Se manca di più, la parte oltre il primo livello compare ancora di colpo: dopo un teletrasporto può succedere.
- Solo tre oggetti fermi e texture quadrate; UV ripetute, triplanare, Terrain3D e altezza non provati. La tabella si riscrive intera: per texture più grandi costerà di più.
- Su disco le pagine occupano 1,58 volte la texture intera, per bordi e metà ripetute.
- La rilettura è stata provata solo a un ottavo di misura e su lavapipe arriva dopo 1 fotogramma; su una scheda vera può metterci di più.
