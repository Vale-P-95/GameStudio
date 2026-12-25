# Rilievo nel pixel shader (PROTOTYPE - NOT FOR PRODUCTION)

**Ipotesi:** su mesh semplici già esistenti il pixel shader può dare rilievo vero, con contorno e ombre propri.
**Stato:** concluso sull'immagine; **il tempo sulla GTX 1660 Super non è misurato** (qui c'è solo Vulkan software).
**Esito:** sì. Muri, coppi, paglia e corteccia sporgono e tagliano il cielo, con 4-5 letture medie per pixel attraversato.
Confronto: `tavole/pixel.jpg` (sinistra: solo normal map, senza ombra propria; destra: rilievo).

## Prima di tutto: le altezze sono capovolte
In 11 materiali su 14 l'altezza dice il contrario della normal map e del colore (fughe alte, pietre basse), già nella libreria di origine.
Giusti solo `granite_setts`, `ploughed_furrows`, `straw_grass`. `prepara_mappe.py` misura il segno contro la normale e raddrizza.
`materiali/*_h.png` restano capovolti (gli orizzonti `_or0/_or1` sono stati rifatti col segno giusto): qui si usano mappe proprie in `uscita/pixel/mappe`.

## File
| File | Che cosa fa |
|---|---|
| `relief_march.gdshaderinc` | la ricerca riusabile: raggio, bordi, spigolo, riquadro di atlante, coni |
| `relief_surface.gdshaderinc` | materiale completo; varianti `RELIEF_EDGE`, `RELIEF_SHELL`, `RELIEF_ATLAS`, `RELIEF_CONES` |
| `bordi.gd` | aggiunge a una mesh piana i dati dei bordi (CUSTOM0-2), senza cambiarne la forma |
| `materiale.gd`, `prova.gd` | costruttore dei materiali; scena di prova |
| `prepara_mappe.py`, `misura.py` | mappe (altezza, coni, orizzonti); misure |

## Matematica
- Quota lungo il raggio, in metri `s`: `z(s) = z0 − s·cosθ/H + ½κ s² sin²θ/H`. Con κ = 0 è un muro, con κ > 0 un tronco: una sola funzione.
- Passi `N = clamp(H·tanθ / passo, 5, 24)`. Il passo si misura sulle mappe: 24 mm muro a secco e selciato, 30 pietre in malta, 40 coppi, 16 paglia, 14 corteccia.
- Uscita al primo incontro, poi secante: una lettura e un'ultima interpolazione. Mip intero, `λ = ½·log2(area del pixel in texel) + 0,25`.
- Assi e densità delle UV dalle derivate, prese prima del ciclo: nessuna tangente, vale per UV specchiate, ruotate, stirate.
- Dissolvenza: `H` cala da 6 a 3 pixel di sporgenza `p = H·sinθ / (distanza·pixel)`; sotto 3 la marcia è spenta.

## Silhouette
- **Tronchi:** κ dalle derivate della normale liscia. Il raggio che risale fuori dal guscio non copre nulla. Mesh gonfiata di 2 cm nel vertex.
- **Muri e tetti:** CUSTOM0 = distanza da **quattro** lati, non dal più vicino: quella vale 0 su tutti i vertici di un quadrilatero, quindi anche al centro.
- **Spigolo del muro:** pieno solo dove lo dicono entrambe le facce; la seconda si legge piegando la UV oltre lo spigolo. Le pietre girano l'angolo.
- **Gronda:** il fianco della falda riparte dal rilievo di sopra, già sotto quota (`z0 < 1`): così i coppi si stagliano visti da sotto.
- **Bordo morbido:** la distanza minima mancata, in pixel, diventa copertura (`alpha_to_coverage`): con MSAA 2x dà un livello intermedio.
- Guscio gonfiato di H sui muri (`swell=`): funziona e tiene il volume, ma la UV salta di 2·gonfiaggio allo spigolo. Scavare verso l'interno basta.

## Misure (1280×720, MSAA 2x, verità a 256 passi; errore su 255)
| Vista | Errore solo normal map | Errore rilievo | Pixel oltre 16/255 | Letture per pixel attraversato / schermo |
|---|---|---|---|---|
| muro 1,5 m | 34,1 | 1,18 | 1,2% | 4,8 / 3,9 |
| muro 4 m / 12 m | 22,0 / 16,2 | 0,55 / 0,35 | 0,7 / 0,4% | 4,2 / 2,5 e 4,0 / 1,6 |
| muro radente | 23,4 | 1,27 | 1,4% | 5,3 / 3,7 |
| gronda / tetto | 23,8 / 22,2 | 0,79 / 0,64 | 0,8 / 0,7% | 4,2 / 2,1 e 4,8 / 2,8 |
| tronco / paglia | 14,2 / 15,2 | 0,53 / 0,68 | 0,7 / 0,8% | 4,6 / 2,6 e 5,6 / 2,1 |
| selciato | 32,8 | 0,59 | 0,6% | 4,0 / 3,3 |

Errore massimo 197-235: singoli pixel sui contorni. Letture massime 17-44. In QHD: 4,1-4,9 per pixel attraversato, 2,1-4,1 a schermo.
- **Movimento** (40 fotogrammi da 1 cm): saltano di oltre 32/255 lo 0,13% dei pixel a 4 m (640×360) e l'1,3% nella vista ravvicinata `edge` (1280×720), rispetto alla verità.
- **Coni: scartati.** Stessa immagine, letture medie dal 12 al 16% **in più**: la lineare esce già dopo 4-5.
- **Ombre:** orizzonti (2 letture) contro marcia a 8. Sul selciato, verso 128 letture: errore 2,2 contro 0,6 (senza ombra 4,6). Sui muri la marcia fa acne sui fianchi,
  anche a 128, quindi lì manca una verità; gli orizzonti sono puliti. Si tengono gli orizzonti.
- **`LIGHT_VERTEX`:** l'ombra del palo si spezza sulle pietre e l'acne sparisce (`corner_1_5_on` contro `_nobend`).
- **Costo stimato, non misurato:** 0,3-0,7 ms in QHD, dai conti della ricerca, con marcia doppia (prepass) dove c'è il ritaglio.

## Uso
    python3 pixel/prepara_mappe.py          # una volta, circa 4 minuti
    SCREEN=1280x720 ./esegui.sh res://pixel/prova.tscn -- "corner_4:on;corner_4:truth;corner_4:on:reads"
    python3 pixel/misura.py still corner_4

## Limiti
- L'ombra a terra resta quella della mesh liscia; SSAO e contatti pure (`DEPTH` non è scritta).
- `bordi.gd`: facce piane e convesse. Fori di finestre e facce a L vanno divisi in pezzi convessi.
- Lo spigolo pulito chiede UV che proseguono dietro l'angolo; altrimenti spegnere `corner_wrap`.
- Sotto 50 cm i fianchi delle pietre mostrano la texture stirata. Il bordo basso della gronda resta dritto.
- Altezza a 8 bit: le mappe di prova sono lisciate e a mezza precisione (RG16F). BC4/BC5 da provare.
