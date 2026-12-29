# Appiglio e arrampicata: come si muove il corpo

Ricerca del 29/12/2026 per le mosse nuove di Wren (D-091, D-094).

## Fonti
| Fonte | Che cosa dà | Licenza e uso |
|---|---|---|
| [LAAS Parkour MoCap](https://gepettoweb.laas.fr/parkour/), 12 risalite sulla sbarra (`mu*`) | presa, trazione, spinta, braccia tese | non dichiarata: solo studio e misure |
| Mixkit [50919](https://mixkit.co/free-stock-video/a-young-athletic-man-rapidly-climbs-the-climbing-training-wall-50919/), [50920](https://mixkit.co/free-stock-video/a-young-strong-woman-displays-his-athletic-skills-on-the-50920/), [50922](https://mixkit.co/free-stock-video/an-athletic-man-rapidly-climbs-the-climbing-training-wall-and-50922/), [43321](https://mixkit.co/free-stock-video/mountain-climber-climbing-a-vertical-rock-face-43321/) | mani e piedi in salita; le pose vengono da 50920, fotogrammi 290-430 | Mixkit Stock Video Free |
| Mixkit [21755](https://mixkit.co/free-stock-video/team-parkour-21755/) | risalita su un muretto in rincorsa, vista di lato fino al passo di uscita | Mixkit Stock Video Free |
| [Breaking Muscle, climb-up](https://breakingmuscle.com/get-up-that-wall-mastering-the-parkour-climb-up/) | piedi sfalsati di circa 45 cm, spinta della gamba alta insieme alla trazione, poi pressione delle mani | letto con riassunto automatico |

I video stanno nella cartella condivisa del progetto, non nel repository.

## Misurato sulla sbarra (mani a circa 1,93 m)
| Momento | Gomito piegato | Busto | Spalle rispetto alla sbarra |
|---|---|---|---|
| Appeso | 37-48° nella maggior parte delle prove | 22-29° indietro | 0,53-0,59 m sotto |
| Metà spinta, petto sopra | 91-122° (prove con busto in avanti) | 39-46° in avanti | 0,28 m sopra |
| Braccia tese | 19-38° | 16-34° in avanti | 0,57-0,64 m sopra |

La sbarra è libera sotto: le gambe dondolano. Su un muro spingono sulla pietra, quindi le gambe **non** si prendono da qui.

## Da quale fotogramma viene ogni posa dell'appiglio
| Posa | Video, fotogramma |
|---|---|
| 1. Appeso, piedi sul muro | 43321, 0 (mani); 50922, 60 (piede sul muro) |
| 2. Trazione | 50919, 135 |
| 3. Petto sopra il bordo | 21755, 116 |
| 4. Braccia tese | 21755, 122 |
| 5. Piedi sul bordo | 21755, 129 |
| 6. In piedi | 21755, 134 |

Tempi di 21755 (24 al secondo): mani giù 113, petto sopra 116, braccia tese 119-122, piedi sul bordo 125, in piedi 134, passo 137. È un muretto basso con rincorsa: da appeso a 2,5 m la trazione è più lenta.

## Pose di Wren
- `tools/blender/wren/anima/parete_pose.py` con le schede `arrampicata.json` (quattro pose approvate; `arrampicata.py` ne fa il ciclo, in cui il piede destro segue il sinistro) e `appiglio.json` (sei pose, da approvare).
- La mano appesa inclina il dorso di circa 22° rispetto alla pietra: con la mano verticale il polso piegava fino a 80°.
