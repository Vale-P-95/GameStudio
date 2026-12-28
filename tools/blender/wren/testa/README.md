# Testa di Wren: da Meshy e Tripo alla testa di gioco

Gli script numerati si lanciano in ordine e si scambiano i file nella cartella di lavoro `/tmp/wren-testa/`. Quelli da 17 in poi vanno lanciati stando in quella cartella. Servono Blender 5.3 come modulo Python (`bpy`), `scipy` e `Pillow`; 10, 11, 13, 17, 20 e `misura_larghezze.py` chiedono anche `opencv` e `mediapipe`.

| Passi | Cosa fanno |
|---|---|
| 01-04 | importano le due teste, portano Tripo sulla forma di Meshy, lisciano i solchi dei capelli |
| 05-07 | adattano la topologia di MakeHuman (CC0) alla forma, con anelli su palpebre e labbra, e stendono le UV |
| 08-12 | cuociono le mappe 4K e le ritoccano: spessore, orli, palpebra, lentiggini |
| 13-15 | texture dell'occhio, angolo interno, montaggio con cornea e ciglia (`ciglia.py`) |
| 16-19 | render della testa calva e allineamento delle quattro viste della tavola |
| 20-22 | verso dei fili dalla tavola, volume dalle sagome, strisce dei capelli |
| 23 | render di controllo con ottica lunga, come la tavola |
| 24-29 | capelli rifiniti, palpebra e segni ripuliti, ciglia nuove, testa rimontata |
| 30 | 52 espressioni, denti, gengive e lingua |
| 31 | schiarisce i puntini quasi neri lasciati dal generatore su tempie e zigomi |
| 32-34 | pelle verso la tavola, sopracciglia, lentiggini e barba corta; palpebre riaperte di 1,6 mm senza toccare il battito; piega dipinta sotto l'occhio sinistro tolta |
| 35 | narici e orecchie ricolorate seguendo la forma (`zona_texel.py` è la parte comune a 34 e 35) |
| 36 | pieghe delle orecchie più profonde, con un tetto di 1,3 mm |
| 37 | rossore, lentiggini e pori |
| 38 | palpebre, piega, caruncola e sopracciglia ridipinte sul piano frontale a 25 pixel per millimetro, dai contorni letti sulla tavola |
| 39 | palpebra alta abbassata di 0,47 mm senza toccare il battito; 520 peli di sopracciglia modellati, con le loro espressioni |
| 40 | iride nocciola oliva, più chiara in basso, con l'ombra della palpebra |
| 41 | strisce dei capelli ritagliate sulla parte dipinta: 30% di area in meno, stessa immagine (si lancia sul personaggio montato, dopo `corpo/23_altezza.py`) |

`prova_solo_tripo.py` rimette la stessa testa sulla forma di Tripo; `misura_larghezze.py` confronta le proporzioni con la tavola.

I file di lavoro pesanti (`.blend`, mappe 4K) stanno nei file del progetto, `wren/testa/lavoro/`, non qui.
**Da sapere:** gli script sono nati uno alla volta e i percorsi sono stati unificati dopo. La catena intera non è ancora stata rilanciata da zero.
