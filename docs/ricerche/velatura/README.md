# Velatura: una piccola rete per la luce, dentro Godot

Ricerca del 26 e 27/12/2026. Domanda di Valerio: si può fare qualcosa di simile a DLSS 5 per Godot, che giri sulla nostra
GTX 1660 Super senza noleggiare nulla?

**Risposta breve.** Una copia di DLSS 5 no: gira solo sulle RTX 50. Una rete nostra, molto più piccola e con un compito solo, sì.
"Velatura" è un nome provvisorio: va controllato che sia libero prima di pubblicarlo.

## Che cosa fanno gli altri

| Fonte | Che cos'è | Che cosa ne abbiamo preso |
|---|---|---|
| [DLSS 5, annuncio NVIDIA](https://www.nvidia.com/en-us/geforce/news/dlss-5-3d-guided-neural-rendering/) | Rete che ridisegna luce e materiali a fine fotogramma, guidata da colore e movimento. Solo RTX 50. Regolazioni per struttura, toni e maschere | L'idea della guida: la rete riceve dati veri della scena e non inventa oggetti |
| [DLSS 5 in Unity](https://discussions.unity.com/t/1735124) | Prova di un appassionato. Le schede più vecchie delle RTX 50 richiedono librerie non ufficiali | Niente: librerie non ufficiali escluse |
| [HDRNet](https://arxiv.org/abs/1707.02880) (Google, 2017) | Rete su un'immagine minuscola che decide correzioni di colore, poi stese a grandezza piena seguendo i bordi | Lavorare in piccolo e stendere in grande seguendo la profondità |
| [Deep Shading](https://arxiv.org/abs/1603.06078) (2016) | Reti da 71 a 134 mila numeri che imitano effetti di luce; da 17 a 60 ms su GTX 980 Ti a 768x512 | La prova che una rete impara l'occlusione, e che a grandezza piena costa troppo |
| [REGEN](https://arxiv.org/abs/2508.17061) (2025) | Rete che rende realistica l'immagine finale: 32 ms a 960x540 su RTX 4090 | Il motivo per cui non ridisegniamo l'immagine intera |
| [Capelli neurali](https://arxiv.org/abs/2605.17557) (2026) | Rete minuscola con un compito solo, 1 ms a 1080p su scheda grande | Un compito solo per rete |
| Decoding Light, LightSpeed, GDC 2025 | Piccole reti che comprimono luce calcolata prima, da 0,3 a 1 ms su RTX 3090 | Unire luce calcolata prima e rete |
| [FSR 2](https://github.com/GPUOpen-Effects/FidelityFX-FSR2) (AMD) | Ricostruzione da risoluzione più bassa, già dentro Godot. A 1080p Qualità 1,3 ms su RX 590 | Paragone di costo per la fase sui fps |

**Che fonti sono.** Pagine e documentazione di chi produce le tecniche, articoli su arXiv, una discussione di forum e una
presentazione alla GDC. I millisecondi altrui sono su schede diverse dalla nostra: servono per gli ordini di grandezza.

## Che cosa abbiamo costruito

Una domanda sola, a cui oggi il gioco non risponde: **quanto cielo vede ogni punto?** Sotto una grondaia, dentro un fienile
o sotto un albero ne vede poco, e lì la luce d'ambiente deve calare.

1. **La risposta giusta** si calcola con calma, fuori dal gioco: la zona vista da 48 lati del cielo, e per ogni punto si conta
   da quanti lati è scoperto. Tiene conto anche di ciò che è fuori dall'inquadratura.
2. **Luce calcolata prima** ("strada 2"): dagli stessi 48 sguardi si ricava una griglia con un punto ogni metro. In gioco si
   legge e basta. Dà le ombre grandi, non quelle piccole.
3. **La rete** ("strada 1"): 16.504 numeri, 64 KB. Lavora su un'immagine 8 volte più piccola per lato, parte dalla griglia e
   aggiunge le ombre piccole che la griglia non può avere.

Le due strade erano alternative nel piano. Insieme vanno molto meglio che da sole.

## Risultati

Due zone delle Pianure Vuote mai usate per allenare, 12 vedute disegnate da Godot a 1920x1080 nel cloud. Errore medio sulla
quota di cielo scoperto: 0 è identico alla risposta giusta. "Adattato" toglie la differenza di gusto fra scuro e chiaro.

| | Borgo (8 vedute) | adattato | Campi e rocce (4) | adattato | Somiglianza |
|---|---|---|---|---|---|
| Oggi, nessuna ombra d'ambiente | 0,393 | 0,182 | 0,311 | 0,140 | |
| `SkyShade` (PR 720) | 0,221 | 0,171 | 0,269 | 0,120 | 0,27 e 0,42 |
| Solo luce calcolata prima | 0,098 | 0,097 | 0,079 | 0,078 | 0,74 e 0,72 |
| **Velatura: luce calcolata prima e rete** | **0,086** | **0,085** | **0,072** | **0,070** | 0,82 e 0,77 |

- **Il salto grande lo fa la luce calcolata prima.** In una terra ferma questa prima rete toglieva un altro 8-12% di errore: grondaie, pozzo, giunti fra le pietre. Quella di oggi toglie di più (sezione seguente).
- La rete **da sola**, senza griglia, non basta: errore 0,177 contro 0,070 (prova breve, sulle lezioni). Dallo schermo non si può sapere che cosa sta fuori campo.
- Una rete doppia (33 mila numeri) non fa meglio: 0,069 contro 0,067. Teniamo la piccola.
- Godot e PyTorch danno gli stessi numeri: differenza media 0,002 su 12 vedute.

**Tremolio camminando** (tre vedute, sei passi di 4 cm, stessi punti del mondo): l'ombra cambia in media di 2,0, 2,9 e 6,2
su 255, contro 4,4, 5,3 e 9,0 di `SkyShade`. Il caso peggiore è sotto un albero.

`SkyShade` resta più ricca nei dettagli minuti (paglia, bordi sottili), ma scurisce anche dove il cielo si vede bene.

## Che cosa sa fare solo la rete

La luce calcolata prima conosce la terra vuota. Wren, i paesani, le creature e gli oggetti spostati non ci sono: la loro ombra
può metterla solo la rete. L'abbiamo riallenata su 8 zone con loro in scena (334 vedute, 15 minuti sul processore, stessa
grandezza di prima) e provata in due zone mai viste, con due creature mai viste (mapinguari e kelpie).

Errore sulla quota di cielo, sulle vedute da 480x270 delle lezioni:

| | Solo luce calcolata prima | Con la rete | Errore in meno |
|---|---|---|---|
| Borgo, terra ferma | 0,092 | 0,070 | 25% |
| Campi e rocce, terra ferma | 0,062 | 0,055 | 12% |
| Borgo, con Wren e creature | 0,120 | 0,087 | 27% |
| Campi e rocce, con Wren e creature | 0,085 | 0,072 | 15% |
| **Borgo, solo dove cade la loro ombra** | 0,240 | 0,170 | **29%** |
| **Campi e rocce, solo dove cade la loro ombra** | 0,183 | 0,122 | **34%** |

- **Dentro Godot**, 16 vedute a 1080p e 6 in QHD: attorno a Wren e alle creature l'errore scende del 27-29% a 1080p e del 26-31% in QHD. In QHD la rete regge senza riallenarla.
- **Limite:** sotto una creatura grande il suolo resta più chiaro del giusto. La rete vede solo quello che sta nell'inquadratura e smussa.
- **Piante al vento** (tre vedute ferme, sei passi): sulle cose ferme l'ombra cambia in media di 0,4 su 255 e sulle piante mosse di 10,9; con `SkyShade` 0,6 e 13,7.
- **Ore del giorno:** quanto cielo si vede non dipende dall'ora, quindi non serve altro allenamento. Serviva invece una taratura. Con i valori di prima (`strength` 0,8 e una tinta del cielo fissa) a mezzogiorno il fienile era quasi nero e la terra perdeva il suo colore. Ora ogni ora tiene i suoi colori (`sky_share` 0), e nel fienile resta circa un terzo della luce di oggi a mezzogiorno e un quinto di notte.

[Confronto a immagini](../../../production/qa/evidence/velatura/confronto.jpg): oggi, sola luce calcolata prima, Velatura, con Wren e creature.

**A occhio la rete si vede poco.** Nell'immagine finita, fra sola luce calcolata prima e rete cambiano in modo percettibile (più di 8
su 255) dal 2 all'11% dei punti, in tre vedute di mezzogiorno. Fra oggi e la sola luce calcolata prima dal 5 al 16%. La rete è più
vicina al vero, ma se costa più di circa 0,2 ms conviene tenere solo la luce calcolata prima.

**Un'altra strada da confrontare, non provata:** dare a Wren e alle creature poche sfere o capsule che le seguono e calcolare la loro
ombra con una formula. Vale anche per ciò che sta fuori campo e potrebbe costare meno della rete, ma non fa grondaie, pozzi e oggetti minuti.

## Millisecondi: ancora da misurare

Nel cloud non c'è scheda grafica: **qui sotto ci sono solo stime**, a 1080p sulla GTX 1660 Super.

| Pezzo | Stima |
|---|---|
| Lettura della profondità e della griglia | 0,05-0,1 ms |
| Rete, 136 milioni di moltiplicazioni | 0,15-0,25 ms |
| Stesura a grandezza piena | 0,2-0,3 ms |
| **Velatura intera** | **0,4-0,65 ms** |
| Solo luce calcolata prima, senza rete | 0,25-0,4 ms |

Tetto di Valerio: al massimo 3 fps in meno per tutte le modifiche insieme, cioè **0,9 ms** partendo da 60 fps.
Velatura ci starebbe, ma da sola: non resterebbe quasi spazio per altro.
Prende il posto di `SkyShade` (stima 1,4 ms in QHD), che però oggi è spenta: rispetto al gioco attuale è un costo in più, non un risparmio.

Misura sul PC: `tools/audit/gpu_cost_map.py` ha le righe "con Velatura (rete)" e "con Velatura (solo luce calcolata prima)".

## Si possono guadagnare fps?

Solo disegnando meno punti e ricostruendo l'immagine. Dati nostri: metà dei punti per lato nella gola di Eight Vales fa
risparmiare 4,7 ms su 17,0 a 1080p, prima di pagare la ricostruzione.

| Strada | Che cosa ne sappiamo |
|---|---|
| FSR 1 di Godot | Già nel menu. Costa poco, l'immagine perde nettezza. Mai confrontato sul PC |
| FSR 2 di Godot | Costa 1,5-2,3 ms (stima). Provato il 27/12 nel cloud al 67% dei punti per lato: case, terra ed erbe rade restano nitide; il prato fitto e il bordo di Wren che corre si sgranano. **Correzione:** avevamo scritto che i nostri shader non gli danno i movimenti di erba e foglie. È sbagliato: Godot li ricava rifacendo il calcolo con l'ora del fotogramma prima |
| Rete nostra di ricostruzione | Possibile, con un tetto di 1,5 ms. Al 75% dei punti per lato il risparmio stimato è 2,5-3 ms: resterebbero 1-1,5 ms netti, 4-5 fps |

La terza è un lavoro a parte: prove e classifica delle altre idee in [altri-usi.md](altri-usi.md).

## Limiti di oggi

- Provata in una terra sola, su zone di 80 metri. Oltre il bordo della griglia usa un valore fisso.
- La griglia così com'è pesa 3,2 MB di memoria video per ettaro. Per terre intere va compressa: numeri a 8 bit e strati che seguono il suolo la portano a meno di 1 MB per ettaro (conto, non provato).
- Oltre alla griglia servono circa 22 MB di immagini di lavoro a 1080p; 18 li usa anche `SkyShade`. Con `sky_share` 0, il valore di oggi, scendono a circa 6. È un conto, non una misura.
- La griglia non sa di porte che si aprono, paesani e Wren: quelle ombre le mette solo la rete.
- L'erba è trattata come il suolo su cui sta, per non farla tremolare.
- Senza luce di rimbalzo i luoghi chiusi diventavano neri: `strength` 0,6 lascia due quinti della luce.

## Fasi

1. Prototipo e confronto: **fatto**, questa pagina.
2. Prova sul PC di Valerio: millisecondi, memoria video e giudizio a occhio, camminando. Se la rete costa più di quanto si vede, si tiene solo la luce calcolata prima.
3. Le sette terre: griglia compressa, calcolo di una terra intera nel cloud (4-6 minuti ogni 80x80 m), uno strumento da riusare.
