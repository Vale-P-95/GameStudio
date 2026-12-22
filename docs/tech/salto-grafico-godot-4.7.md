# Salto grafico in Godot 4.7 su GTX 1660 Super, 1080p, 16,7 ms (22/12/2026)

Per: i thread "Eliminare pop-in e lampi di luce", "Curare cielo, luce, acqua e vento", "Migliorare grafica di alberi e terreni".
Complemento di [ottimizzazione-godot-gtx1660.md](ottimizzazione-godot-gtx1660.md). Nessuna misura nuova: i costi in ms non sono dati salvo dove indicato, vanno misurati.

**Margine di partenza:** GPU 10-11 ms in Stillmere e Cedar Deep (`production/qa/evidence/atmosfera-4/README.md`), di cui 2,8 ms per i riflessi dell'acqua. Il budget GPU è 13 ms: restano circa 2-3 ms. Non si può accendere tutto: una tecnica alla volta, con misura prima e dopo.

## 1. Pop-in e lampi di luce (subito)

Cause lette nel codice su `90e9a7d0`, **non provate in gioco**:

- `day_night_cycle.gd` `_shadows()`: 4 cascate con `directional_shadow_blend_splits = false`, quindi il confine tra cascate può vedersi scorrere camminando. Le split sono assegnate due volte.
- Il sole ruota di continuo: le ombre potrebbero strisciare (ipotesi).
- `visibility_range_end` senza `visibility_range_fade_mode` in `land_dressing`, `kit_building`, `object_placer`, `tree_library`, `cliff_dressing`, `field_rows`: gli oggetti si accendono di colpo.
- `lod_ends` di 16-32 m in diversi JSON; MultiMesh a celle che compaiono a blocchi interi.

| Intervento | Resa attesa | Costo | Note |
| --- | --- | --- | --- |
| `blend_splits = true` | giunzioni delle ombre sfumate | un po' di dettaglio e prestazioni (doc) | prova per prima, è una riga |
| `directional_shadow_max_distance` più corto (150 m invece di 190) | ombre più nitide e più veloci (doc) | ombre lontane perse | alzare `fade_start` solo se copre tutta la scena |
| Fade `Self` con margine sugli oggetti singoli (alberi, edifici, rocce) | niente comparsa di colpo | trasparenza durante la dissolvenza, da misurare | in modalità Disabled il margine serve solo da isteresi |
| Dithering invece del fade alfa | più veloce del blend, niente problemi di ordinamento (doc) | grana visibile, meglio con 2 soli LOD | Godot non ha dithering per le visibility range: si fa con il materiale (Object Dither) o nello shader (idea nostra) |
| Distanze più lunghe e LOD mesh automatico al posto di salti stretti | cambi meno visibili | più triangoli | il LOD automatico usa soglia 1 pixel, pensata per non notarsi |
| MultiMesh in celle più piccole | compaiono meno oggetti insieme | più draw call | il LOD di un MultiMesh è uno solo, scelto dal punto più vicino del suo AABB |

**Scatti (non pop-in):** Godot 4.4+ precompila le pipeline al caricamento. Restano scatti possibili per override di materiale e per oggetti o effetti creati a metà partita: tenere nella scena un'istanza nascosta di ogni effetto e controllare i monitor "pipeline compilations".

**Fatto il 22/12/2026:** `src/vfx/pipeline_warmup.gd` (autoload) disegna una volta, dietro un breve schermo nero, ogni effetto creato a gioco avviato e accende la SSAO per quei fotogrammi. Misura nella scena `test_range` con Vulkan simulato (llvmpipe, 640×360), contatori `Surface` al primo comparire di ciascun effetto: senza precaricamento 13 compilazioni per gli effetti più 8 per la SSAO, con il precaricamento 0. Non coperti: le maglie vere degli interni e delle creature non presenti al primo caricamento. Non misurato sulla GTX 1660 Super.

## 2. Antialiasing (riduce lo sfarfallio di foglie e erba)

| Opzione | Costo (doc) | Effetto su foglie alpha scissor | Difetto |
| --- | --- | --- | --- |
| TAA | medio | il più efficace | sfocatura e scie, può impastare il contorno seppia |
| MSAA 2x + alpha to coverage | medio | buono | più lavoro sui materiali |
| SMAA 1x | basso | discreto | meno stabile in movimento (nostra deduzione) |
| FSR 2.2 | alto | molto efficace, più nitido del TAA | costo |

Proposta: confronto A/B con la stessa camminata, TAA contro MSAA 2x + alpha to coverage.

## 3. Luce indiretta

Ordine di costo dichiarato dalla doc, dal più leggero: ReflectionProbe (Once), LightmapGI, VoxelGI, SSIL, SDFGI.

| Tecnica | Per noi |
| --- | --- |
| ReflectionProbe "Once" in villaggio e interni | **sì, da provare**: quasi gratis, ma poca luce indiretta |
| SSIL | solo come opzione "Alta", da misurare: aggiunge un rimbalzo in tempo reale, anche con giorno e notte |
| SDFGI | **no** di base: il più caro. Regge il giorno e notte (semi tempo reale), ma i margini non bastano |
| LightmapGI | no all'aperto: è cotta, non segue il giorno e notte |
| VoxelGI | no per il mondo aperto; muri sottili lasciano passare la luce |
| Colore ambiente e nebbia che cambiano con l'ora, SSAO leggera | la via economica (proposta nostra, da misurare) |

## 4. Nebbia volumetrica

Già attivabile in `day_night_cycle.gd` per PC potenti. Il costo si regola con Volume Size e Volume Depth (Project Settings); la riproiezione temporale costa poco ma lascia scie con luci e FogVolume che si muovono (luci brevi: energia volumetrica 0). FogVolume per nebbia locale in conche e cascate. Se compaiono lampi solo con la volumetrica accesa, è il primo sospetto da isolare.

## 5. Erba fitta e alberi

- Vicino: ciuffi in MultiMesh per cella, alpha scissor o geometria. Medio: ciuffo con molti meno triangoli. Lontano: impostor o colore del terreno, con dissolvenza dithering. L'autore di hexaquo misura poco meno di 2 ms per l'effetto completo **sul suo PC**, non sul nostro.
- Ombre dell'erba spente: nel progetto GodotGrass sono segnate come costo molto alto. GodotGrass (MIT) è un riferimento da studiare, non una dipendenza provata.
- Il brutto "tappeto a fronde" delle catture è anche un problema di modello, non solo di tecnica: servono forme di ciuffo diverse, variazione di altezza e colore, raccordo con il terreno.

## 6. Ordine consigliato

1. `blend_splits` e split ripulite, poi fade sulle visibility range: cura i due difetti segnalati.
2. Confronto antialiasing (TAA contro MSAA 2x + alpha to coverage).
3. Erba a tre livelli con dissolvenza.
4. ReflectionProbe e ambiente per ora del giorno; SSIL solo se resta margine.
5. Nebbia volumetrica come opzione grafica.

## Verifica delle fonti (22/12/2026)

| Affermazione | Esito | Fonte (titolo e indirizzo) | Nota o correzione |
| --- | --- | --- | --- |
| Fade mode Disabled/Self/Dependencies, margine, solo fade alfa, dithering più veloce via materiale | confermato | Visibility ranges, sorgente doc 4.4: https://docs.godotengine.org/uk/4.4/_sources/tutorials/3d/visibility_ranges.rst.txt | letta la 4.4, non la 4.7 (la pagina 4.7 mostrava solo il menu) |
| Blend splits, max distance, fade start, atlas condiviso | confermato | 3D lights and shadows, sorgente doc 4.5: https://docs.godotengine.org/it/4.5/_sources/tutorials/3d/lights_and_shadows.rst.txt | versione 4.5 |
| Confronto TAA, MSAA, SMAA, FSR2 | confermato | 3D antialiasing, sorgente doc 4.5: https://docs.godotengine.org/it/4.5/_sources/tutorials/3d/3d_antialiasing.rst.txt | versione 4.5 |
| Ordine di costo della luce indiretta e comportamento dinamico | confermato | Introduction to global illumination, sorgente doc 4.5: https://docs.godotengine.org/it/4.5/_sources/tutorials/3d/global_illumination/introduction_to_global_illumination.rst.txt | la pagina dedicata a SDFGI non è stata letta (limite del servizio di lettura) |
| Nebbia volumetrica: impostazioni e scie | confermato | Volumetric fog, sorgente doc 4.4: https://docs.godotengine.org/uk/4.4/_sources/tutorials/3d/volumetric_fog.rst.txt | versione 4.4 |
| LOD mesh: soglia 1 pixel, un solo LOD per MultiMesh | confermato | Mesh LOD, sorgente doc 4.4: https://docs.godotengine.org/uk/4.4/_sources/tutorials/3d/mesh_lod.rst.txt | versione 4.4 |
| Precompilazione delle pipeline e scatti residui | confermato | Pipeline compilations, sorgente doc 4.5: https://docs.godotengine.org/fr/4.5/_sources/tutorials/performance/pipeline_compilations.rst.txt | versione 4.5 |
| Erba a LOD e impostor, meno di 2 ms | variante | hexaquo, Grass rendering part 4: https://hexaquo.at/pages/grass-rendering-series-part-4-level-of-detail-tricks-for-infinite-plains-of-grass-in-godot/ | misura dell'autore, hardware diverso |
| GodotGrass MIT, ombre dell'erba molto costose | confermato | README del progetto: https://github.com/2Retr0/GodotGrass | non provato |

Skill usate: `verifica-fonti`. Consultata la nota di `performance-optimization` già applicata in ottimizzazione-godot-gtx1660.md.
