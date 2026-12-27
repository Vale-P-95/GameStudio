# Grappoli: una maglia densissima che si dirada da sola

PROTOTYPE - NOT FOR PRODUCTION. **Stato:** concluso nel contenitore, **mai misurato su una scheda vera**.
**Ipotesi:** in Godot 4.7.2 di serie si può disegnare una maglia da milioni di triangoli scegliendo il dettaglio pezzo per pezzo, senza fessure né scatti, con i materiali e le ombre del motore.

![confronto](confronto.jpg)

## Come funziona
1. `costruttore/costruisci` (C++, `clusterlod.h`) taglia la maglia in grappoli da 128 triangoli al massimo e costruisce la gerarchia.
2. `cluster_asset.gd` carica vertici e strisce in texture, gerarchia in buffer.
3. `cluster_cut.glsl`, prima di ogni fotogramma, tiene i grappoli con `e(gruppo) > t` e (`originale` oppure `e(gruppo da cui nasce) <= t`), sulle sfere dei **gruppi**. Scarta quelli fuori quadro, di spalle o nascosti nel fotogramma prima.
4. Ogni grappolo è un'istanza di una MultiMesh indiretta. Le ombre hanno una lista loro: soglia 3 px, niente tolto per la camera.

**Il modello ripetuto ha gli indici.** Ogni grappolo è una striscia sola: il triangolo i usa i posti i, i+1, i+2. Le strisce hanno lunghezze diverse, quindi il modello ha 6 superfici (104-280 posti), ognuna col suo comando e il suo tratto di lista; se un tratto è pieno si usa una striscia più lunga.

## Provare
```
costruttore/costruisci.sh     # dati in /home/user/tools/data/grappoli, qualche minuto
godot --headless --path . --import
./prova.sh mode=clusters out=/tmp/x from=6 to=3 frames=40    # mode: clusters, dense, engine, cycle
./misura.sh all /tmp/grappoli
python3 confronta.py error|pops|leaks ... ; python3 foglio.py /tmp/grappoli confronto.jpg    # numpy, pillow
```

## Risultati
Arco in pietra originale, 2.026.828 triangoli, 1280x720, fov 50, soglia 1 px. Errore = differenza media 0-255 dalla maglia densa.

| Distanza | Triangoli: grappoli | LOD del motore | Errore: grappoli | LOD del motore | Vertex shader per triangolo |
|---|---|---|---|---|---|
| 24 m | 128.719 | 126.552 | 0,11 | 0,11 | 1,93 |
| 12 m | 258.220 | 253.222 | 0,27 | 0,31 | 1,92 |
| 6 m | 467.020 | 506.558 | 0,58 | 0,72 | 1,83 |
| 3 m | 559.765 | 1.013.232 | 1,03 | 0,97 | 1,75 |
| 1,5 m | 315.668 | 2.026.830 | 0,33 | 0,00 | 1,66 |

- **Vertici, il rischio principale.** Conteggio a lotti di 32 vertici, un modello e non una misura: strisce 1,6-1,9 per triangolo; triangoli sciolti 3,1-3,4; indici propri di ogni grappolo circa 1,05; maglia densa normale 0,83.
  Quindi per numero di vertici si vince a 1,5 m, si è circa pari a 3 m e **da 6 m in su il LOD del motore costa la metà**.
- Provati anche modelli a griglia con 3-6 righe: su maglie irregolari non migliorano la striscia.
- **Triangoli vuoti** (giunte e avanzi): 35-44% di quelli mandati alla scheda.
- **Fessure:** 0 bordi aperti sulla CPU (10 distanze, 2 soglie). Su magenta, 0 pixel scoperti all'interno della sagoma con una copia. Con 4 copie, 3 pixel in un fotogramma su 6: restano anche senza alcuno scarto, dove due sagome quasi si toccano.
- **Scatti**, 40 fotogrammi da 6 a 3 m: il salto più grande dell'errore è 0,030, contro 0,753 del LOD del motore. Il solo cambio di dettaglio vale in media 0,020 e al massimo 0,055.
- **Memoria:** 54 MB, 26,6 byte per triangolo di partenza; più 6,6 MB di lavoro. Le copie non ripetono i dati. Cinque carichi e scarichi: la memoria torna uguale.
- **4 copie** a 9 m: 808.845 triangoli, errore 0,77 (motore: 886.212, errore 0,93).
- 12 dispatch per fotogramma; 6 disegni indiretti per passata.

## Limiti
- Nessun tempo di GPU: va provato sulla 1660 prima di ogni altro passo.
- **Ombre pesanti da vicino:** 765 mila triangoli a 1,5 m, ripetuti per ogni cascata. Con soglia 8 px sono 376 mila e l'errore passa da 0,33 a 0,50. L'errore della gerarchia conta anche le normali, che alle ombre non servono.
- **Scarto dei nascosti in movimento:** col margine fisso di prima (0,5 m) bastava muoversi perché non togliesse nulla. Ora il margine viene dalla profondità più vicina: a 12 cm per fotogramma toglie l'8-23% dei triangoli, con 1 pixel sbagliato in un fotogramma su 10. Oltre 20 cm per fotogramma non toglie quasi nulla.
- Solo oggetti fermi e scala uniforme. Una camera sola. TAA, FSR2, SDFGI e sonde non provati.
- All'uscita Godot segnala una texture non liberata; non cresce con i carichi.

## Prossimi passi
1. Sul PC: grappoli contro LOD del motore a 1,5, 3 e 6 m.
2. Se regge: LOD del motore oltre 3-4 m, grappoli solo da vicino.
3. Errore di sola posizione per la lista delle ombre.
