# Geometria che si infittisce da vicino: stato al 25/12/2026, sera

PROTOTYPE - NOT FOR PRODUCTION. Tutto spento nel gioco. Nessun millisecondo misurato su una scheda vera. In pausa per il ritmo di consumo.

| Cartella | Esito | Seguito |
|---|---|---|
| `minuteria/` | Nelle Pianure vere cambia a colpo d'occhio (`gioco/prima-dopo.jpg`) | avanti |
| `scaglie/` | La pelle del Tarantasio diventa pelle di rettile fino a 4 m (`confronto.jpg`, scena di prova) | avanti |
| `suddivisione/` | Guadagno piccolo ma pulito su secchi, giare, botti | solo una lista corta di oggetti |
| `grappoli/` | Funziona, nessun guadagno visibile sui livelli di Godot | ferma |
| `vertici-che-scivolano/` | Funziona, nessun guadagno visibile | ferma |

## Prossimi passi

1. Misura in QHD con Wren e memoria video: `minuteria/gioco/porta.sh <copia del gioco>`, `--import`, poi `prova_pc.tscn` (comando nel README di `minuteria/`). La fa la sessione "Eliminare scatti, pop-in e lampi". Decide se si va avanti.
2. Minuteria: quota dei cumuli in `DrawnGround` (piedi e collisione), erba tolta dai cumuli, cumuli di centro strada più vari, prova con il suolo in rilievo acceso.
3. Scaglie: ridipingere la pelle del Tarantasio sui nuovi semi (fra 12 e 30 m tornano le celle vecchie), tetto di triangoli con più draghi, prova nel gioco vero.
4. Riscrittura in `src/` solo dopo la misura e il sì di Valerio.

## Difetti trovati dal controllo indipendente e non corretti

- `suddivisione/refine.glsl`: con un oggetto in movimento il controllo di profondità toglie pezzi visibili; manca un margine relativo (sfarfallio anche da fermo su una casa a 9 m); con scala non uniforme l'errore sale fino a 3 volte. Lo scalino del secchio viene da `refine_vertex.gdshaderinc:121`.
- `grappoli/cluster_cut.glsl`: se la lista trabocca si leggono voci non scritte; margine di profondità corto agli angoli dell'immagine.
- `suddivisione` e `grappoli` usano `firstInstance`, che con D3D12 Godot azzera: vanno solo con Vulkan.
- Con due viste contemporanee la mappa di profondità condivisa si rifà a ogni disegno.
- `src/rendering/instance_sieve.glsl` (nel gioco, spento) ha lo stesso margine fisso di 1,2 m: da verificare in movimento.
- L'avviso di 2 texture non liberate all'uscita viene dal motore (`get_white_texture`) e non cresce.

Viste vere del gioco e lanciatore: `/mnt/project-files/geometria-fitta/vista.tgz`.
