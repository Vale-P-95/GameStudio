# Flusso: nebbia fredda che scorre

**PROTOTYPE - NOT FOR PRODUCTION.** Stato: in corso, manca la misura sul PC.

**Domanda.** Una nebbia calcolata sulla scheda video può scendere dai pendii, riempire le conche, fermarsi a un muro e sfilacciarsi al mattino, spendendo poco?

## Che cosa fa

L'aria fredda è trattata come un liquido leggerissimo steso sul terreno. Ogni cella ricorda quanto è spesso lo strato, quanta acqua contiene e verso dove si muove.
Due griglie da 256×256 seguono la camera: una vicina (celle di 2 m, 512 m di lato) e una lontana (8 m, 2 km). Una terza, fine, fa il varco dietro chi cammina.

- `heavy_air.gd`: la simulazione. Le istruzioni d'uso sono in testa al file. `heavy_air_settings.gd`: tutti i numeri da regolare.
- `aria_pesante.glslinc`: da incollare in chi disegna l'aria; offre `heavy_sigma(vec3 p)`.
- `demo.gd`, `marcia.gd`: solo immagini di prova (128 passi per punto, lente).

**Il mattino.** Il sole toglie acqua, ma la nebbia non sbiadisce tutta insieme:
1. il terreno si scalda a chiazze (`patchy`, `patch_size`) e le sponde girate verso il sole si asciugano prima, se si scrive la direzione in `air.sun` (se resta a zero, il sole è uguale per tutti);
2. nel disegno i buchi si allargano e restano brandelli ancora densi, senza cambiare la quantità media di nebbia.

Chi cambia `water_*` o `extinction` nei numeri deve definire anche `HEAVY_FULL` prima di incollare il file.

## Come si prova

```
./scatto.sh flusso/prove.gd -- massa piana        # nomi a scelta; senza nomi tutte, ma servono molti minuti
./scatto.sh flusso/demo.gd -- alba                # 8 momenti, out/flusso/alba.jpg
./scatto.sh flusso/demo.gd -- mappa               # sei momenti dall'alto
./scatto.sh flusso/demo.gd -- vista valle,muro 160,260
./scatto.sh flusso/demo.gd -- moto muro 200       # una persona attraversa la nebbia
```
Se la macchina è occupata: `LIMIT=590` davanti e poche prove per volta.

## Misurato (disegno software, 25/12/2026)

| Prova | Esito | Limite |
|---|---|---|
| `massa`: 3000 passi | errore 5·10⁻⁸ aria, 6·10⁻⁸ acqua, mai sotto zero | 10⁻⁴ |
| `piana`: nebbia già ferma | dislivello 1 µm, velocità 0 | 1 mm |
| `conca`: versata di lato, freno 0,02 dello studio | 2,5 cm dopo 10 minuti | 5 cm |
| `dondolo`: la stessa, freno del gioco 0,006 | 2,73 m a 5 minuti, 33 cm a 10 | si calma |
| `muro` da 40 cm, alto 3 m | nebbia di 2,5 m: passa 0. Di 5 m: trabocca e resta a 3,15 m | 0 e 3,2 m |
| `casa` | dentro 0, dietro 1,48 m, di fianco 2,10 m | dentro 0 |
| `pendio` del 2% | 0,124 m/s contro 0,124; a regime 0,095 contro 0,097 | 5% |
| `finestra` che si sposta | 55.680 celle, 0 diverse anche di un solo bit | 0 |
| `vento` a 18 m/s su gradini di 30 m | nessun valore rotto, massa esatta a 2·10⁻⁸ | 10⁻⁴ |
| `bilancio`: notte e giorno | 0,5346 m contro 0,5345; di giorno l'acqua finisce | 1% |
| `profilo`: somma contro formula | uguali a sei decimali | 0,1% |
| `profilo`: col 35% dell'acqua | quantità media 0,96 del dovuto, coperto dal 99% al 53%, picco ancora al 70% | media ±20% |
| `macchie`: terreno ruotato di 30° | somiglianza 0,995 | 0,95 |
| `memoria`: creata e liberata 10 volte | 0 byte rimasti | 0 |

**Un difetto vero corretto.** Le velocità erano tenute a 16 bit: sui pendii dolci la spinta di un passo si perdeva nell'arrotondamento e la nebbia scendeva a 0,099 m/s invece di 0,124. Ora sono a 32 bit (+1 MB).
Due prove invece erano sbagliate: pendio e muro venivano letti prima che la nebbia avesse avuto il tempo di arrivare a regime.

**Le macchie a scacchi nella mappa** sono del terreno, non della griglia. La valle di prova è fatta di onde regolari: le macchie più chiare stanno nelle conche chiuse (per esempio a x 88, z −52, profonda 0,6 m), le più deboli sui ripiani. Ruotando il terreno, ruotano con lui.

## Letture e byte

- Memoria: 10,25 MB in tutto. 9 MB le due griglie (72 byte per cella), 0,25 la scia, 1 il rumore 3D. Lo studio ne prevedeva 6,5.
- Un passo: quattro passate su 65.536 celle; griglia vicina 15 volte al secondo, lontana 3,75.
- Per punto d'aria: 5 letture vicino (2 mappe, 3 di rumore), 6 nei 64 m della scia; se il punto è sopra la nebbia, senza le 3 di rumore.
- Tempo sulla GTX 1660 Super: **non misurato**. Lo studio stimava 0,03-0,07 ms medi per la simulazione, con velocità a 16 bit.

## Limiti

- Un solo strato: niente nebbia sotto e sopra un ponte, niente rotoli veri (i ricci vengono dal rumore).
- Col freno del gioco una grande conca dondola per più di 10 minuti. Con 0,02 si calma prima, ma sui pendii dolci la nebbia scende più lenta.
- All'alba la nebbia svanisce in circa 100 secondi. Per farla durare: meno `evaporate` e `loss_day`.
- Dopo 240 s il bordo della nebbia, visto dall'alto, ha piccole ondulazioni: non ne ho cercato la causa.
- Le chiazze calde sono fisse nel mondo e si ripetono ogni 150 m.
- L'ombra di colline e alberi sul suolo non rallenta l'evaporazione: conta solo la pendenza.
- Manca la prova del bilancio con i bordi aperti (quanto entra ed esce dalla finestra).
- Movimento guardato solo a fotogrammi, non in video.
