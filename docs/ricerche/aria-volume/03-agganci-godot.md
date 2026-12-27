# Agganci di Godot 4.7.2 per la nostra aria con volume

Letto sui sorgenti `4.7.2-stable` (commit `ed1daf0b`) e provato con sonde vere in disegno software (llvmpipe, 640x360).
Le sonde stanno in `prototypes/aria-viva/sonde/` (progetto a parte): `./run.sh p3_raggi.gd -- mossa`.
Sigle dei file, tutti sotto `servers/rendering/`:
**FC** = `renderer_rd/forward_clustered/render_forward_clustered.cpp`, **FOG** = `renderer_rd/environment/fog.cpp`,
**VFP** = `renderer_rd/shaders/environment/volumetric_fog_process.glsl`, **VF** = `renderer_rd/shaders/environment/volumetric_fog.glsl`,
**SF** = `renderer_rd/shaders/forward_clustered/scene_forward_clustered.glsl`, **LS** = `renderer_rd/storage_rd/light_storage.cpp`,
**CULL** = `renderer_scene_cull.cpp`.

## In breve

1. **La nostra aria può entrare nel volume del motore, e la leggono gratis opachi, cielo e vetri. Provato.**
   Non si scrive nella mappa finale (il motore la rifà dopo di noi), ma nella texture della **storia** (`prev_light_density_map`)
   a `PRE_OPAQUE`, con riproiezione al 100% e densità del motore a 0. Il motore prende la nostra luce e densità,
   le integra e le dà a tutti i materiali senza toccare uno shader. Vale anche con MSAA 4x.
2. **L'ombra vera del sole c'è già: atlante e matrici sono leggibili. Provato.** Nessun metodo pubblico li dà, ma
   il RID si trova in 0,2 ms (vedi §3); le matrici si rifanno in GDScript con scarto massimo 3 su 10 milioni.
3. Il prezzo è la fragilità: ci appoggiamo a dettagli interni. Va legato alla versione esatta del motore, con
   controllo della forma di ogni texture e ripiego (FogVolume + `Texture3DRD`, tutto pubblico, provato).

## Tabella delle strade

| Strada | Funziona | Provata o letta | Costo | Rischio |
|---|---|---|---|---|
| **A. Scrivere luce+densità nella storia della nebbia** a `PRE_OPAQUE` | **sì**: opachi, cielo, vetri, MSAA | **provata** (`p2 storia`, `p3`) | nostro calcolo + densità, copia e integrazione del motore quasi a vuoto | medio: RID interno; un fotogramma di ritardo; bordi (risolti, §2) |
| B. Riscrivere la mappa finale a `POST_OPAQUE` | a metà: solo cielo e trasparenti; gli opachi vanno composti da noi | **provata** (`p2 dopo`) | come A + passata a schermo | medio: RID interno; MSAA (§5) |
| C. Scrivere la mappa finale a `PRE_OPAQUE` | **no**: riscritta dopo, prima degli opachi | letta (FC:2173, 2182, 1680; FOG:1219) | - | - |
| **D. FogVolume che legge una nostra `Texture3DRD`** (materiale o globale) | sì, tutti i materiali | **provata** (`p5`) | un giro in più su tutto il volume | basso (tutto pubblico), ma precisione povera (§1) |
| E. Globale `sampler3D` + `FOG` scritto in `fragment()` | sì, solo nei nostri shader | letta (SF:1523, `shader_types.cpp:193`); la globale 3D è provata in `p5` | una lettura 3D per pixel | basso; `StandardMaterial3D` e sky restano fuori se non riscritti |
| **F. Atlante delle ombre del sole via RID** | **sì** | **provata** (`p1`, `p3`) | zero disegni in più | medio: RID interno; altre viste lo sporcano (§3) |
| **G. Matrici delle cascate rifatte in GDScript** | **sì**, scarto ≤ 3e-7 | **provata** (`p6`) | qualche decina di righe, CPU | basso: formula da ricontrollare a ogni versione |
| H. Buffer delle luci direzionali via RID | sì, trovato in 54 ms | **provata** (`p6`) | una ricerca all'avvio | medio-alto: cerca a tentoni; `buffer_get_data` ferma la GPU, in gioco va legato come uniform |
| **I. SubViewport ortografico nel verso del sole**, profondità copiata da un CompositorEffect | **sì** | **provata** (`p4`: letto 0,5376, atteso 0,5372) | ridisegna la terra dal sole (si può fare ogni N fotogrammi) | basso: tutto pubblico |
| L. Uniform set del motore preso così com'è | no: non è esposto e va bene solo con lo shader per cui è fatto | letta | - | - |
| M. Materiale spatial che scrive `ATTENUATION` | non in una texture qualsiasi (gli shader Godot non hanno `imageStore`); solo nel colore di una vista a fette | solo ragionata | una vista in più, con le sue cascate da rifare | alto costo, nessun vantaggio su F e I |
| N. Uniform buffer di `get_render_scene_data()` | **no** per le ombre | letta | - | - |

**Consiglio:** A + F + G come strada principale; I + D come ripiego se una versione nuova del motore cambia gli interni.

## 1. La nebbia volumetrica del motore

**Volume.** Larghezza `size * r`, altezza `size / r`, con `r = w / ((w+h)/2)` (FC:1331-1334); di fabbrica 64 e 64 fette
(`rendering_server.cpp:3798-3799`): a 16:9 fanno **81x50x64**, misurato. Le texture sono sei (FOG:468-512):

| Texture | Formato | Uso | Byte per cella |
|---|---|---|---|
| `light_density_map` (rgb = luce diffusa, a = densità) | RGBA16F | STORAGE + COPY_FROM (136) | 8 |
| `prev_light_density_map`, la storia | RGBA16F | STORAGE + SAMPLING + COPY_TO (265) | 8 |
| `fog_map`, finale (rgb = luce accumulata, a = trasmittanza) | RGBA16F | STORAGE + SAMPLING (9) | 8 |
| `density_map`, `light_map`, `emissive_map` | R32UI | STORAGE + COPY_TO + ATOMIC (280) | 4 x 3 |

36 byte per cella: 9 MB a 81x50x64, circa 75 MB a 163x100x128. Gli usi, tutti diversi fra loro, sono la firma con cui si riconoscono.

**Profondità.** `z = lunghezza * ((i + 0,5) / fette) ^ detail_spread` (VFP:225-229); lo shader di scena inverte la curva (SF:1091-1099).
Oltre la lunghezza vale l'ultima fetta; il cielo legge sempre quella (`sky.glsl:150-158`).

**Passate** (FOG:568-1231): 1) FogVolume, uno alla volta, somme atomiche; 2) densità e luce, gruppi 8x8x1; 3) copia nella storia,
solo con riproiezione; 4) filtro facoltativo; 5) integrazione per colonne. Se la densità è sotto 0,00005 la parte luci si salta (VFP:398):
per questo la strada A lascia al motore solo letture e scritture. Nella strada normale il costo cresce con celle x luci del grappolo;
i millisecondi su scheda vera **non sono misurati** (qui il disegno è software).

**Ombre e luci.** Sole: cascata scelta per profondità, **una sola lettura** dell'atlante, ombra `exp(-10 * metri dietro l'ostacolo)`
(VFP:411-433). Lampade: dal grappolo, stessa formula, atlante a parte (VFP:463-700). Cielo: due letture di radianza, o colore ambiente (VFP:445-461).

**Riproiezione** (VFP:329-363): sposta il centro della cella nella camera di prima, legge la storia, mescola (0,9 di fabbrica).
Lo spostamento casuale (Halton, 16 passi) c'è **solo** dove la storia è valida, uguale per tutte le celle.

**Difetti**
- **Distanza sbagliata ai lati:** integra lungo la profondità, non lungo il raggio (VFP:844-848). Con campo 75° a 16:9 il raggio d'angolo
  è lungo 1,86 volte: agli angoli l'aria è quasi la metà del giusto. Noi possiamo correggere moltiplicando densità e luce per `lunghezza raggio / z`.
- **Ombra che trapela:** quel decadimento di 10 cm sfuma ma non è una penombra; niente sfumatura fra cascate, un solo campione.
- **Scie:** si mescola senza confrontare vecchio e nuovo (VFP:810): luci e ombre in moto lasciano la coda. I bordi appena scoperti sono senza jitter e tremano.
- **Bande e gradini:** jitter uguale per tutte le celle, nessun rumore per pixel nella lettura finale (SF:1099): con poche celle si vedono gradoni.
- **Filtro cieco:** 7 campioni solo in orizzontale e verticale, senza guardare la profondità (VFP:864-878): allarga i raggi e buca i muri.
- **Una sola g** (Henyey-Greenstein, VFP:262), luce singola, trasmittanza grigia (un solo canale): niente assorbimento colorato.
- L'integrazione per fetta è quella giusta che conserva l'energia (VFP:848-851): quella ci va bene.

**Limiti di `shader_type fog`**
- Entra: `TIME, WORLD_POSITION, OBJECT_POSITION, UVW, SIZE, SDF`; esce: `ALBEDO, DENSITY, EMISSION` (`shader_types.cpp:512-525`). Niente luci, ombre, profondità, posizione della camera.
- Uniformi, texture, texture globali: sì. **`Texture3DRD` sì, da materiale e da globale: provato (`p5`).** `Texture2DRD` passa dalla stessa registrazione (letto).
- Uscita povera: densità a passi di 1/1024 e **buttata se sotto 0,001** (VF:229-230); emissione moltiplicata per la densità e tagliata a 4, in 11+11+10 bit (VF:239-244);
  colore in 11+11+10 bit (VF:271-275). La foschia sottile fa bande o sparisce: ecco perché D è il ripiego e non la prima scelta.

## 2. L'idea più importante: il nostro volume al posto del suo

**Ordine vero in un fotogramma** (FC): prepassata di profondità (2120) → **`PRE_OPAQUE`** (2173) → `_pre_opaque_render` (2182): ombre (1569-1612),
SSAO (1614), luci nel buffer (1668), **nebbia (1680)** → opachi (2202) → **`POST_OPAQUE`** (2270) → cielo (2296) → risoluzione MSAA (2308) →
**`POST_SKY`** (2332) → speculare a parte (2335) → copie di schermo e profondità (2366-2386) → **`PRE_TRANSPARENT`** (2408) → trasparenti (2426) →
risoluzione (2438) → **`POST_TRANSPARENT`** (2458) → FSR2/TAA (2461-2543) → bagliore, esposizione, tonemap (2550).

Fra il calcolo della nebbia e gli opachi **non passa nessun nostro codice**: scrivere la mappa finale in tempo per gli opachi è impossibile.
La storia invece è un *ingresso* del calcolo, e si scrive prima:

`finale = mix(calcolo del motore, storia letta, reproject_amount)` (VFP:810). Con quantità 1,0 resta solo la nostra.

Ricetta provata: `volumetric_fog_enabled = true`, `density = 0`, `ambient_inject = 0`, `temporal_reprojection_amount = 1.0` (il motore non la taglia,
la proprietà accetta il valore), `RenderingServer.environment_set_volumetric_fog_filter_active(false)`, e il calcolo a `PRE_OPAQUE` scrive
`rgb = diffusione * luce in arrivo`, `a = estinzione`, per metro, 16 bit con virgola. Misure in `p2`: cielo (0,9911 0,1981 0,0497) contro (1 0,2 0,05) attesi;
stessi numeri con MSAA 4x; vetro dentro l'aria alla sua distanza.

Regole che ne vengono:
1. **Si scrive nello spazio della camera del fotogramma prima**: il motore rilegge la storia riportandola alla camera di adesso (FOG:1138, `renderer_scene_render_rd.cpp:1387`).
   Torna comodo: a `PRE_OPAQUE` anche l'atlante delle ombre è quello del fotogramma prima, quindi aria e ombre combaciano. Resta un fotogramma di ritardo per ciò che si muove.
2. **Bordi scoperti dal movimento.** Dove la storia non esiste il motore usa la sua densità, cioè zero: si vede una cornice senza aria (provato, `mossa senzabordo`).
   Rimedio provato (`p3 mossa`): per quelle sole celle scriviamo, nello spazio della camera di **adesso**, `density_map` ed `emissive_map` (R32UI, densità x1024;
   luce x511/511/255 impacchettata 11+11+10) con un po' di rumore. Il motore le legge e poi le azzera (VFP:373-393, 820-822). Vale anche per i tagli di camera.
3. Lo strato di storia, media e jitter lo teniamo in texture **nostre**, con le nostre regole; la storia del motore è solo la porta d'ingresso.
4. La lettura in movimento interpola una volta sola: leggera morbidezza, non si accumula.
5. Le celle del motore non seguono la piramide esatta della camera: larghezza `mix(vicino, lontano, z / lunghezza)` (FOG:1076-1088, VFP:322). Va copiata identica.
6. **Nebbia semplice del motore:** si unisce da sé, moltiplicata per la nostra trasmittanza (SF:1506-1514): buona per ciò che sta oltre il volume.
   `rendering/environment/fog/use_legacy_blending` deve restare spento (`rendering_server.cpp:3797`).
7. Il ciclo del giorno accende già la nebbia del motore (`src/levels/atmosphere/day_night_cycle.gd:357-362`, densità 0,01, lunghezza 90): una delle due, non insieme.

## 3. L'ombra del sole

**RID interni.** Un RID è `contatore globale << 32 | posto` (`core/templates/rid_owner.h:157-160`), il posto liberato per ultimo è il primo riusato (152), e
`rid_from_int64` è una funzione di GDScript (`variant_utility.cpp:1779`). La "trappola" di `base.gd`: a `PRE_OPAQUE` crea 24 texture minuscole e le libera,
ricordando i posti; a `POST_OPAQUE` ne crea una e prova `texture_is_valid` (nessun errore a vuoto) sulle poche coppie possibili. Trova le sette texture in **0,2 ms**, una volta sola.
- Se esistono già (effetto acceso a gioco avviato) si fanno rifare: nebbia spenta un fotogramma e riaccesa, atlante con `directional_shadow_atlas_set_size` a un'altra misura. Provato in `p4`.
- La nebbia viene rifatta se cambia la **proporzione** della vista, non la sola risoluzione (FC:1339). Rifacendola senza spegnerla, il motore riusa i posti delle vecchie texture:
  la trappola deve cercare anche quelli, o spegnere un fotogramma (la versione in `base.gd` non li cerca).
- Ogni fotogramma: `texture_is_valid` + formato, misura e uso attesi; se non tornano, niente scrittura e ripiego su D.

**Atlante** (LS:2753-2764): di fabbrica 4096x4096, D16 (`p1`: formato 123), `SAMPLING | DEPTH_STENCIL`: si legge da un compute. Quattro cascate, una per quadrante (FC:2648-2658).
Profondità 1 dal lato del sole, 0 in fondo.
**Attenzione:** è **uno solo per tutte le viste** (LS:2753; FC:1571 lo svuota a ogni vista che ha un sole con ombre). Ritratti, mappe o viste della stessa terra lo sovrascrivono, e a `PRE_OPAQUE` ci
troveremmo il loro. Rimedio: copiarlo a `POST_OPAQUE` della vista principale in una nostra texture (anche più piccola e ammorbidita, che ai raggi fa bene). Letto, non provato.
`SplitShading` disegna la terra in un SubViewport: l'aria va attaccata a quella vista.

**Matrici.** La formula è in CULL:2146-2365 (centro della piramide, raggio, arrotondamento alla griglia) più LS:814-836. `cascades()` in `p3_raggi.gd` la rifà:
confrontata con quelle vere del motore, scarto massimo 0,0000003 (`p6`). Copre un sole, 4 parti, camera prospettica; per 1 o 2 parti cambia il rettangolo.

**Buffer delle luci** (LS:708-711): 8 x 464 byte; struttura in `light_data_inc.glsl:62-92`; matrici nello spazio della **vista**. Trovato in 54 ms provando i contatori bassi con gli errori spenti.
Non serve se si usano le matrici rifatte. È aggiornato dopo `PRE_OPAQUE` (FC:1668): letto lì vale per il fotogramma prima.

**Uniform buffer di scena** (`render_scene_data_rd.h:118-184`): camera, fotogramma prima (`prev_ubo`), nebbia semplice, ambiente, noccioli delle ombre, `directional_light_count`.
**Nessuna luce e nessuna matrice d'ombra.** La camera i nostri script la prendono già da `get_cam_transform()` e `get_cam_projection()`.

**`RenderingServer`:** `texture_get_rd_texture` dà il RID di una `Texture` normale o del **colore** di una vista; `viewport_get_render_target` dà un RID che non serve al calcolo.
Nessun metodo dà atlanti, profondità di una vista o buffer delle luci. La profondità di una vista si prende solo dal suo CompositorEffect.

**SubViewport del sole (I), regole provate in `p4`:** camera ortografica con `transform` del sole e **proprio `compositor`** (se no eredita quello del mondo) e proprio `Environment`;
basta `PRE_OPAQUE`, la profondità c'è già. Il sole va su uno strato (`layers`) che questa camera non vede: le cascate non vengono rifatte (CULL:3363) e l'atlante resta della vista principale.
Pro: portata e risoluzione nostre, anche oltre le cascate, aggiornabile di rado. Contro: ridisegna la terra, e il giro dei colori parte comunque (`UNSHADED` lo alleggerisce). Alberi al vento a scatti se si aggiorna di rado.

**Un aiuto già pronto:** `light_density_map` (uso 136) contiene luce per ombra già calcolate dal motore, lampade comprese: con un RID si leggerebbe a `POST_OPAQUE`. Ma toglie il controllo sui campioni: solo un'idea, non provata.

## 4. Buffer con nome in `RenderSceneBuffersRD`

Si leggono con `get_texture(contesto, nome)` dopo `has_texture`; ci sono solo se la funzione è accesa.

| Contesto | Nomi |
|---|---|
| `render_buffers` | `color`, `color_msaa`, `color_upscaled`, `depth`, `depth_msaa`, `velocity`, `velocity_msaa`, `blur_0`, `blur_1`, `back_color`, `back_depth`, e le varianti `_subsampled` |
| `forward_clustered` | `specular`, `specular_msaa`, `normal_roughness`, `normal_roughness_msaa`, `voxel_gi`, `voxel_gi_msaa` |
| `rb_ssao`, `rb_ssil` | `final`, `deinterleaved`, `deinterleaved_pong`, `importance_map`, `importance_pong`; solo ssil: `edges` |
| `rb_ssds` / `rb_sslf` | `linear_depth` / `last_frame` |
| `rb_ssr` | `final`, `ssr`, `hiz`, `mip_level`, `normal_roughness` |
| `rbgi` / `sky_buffers` / `VRS` / `rb_smaa` | `ambient`, `reflection` / `half_texture`, `quarter_texture` / `texture` / `edges`, `blend`, `stencil` |

**La nebbia non c'è.** `"Fog"` è un *dato* interno, non una texture (`environment/fog.h:42`, FC:1356), e `get_custom_data` non è esposto (`render_scene_buffers_rd.cpp:51-82`).
Il trucco di `sky_shade.gd` (creare noi `rb_ssao/final`) qui non vale: per la nebbia il motore legge `fog->fog_map` (FC:3711-3713), e `create_texture` fa solo texture piane. Da qui la trappola dei RID.

## 5. Trasparenti, cielo, MSAA, bagliore: se l'aria si compone a schermo

| Momento | Che cosa va storto |
|---|---|
| `POST_OPAQUE` | Il cielo si disegna dopo e copre ciò che sta oltre. Con MSAA si riceve la copia risolta, ma cielo e trasparenti lavorano sull'originale e la risoluzione finale la riscrive (FC:2258, 2313, 2438): **il nostro lavoro sparisce**, salvo comporre con un disegno sulla texture MSAA |
| `POST_SKY` | Stesso guaio con MSAA; SSS e speculare separato si sommano dopo (FC:2335-2346): riflessi senza aria davanti |
| `PRE_TRANSPARENT` | La copia per `hint_screen_texture` è già fatta (FC:2373): acqua e calore rifrangono un mondo **senza** aria |
| `POST_TRANSPARENT` | Funziona anche con MSAA, prima di TAA, bagliore ed esposizione. Ma vetri, acqua, fumo e scintille non scrivono profondità: prendono l'aria dello sfondo. Una fiamma vicina davanti al cielo scompare nella foschia |

In tutti i casi, sui bordi MSAA una sola profondità per pixel dà aloni, e le particelle nell'aria vanno sfumate a parte.
Bagliore, esposizione e tonemap vengono dopo tutto (FC:2550), quindi l'aria chiara li accende come deve, qualunque sia la strada.
La strada A evita ogni riga di questa tabella: l'aria sta dentro lo shader di ogni superficie, alla sua distanza, per campione. Rischio che resta: gli shader con `fog_disabled` o `FOG` scritto a mano non la ricevono,
e i materiali additivi vanno guardati uno per uno.

## 6. Cosa non è provato

- I tempi su una scheda vera, e il comportamento su schede NVIDIA, AMD e Intel e con D3D12 (senza atomiche su immagine le tre mappe intere diventano buffer, FOG:490-499: il rimedio dei bordi andrebbe cambiato).
- Disegno su thread separato, cambio di misura della finestra a gioco avviato, più viste con la nebbia accesa, visione stereo.
- La copia dell'atlante a `POST_OPAQUE` e la convivenza con `SplitShading`, `SkyShade` e `ContactShadows`.
