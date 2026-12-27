# Stillmere: bibbia visiva

21 dicembre 2026 · Bozza 1 · Autore: sessione "Art direction" · Per: sessione prototipo (blockout e costruzione del livello in Godot)

Questo documento dice **come deve apparire** Stillmere e dà valori pronti da usare in Godot. Cosa c'è e dove sta è in [stillmere-level-design.md](../levels/stillmere/stillmere-level-design.md) (le sezioni citate qui sono le sue). Lo stile è la variante c di D-026: materiali morbidi da diorama dipinto a mano, rampa a tre toni, grana di carta, contorno sottile color seppia (`design/art/art-direction.md`, shader in `assets/art/shaders/`). Dal 21/12/2026 le creature hanno una sola forma, quella intera (D-046).

**In una frase:** un lago basso nella nebbia, dipinto ad acquerello morbido, dove il villaggio è l'unico punto caldo e tutto il resto è verde salvia, ocra e grigio-azzurro.

## 1. Regole di lettura del mondo (colore come segnale)

| Colore | Significato a Stillmere | Dove si usa |
| --- | --- | --- |
| Oro d'inchiostro `#D9A441` | Interagibile, inchiostro vivo, indizio | Solo emissivo, mai su superfici grandi: tracce, fuochi di lettura, oggetti raccoglibili |
| Giallo malato `#C8B93A` (fango `#8A8A3C`) | Fiato dell'hodag, canne ammalate | Solo nube sul Reek Vent, canne gialle del causeway e della palude del Tarantasio |
| Grigio Cancelleria `#5B6B7A` | Presenza amministrativa | Barca della Cancelleria, avvisi su palo |
| Rosso correzione `#B23A2E` | Segni da correttore | Sigilli, segni sui fogli degli avvisi, mai ambientale |
| Bianco carta `#F7F3EA` | **In sospeso** | La regola "carta bianca = tagliato" del livello è legata agli stati del corpo delle creature, abbandonati con D-046. Finché la trama non ridefinisce la Cancelleria, il bianco carta si usa **solo** per gli avvisi su palo e per la costola del santuario (che resta l'oggetto più chiaro del livello) |
| Nero censura `#0B0B0B` | Redazione | Non compare nel mondo, solo sulle pagine del Bestiario |

Il saturo massimo (oro, rosso) sta solo su creature, oggetti chiave e segni. L'ambiente resta a saturazione media (S 25-45%).

## 1b. Resa colori e grading (standard dal 22/12/2026)

Valerio ha giudicato la resa del test "opaca, sbiadita e più scura, come con un filtro", e ha chiesto di avvicinarla ai render Higgsfield/Blender. Cause trovate nel confronto fra lo screenshot del test (GTX 1660 Super) e i render di revisione delle creature:

| Causa | Valore vecchio | Valore nuovo (standard) |
| --- | --- | --- |
| Tonemap | Filmic (comprime e desatura) | ACES, esposizione 1,0, regolazione finale saturazione 1,1 e contrasto 1,05 |
| Rampa di luce | ombre `(0.50, 0.54, 0.68)`, mezzi toni `(0.86, 0.82, 0.78)`, luci `(1.0, 0.96, 0.88)`: tutto sotto 1, quindi ogni colore usciva più scuro | ombre `(0.64, 0.62, 0.84)` (fredde ma colorate), mezzi toni `(1.0, 0.97, 0.94)`, luci `(1.12, 1.05, 0.92)` (sopra 1 per compensare) |
| Saturazione dell'albedo | nessuna | `albedo_saturation` 1,25 nello shader del libro |
| Riflessi | opaco al 100% (`SPECULAR` 0) | riflesso a macchia morbida: 0,12 sul mondo, 0,45 sulle creature (smalto dipinto, come i render) |
| Nebbia | densità 0,012, grigio-verde `#C9D4CF`: grigiava tutto il terreno | densità 0,005, azzurro chiaro `#BCD2DC`; la profondità resta di valore, ma senza il velo |
| Luce | sole 1,0, ambiente 0,8 | sole 1,15, ambiente 1,0 |
| Cielo | `#A7B8B4` / `#E7D9B8` | `#8FB4CC` / `#F2E3BF` |
| Carta (post) | grana 0,07, tinta 0,22, vignetta 0,28 | **rimossa del tutto il 22/12/2026 (D-050)**: nessun filtro a schermo; materiali morbidi e luce danno lo stile |

**Regola per i preset di luce della sezione 3:** i valori di energia di quella tabella valgono come rapporti; con il nuovo standard si moltiplicano per 1,15 (sole) e l'ambiente va a 1,0. Le nebbie si usano a metà della densità indicata e con una tinta più azzurra o più calda a seconda del momento, non grigia. La profondità si fa ancora col valore, non con la desaturazione.

**Riferimento di colore:** le immagini Higgsfield (tavole chiave, concept) e i render di revisione delle creature. Chi fa render o texture confronta la propria resa con quelle prima di consegnare; se appare più spenta, ha ragione la tavola.

**Filtro carta:** abbandonato (D-050). Resta solo la resa dei materiali.

**Come confrontare nel test** (stessa scena, stessa camera): `godot --path . prototypes/art-style-test/style_test.tscn -- --orbit=0.5 --screenshot=nuovo.png` e lo stesso con `--grade=old` per la resa vecchia; con `--models --focus=1` per il kappa. Nel test, tasto `G` alterna le due rese. Nota: nell'ambiente di sviluppo senza GPU il render è software e sovraesposto; il confronto va fatto sulla GTX.

## 2. Palette del livello

Base di terra (da `art-direction.md`): salvia `#7E8F5A`, ocra canneto `#C9A961`, nebbia `#A7B8B4`, fango `#5A4A38`. Per zona, con una tinta dominante e un accento:

| Zona | Dominante | Secondario | Accento | Ombra (mai nero) |
| --- | --- | --- | --- | --- |
| Approach | nebbia `#A7B8B4`, salvia `#7E8F5A` | terra battuta `#8A7B62` | pali di legno grigio `#6E6A5E` | `#4A5560` |
| The Landing | legno caldo `#9A7448`, canna secca `#C9A961` | tetto di canne `#B8975A`, tela `#E6D9B8` | lanterna `#F0B050` (unica luce calda forte) | `#4A3A34` |
| Cut Woods | torba `#4A4034`, legno tagliato `#B58A55` | salvia scura `#5F7048` | segatura chiara `#D8C08A` | `#3A3A3A` con tinta fredda |
| Wild Man's Woods | verde bosco `#4F6B3F`, humus `#6B5236` | luce filtrata `#E8D9A0` | muschio `#8FA85A` | `#34402F` |
| The Ford | acqua verde-grigia `#7C9A92`, ghiaia `#A39A88` | erba di riva `#8CA060` | cetrioli `#7FAE4B` | `#3F4A4A` |
| Shore Road e Bone Shrine | grigio-azzurro `#98A8A8`, sabbia `#B9AE92` | canne `#C9A961` | costola `#F2EBDA` | `#505A5E` |
| The Sink | giallo malato `#B5A845`, fango `#6A6232` | cielo piatto `#CFC59A` | acqua scura `#3E4A3C` | `#3A3820` |

Regola di profondità: in lontananza i colori **si schiariscono e si raffreddano** verso `#A7B8B4` (valore, non saturazione), come in un acquerello.

## 3. Luce: preset per momento (D-032)

Un preset per momento del capitolo (tabella 1.4 del level design). Valori per `DirectionalLight3D` + `Environment` (Forward+, una sola luce con ombre: 2 cascate, distanza ombre 120 m; il livello dice 3 cascate ma Godot ne offre 1, 2 o 4, quindi usare 2 o 4). Rotazione X = altezza del sole sotto l'orizzonte negativa; Y = direzione.

| # | Preset | Colore luce | Energia | Rot. X / Y | Cielo / ambiente (colore, energia) | Nebbia (colore, densità, profondità) | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Alba nebbiosa | `#FFD9A8` | 0,9 | -12° / 40° | `#C9D3CE`, 0,9 | `#B9C6C2`, 0,012 | Sole basso nella nebbia, ombre lunghe e morbide, lanterna visibile da lontano |
| 2 | Mattina, nebbia che si alza | `#FFE9C4` | 1,2 | -28° / 55° | `#BFD0D0`, 1,0 | `#BFCBC8`, 0,008 | La nebbia cala di densità nel capitolo, usa una curva sul parametro |
| 3 | Mattina (hodag) | `#FFF1D6` | 1,4 | -38° / 70° | `#B9CDD2`, 1,0 | `#C4D0CC`, 0,005 | Più contrasto: serve leggere l'arena |
| 4 | Sera (fuoco R1) | `#FFB070` | 1,0 | -8° / 250° | `#8E8FA6`, 0,7 | `#A9A4A8`, 0,010 | Il fuoco e la lanterna sono la luce principale del villaggio |
| 5 | Mattina del giorno dopo | `#FFE8C0` | 1,3 | -30° / 60° | `#BCCFC4`, 1,0 | `#C0CCC4`, 0,006 | Bosco: raggi tra gli alberi, nebbia in basso |
| 6 | Tramonto (guado) | `#FF9E5E` | 1,1 | -6° / 265° | `#B09A9C`, 0,8 | `#B7A59F`, 0,009 | Acqua che riflette il cielo arancio, rim dorato sul kappa |
| 7 | Crepuscolo | `#E8A27C` | 0,6 | -3° / 270° | `#7E86A0`, 0,6 | `#8E93A3`, 0,014 | Costola del santuario come punto più chiaro |
| 8 | Mattina / sera (lettera) | come 2 e 4 | | | | | |
| 9 | Pomeriggio coperto | `#E8E4D8` | 0,7 | -45° / 120° | `#A9B3B0`, 0,9 | `#B5BDB8`, 0,010 | Cielo coperto, ombre quasi assenti |
| 10 | **Tarantasio**: cielo coperto giallastro | `#E5E0A8` | 0,55 | -60° / 100° | `#B9B58A`, 0,85 | `#B3AE72`, 0,016 | Luce piatta e malata, niente ombre nette; la nebbia ha una tinta gialla leggera |
| 11 | Sera, lanterne | `#9AA6C4` | 0,4 | -4° / 255° | `#4C5878`, 0,5 | `#59627C`, 0,013 | Le lanterne (luci omni senza ombra, `#F0A94C`, raggio 8 m, max 12 in vista) fanno il resto |
| 12 | Notte (cosa manca) | `#7F90C0` | 0,2 | -30° / 200° | `#2A3452`, 0,45 | `#313B58`, 0,010 | Solo fuoco di lettura e luna |

Tonemap `Filmic` (esposizione 1,0, bianco 6,0), SSAO bassa, niente SDFGI. Nebbia volumetrica spenta; la nebbia di altezza (`fog_height`) a +1,5 m con densità 0,5 per fare il lago nella nebbia. Pioggia: nessuna nello slice.

## 4. Materiali (come si dipingono)

Linguaggio comune: **colore piatto con una pennellata di variazione**, ombre bluastre, luci calde, bordo dorato appena visibile solo su ciò che è importante. Rugosità sempre al massimo (nessun riflesso speculare), tranne l'acqua. Texture albedo+altezza 1024², tileable, dipinte a mano o generate e rifinite (Krita, Material Maker). Il materiale unico è `storybook_world.gdshader` (parametri `albedo_color`, `albedo_tex`, `pigment_variation`, rampa a tre toni, rim dorato).

| Materiale | Albedo base | Look | Parametri shader |
| --- | --- | --- | --- |
| Legno bagnato (passerelle, palafitte, moli) | `#7A5A3A`, venature `#5A4028` | Tavole segnate, bordi smussati, macchie scure d'acqua alla base | `pigment_variation` 0,18, rim off |
| Legno tagliato fresco (Cut Woods) | `#C9A06A`, anelli `#8A6238` | Sezioni chiare e anelli ben visibili: leggono da lontano | 0,10 |
| Canna del tetto | `#B8975A` | Fasci con linee verticali sottili, bordo sfrangiato | 0,15 |
| Pietra (confine, guado, costola) | `#9A978C`; costola `#F2EBDA` | Pietra tonda, spigoli arrotondati, macchie di muschio `#7A8A4F` | 0,12; costola con rim dorato 0,5 |
| Torba e fango | `#4A4034`, bagnato `#3B3226` | Piatti, con piccole lame di luce acquosa | 0,20 |
| Erba (terreno) | `#7E8F5A` | Mezza grana, ciuffi dipinti tipo pastello | 0,25 |
| Tela e vele | `#E6D9B8` | Pieghe morbide, nessun bianco puro | 0,10 |
| Ferro e filo (gabbia dell'hodag) | `#4D4A44` | Opaco, bordo seppia più spesso | 0,05 |

Contorno: sepia `#2B1D14` sottile e a larghezza variabile (nessun pennello). **Edifici e props di arredo: contorno più sottile** (0,6 del valore delle creature), terreno e canne **senza contorno** (rumore visivo e costo).

**Aggiornamento 22/12/2026:** i valori per categoria di edifici, arredi, rocce, muretti, tronchi e chiome sono in [revisione-grafica-2026-12-22.md](revisione-grafica-2026-12-22.md) ("Regola dei contorni del mondo").

## 5. Vegetazione

| Elemento | Forma | Colore | Note per la costruzione |
| --- | --- | --- | --- |
| Canneto verde | Ciuffi alti 1,2-2 m di 6-10 lame, punte leggermente ricurve | base `#6F8A4A`, punta `#A9B56B` | `MultiMesh`, alpha scissor, ≤ 60 tri a ciuffo, 3 varianti (alto, medio, basso) |
| Canneto giallo (malato) | Stesso mesh, più storto e spoglio | `#C8B93A`, base `#8A8A3C` | Solo causeway e The Sink; segnale di pericolo |
| Erba di palude | Ciuffi bassi 0,3-0,6 m a lame larghe | `#7E8F5A` con strisce `#A3B070` | Strato terreno + istanze rade vicino ai percorsi |
| Ontano tagliato | Ceppo largo con cima mozza e rametti di ricrescita | corteccia `#5A4A38`, taglio `#C9A06A` | 300-600 tri |
| Albero vivo del bosco | Tronco diritto, chioma a 3 masse tonde (non fogliame singolo) | chioma `#4F6B3F`/`#5F7B47`, ombre `#34402F` | Chiome a card con alpha scissor, 2 varianti di colore; il valore cambia con l'altezza |
| Quercia del confine | Unica, enorme, chioma a 5 masse, tronco con nodi | `#566B3C` | Landmark, 1200 tri, contorno completo |
| Muschio e felci | Macchie al piede degli alberi | `#8FA85A` | Decal piatti, nessuna geometria |
| Ninfee e cetrioli (guado) | Foglie a disco, cetrioli piccoli ovali | foglie `#6F9A5A`, cetrioli `#7FAE4B` | Cetrioli con rim oro quando raccoglibili |

Densità: canneto 40.000 istanze (level design 5.4), visibilità 150 m, impostori oltre 60 m, max 2 strati di overdraw. Il vento è un ondeggiamento lento in `vertex()` (ampiezza 0,04 m, frequenza 0,3 Hz) solo sulla punta delle lame.

## 6. Architettura e props (stile)

- **Palafitte (The Landing).** Case basse a pianta quadrata su pali storti, tetto di canne ripido con grondaia sfrangiata, una finestra con scuro aperto. Ogni casa ha **una asimmetria** (palo inclinato, tetto più lungo da un lato). Colore legno caldo; interno visibile dalle finestre in giallo caldo. Forme tonde e leggermente pesanti.
- **Torre storta.** Landmark del villaggio, sempre visibile dal ponte: torre di legno inclinata di 6-8°, tetto a cono, lanterna in cima (luce omni `#F0B050`, senza ombre).
- **Moli e passerelle.** Tavole larghe, parapetto a una corda, pali di ormeggio con un nastro di tela; la terza tavola marcia è visibilmente più scura e incrinata.
- **Barca della Cancelleria.** Unico oggetto con linee **dritte e simmetriche** del livello: scafo grigio `#5B6B7A`, vela quadrata grigio-azzurro, stemma. Funziona da segnale perché tutto il resto è curvo.
- **Avvisi su palo.** Foglio bianco `#F7F3EA` con bordo strappato e un piccolo sigillo rosso; leggibili da 30 m. (Aspetto provvisorio finché la trama non ridefinisce la Cancelleria.)
- **Costola del santuario.** Curva pallida alta più di una porta, osso levigato con venature, un lato in luce, base nell'acqua; è il punto più chiaro dell'intero livello.
- **Gabbia e carro da fiera.** Legno e filo di ferro, tela a brandelli: leggono come "trucco da fiera", non come mostro.
- **Fuochi di sosta (R1-R4).** Ceppo con anello di pietre, fiamma stilizzata a tre lingue, luce omni calda `#FFB070` raggio 10 m, emissivo oro su un libro aperto vicino: è il segnale "qui si salva".

## 7. Acqua e nebbia

- **Regola di Valerio (25/12/2026, D-068), per tutte le terre:** l'acqua è verosimile e realistica e prosegue quella già in uso. Niente acqua a strati dipinti alla Wind Waker. Dove i punti qui sotto dicono "dipinta", vince questa regola.
- Piano d'acqua unico a Y = 0, colore profondo `#4F6B66`, basso fondale `#8FAEA3`, depth fade 1,5 m, schiuma di riva `#DDE8E2` a bande sottili dipinte. Niente rifrazione. Riflesso: gradiente del cielo, non planare.
- Superficie con onde lente a due normali scorrevoli, ruvidezza 0,25. È l'unica superficie con un minimo di brillantezza.
- Acqua del guado: più chiara e trasparente `#9AB8B0`, ciottoli visibili.
- The Sink: acqua torbida `#4A5040`, strisce giallastre in superficie.
- Nebbia = luce: la profondità del livello si legge soprattutto dalla nebbia; tenerne sempre una fascia bassa sul lago.

**Realizzazione (D-053, 21/12/2026).** Tutto in `src/levels/atmosphere/storybook_atmosphere.gd` e negli shader `assets/art/shaders/storybook_{sky,water,mist,light_shaft}.gdshader`; i valori per terra stanno nel blocco `atmosphere` del file dei preset di luce.

- **Cielo:** gradiente zenit-orizzonte, alone del sole e due strati di nuvole a tre toni proiettati su una cupola piatta. Ogni preset può fissare `sky_top`, `sky_horizon`, `cloud_coverage` e `cloud_light`; se non li ha, i colori si ricavano da nebbia e ambiente. La nebbia vela il cielo solo al 30% (`fog_sky_affect`). Radiance a 64 px aggiornata in modo incrementale; nel passaggio della radiance le nuvole stanno ferme.
- **Acqua:** tipi `lake`, `ford`, `sink` e `river` con i colori di questa sezione. Riflesso: radiance del cielo più una ReflectionProbe `UPDATE_ONCE` sul villaggio (−190, 6, 70; 180×44×180 m).
- **Nebbia bassa:** 40 carte verticali (34×7 m) sparse sull'ellisse del lago; svaniscono dove toccano il terreno e vicino alla camera, e oltre 260 m spariscono.
- **Cedar Deep:** raggi di luce dorati `#E8C468` (coni additivi inclinati lungo il sole, 2 per POI) e nebbia a terra (2 carte per POI). Nessun cielo da curare: si vede poco.
- **Costo misurato sulla GTX 1660 Super** (21/12/2026, Forward+, 1920×1061 in finestra, vsync spento, `tools/godot/atmosphere_bench.tscn`): differenza di tempo GPU fra atmosfera accesa e spenta. Lago verso il villaggio 1,01 ms (8,12 contro 7,11), cielo sul lago 0,33, guado al tramonto 0,09, raggi a Cedar Deep 0,70, Cedar Deep a mezzogiorno 0,17. Tutte le viste restano fra 6,9 e 8,1 ms, contro i 16,6 ms dei 60 fps. Il costo più alto viene dalla sonda riflessi e dalla nebbia sul lago. Prova: `production/qa/evidence/atmosphere/` (render software in Compatibility, non rappresentativo del Forward+).

**Giorno, notte, vento e acqua (D-056, 22/12/2026).** Nodi `WindField`, `WaterMotion` e `DayNightCycle` in `src/levels/atmosphere/`, figli della scena di ogni terra.

- **Ciclo:** il blocco `day_cycle` del file dei preset fissa le ore chiave (alba 6:12, mezzogiorno 12:30, tramonto 18:00, notte 22:30) e sfuma fra i preset della sezione 3. Il sole va da est a ovest passando a sud, di notte la stessa luce è la luna; cielo con stelle. Il sole sorge alle 6:00 e tocca l'orizzonte alle 19:00, così alle 17:30-18:30 la luce è ancora radente e dorata (con il tramonto alle 18:00 il sole era spento proprio nelle viste del tramonto).
- **Vento:** uno solo per terra (`wind_field`), con direzione fissa e forza che respira: piega canne, erba, chiome e i loro contorni, scorre sull'acqua.
- **Acqua:** tre onde (22, 14 e 8 m, al massimo 10 cm) su una griglia che segue la camera; le barche le cavalcano; `Buoyancy` per i corpi liberi (spinta di Archimede).
- **Ombre:** quattro cascate fuse fra loro, fino a 190 m. La prima cascata è corta, per ombre nitide vicino a Wren.
- **Pioggia e bagnato:** nella tempesta di Cedar Deep (`day_cycle.rain` nei preset) righe di pioggia inclinate dal vento, terreno scurito, pozzanghere con riflesso del cielo e cerchi delle gocce. A Stillmere nello slice non piove.
- **Panni e bandiere:** `storybook_cloth.gdshader` (nessuna simulazione).
- **Raggi veri (PC potenti):** nebbia volumetrica con `god_rays` o l'argomento `--god-rays`, spenta di base.
- **Ombre delle nuvole:** macchie morbide che scorrono col vento (`storybook_cloud_shadows.gdshader`), solo col sole alzato e secondo la copertura del cielo. Alba e tramonto hanno un bagliore più forte.
- **Nuvole a pennellata:** il bordo delle nuvole è tirato lungo il vento (`brush_strength` in `storybook_sky.gdshader`) e cielo, ombre delle nuvole, foglie, acqua e stoffe seguono la stessa direzione (`wind_field`).
- **Bordo dell'acqua:** schiuma rada e spezzata (`foam_strength` 0,55), mai un contorno continuo; l'acqua si assottiglia negli ultimi 0,6 m e lascia vedere il fondo (`shore_fade`, `edge_alpha`).
- **Riflessi:** rive, case e alberi si specchiano a forme leggibili: il vento increspa poco lo specchio (`reflection_ripple`) e il contorno riflesso è affinato nello shader.
- **Passi nell'acqua:** cerchi disegnati nello shader del lago (`WaterRippleField`), che piegano anche il riflesso e svaniscono in 2 secondi; li lasciano Wren e le creature che guadano.
- **Fiumi:** corrente e schiuma da una flow map cotta in Blender (`tools/blender/bake_flow_map.py`), veloce al centro, divisa attorno ai massi sommersi, con schiuma a monte, in scia e sulle cascate.
- **Foglie al vento:** poche foglie portate da `wind_field` attorno alla telecamera, con i colori della terra (`atmosphere.leaves` nei preset): ontano a Stillmere, paglia secca nelle Pianure; non si vedono negli interni.
- **Rovesci e temporali:** in alcuni giorni di gioco piove per 2-2,5 ore (`day_cycle.showers`, Stillmere più spesso delle Pianure): sole debole, cielo chiuso, più foschia e vento; sopra metà intensità lampo e poi tuono. Con `reduce_flashing` il lampo non c'è. Il primo giorno è sempre sereno.
- **Luce calda, ombre blu, foschia lontana** (seconda revisione grafica): sole ambrato e ambiente azzurro; la foschia parte a 45 m a Stillmere e 35 m a Cedar Deep (`day_cycle.depth_fog`); l'acqua del lago è più scura e riflette di più.
- **Tonemap nel livello:** Filmic, bianco 4,0 (con il bianco a 1,0 la pelle di Wren si bruciava al mattino); esposizione 0,9 col sole alto e fino a 1,3 ad alba, tramonto e notte, con il 25% di luce ambiente in più a sole basso.

## 8. Inchiostro e segnali (VFX)

- **Inchiostro vivo:** nero `#14110F` con bordo caldo e piccole gocce, colata lenta; sorgenti d'inchiostro (D-042): pozze lucide ferme con un anello d'oro sottile.
- **Tracce e indizi:** filo d'oro `#D9A441` che si accende all'avvicinarsi (emissione 0,8, raggio 6 m), mai testo a schermo.
- **Fiato dell'hodag:** nube gialla bassa, particelle lente, densità visibile ma mai opaca (si vede la passerella).
- **Telegrafi in combattimento:** bagliore bianco = parabile, inchiostro rosso = schivata (regola delle meccaniche), leggibili anche con il giallo malato dello sfondo del Tarantasio: il rosso va su un contorno chiaro.

## 9. Come costruirlo (ordine consigliato per il prototipo)

1. **Blockout con materiali segnaposto** per zona: usa la palette della sezione 2 come colori `albedo_color` e `storybook_world.gdshader` senza texture. Questo basta già a leggere lo stile.
2. **Un preset di luce alla volta**, salvato come risorsa (`Environment` + rotazione luce), a partire dai preset 1, 3, 6 e 10. Un file per preset in `res://src/levels/stillmere/lighting/`.
3. **Terrain3D:** le 12 texture della sezione 5.3 del level design. Colori base e carattere dalla sezione 4.
4. **Props P0** (passerelle, palafitte, moli, canneto, alberi, fuochi) con il materiale unico; poi P1.
5. **Post:** `ink_outline` sulle creature e sugli edifici, nessun post-process (D-050), **misurato** (benchmark già fatto: 2,12 ms con tutto acceso, budget 1,5 ms per la sola carta: se serve, prima ottimizzazione nel README del test).
6. **Evidenza:** uno screenshot per preset in `production/qa/evidence/stillmere/`.

## 10. Da definire e dubbi

- Il ruolo della Cancelleria è in revisione (messaggio di Valerio del 21/12/2026): barca, avvisi e sigilli sono provvisori e isolati in pochi oggetti, facili da cambiare o togliere.
- Texture del terreno: valutare 3-4 tile generati su Higgsfield e rifiniti (budget da concordare), oppure dipinte a mano; non ancora decisi.
- Wild Man's Woods e The Sink hanno meno riferimenti: i colori della sezione 2 sono una proposta da provare in scena.

Skill usate: `art-bible` (struttura delle sezioni, non eseguita per intero), `godot-3d-essentials` e `godot-shaders` come riferimento per i valori.
