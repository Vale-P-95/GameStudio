# Vertici che scivolano

PROTOTIPO, non per la produzione. Stato: concluso in laboratorio, **mai misurato su una scheda vera**.

**Domanda**: si possono cambiare i livelli di dettaglio senza scatti e senza crepe con le mesh normali di Godot 4.7.2?
**Risposta**: sì. Allo scambio l'immagine cambia al massimo di 1/255, contro 33-124/255 dello scambio secco. Il risparmio di
triangoli c'è solo da vicino; da lontano, a pari fedeltà, costa quanto i LOD di Godot. Immagini: `confronto.jpg`.

## Come funziona
1. `costruttore/scivola.cpp` semplifica una volta sola con meshoptimizer, si ferma a errori crescenti e ricorda dove finisce
   ogni vertice tolto. Ogni livello è un indice normale di Godot; il motore sceglie il livello da sé.
2. Ogni vertice porta in `CUSTOM0/1` la sua meta: posizione, normale, tangente, UV e livello in cui sparisce.
3. `shaders/scivola.gdshaderinc` lo sposta verso la meta in base alla sola distanza dalla camera principale. A fine corsa la
   forma coincide triangolo per triangolo col livello seguente. Prepass, colore e ombre fanno lo stesso conto.
4. Gli oggetti grandi sono divisi in pezzi. I bordi non sono bloccati: combaciano perché un vertice non si muove finché tutto
   il suo pezzo non ha cambiato livello (`inizio >= scambio + diametro del pezzo`). Lontano subentra una mesh unica.

`OggettoScivolante.aggiorna(k)` va chiamata se cambiano risoluzione, campo visivo, soglia, rotazione o scala.

## Risultati (1280x720, soglia 0,5 px = 1 px a 2560; lavapipe, quindi nessun tempo)
Migliaia di triangoli a schermo, fra parentesi l'errore medio in 255esimi dal denso sui pixel dell'oggetto e della sua ombra.

| Distanza | Roccia 1.555k: noi | Godot | Trave 1.497k: noi | Godot | Makara 100k: noi | Godot |
|---|---|---|---|---|---|---|
| 1 m | 1.085 (0,28) | 1.555 (0) | 837 (0,81) | 749 (0,56) | 100 (0,21) | 100 (0) |
| 3 m | 802 (0,96) | 1.555 (0) | 383 (2,23) | 374 (1,70) | 84 (0,56) | 100 (0) |
| 4,5 m | 684 (0,99) | 778 (0,84) | 231 (2,91) | 187 (2,70) | 67 (0,68) | 100 (0) |
| 7 m | 467 (1,99) | 389 (1,79) | 149 (3,95) | 94 (3,86) | 53 (1,05) | 100 (0) |
| 14 m | 221 (3,35) | 194 (3,12) | 84 (6,34) | 47 (5,97) | 32 (1,94) | 50 (1,03) |
| 35 m | 108 (5,80) | 97 (5,56) | 36 (10,23) | 23 (9,47) | 22 (3,43) | 25 (2,73) |

"Godot" = LOD automatici dell'importatore, stessa soglia, oggetto intero. Le ombre vanno contate a parte (log `FOTO`).

- **Scambi** (stessa camera, si forza solo il livello): scivolando max 1/255 su 20 scambi, e 0 nei 3 passaggi pezzi -> mesh unica;
  scambio secco 33-124/255.
- **Avvicinamento, 40 fotogrammi**, salto massimo dell'errore medio fra un fotogramma e il seguente: roccia 0,14 (Godot 0,88,
  nostri livelli senza scivolare 0,39); makara 0,09 (Godot 0,94, secco 0,18).
- **Crepe**, 24 viste, pixel in cui si vede attraverso: makara 0 (secco 706), roccia 0 (secco 1.347), roccia ruotata 0 (secco 1.070).
  Nei conti su CPU: 0 spigoli aperti in 40 camere, anche con l'oggetto ruotato a caso; ignorando la rotazione 84-659.
- **Byte per triangolo denso, tutti i livelli compresi**: roccia 29,2 e trave 28,4 (Godot 32,0 e 32,1); makara 51,0 (Godot 35,3).
  Il vertice pesa 32 byte invece di 16; sui modelli fitti si recupera con gli indici a 16 bit dei pezzi.
- **60 copie di un sasso da 145k** (un MultiMesh per livello): 1,35-1,59 M triangoli invece di 8,7; salto massimo 0,011 contro 0,028 dello scambio secco.
- **Chiamate di disegno**: 58 per la roccia, 17 per trave e makara, finché non subentra la mesh unica (1). Godot: 1.

## Limiti trovati
- Durante lo scivolamento l'errore è un po' più alto che con lo scambio secco: la forma si semplifica in anticipo.
- `peso delle normali` = 1 come Godot. Con circa 0,02 la roccia a 14 m scende da 221k a 39k triangoli, ma l'errore sale da 3,3 a 9,2
  e i dettagli di luce si impastano. 1 pixel di errore di posizione non basta a giudicare.
- Modelli con UV a tante isolette: il makara non scende sotto 11k triangoli. Sciogliere i tagli toglie il limite ma fa comparire macchie nere.
- Il cedro del gioco (24k triangoli per 18 m) non ha dettaglio in eccesso: qui la tecnica non serve. Serve partire da modelli fitti.
- Colori di vertice, seconda UV, ossa e blend shape non sono portati. Il makara è provato **fermo**, come una statua.
- Il materiale deve usare il nostro `vertex()`: niente mesh d'ombra ridotta. Ogni shader del gioco che lo usa deve includerlo.
- Non provati: tempi, TAA e vettori di movimento (dal sorgente: il motore ricalcola il vertice vecchio con la camera nuova, quindi ignora
  lo scivolamento), camera ortogonale, riflessi, SDFGI, scala non uniforme.

## Rifare
```sh
D=/home/user/tools/data/vertici-che-scivolano
python3 -I costruttore/leggi_glb.py <repo> assets/art/creatures/makara/makara.glb makara $D   # numpy, pillow; usa gli oggetti LFS già su disco
sh costruttore/costruisci.sh                                                                  # compila e genera (circa 4 minuti)
godot --path . --import
godot --path .                                     # libera: WASD, 1-4 = scivola/secco/Godot/denso, L = livelli
godot --path . -- prova=foto oggetto=makara uscita=/tmp/f/   # anche carrellata, scambi, crepe, peso, folla
python3 costruttore/misura.py /tmp/f foto makara
```
