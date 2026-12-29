# Appiglio e arrampicata: come si muove il corpo

Ricerca del 29/12/2026 per le mosse nuove di Wren (D-091, D-094).

## Fonti
| Fonte | Che cosa dà | Licenza e uso |
|---|---|---|
| [LAAS Parkour MoCap](https://gepettoweb.laas.fr/parkour/), 12 risalite sulla sbarra (`mu*`) | presa, trazione, spinta, braccia tese | non dichiarata: solo studio e misure |
| Mixkit [50919](https://mixkit.co/free-stock-video/a-young-athletic-man-rapidly-climbs-the-climbing-training-wall-50919/), [50920](https://mixkit.co/free-stock-video/a-young-strong-woman-displays-his-athletic-skills-on-the-50920/), [50922](https://mixkit.co/free-stock-video/an-athletic-man-rapidly-climbs-the-climbing-training-wall-and-50922/), [43321](https://mixkit.co/free-stock-video/mountain-climber-climbing-a-vertical-rock-face-43321/) | mani e piedi in salita; le pose vengono da 50920, fotogrammi 290-430 | Mixkit Stock Video Free |
| [Breaking Muscle, climb-up](https://breakingmuscle.com/get-up-that-wall-mastering-the-parkour-climb-up/) | piedi sfalsati di circa 45 cm, spinta della gamba alta insieme alla trazione, poi pressione delle mani | letto con riassunto automatico |

I video stanno nella cartella condivisa del progetto, non nel repository.

## Misurato sulla sbarra (mani a circa 1,93 m)
| Momento | Gomito piegato | Busto | Spalle rispetto alla sbarra |
|---|---|---|---|
| Appeso | 37-48° nella maggior parte delle prove | 22-29° indietro | 0,53-0,59 m sotto |
| Metà spinta, petto sopra | 91-122° (prove con busto in avanti) | 39-46° in avanti | 0,28 m sopra |
| Braccia tese | 19-38° | 16-34° in avanti | 0,57-0,64 m sopra |

La sbarra è libera sotto: le gambe dondolano. Su un muro spingono sulla pietra, quindi le gambe **non** si prendono da qui.

## Pose di Wren
- `tools/blender/wren/anima/parete_pose.py` con le schede `arrampicata.json` (quattro pose approvate; `arrampicata.py` ne fa il ciclo, in cui il piede destro segue il sinistro) e `appiglio.json` (provvisoria: mancano piedi sul muro e uscita in piedi).
- La mano appesa inclina il dorso di circa 22° rispetto alla pietra: con la mano verticale il polso piegava fino a 80°.
