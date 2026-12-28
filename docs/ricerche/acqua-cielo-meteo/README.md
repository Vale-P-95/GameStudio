# Acqua, cielo, nuvole e meteo: guida di lettura

> Che cosa di questa ricerca è nel gioco, in prova o scartato: schede [pioggia](../../tecniche/pioggia.md), [acqua](../../tecniche/acqua.md), [cielo](../../tecniche/cielo.md) e [indice delle tecniche](../../TECNICHE.md).

Ricerca del 24/12/2026. Obiettivo: resa dipinta a mano su GTX 1660 Super, Godot 4.7.
`[A]` = pagina aperta durante la ricerca; `[V]` = vista solo nei risultati di ricerca (contenuto non verificato).
"Da prendere" è un suggerimento nostro, non una sintesi garantita della fonte. Nessun codice è stato copiato.
Licenza indicata solo per il codice; "non verificata" significa: non usarlo prima di aver letto il file LICENSE.

**Confronto fra acqua vera e acqua del gioco (28/12/2026):** [confronto-vasche.md](confronto-vasche.md), con dieci difetti, correzioni e video di riferimento.

**Confronto fra cielo e meteo veri e del gioco (28/12/2026):** [confronto-cielo.md](confronto-cielo.md), con dieci difetti e correzioni proposte.

**Come gli studi fanno la pioggia, e che cosa adottiamo (28/12/2026):** [pioggia-degli-studi.md](pioggia-degli-studi.md), dodici tecniche in ordine di resa per costo.

## 0. Da dove partiamo

Non ripartire da zero. Abbiamo già (D-053, D-056, [bibbia visiva §7](../../../design/art/stillmere-bibbia-visiva.md)):
cielo dipinto senza raymarching, ombre delle nuvole, tre onde con galleggiamento, 12 cerchi d'acqua nello shader,
schiuma di riva, fiumi con flow map, cascate con arcobaleno, pioggia con pass "bagnato" e pozzanghere, rovesci per giorno,
e campi compute per erba e impronte (`src/rendering/touch_field.gd`, `footprint_field.gd`).
La D-053 esclude nuvole volumetriche, SSR, riflessi planari e Sky3D: le fonti su questi temi servono come studio; per adottarli va proposta una modifica.

## 1. Cosa Godot 4.7 non dà pronto (per quanto risulta)

- Nessuna simulazione d'acqua interattiva, acqua di riva, caustiche o sistema meteo pronti: si fanno con shader, compute o addon. Valutazione nostra, non una dichiarazione ufficiale.
- Riflessi planari: non ci sono come nodo integrato, esistono solo plugin ([proposta 4423](https://github.com/godotengine/godot-proposals/issues/4423) `[V]`, contenuto da controllare).
- La screen texture non include gli oggetti trasparenti: [discussione sul forum](https://forum.godotengine.org/t/hint-screen-texture-doesnt-render-transparent-materials/131176) `[V]`.
- Il [Compositor](https://docs.godotengine.org/es/4.x/tutorials/rendering/compositor.html) `[V]` permette pass compute propri: è la porta per le estensioni (verificare lo stato "sperimentale" sulla 4.7).
- [Note della 4.7](https://godotengine.org/releases/4.7/) `[A]`: nella parte letta non risultano novità per acqua, nuvole o meteo.

## 2. Acqua: onde, interazione, riva

| Fonte | Tipo | Licenza codice | Da prendere |
|---|---|---|---|
| [Wave Particles, Yuksel](https://cemyuksel.com/research/waveparticles/) `[A]` | paper, tesi, slide, video | nessun codice indicato | scie e onde da oggetti a costo legato alle particelle, non all'area |
| [Water Surface Wavelets, Jeschke e altri 2018](https://pub.ista.ac.at/group_wojtan/projects/2018_Jeschke_WaterSurfaceWavelets/WaterSurfaceWavelets.pdf) `[V]` | paper | - | onde piccole che rifrangono attorno alle rive su griglia grossa; probabilmente troppo per noi ora |
| [Generalizing Shallow Water with Dispersive Waves](https://history.siggraph.org/?p=132436) `[V]` | paper | - | unire corrente bassa e onde |
| [Shallow water in real time, tesi Abertay](https://rke.abertay.ac.uk/en/studentTheses/shallow-water-equations-in-real-time-computer-graphics/) `[V]` | tesi | - | introduzione pratica alle SWE per guadi |
| [WebGL Water, Evan Wallace](https://madebyevan.com/webgl-water) `[A]` | demo | non dichiarata | heightfield interattivo più caustiche |
| [Caustiche in WebGL, stesso autore](https://medium.com/@evanwallace/rendering-realtime-caustics-in-webgl-2a99a29a0b2c) `[V]` | articolo | - | area dei triangoli rifratti = intensità; per noi basta una texture proiettata sul basso fondale |
| [Water Flow in Portal 2, Vlachos, SIGGRAPH 2010](https://www.advances.realtimerendering.com/s2010/Vlachos-Waterflow(SIGGRAPH%202010%20Advanced%20RealTime%20Rendering%20Course).pdf) `[V]` | slide | - | flow map a due fasi: controllare il nostro flusso e trascinarci la schiuma |
| [Sea of Thieves, technical art](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf) `[V]` | talk SIGGRAPH 2018 | - | acqua stilizzata "leggibile" in produzione |
| [Crest: basso fondale e riva](https://crest.readthedocs.io/en/stable/user/shallows-and-shorelines.html) `[V]` e [simulazioni](https://crest.readthedocs.io/en/4.14/user/ocean-simulation.html) `[V]` | documentazione (Unity) | non verificata | schiuma persistente in texture che nasce, scorre e svanisce; profondità di riva precalcolata |

### Godot: addon e progetti

| Progetto | Licenza | Nota |
|---|---|---|
| [CaptainProton42/DynamicWaterDemo](https://github.com/CaptainProton42/DynamicWaterDemo) `[A]` | MIT | onde GPU con interazione; riferimento per il punto 1 delle idee |
| [2Retr0/GodotOceanWaves](https://github.com/2Retr0/GodotOceanWaves) `[A]` | MIT | oceano FFT con schiuma e spruzzi; eccessivo per laghi |
| [Waterways](https://github.com/Arnklit/Waterways) `[A]` (README) | MIT secondo la pagina [WaterGenGodot](https://github.com/Arnklit/WaterGenGodot) `[A]` | fiumi da curve con flow e foam map; versione Godot da verificare (originale 3.x, esiste un [port .NET](https://godotengine.org/asset-library/asset/2607) `[V]`) |
| [Boujie Water Shader](https://godotengine.org/asset-library/asset/2070) `[A]` | MIT | Godot 4.1+; onde Gerstner e schiuma |
| [Swell](https://forum.godotengine.org/t/swell-a-free-water-system-for-godot-4-7-2-some-4-8-features/146916) `[A]` | non indicata | annunciato, uscita prevista Q1 2027; 45 fps mediani dichiarati su GTX 1070 Ti: pesante |
| [OceanPro](https://forum.godotengine.org/t/oceanpro-1-0-gpu-fft-ocean-system-for-godot-4-7/144004) `[A]` | commerciale, 25 $ (termini non indicati) | non serve |

## 3. Riflessi economici

Teniamo cielo nella radiance più una ReflectionProbe `UPDATE_ONCE`. Da guardare solo se non basta:
[planar reflections in Unreal](https://dev.epicgames.com/documentation/en-us/unreal-engine/planar-reflections-in-unreal-engine) `[V]` (costi e limiti del metodo),
[PlanarReflector-CPP](https://godotengine.org/asset-library/asset/4102) `[V]` (licenza non verificata),
[shader SSR per acqua trasparente](https://godotshaders.com/shader/transparent-water-shader-supporting-ssr/) `[V]` (licenza non verificata).

## 4. Cielo e nuvole

| Fonte | Tipo | Da prendere |
|---|---|---|
| [Cloudscapes di Horizon Zero Dawn, 2015](https://www.advances.realtimerendering.com/s2015/The%20Real-time%20Volumetric%20Cloudscapes%20of%20Horizon%20-%20Zero%20Dawn%20-%20ARTR.pdf) `[V]` | slide SIGGRAPH | weather map (copertura, tipo, pioggia) che guida il cielo |
| [Nubis: authoring, 2017](https://advances.realtimerendering.com/s2017/Nubis%20-%20Authoring%20Realtime%20Volumetric%20Cloudscapes%20with%20the%20Decima%20Engine%20-%20Final%20.pdf) `[V]` | slide | come un artista dipinge il tempo |
| [Nubis Evolved, 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-NubisEvolved-NoVideos.pdf) e [Nubis Cubed, 2023](https://advances.realtimerendering.com/s2023/Nubis%20Cubed%20(Advances%202023).pdf) `[V]` | slide | solo studio: sopra il nostro budget |
| [RDR2, Fabian Bauer, SIGGRAPH 2019](https://advances.realtimerendering.com/s2019/index.htm) `[A]` ([slide PPTX](https://advances.realtimerendering.com/s2019/slides_public_release.pptx), 232 MB) | talk | cielo, nebbia e nuvole come un solo sistema |
| [Cieli e luce di Ghost of Tsushima, Patry 2021](https://advances.realtimerendering.com/s2021/jpatry_advances2021/index.html) `[V]` | talk SIGGRAPH | ora del giorno e tempo coerenti su un open world |
| [Nuvole di The Witness, Luis Antonio](https://www.artofluis.com/3d-work/the-art-of-the-witness/clouds/) `[V]` | breakdown artistico | nuvole dipinte a forme grandi, il riferimento più vicino al nostro stile |

| Godot | Licenza | Nota |
|---|---|---|
| [Sunshine Clouds 2](https://store.godotengine.org/asset/bonkahe/sunshine-clouds/) `[A]` | MIT | volumetriche anche cartoon; contrarie a D-053 |
| [Sky3D](https://store.godotengine.org/asset/tokisangames/sky3d/) `[A]` | MIT | giorno/notte, luna, meteo base; escluso da D-053, utile per le fasi lunari |
| [godot-4-stylized-sky (GDQuest)](https://github.com/gdquest-demos/godot-4-stylized-sky) `[A]` | non verificata (c'è un file LICENSE) | confronto per lo shader del cielo |
| [clayjohn/godot-volumetric-cloud-demo](https://relatedrepos.com/gh/clayjohn/godot-volumetric-cloud-demo) `[V]` | non verificata | raymarching in uno sky shader |
| [Sky shader in Godot 4](https://godotengine.org/article/custom-sky-shaders-godot-4-0/) `[V]` | articolo ufficiale | pass a mezza risoluzione (già in uso) |

## 5. Meteo, vento, simulazione

| Fonte | Da prendere |
|---|---|
| [Vento di Ghost of Tsushima, GDC 2021](https://gamedeveloper.com/design/using-vorticles-to-simulate-wind-in-i-ghost-of-tsushima-i-) `[A]` | direzione costante, forza da rumore Perlin, "vorticles" che spingono le particelle, quota dal terreno |
| [Scheda GDC Vault "Blowing from the West"](https://gdcvault.com/play/1027350/Blowing-from-the-West-Simulating) `[V]` | il talk completo sul vento |
| [VFX di Ghost of Tsushima](https://blog.playstation.com/2021/01/12/how-stunning-visual-effects-bring-ghost-of-tsushima-to-life/) `[V]` | particelle che reagiscono a vento e giocatore |
| [Superstorms di Horizon, GDC Vault](https://gdcvault.com/play/1028023/The-Real-Time-Volumetric-Superstorms) `[V]` | temporale come evento con forma e posizione |
| [Advanced Weather, GDC Vault](https://gdcvault.com/play/1027923/Advanced-Graphics-Summit-Advanced-Weather) `[V]` | da aprire: contenuto non noto |
| [CEDEC 2017 Breath of the Wild, traduzione](https://gist.github.com/idbrii/e39fe96279aa1670319bfa521d907399) `[A]` | il suono cambia con pioggia e ora. La pagina non tratta il "chemistry engine" |
| [Video: meccaniche di Breath of the Wild](https://gamedeveloper.com/design/video-designing-i-zelda-breath-of-the-wild-i-s-unconventional-mechanics) `[V]` | meteo che ha conseguenze di gioco (lega con I-22) |
| [GodotWeatherSystem](https://github.com/mlavik1/GodotWeatherSystem) `[V]` | licenza e versione non verificate |

## 6. Bagnato, pozzanghere, pioggia, arcobaleni

| Fonte | Da prendere |
|---|---|
| [fxguide: making wet environments](https://www.fxguide.com/?p=43362) e [rain](https://www.fxguide.com/?p=42356) `[V]` | bagnato fisico (lavoro legato a S. Lagarde): scurire, lucidare, riempire le cavità |
| [Tatarchuk, pioggia diretta dall'artista, 2006](https://advances.realtimerendering.com/s2006/Tatarchuk-Rain.pdf) `[V]` | strati di pioggia, gocciolii, schizzi |
| [Water drop materials, MIT 1999](https://groups.csail.mit.edu/graphics/pubs/wet_materials_egwr99.pdf) `[V]` | perché il bagnato scurisce |
| [NVIDIA RainbowFogbow](https://developer.download.nvidia.com/SDK/9.5/Samples/DEMOS/Direct3D9/src/HLSL_RainbowFogbow/docs/RainbowFogbow.pdf) `[V]` (codice NVIDIA, licenza non verificata: solo lettura) | arcobaleno da lookup su angolo sole-vista: estende `rainbow.gdshader` al dopo-pioggia nel cielo |

## 7. Cinque idee per il gioco, in ordine

La "novità" è prudente: non abbiamo fatto una ricerca di priorità. "Combinazione forse nuova" vuol dire solo che non l'abbiamo trovata in queste fonti.

1. **Acqua che risponde, disegnata a cerchi d'inchiostro.** Heightfield compute che segue la camera (es. 256x256), al posto dei 12 cerchi; l'altezza viene quantizzata in anelli dipinti, e rimbalza su rive e massi. Simulazione: nota (WebGL Water, DynamicWaterDemo), non integrata in Godot. La resa a tratto è una variante stilistica. Costo da misurare.
2. **Una sola "memoria del tempo" in texture.** Canali bagnato, pozzanghera, schiuma, battigia: la pioggia riempie, il sole asciuga (prima i pendii), l'onda lascia la sabbia scura che schiarisce. Sostituisce il bagnato uniforme attuale e si appoggia a `footprint_field`. Nota in singole parti (Crest, Lagarde), assente pronta in Godot.
3. **Weather map dipinta per terra.** Una piccola texture che muove insieme nuvole del cielo, ombre a terra, rovesci visibili da lontano (cortine di pioggia a carte) e bagnato. Nota (Horizon, RDR2), senza volumetriche: rispetta D-053. Assente in Godot.
4. **Arcobaleno e luce dopo il rovescio, legati al bestiario.** Schiarita con arco nella direzione fisica corretta, suolo ancora lucido, creature o piste che compaiono solo allora (I-22, I-130). Effetto noto; il legame con le regole dei Pact è la parte nostra.
5. **La pioggia che scrive e cancella le tracce.** Sulla mappa dell'idea 2, pioggia, corrente e vento sfumano impronte e filo d'inchiostro, trascinandoli a valle: la pista si legge in base al tempo trascorso. Impronte che invecchiano esistono; l'unione con advezione dell'inchiostro e caccia è una **combinazione forse nuova**, da verificare.

Ordine consigliato: 2 e 3 (costo basso, effetto su tutte le terre), poi 1, poi 4 e 5. Ogni passo va misurato sulla 1660 Super.

## 8. Aggiunte del 27/12/2026: proprietà di luce e acqua

Elenco delle proprietà richiesto da Valerio (13 di luce, 14 di acqua): [documento](https://claude.ai/artifact/17wLpwdtcTCAwZN445yCEF).

| Fonte | Da prendere |
|---|---|
| [Note di Godot 4.7](https://godotengine.org/releases/4.7/) `[A]`, quasi tutta | luci rettangolari vere (`AreaLight3D`), uscita HDR; nulla di pronto per l'acqua |
| [GodotOceanWaves, copia di sebbasim](https://github.com/sebbasim/GodotOceanWaves) `[A]` | mare calcolato con FFT; non dichiara tempi e non parla di rive |
| [OceanPro 1.0](https://forum.godotengine.org/t/oceanpro-1-0-gpu-fft-ocean-system-for-godot-4-7/144004) `[V]`, [acqua ad assorbimento](https://godotshaders.com/shader/absorption-based-stylized-water/) `[V]` | da aprire se servirà un mare aperto con tempesta |
| [Unità fisiche di luce e camera](https://docs.godotengine.org/en/stable/tutorials/3d/physical_light_and_camera_units.html) `[V]` | la pagina non si è caricata per intero |

Il mare del porto (`tools/blender/narrows_porto/mare.py`) usa fisica da manuale, senza codice altrui: dispersione lineare, iconale con fast marching, energia lungo i raggi, rottura a un'ampiezza di 0,4 volte la profondità.
