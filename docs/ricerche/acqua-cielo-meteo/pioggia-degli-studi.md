# Come gli studi fanno la pioggia, e che cosa adottiamo

Ricerca del 28/12/2026, chiesta da Valerio. Solo tecniche: niente immagini, texture o codice presi dai giochi.
`[A]` = pagina o slide lette durante la ricerca; `[V]` = vista solo nei risultati, contenuto non verificato.
Le fonti già raccolte su cielo e vento restano nel [README](README.md).

## In breve

Nessuno studio fa la pioggia con un effetto solo. Remember Me usa quattro strati di gocce, una mappa dall'alto che dice dove piove,
schizzi a terra, cerchi, pozze e materiali bagnati, in circa 3 ms su console del 2012. È la stessa ossatura che abbiamo nel porto:
ci mancavano gli strati lontani e gli schizzi veri. Quello che cambia di più l'immagine non sono le gocce, è la superficie bagnata.

## Che cosa adottiamo, in ordine di resa per costo

I costi degli studi valgono sulle loro macchine. I nostri sulla scheda da 6 GB sono da misurare: nessun numero qui sotto è una misura nostra.

| # | Tecnica | Chi la usa | Che cosa dà | Costo dichiarato | In Godot 4.7 | Da noi |
|---|---|---|---|---|---|---|
| 1 | Bagnato secondo la porosità: il poroso scurisce molto, il liscio quasi niente | [Remember Me](https://seblagarde.wordpress.com/2013/04/14/water-drop-3b-physically-based-wet-surfaces/) `[A]`, [Uncharted 4](https://www.advances.realtimerendering.com/other/2016/naughty_dog/NaughtyDog_TechArt_Final.pdf) `[A]` | pietra e legno credibili: è il grosso dell'effetto | non dichiarato | sì, passaggio unico a tutto schermo | c'era; ora scurisce anche legno e vimini |
| 2 | Mappa dall'alto di ciò che ripara | [Remember Me](https://seblagarde.wordpress.com/2012/12/27/water-drop-2a-dynamic-rain-and-its-effects/) `[A]` 256×256, [Assassin's Creed 4](https://bartwronski.com/wp-content/uploads/2014/03/ac4_gdc.pdf) `[A]` 128×128 | asciutto sotto archi e gronde | 0,2-0,3 ms per rifarla a ogni fotogramma | sì; la nostra è cotta una volta, 384×384 | c'era; ora il vento porta l'acqua sotto il bordo |
| 3 | Strati di pioggia lontana su cilindri attorno all'occhio | Remember Me (4 strati) `[A]`, [The Witcher 3](https://quick-geek.imtqy.com/articles/437100/index.html) (cortine all'orizzonte) `[A]` | profondità: torre e gru sfumano | 1,7 ms i 4 strati, su PS3 a 720p | sì, 4 cilindri senza particelle | **aggiunto**: 6,5, 13, 24 e 48 m |
| 4 | Schizzi a corona dove cade la goccia, posati con la mappa dall'alto | Remember Me (20-60 per volta) `[A]`, [ToyShop di ATI](https://advances.realtimerendering.com/s2006/Chapter3-Artist-Directable_Real-Time_Rain_Rendering_in_City_Environments.pdf) (5.000-8.000) `[A]` | la pioggia tocca terra | 0,25-0,33 ms | sì, un solo MultiMesh, posti scelti nello shader | **aggiunto**: fino a 1.400, anche su barili e gradini |
| 5 | Pozze riempite per quota: prima le fughe, poi le lastre basse | [Remember Me, 2b](https://seblagarde.wordpress.com/2013/01/03/water-drop-2b-dynamic-rain-and-its-effects/) `[A]`, Uncharted 4 (pozza, bordo che aderisce, alone umido, asciutto) `[A]` | bordo pulito che segue la pietra | non dichiarato | sì: usiamo la quota vera delle lastre | **rifatto** |
| 6 | Cerchi solo dove c'è acqua, più fitti con più pioggia | Remember Me, 2b `[A]`: 4 strati | la pozza è viva | 0,15 ms | sì | c'era, 2 strati |
| 7 | Intensità che cambia numero di gocce, schizzi e veli, non solo la luminosità | Remember Me: leggera 0,33, media 0,66, forte 1 `[A]` | pioviggine diversa dal rovescio | nessuno | sì | **aggiunto** a veli e schizzi |
| 8 | Gocce che cadono dai bordi dei tetti | ToyShop `[A]`, Remember Me `[A]` | il tetto scarica | non dichiarato | sì | c'era: 628 punti |
| 9 | Asciugatura a tempi diversi: prima il lucido, poi lo scuro, per ultime le pozze | Remember Me, 3b e 2b `[A]` | dopo la pioggia resta il segno | nessuno | sì | **da fare**: ora tutto asciuga insieme |
| 10 | Suono secondo il materiale su cui cade, con sorgenti proprie per tettoie e interni | [Ghost of Yōtei](https://www.asoundeffect.com/ghost-of-yotei-game-audio/) `[A]`: 4 sorgenti attorno al giocatore | si sente dove si è | non dichiarato | sì | in parte: pietra, aperto e interni; mancano legno, telo e gronde |
| 11 | Wren bagnata: pelle liscia e lucida, capelli scuri e pesanti, lana scura, cuoio poco | Uncharted 2 e 3 secondo [fxguide](https://www.fxguide.com/?p=43362) `[A]`; Uncharted 4 abbassa i capelli `[A]`; [Yōtei](https://blog.playstation.com/?p=411201) usa una griglia attorno al personaggio `[A]` | Wren sta nella scena | non dichiarato | sì: maschera per materiale; il nostro velo già la scurisce in modo generico | **da fare con chi cura Wren** |
| 12 | Alone attorno alle luci e coni di pioggia sotto i lampioni | ToyShop `[A]` | sera piovosa | non dichiarato | sì, con quadri sfumati | **da provare** alla sera, a poco costo |

## Che cosa non facciamo, e perché

- **320.000 gocce simulate una per una** (Assassin's Creed 4 `[A]`): spostarle costa meno di 0,1 ms, ma disegnarle da 0,4 a 4 ms su Xbox One. I cilindri danno la stessa profondità a costo fisso.
- **Rigagnoli che scorrono sui muri**: Lagarde li chiama l'eccezione, non la regola `[A]`. Restano per grondaie e muri senza gronda.
- **Gocce sull'obiettivo** (0,3-0,5 ms `[A]`): coprono l'azione e ricordano la telecamera.
- **Onde simulate nelle pozze** (ToyShop `[A]`): i cerchi calcolati bastano a questa scala.
- **Nebbia volumetrica nel porto**: esclusa dalla D-069.

## Vento e aria

Ghost of Tsushima fa partire tutto da un solo vento ([PlayStation Blog](https://blog.playstation.com/2021/01/12/how-stunning-visual-effects-bring-ghost-of-tsushima-to-life/) `[A]`; [GDC 2021](https://gdcvault.com/play/1027350/Blowing-from-the-West-Simulating) `[V]`).
Nel porto la pioggia pende nella direzione del vento, ma l'angolo è fisso: legarlo alla forza del vento è il passo dopo.
La cortina lontana di The Witcher 3 è un cilindro con rumore che scorre e sfuma con la profondità `[A]`: la nostra fa lo stesso mestiere.

## Che cosa non ho trovato

- Per Red Dead Redemption 2 il talk [SIGGRAPH 2019](https://advances.realtimerendering.com/s2019/index.htm) riguarda cielo, nuvole e nebbia. Le slide pesano 232 MB e non le ho lette: niente di verificato sulla pioggia.
- Per God of War e Horizon nessuna fonte di prima mano sulla pioggia nelle ricerche fatte.
- La pagina di The Witcher 3 è la traduzione di un'analisi fatta da un appassionato, non una fonte dello studio.
- [`GPUParticlesCollisionHeightField3D`](https://docs.godotengine.org/en/4.7/classes/class_gpuparticlescollisionheightfield3d.html) `[V]` è la mappa dall'alto pronta di Godot: ferma le particelle, ma non dice ai materiali che cosa è asciutto. Per questo teniamo la nostra.
