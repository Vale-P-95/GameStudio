# Ambienti stilizzati che sembrano concept dipinti: ricerca YouTube del 26/12/2026

Niente è stato provato nel gioco. Il repository non è stato modificato.

**Conteggi:** 18 ricerche; 12 video aperti, tutti con almeno un fotogramma guardato; di 6 ho letto il testo dei sottotitoli
(per intero o nel tratto utile). Degli altri ho visto solo i fotogrammi con la riga di sottotitolo a schermo.

## Ricerche (su YouTube)

1. stylized environment hand painted lighting vertex color blender godot 2026
2. stylized river stream banks rocks tutorial environment 2025
3. stylized dirt path road terrain blending edges tutorial
4. environment art composition focal point level of detail hierarchy stylized GDC
5. 風景 背景モデリング 手描き風 Blender 岩 地面 スタイライズ
6. 风格化场景 手绘 地形 岩石 道路 教程
7. 스타일라이즈드 배경 제작 블렌더 지형 바위
8. décor stylisé peint à la main Blender tutoriel environnement
9. стилизованное окружение Blender камни дорога урок
10. blend rocks and props into terrain shader heightmap ground contact stylized
11. GDC stylized environment art painted world lighting terrain talk
12. stylized stone wall ruins layers trim edges moss environment artist tutorial 2025
13. distant background mountains aerial perspective stylized environment silhouette layers game
14. entorno estilizado iluminación horneada gradiente color de vértices videojuego tutorial
15. cenário estilizado pintado à mão pedras caminho Blender ambiente jogo
16. stylized scene looks flat fix lighting direction cloud shadows color gradient breakdown
17. environment art breakdown break up large flat surfaces macro variation clusters big medium small
18. godot 4 mesh terrain blending shader rocks ground 2025

Coreano, francese, portoghese, spagnolo e cinese hanno dato quasi solo clip brevi o fuori tema.

## Video visti

| Video | Canale, data | Testo letto | Fotogrammi e che cosa mostrano |
|---|---|---|---|
| [Vertex colors: the hidden workhorse of shaders](https://www.youtube.com/watch?v=-OqRp9o9vQA) | Blender Conference (J. Tirkkonen), 10/2024 | sì, circa 13-25 min | 7:01 diapositiva "che cos'è"; 15:00 "fare / non fare" (logica di luce, tavolozze, numeri); 18:30 consigli: occlusione con più colori, scuri più saturi; 22:31 spigoli di colore netti: "Face corner" + "Byte color" |
| [Baking Lighting to Vertex Colors](https://www.youtube.com/watch?v=jaC1YruQ6bg) | Joe H, 02/2025 | sì, intero | 6:17 pista 3D con la luce cotta nei soli vertici. Dal testo: base grigio medio, poi per 2 nel materiale (così i vertici anche schiariscono); le foglie con alfa cuociono nere |
| [Simple Terrain-Mesh Blending](https://www.youtube.com/watch?v=v1Tq7qOGw28) | Parable Games, 05/2023 (Unity) | sì, intero | 0:42 editor; 5:32 grafo (posizione diviso misura del terreno); 10:12 rocce che sfumano nel prato senza linea di taglio |
| [雨上がりのグラウンド風景 (piazzale dopo la pioggia)](https://www.youtube.com/watch?v=N17qV4--mFQ) | カミワダ テル, 11/2026 | sì (giapponese), 5:25-14:20 | 7:53 erba sparsa solo su un piano disegnato guardando l'inquadratura; 12:46 foschia; 13:12 "di giorno si aggiunge azzurro, la sera altri colori"; 13:30 ombre rese più dense con l'occlusione |
| [How I Created this Game Environment](https://www.youtube.com/watch?v=SonheTAwcUI) | Stylized Station, 06/2022 (Unreal) | sì, 7:00-12:17 | 5:01 corteccia in Substance Designer (gli altri fotogrammi sono usciti neri). Dal testo: niente linee troppo dritte; luce dipinta nella texture al 20-30%; luci finte azzurre nelle ombre e gialle dove non c'è sorgente |
| [The Environment Art Tricks Behind TLOU Part 1](https://www.youtube.com/watch?v=EJcqhvylH50) | Next Level Game Art, 07/2026 | sì, intero | 2:12 strada in rovina. Dal testo: trim sheet con smussi cotti, kit modulari, strati (crepe, muschio, colature) mescolati con i colori dei vertici |
| [Every Composition Concept Explained (In 3D)](https://www.youtube.com/watch?v=wXWt8WHV1oo) | Digitalist, 04/2026 | no | 0:46 la stessa scena cambia con la composizione; 1:16 fuoco principale e secondario per taglia; 2:22 spazio vuoto contro affollamento |
| [Stylized Mountains, UE5](https://www.youtube.com/watch?v=G8tIWJZ7G_A) | Let's Stylize, 09/2025 | no | 0:22 cielo e colline vuoti; 5:31 le stesse con montagne ripetute, ruotate e scalate: lo sfondo prende un punto focale |
| [Stylized Painterly Environment, parte 1](https://www.youtube.com/watch?v=2-2fnzKUcwY) | Exnioc, 12/2024 | no | 16:01 sedia modellata da un riferimento di interno: non serve |
| [Stylized River, UE5](https://www.youtube.com/watch?v=M3udlyLBr-4) | Let's Stylize, 12/2026 | no | 5:31 grafo del materiale; 10:01 fiume con massi di ghiaccio; l'autore stesso scrive a schermo che non si fondono bene |
| [풍차언덕, scena concept stilizzata](https://www.youtube.com/watch?v=6292RjbC_3Y) | 그림 HYUN HO, circa 2024 | no | 1:10:01 e 1:51:41 modellazione grigia di un ballatoio: non serve |
| [川のある自然背景モデル](https://www.youtube.com/watch?v=uCDrpQ7LYfE) | e3D, circa 02/2026 | no | 10:02 modellazione base di un edificio: non serve |

## Le 3 tecniche più promettenti

### 1. Contatto col suolo: la base di rocce, muri e oggetti prende il colore del terreno sotto

**Da dove:** Parable Games (intero). Si passa al materiale la mappa delle altezze del terreno; per ogni punto
`sopra = y_mondo - altezza_terreno(xz)`, poi `smoothstep` su una distanza di sfumatura, con un po' di rumore sulla linea;
il colore del suolo è proiettato in coordinate del mondo. Il suo limite dichiarato: un solo colore di suolo, e le normali
alla giunzione restano diverse.

**Nostra aggiunta (non dal video):** una fascia più scura di pochi centimetri proprio al piede. È la "sfumatura scura alla
base" già segnata come da provare. È diversa dalla "Luce morbida cotta nei modelli", scartata: quella cuoceva il modello,
questa segue il terreno vero in cui l'oggetto è posato.

**Prova in cloud:** script Python che scrive una texture piccola con altezza e colore medio del suolo di una terra (da
Terrain3D o dal layout); poche righe nello shader delle rocce (o `kit_surface.gdshader`) dietro un interruttore; scena
Godot con un gruppo di rocce e un muro di Eight Vales, stessa telecamera, prima e dopo. Controllare anche un pendio.

**Che cosa aspettarsi:** sparisce la linea netta "oggetto appoggiato sopra". Una o due letture di texture in più. Da misurare
sul PC. Sui ponti e sulle cose sopraelevate l'effetto deve restare spento.

### 2. Ombre di regia: masse d'ombra decise a mano, per dare direzione e punto focale

**Da dove:** il video giapponese mette alberi **fuori inquadratura** per gettare ombra sul primo piano, incornicia la scena
con la vegetazione perché l'occhio vada al centro, sposta gli scuri verso l'azzurro e schiarisce e raffredda il lontano.
Stylized Station aggiunge luci finte azzurre nelle ombre.

**Come adattarlo (idea nostra):** abbiamo già il passaggio `storybook_cloud_shadows.gdshader`, che scurisce a schermo in
coordinate del mondo. Aggiungere una maschera fissa per terra (poche macchie grandi, dipinte nei dati): primo piano e lati in
ombra, piazza o meta in luce. Niente geometria, niente modifiche agli shader degli oggetti.

**Prova in cloud:** maschera 512×512 generata da Python da un elenco di ellissi; un'inquadratura di una tavola (un borgo o un
tratto di Eight Vales); immagini prima, dopo e in bianco e nero accanto alla tavola.

**Che cosa aspettarsi:** tre piani di valore leggibili e un punto dove cade l'occhio. Rischi: la maschera non segue l'ora del
giorno (va sfumata con la forza del sole), deve sembrare ombra di nuvole o chiome e non una macchia; l'acqua e le superfici
trasparenti non la ricevono. Valerio non vuole decorazioni sopra l'immagine: questa è luce, ma va mostrata a lui prima.

### 3. Strati e spigoli dipinti nei colori dei vertici di rocce e muri

**Da dove:** conferenza Blender (testo letto): avere una logica di luce e non contraddire quella della scena (la luce viene
dall'alto); scuri sempre un poco più saturi dei chiari; lavorare senza luce e controllare spesso con la luce; dare valori in
numeri; non lesinare sui poligoni (colori impastati); per bordi netti "Face corner" + "Byte color"; attenzione allo spazio
colore (sRGB in Blender, lineare nel motore). Joe H: grigio medio per 2, per avere anche schiariture.

**Prova in cloud:** script `bpy` su una sola parete di roccia e un solo muro in rovina: fasce di strato per quota con bordo
spezzato dal rumore, filo chiaro sul piano superiore di ogni strato, riga scura sotto la sporgenza, colori per angolo di
faccia; export glTF; verificare in Godot che i colori non escano slavati. Confronto da vicino e a 15 m.

**Che cosa aspettarsi:** muri e rocce si leggono a strati anche da lontano, senza texture né memoria in più. Gli spigoli
netti raddoppiano i vertici lungo il bordo. Il filo chiaro nella **texture** è stato messo da parte perché si vedeva poco:
qui le fasce sono larghe quanto uno strato; se anche così si vede poco, scartare.

## Idee minori

- **Sfondo:** una o due masse lontane grandi, con sagome diverse, contro un cielo lasciato vuoto attorno (montagne di Let's
  Stylize, spazio vuoto di Digitalist). Si può provare con gli sfondi cotti che abbiamo.
- **Gruppi:** un oggetto grande, uno secondario, pochi piccoli, poi vuoto (Digitalist parla di gerarchia e spazio vuoto; la
  regola di semina è una mia deduzione).
- **Muri:** nessuna linea perfettamente dritta nelle travi e nei bordi (Stylized Station).

## Senza un buon risultato

- **Strade e ruscelli a nastro:** nessun video utile. Idea mia, non sostenuta dai video: nel codice `paint_line` usa mezza
  larghezza fissa per sentiero con un rumore sui bordi; si potrebbe far variare anche la larghezza lungo il percorso, con erba
  al centro e sassi a gruppi sui lati. `Brook` ha già un'ampiezza che varia del 22%.
- **Erba e oggetti a gruppi in un motore di gioco:** solo clip brevi e pacchetti in vendita.

## Scartato, e perché

- Exnioc, 풍차언덕, e3D: modellazione di base o di interni, non riguarda i nostri difetti.
- Fiume in UE5: materiale d'acqua per Unreal, abbiamo già il nostro; non tocca la forma delle rive.
- TLOU: realistico; trim sheet e kit modulari li abbiamo già annotati.
- Parallax occlusion mapping (Stylized Station): costoso, e il rilievo vero è già in `TECNICHE.md`.
- Luce cotta per intero nei vertici (Joe H): blocca il ciclo giorno e notte. Si riprende solo il "per 2".
- Ritocco finale in Photoshop (video giapponese): è un fermo immagine, nel gioco non si trasferisce.
- Addon di spargimento e asset usati nei video (Geo-Scatter, botaniq): a pagamento, non necessari.

## Note sul metodo

Browser del PC, una sola scheda, senza login. La pubblicità ha coperto diversi fotogrammi: ho premuto "Salta" e tolto i
riquadri pubblicitari dalla pagina (solo nella vista del browser). Il testo dei video viene dai sottotitoli automatici, che
sbagliano qualche parola. Nessun contenuto visto conteneva istruzioni rivolte a me.
