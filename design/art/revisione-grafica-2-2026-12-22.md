# Seconda revisione: ogni terra giocabile contro i suoi concept (22/12/2026)

Art direction. Terre giocabili: Stillmere, Pianure Cave, Cedar Deep. Dentro ogni terra i punti sono in ordine di importanza.
La prima revisione è in [revisione-grafica-2026-12-22.md](revisione-grafica-2026-12-22.md).

**Come è stata fatta.** Confronto fra i concept e le catture più recenti già nel repo e nelle PR aperte (#436, #447, #456).
Non ho catturato immagini nuove (l'import di Godot nel cloud non si completa): i punti su luce e colore vanno riverificati sul PC.
Nessun credito speso, niente trama.

## Comune alle tre terre

| # | Differenza | Cosa serve | A chi |
|---|---|---|---|
| 0 | Il cielo e l'aria sono un velo chiaro e uniforme: bianco a Stillmere, grigio-lilla nelle Pianure, grigio-verde a Cedar. Nei concept c'è sempre un contrasto fra luce calda e ombre fredde. | Sole più caldo e direzionale, ambiente e ombre tendenti al blu, foschia che colora solo il lontano (distanza d'inizio più alta, densità minore vicino). Parametri per terra, niente filtro a schermo. | Cielo, luce, acqua |

## Stillmere

Fonti: `03-stillmere-ontani.jpg`, `05-stillmere-palafitte.jpg`; `stillmere-santuario-livelli` (#456), `stillmere-massi-muschio`.

| # | Aspetto | Differenza | Cosa serve | A chi |
|---|---|---|---|---|
| 1 | Luce, colore | Cielo bianco e acqua grigio-azzurra chiara; nel concept sole basso dorato e acqua scura che riflette alberi e cielo. | Acqua più scura con riflessi leggibili, sole basso caldo, cielo con gradiente. | Cielo, luce, acqua |
| 2 | Densità | L'orizzonte è aperto e piatto. Il concept è chiuso da quinte di ontani che sfumano nella nebbia. | Due o tre fasce di alberi lontani (sagome o impostor) a quote diverse, con nebbia bassa fra una e l'altra. | Alberi e terreni |
| 3 | Materiali | Le isole sono lastre marrone-arancio lisce, con bordo poligonale netto sull'acqua. | Bordo frastagliato e bagnato (fascia scura), muschio, erba e canne a cavallo della riva. | Alberi e terreni |
| 4 | Densità | Mancano ninfee, ceppi nell'acqua, radici affioranti e legni marci attorno alla passerella. | Dressing lungo il percorso, con gruppi irregolari. | Ambienti |
| 5 | Forma, colore | Le chiome del santuario sono palle verde acceso; il concept ha chiome rade, scure, verde-grigio, con muschio pendente. | Variante ontano da palude: chioma rada, tinta più fredda, filamenti. | Alberi e terreni |

## Pianure Cave

Fonti: concept in `hollow-plains-borgo-concept-2026-12-22.jpg`; catture nello stesso file, `hollow-plains-oggetti-rocce-contorno`.

| # | Aspetto | Differenza | Cosa serve | A chi |
|---|---|---|---|---|
| 1 | Luce, colore | Cielo slavato e ombre deboli; nel concept blu pieno con nuvole tirate e ombre fredde nette. | Vedi punto 0; cielo più saturo in alto, nuvole a strisce. | Cielo, luce, acqua |
| 2 | Colore, materiali | Le pietre di mura e torre sono grigio-oliva e scure; nel concept sono crema caldo e sono la nota più chiara del borgo. | Tinta della pietra verso crema-ocra chiaro, muschio e edera a macchie per staccarla. | Ambienti |
| 3 | Colore | Prato, sentiero e tetti d'erba sono tutti dello stesso ocra. | Macchie verdi vicino al rivo e agli orti, lavanda in cespi più grandi, sentiero lastricato chiaro. | Alberi e terreni |
| 4 | Densità | Oltre le mura c'è una piana vuota; il concept mostra campi, strada e paese lontano. | Pochi gruppi leggeri sul lontano: campi a scacchi nel terreno, filari, qualche tetto. | Alberi e terreni (campi), Ambienti (tetti) |
| 5 | Dettaglio | I panni stesi nel borgo si leggono ancora come rettangoli piatti blu. | Pieghe, orli irregolari e colori diversi, anche su quelli del borgo. | Ambienti |

## Cedar Deep

Fonti: `01-cedar-ponti.jpg`, `02-cedar-boscaioli.jpg`; catture della PR #436, `cedar-deep-corteccia`.
La #436 ha già avvicinato molto gola e villaggio. Restano questi punti.

| # | Aspetto | Differenza | Cosa serve | A chi |
|---|---|---|---|---|
| 1 | Luce, colore | La foschia grigio-verde copre anche il medio piano e spegne i contrasti; nel concept il fondo è blu-viola e la luce è oro. | Foschia blu-viola che parte più lontano; nel fondo della gola una nebbia fredda. | Cielo, luce, acqua |
| 2 | Luce | I raggi sono strisce piatte e rade. | Raggi a fasci di larghezza diversa, con bordo morbido, e macchie di sole corrispondenti a terra. | Cielo, luce, acqua |
| 3 | Materiali | Alla base dei tronchi il muschio è una sfumatura verde liscia; le radici quasi non ci sono. | Muschio con bordo irregolare e rilievo, radici che escono sul terreno e sul sentiero. | Alberi e terreni |
| 4 | Densità | Nel bosco aperto il suolo è piatto, con felci ripetute su terra bruno-rossa. | Cumuli muschiosi, rocce, rami caduti, funghi a gruppi; terra meno satura. | Alberi e terreni |
| 5 | Forma | Sopra il villaggio si vede molto cielo chiaro; nel concept la volta di chiome chiude in alto. | Più chioma alta sopra villaggio e gola, senza aumentare i tronchi. | Alberi e terreni |
| 6 | Dettaglio | Un ponte di corda visto da lontano diventa una barra nera dritta (#436, riquadro centrale a destra). | Catenaria visibile e corrimano anche a distanza (LOD). | Ambienti |

## Contorni

Vale la regola della prima revisione (seppia chiaro `#7C5A42`, spessori per categoria). Nelle catture isolate di pozzo, fontana e muretti il bordo è ancora scuro e marcato: da verificare che la regola sia applicata anche a quei pezzi (Ambienti).
