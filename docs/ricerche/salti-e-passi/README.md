# Salti, atterraggi, passo furtivo e corsa laterale: riferimenti

Ricerca del 1/1/2027 per le mosse chieste da Valerio. Serve a scegliere le pose; la tecnica è nella scheda [animazioni](../../tecniche/animazioni.md#salti-nuovi-atterraggi-passo-furtivo-e-corsa-laterale).

## Come leggere questa cartella
- **Catture CMU:** persone vere, libere anche nei prodotti venduti ([crediti](../../third-party/art-assets.md)). Da queste vengono le pose; i file non sono nel repository.
- **Video su YouTube:** guardati fotogramma per fotogramma nel browser. Non sono di uso libero, quindi si tiene solo il link (D-106).
- **Misurato:** tempi, distanze e angoli letti sulle catture. **Dedotto:** le quote degli atterraggi e le velocità di gioco, da provare.

## Da dove viene ogni mossa
| Mossa | Cattura (scheda) | Misure sulla persona vera |
|---|---|---|
| Balzo a piedi uniti | 105_41 (`salto_pari.json`) | circa 1,6 m, 0,4 s in aria; dopo il contatto scende fino a 139° di ginocchio (sul corpo di Wren) |
| Balzo con presa al bordo | nessuna (`presa_volo.json`), pose scritte da noi | dal [video del salto al muro](https://www.youtube.com/watch?v=7JiawumCcfA), 6:34-6:40, rallentato: corpo disteso allo stacco, ginocchia su in volo, mani e piedi quasi insieme, poi le gambe assorbono |
| Atterraggio basso | 13_19 (`atterra_basso.json`) | salto di circa 1,45 m; ginocchio a circa 85° |
| Atterraggio medio | 105_41, la discesa | fondo 0,23 s dopo il contatto |
| Atterraggio che riparte | 131_07 (`atterra_corsa.json`) | primo passo circa 0,6 s dopo l'arrivo |
| Camminata accovacciata | 136_09 (`furtivo.json`) | ciclo 1,3 s e 1,1 m, quindi circa 0,85 m/s; bacino all'83% dell'altezza in piedi; ginocchio fra 55° e 103° |
| Corsa laterale | 141_32, camminata incrociata, allargata e abbassata (`laterale_incrocio.json`) | [video di corsa laterale](https://www.youtube.com/watch?v=VPjHigF8hIs), 2,7-3,5 s: ciclo di circa 0,63 s, busto inclinato, braccia larghe |
| Passo laterale di guardia | 102_28, difesa nel basket (`laterale.json`) | fino a 2,6 m/s, i piedi non si incrociano |

## Limiti
- Le catture sono su terreno piano: le quote degli atterraggi (1 m, 2,5 m) sono una proposta, non una misura.
- La corsa laterale è la meno sicura: nessuna cattura trovata corre di lato incrociando i piedi. Ritmo e braccia vanno presi dal video quando si anima.
- Mixkit non ha riprese adatte: nei salti c'è quasi sempre una capriola in aria, i ladri camminano in piedi.
- Scartate: 139_32 e 143_41 (furtivi poco piegati), 127_13 (schivata in corsa), 143_07 (saltelli di lato), 01_11 (scende a gradini).
