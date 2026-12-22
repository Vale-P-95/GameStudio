# Piano: ambienti su più livelli

*Approvato il 22 dicembre 2026 (D-059), pilota su Stillmere. Proposta originale (P-09): Richiesta di Valerio: negli ambienti aperti niente piattezza; salite, discese, scalinate e ponti, per più immersione e realismo.*

**Skill usate:** `level-design` (metriche del personaggio, percorso critico, scorciatoie senza vicoli ciechi).

![Profili di quota: oggi e proposta](piano-verticalita-profili.jpg)

## 1. Com'è oggi (misurato sulle heightmap lungo il percorso principale)

| Terra | Percorso | Terreno quasi piatto (sotto 3°) | Tratti di 100 m con meno di 2 m di dislivello |
| --- | --- | --- | --- |
| Stillmere | 3,2 km | 84% | 26 su 32 |
| Hollow Plains | 3,4 km | 76% | 13 su 33 |
| Cedar Deep | 2,1 km | 38% | 3 su 21 |

Cedar Deep sale già, ma quasi sempre a pendio liscio: mancano salti netti, ponti e passaggi sopra o sotto.

## 2. L'idea, con quello che fanno altri giochi

Solo principi, niente copie di luoghi o forme.

- **Zelda: Breath of the Wild** ([riassunto](https://www.blog.radiator.debacle.us/2017/10/open-world-level-design-spatial.html)): rilievi a triangolo di tre taglie, che nascondono e poi rivelano; la cima attira, il fianco invita a girare.
- **Dark Souls:** si fa un giro lungo e si riapre una scorciatoia dall'alto verso un posto già noto.
- **Elden Ring:** si vede un luogo sopra o sotto di sé molto prima di capire come arrivarci.
- **Monster Hunter:** le zone di caccia hanno piani diversi collegati, e lo scontro si sposta fra di loro.

## 3. Regole proposte per ogni terra aperta

1. **Tre quote leggibili:** basso (acqua, gole, letti secchi), via (strade e villaggi), alto (crinali, ponti, belvedere).
2. **Un cambio di quota di almeno 3 m ogni 60-80 m** di percorso. Il piatto oltre 100 m è ammesso solo se è voluto (il lago, il vuoto di Hollow Plains, le arene).
3. **Vista prima della strada:** da ogni punto alto si vede la meta successiva e il posto da cui si viene (vale D-039 per i luoghi nascosti).
4. **Ogni salita lunga ha un ritorno breve:** corda, scivolo o passerella che si apre dall'alto.
5. **Niente salti obbligati nuovi:** si usano le mosse che Wren ha già. Scavalco fino a 1,2 m, appiglio fino a 2,2 m, pareti segnate da scalare, capriola oltre 3 m di caduta, danno oltre 6 m.
6. **Leggibilità:** strade sotto i 20°, pendii camminabili fino a 35-40°, oltre è roccia. Alzata dei gradini 0,18 m.
7. **Dove si scivola o si cade si torna sul percorso:** nessuna gola senza uscita e nessuna caduta letale nei primi minuti.

## 4. Terra per terra

### Stillmere (la palude resta piana sull'acqua, il resto si alza)
- Arrivo su un **argine alto**: il lago e la costola del santuario si vedono subito, poi una gradinata scende al villaggio.
- **Villaggio su due piani:** molo in basso, case e passerelle a 3-5 m, scale e ponticelli fra le palafitte.
- Cut Woods: **ceppaie e tronchi caduti** come rampe e passerelle sopra la radura dell'hodag.
- Boschi dell'uomo selvatico: tornanti, muri di roccia, **ponte di corda** sopra la gola.
- Guado in una **valletta incassata** con un ponte di pietra in alto; santuario su uno **sperone** con scalinata.

### Hollow Plains (il vuoto resta, ma ondulato e tagliato)
- Ingresso da un **ciglio** che apre tutta la piana.
- Villaggi a **gradoni con muri di sostegno** e scalette. La PR 341, ancora aperta, ha già un borgo con tre gradoni da 2,5 m, un rialzo di 4,5 m per il mastio e rampe: si parte da lì.
- I dislivelli forti si concentrano nei luoghi; la piana fra un luogo e l'altro resta orizzontale, solo ondulata (art direction).
- **Torrente secco incassato** di 6-8 m, con un ponte crollato e uno intero.
- Campi a terrazze, torri sulle creste, la collina della casa-torre con la salita a spirale.
- Le arene di Khodumodumo e del bonnacon **restano aperte e piane**.

### Cedar Deep (da pendio a foresta a piani)
- **Scalinate di radici** e terrazze del cantiere.
- **Ponti di tronco** e ponti di corda fra una riva e l'altra della gola, con il sentiero sotto.
- Passerelle dei boscaioli attorno ai cedri, scivolo dei tronchi come ritorno.
- **Scalinata** finale ai Grandi Cedri. I fuochi restano su uno spiazzo piano.

### Terre successive
Nascono già con la scheda delle quote: Eight Vales a gradoni con ponti alti (V01, V02, V06 del catalogo), Scrivenhold con scale, archi e case-ponte.

## 5. Come si costruisce

- **Terreno (Terrain3D):** ha una sola quota per punto, un punto ogni metro. Colline, valli e gole si fanno rigenerando le heightmap da `gen_layout.py`. Strapiombi, archi e muri verticali no.
- **Moduli in Blender** (0 crediti, D-055), appoggiati sul terreno: gradinata di pietra, scala di legno, muro di sostegno, passerella, ponte di corda, di tronco e di pietra, parete da scalare, rocce a strati. Molti sono già nel catalogo (C04, V02, V06).
- **Scale:** il personaggio non sale i gradini da solo, quindi ogni scala ha sotto una rampa di collisione invisibile.
- **Creature:** oggi camminano in linea retta, senza navigazione. Con dislivelli e ponti serve una **navmesh** (`NavigationRegion3D`), altrimenti si incastrano o cadono. È il lavoro di codice più grosso del piano; fino ad allora le arene restano senza ostacoli nuovi.
- **Alberi ed erba** si riadattano da soli alla nuova altezza; le pareti di roccia oltre 40-50° le sta aggiungendo il lavoro sul terreno.
- **Controlli:** percorso automatico che cammina strade, scale e ponti (esiste per Hollow Plains), schermate dall'alto e di profilo, misura dei fotogrammi sulla GTX 1660 Super. Le colline aiutano le prestazioni solo se si aggiungono gli occluder.
- **Camera:** da provare sotto i ponti e sulle scale strette.

## 6. Ordine di lavoro

| Fase | Cosa | Si chiude quando |
| --- | --- | --- |
| 1. Pilota | Un tratto di Stillmere: argine d'arrivo, gradinata, villaggio su due piani | Valerio lo ha provato e le regole del §3 sono confermate |
| 2 | Resto di Stillmere e navmesh per le creature | Percorso automatico senza blocchi, arene provate |
| 3 | Hollow Plains | Idem |
| 4 | Cedar Deep | Idem |

Il pilota è in Stillmere perché è la terra più piatta ed è quella della vertical slice.

**Crediti:** nessuno obbligatorio. Facoltativo: una tavola concept Muse per terra (3 × 0,25 = 0,75 crediti).

## 7. Da allineare dopo l'approvazione
`stillmere-level-design.md`, `hollow-plains-level-design.md`, `cedar-deep-level-design.md` (quote e percorsi), `catalogo-strutture-e-oggetti.md` (moduli nuovi).
