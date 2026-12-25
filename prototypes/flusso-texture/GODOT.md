<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# Che cosa permette Godot 4.7.2 (letto nel sorgente)

**In breve**
- **Livelli (mip):** si può fare in puro GDScript, senza toccare shader, scene o motore. Ogni passaggio è provato da solo, non ancora lo streamer intero.
- **Pagine:** serve un atlante fisso scritto da noi; gli «sparse» veri non sono accesi e senza cambiare il motore non sono una strada sana.
- **Costo da tenere d'occhio:** non il caricamento, ma i materiali da rifare a ogni scambio (circa 0,03 ms l'uno qui).

Sorgente: tag `4.7.2-stable`, commit `ed1daf0b`. **[P]** = provato qui con Godot 4.7.2 e lavapipe; senza segno = solo letto nel sorgente.
Abbreviazioni: `CT` = `scene/resources/compressed_texture.cpp`, `RD` = `servers/rendering/rendering_device.cpp`, `TS` = `servers/rendering/renderer_rd/storage_rd/texture_storage.cpp`, `MS` = `.../material_storage.cpp`, `RL` = `core/io/resource_loader.cpp`, `RSD` = `servers/rendering/rendering_server_default.h`.

## 1. Il file `.ctex` byte per byte [P]
Tutto little endian. Scrittura: `editor/import/resource_importer_texture.cpp:352-392` e `:272-348`. Lettura: CT:39-93 e CT:300-448.

| Byte | Tipo | Campo |
|---|---|---|
| 0 | 4 byte | `GST2` |
| 4 | u32 | versione, 1 |
| 8, 12 | u32, u32 | larghezza e altezza **dichiarate** (quelle di `get_size()`) |
| 16 | u32 | flag: bit 22 stream, 23 ha i mip, 24 detect 3D, 26 detect normal, 27 detect roughness |
| 20 | u32 | limite di mip, scritto ma mai usato |
| 24-35 | 3 x u32 | riservati |
| 36 | u32 | tipo di dati: 0 immagine grezza o BC, 1 PNG, 2 WebP, 3 Basis |
| 40, 42 | u16, u16 | larghezza e altezza **reali** dell'immagine |
| 44 | u32 | numero di mip oltre al livello 0 |
| 48 | u32 | `Image.Format` |
| 52 | | dati |

- **Tipo 0 (BC e non compresso):** livelli di seguito, dal più grande al più piccolo, senza spazi né intestazioni. Inizio del livello `k` = `52 + somma(i<k) byte(i)`; per BC `byte(i) = ceil(w_i/4) * ceil(h_i/4) * B`, con `w_i = max(1, w >> i)`, B = 8 (BC1, BC4) o 16 (BC3, BC5, BC6H, BC7). La coda dal livello `k` alla fine è già un'`Image` valida: `seek`, `get_buffer`, `Image.create_from_data(w_k, h_k, true, format, bytes)`. Byte uguali a quelli del motore [P]. In alternativa `Image.get_mipmap_offset(k)`.
- **Tipi 1 e 2:** per ogni livello `u32 dimensione` + file PNG o WebP. Si salta di livello in livello senza decodificare [P]. In memoria video diventano RGBA8 (4 byte a pixel).
- **Tipo 3 (Basis):** un solo blocco, i livelli non si separano.
- I file BC si chiamano `*.s3tc.ctex` o `*.bptc.ctex`: il nome giusto è la riga `path...` del `.import`.

**Il motore carica mai meno della catena intera? No.** `load()` non passa mai un limite (CT:142, valore predefinito 0) e l'importatore ha scritto «Support for texture streaming is not implemented yet», `stream = false` (`resource_importer_texture.cpp:757-758`). Il ramo `size_limit` è morto e pure sbagliato: confronto rovesciato e `seek` che somma più volte (CT:431-435), larghezza piena con dati ridotti (CT:394). Non contarci.

## 2. Scambiare una texture mentre il gioco gira
**Ricetta consigliata** (nessuno shader, nessun materiale toccato):
```gdscript
# worker thread: read the tail of the file, build the Image, upload
var fresh := RenderingServer.texture_2d_create(image)
# main thread
RenderingServer.texture_replace(texture.get_rid(), fresh)      # consumes `fresh`: do not free it
RenderingServer.texture_set_size_override(texture.get_rid(), full_w, full_h)
```

| Chiamata | Da un thread di lavoro (thread model «Safe», predefinito) |
|---|---|
| `RS.texture_2d_create` | Sì, e il lavoro si fa **su quel thread**: `can_create_resources_async()` è true (`renderer_compositor_rd.h:149`, RSD:147-156) |
| `RS.texture_replace`, `RS.free_rid`, `texture_set_size_override` | Sì, ma vanno in coda e girano sul thread principale (RSD:246, 1187). Non bloccano |
| `RS.texture_2d_get`, `texture_get_rd_texture` | Bloccano il chiamante finché il principale svuota la coda, più lettura dalla scheda |
| `RD.texture_create` (con dati) | Sì: nessuna guardia (RD:1548) |
| `RD.texture_update`, `texture_copy`, `texture_get_data`, `texture_clear`, `free_rid` | **No**: `ERR_RENDER_THREAD_GUARD` (RD:2255, 2960, 2674, 3120, 7604). Usare `RS.call_on_render_thread` |
| `RS.texture_rd_create` | Creare sul thread principale: usa una texture RD che potrebbe essere liberata |

`texture_buffer_copy` e una copia buffer verso texture **non esistono** nell'API pubblica.

- **RID stabile:** `texture_replace` libera la vecchia texture RD e copia i campi nuovi nello stesso oggetto (TS:2022-2066). I materiali tengono il RID di RenderingServer, quindi non si toccano. Azzera però la misura dichiarata: va rimessa. Aggiorna da solo l'atlante di decal e luci ad area.
- **Materiali:** liberare la texture RD distrugge a catena gli uniform set che la usano (`_free_dependencies`, RD:196). Ogni materiale coinvolto riceve l'avviso e si mette in coda (MS:2398-2409); prima del disegno rifà cache texture e **un** uniform set (MS:1155-1246). Costo proporzionale ai materiali che usano quella texture, non agli altri.

  | Materiali (ognuno con la sua istanza) | Scambio della loro texture [P] | Scambio di una texture estranea [P] |
  |---|---|---|
  | 100 | 3,2 ms | 0,4 ms |
  | 1000 | 31 ms | 0,1 ms |
  | 3000 | 71 ms | 0,8 ms |

  Tempi CPU di questa macchina condivisa, misurati con `force_draw`: valgono come ordine di grandezza. Ogni materiale si rifà **una volta per fotogramma** anche se cambiano più texture: scambiare insieme albedo, normal e ORM dello stesso materiale, e condividere i materiali.
- **Memoria vecchia:** finisce nella lista del fotogramma corrente e si libera quando quello stesso indice torna (RD:7645, 8048-8075): con `frame_queue_size = 2` sono 2 fotogrammi, confermati [P]. Nel frattempo vecchia e nuova convivono: prevedere il picco.
- **BC, limiti:** `RD.texture_update` vuole **sempre tutta la catena** di un layer (RD:2283-2284), niente regioni né singoli mip. `RD.texture_copy` accetta rettangoli e mip diversi, anche fra texture di misure diverse; Godot non controlla l'allineamento a 4 pixel né che i formati coincidano (una copia da (3,5) passa senza errore [P]): è a carico nostro. Origine multipla di 4; lati multipli di 4 oppure fino al bordo vero del mip. Copiare i mip `k+1` di una BC7 nei mip `k` di una texture grande la metà dà byte identici [P]: per **scendere** di livello non serve rileggere il disco.
- Le texture nate da `RS.texture_2d_create` hanno `SAMPLING | CAN_UPDATE | CAN_COPY_FROM` (TS:1026): sorgente sì, **destinazione di una copia no**. Per copiarci dentro serve `RD.texture_create` con `CAN_COPY_TO` + `RS.texture_rd_create`; in quel caso la texture RD è nostra e va liberata a mano (TS:2227).

## 3. Caricare 16 MB senza scatti
Ci sono due strade diverse, con memorie di passaggio diverse.

| | `texture_create` con dati (anche `texture_2d_create`) | `RD.texture_update` |
|---|---|---|
| Thread | qualsiasi | solo quello principale |
| Memoria di passaggio | un «transfer worker» con buffer suo, grande quanto la catena arrotondata a potenza di 2 (RD:7242-7244) | blocchi comuni, `staging_buffer/block_size_kb` 256, `max_size_mb` 128 |
| Coda della scheda | quella di trasferimento, se esiste (RD:8416) | quella grafica |
| Copie per 16 MB BC7 | una per mip | 4096 (pezzi da `texture_upload_region_size_px` = 64) |
| Costo sul thread principale [P] | scambio 0,02 ms | da 3 a 19 ms |

Impostazioni in `rendering/rendering_device/` (`core/config/project_settings.cpp:1823-1828`).
**Che cosa ferma il fotogramma**
- `texture_update` oltre i 128 MB in volo: prima aspetta i fotogrammi vecchi, poi svuota tutto e aspetta la scheda (RD:954-1036).
- La **prima volta** che una texture nuova viene usata, il fotogramma aspetta sulla scheda la fine del suo trasferimento (semaforo, RD:7278-7285). Il trasferimento parte solo quando un disegno la usa (RD:7359-7378): lasciar passare fotogrammi prima dello scambio non aiuta. Stima, non misura: 16 MB su PCIe 3.0 x16 sono 1,5-2 ms.
- Se il worker è ancora occupato, aspetta il **thread che carica** (RD:7212-7215). Il principale può aspettare solo se nello stesso worker un altro caricamento sta copiando (RD:7372).
- I worker sono al massimo quanti i core (RD:8437) e i loro buffer **non si restringono mai**: dopo sei prove con 4K BC7 la memoria non attribuita è salita da 4,6 a 66,6 MB [P] (di solito RAM di sistema).

**Ricetta:** un solo thread per lettura, `Image` e `texture_2d_create`; sul principale solo `texture_replace` e misura. Tetto di circa 16 MB per fotogramma, da tarare sulla GTX 1660 Super. Qui il principale non si è fermato durante la creazione (4-8 ms a fotogramma contro 2-4 a riposo), ma il primo fotogramma dopo lo scambio è salito a 7-31 ms: su lavapipe il trasferimento lo fa il processore, quindi il numero **non** vale per la scheda vera.
Idea non dimostrata: creare la texture B, che costringe il worker pieno a spedire A, e scambiare A solo dopo. Qui i tempi non bastano a dire se aiuta.

## 4. Sostituire il caricatore [P]
**Funziona**: un `ResourceFormatLoader` in GDScript messo davanti prende ogni `.ctex` in scene, `load()`, caricamenti a thread e in un `.pck` esportato (provato con il binario dell'editor e `--main-pack`, non con un export template).
Percorso: `res://a.png` → `ResourceFormatImporter` legge il `.import` → `ResourceLoader::_load(path.ctex, "res://a.png", "CompressedTexture2D")` (`core/io/resource_importer.cpp:191`) → primo loader che riconosce (RL:284-293). `_load` riceve in `path` il `.ctex` e in `original_path` il `.png`. Se torna un codice di errore, prova il loader successivo: rinunciare è gratis.

**Trucco che evita ogni rottura:** restituire una vera `CompressedTexture2D` caricata da un `.ctex` ridotto, con intestazione 0-35 originale (misura piena) e intestazione immagine 36-51 con misura e mip ridotti. Provato: `get_size()` = 1024x512, sulla scheda 256x128, classe giusta.
```gdscript
func _get_recognized_extensions() -> PackedStringArray: return ["ctex"]
func _handles_type(type: StringName) -> bool: return type == &"CompressedTexture2D" or type == &"Texture2D"
func _get_resource_type(path: String) -> String: return "CompressedTexture2D" if path.ends_with(".ctex") else ""
func _load(path: String, original: String, _sub: bool, _cache: int) -> Variant:
	var texture := CompressedTexture2D.new()
	texture.load_path = small_ctex_for(path)   # bytes 0-35 copied, then reduced image header + tail
	return texture
```
Registrare in `_init()` di un autoload, il primo della lista: i loader con `class_name` si registrano da soli ma **in coda** (RL:1684), quindi dopo quello del motore. Gli autoload e i loro `preload` precedenti sfuggono.

Che cosa si rompe:
- Restituendo `ImageTexture`: ogni `@export var x: CompressedTexture2D` diventa **null senza errore** [P]. Con `Texture2D` e `StandardMaterial3D` va bene. Con il trucco sopra non succede.
- La cache tiene la risorsa sotto `res://a.png`: una sola copia, giusta per lo streamer (`load()` ripetuto dà lo stesso oggetto [P]).
- `_load` gira sul thread di chi carica: principale per la scena, di lavoro per `load_threaded_request` [P]. Niente stato condiviso senza mutex.
- `StandardMaterial3D` prende la misura da `get_width()` (`material.cpp:2516`): resta quella piena.
- Negli shader `textureSize()` e `texelFetch()` vedono la misura **ridotta**, e cambia a ogni scambio. `texture()`, `textureLod` con LOD calcolato da `textureSize`, e le derivate restano corretti.
- `get_image()` restituisce l'immagine ridotta.
- `Texture2DArray` (`.ctexarray`): ha un altro loader, non viene toccata. Tutti i layer devono avere stessa misura, formato e mip (TS:1085-1088): lo streaming è per array intero, non per layer.
- WebP e PNG: decodifica lenta e RGBA8 in memoria. Meglio importare in BC le texture 3D.

## 5. Limitare o sfumare il livello più fine di una texture
**Per singola texture, senza toccare shader: no.**
- I campionatori sono pochi e comuni a tutti i materiali, con `min_lod` fisso a 0 (MS:2660-2742; valore in `rendering_device_commons.h:538`). Il set del materiale contiene parametri e texture, nessun campionatore (MS:1217-1242). Il bias dei mip esiste solo per viewport.
- `RD.texture_create_shared_from_slice` crea una vista che parte dal mip `k` [P], ma `RS.texture_rd_create` la rifiuta [P] (TS:2167). Va bene solo nei nostri compute, e comunque non libera memoria.
- La scheda viene aperta con `shaderResourceMinLod` acceso, ma per usarlo bisogna scrivere shader.

**La sfumatura però non serve, se si carica in anticipo.** Tolti `k` livelli, la scheda calcola `lod - k` e legge gli stessi mip con gli stessi pesi. Prova su BC7 con filtro anisotropo, differenza massima per pixel (0-255):

| LOD | Tolto 1 livello | Tolti 2 | Tolti 3 |
|---|---|---|---|
| 1,13 | 0 | 111 | 156 |
| 2,45 | 0 | 0 | 53 |
| 3,13 | 0 | 0 | 0 |

Quindi `floor(level)` del contratto è la soglia esatta: scambiare quando il LOD sta ancora **sopra** il livello in arrivo è invisibile. Il salto si vede solo se si arriva tardi.

## 6. Immagini sparse
**Verdetto: no con la nostra versione del motore su Vulkan.** Le pagine vanno fatte con un atlante fisso e una tabella di indirizzi.
- `sparseBinding` e `sparseResidencyImage2D` sono esclusi di proposito e non c'è un'impostazione (`rendering_device_driver_vulkan.cpp:809-823`). Creare un'immagine sparse senza averli chiesti è un uso non valido di Vulkan: su qualche driver può andare, ma non è una base su cui costruire.
- Il punto in cui si potrebbe cambiare la creazione della scheda (`VulkanHooks::create_vulkan_device`, `drivers/vulkan/vulkan_hooks.h:47`) è una classe C++ interna, usata da OpenXR e non esposta a GDExtension. Resterebbe un layer Vulkan esterno che accende le funzioni: una toppa, non per un gioco distribuito.
- **Importare un `VkImage` invece si può**: `RD.texture_create_from_extension` crea solo la vista (`rendering_device_driver_vulkan.cpp:2445`). Provato riavvolgendo l'handle di una BC7 già esistente e passandolo a `texture_rd_create`: accettato (non ho verificato il disegno). La proprietà resta nostra. Attenzione: Godot parte da «uso sconosciuto» (`rendering_device_graph.h:196`), quindi il primo passaggio di stato potrebbe scartarne il contenuto. Riempirla dopo.
- Un GDExtension può avere `VkDevice` e coda con `RD.get_driver_resource` (RD:8714).
- Direct3D 12: le risorse riservate non richiedono funzioni accese alla creazione, e anche lì l'importazione c'è (`rendering_device_driver_d3d12.cpp:1500`). Con un GDExtension in C++ sembra possibile, ma **non è provato**, sta fuori dai vincoli del piano e il gioco non ha scelto D3D12 (in `project.godot` non c'è la voce, il motore usa Vulkan).

## 7. I contatori di memoria
| Fonte | Che cosa conta | Uso |
|---|---|---|
| `RD.get_memory_usage(MEMORY_TEXTURES)` | Byte assegnati dal driver a ogni texture RD, compresi bersagli di disegno e mip (RD:1746, 8006). Dal vivo | **Quello giusto per prima e dopo** |
| `RENDERING_INFO_TEXTURE_MEM_USED` | Lo stesso numero, copiato una volta per disegno (`rendering_server_default.cpp:212`) | Va bene, in ritardo fino a un fotogramma |
| `MEMORY_TOTAL`, `VIDEO_MEM_USED` | Tutte le assegnazioni, **anche in RAM di sistema** (buffer di passaggio) | Per scoprire i costi nascosti |
| `RD.get_driver_total_memory()` | 0 qui [P]: conta solo con il tracciamento extra della memoria GPU | Solo diagnosi |

I numeri tornano: 4096 con mip occupa 21,333 MB in BC7, 10,667 in BC1, 85,334 in RGBA8 [P].
Attenzioni:
- Aspettare almeno 3 fotogrammi dopo uno scambio, o si contano vecchia e nuova.
- **Il contatore deriva con più thread:** in `texture_create` la somma non è protetta (RD:1746). Dopo 18000 creazioni da 4 thread mancavano 32 KB [P]; un errore solo su una 4K varrebbe 21 MB. Creare da un solo thread e, per le misure, confrontare con la somma calcolata delle texture.
- Non vede le texture importate da un'estensione, né i blocchi che l'allocatore tiene da parte per frammentazione. La prova finale dei 6 GB va fatta sul PC con gli strumenti del driver.
- In `--headless` non ci sono numeri utili.

## Conseguenze per i prototipi
- `livelli/`: caricatore davanti + `.ctex` ridotto + `texture_replace`. In produzione conviene generare i file ridotti all'esportazione, invece che al primo avvio.
- `pagine/`: atlante BC creato con `CAN_COPY_TO`; `texture_update` riscrive tutto l'atlante, quindi ogni pagina va creata come piccola texture BC (anche da un thread) e copiata con `texture_copy` sul thread principale, allineata a 4.
- `oltre-4k/`: i compute non scrivono direttamente in BC, ma si può scrivere i blocchi in una texture `R32G32B32A32_UINT` grande un quarto per lato e poi fare `texture_copy` nella BC7: byte identici [P], su lavapipe. La misura da passare è quella della sorgente, in blocchi (16x16 per 64x64 pixel).
