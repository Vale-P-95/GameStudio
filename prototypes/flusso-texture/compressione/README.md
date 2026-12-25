<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# Compressione: il formato più leggero a parità di resa

> PROTOTIPO, non va nel gioco. Stato: concluso nel cloud; da provare sul PC.

**Domanda.** Un collega porta tutto a BC7 (`docs/tech/memoria-texture.md`). Si può scendere ancora senza perdere dettaglio, scegliendo mappa per mappa?

**Risposta.** Sì, ma solo del **13%** sul campione: due mappe di ruvidità senza AO, due colori e una normale. Quasi tutto il resto contiene dettaglio che non si può togliere senza superare i limiti.

**Correzione.** La prima versione diceva 23% (393 MB). Una regola saltava il limite sull'AO quando la perdita «sembrava rumore»: tre mappe passavano con errore 0,073-0,085 contro un limite di 0,02. La prova del rumore non regge: fori veri larghi un texel ottengono 0,96 su 1, il rumore 1,00 (`test_choose.py`). Ora il limite vale per tutte.

| 28 mappe vere, con i mip | Memoria |
|---|---|
| Non compresse | 2053 MB |
| Tutto BC7 | 513 MB |
| **Nostra scelta, nessuno shader cambia** | **447 MB (-13%)** |
| Come sopra, ma BC1 su tutti i colori (grana visibile, sconsigliato) | 348 MB |

| Ruolo | Tutto BC7 | Scelta | Che cosa cambia |
|---|---|---|---|
| Colore (12) | 240 | 219 | BC1 solo su cedro e pino; gli altri BC7 |
| Luce propria (2) | 6,7 | 6,7 | BC7 |
| Normali (8) | 155 | 151 | BC5 al posto di BC7: stesso peso, errore minore in 7 su 8; massi a metà lato |
| AO/ruvidità/metallo (6) | 112 | 71 | viso e testa di Wren a un quarto del lato in BC1; le altre quattro BC7 intere |

## Inventario (114 immagini in 25 modelli e 13 file sciolti, 100 diverse)
- **Canale costante:** in 26 mappe AO/ruvidità/metallo su 29 il blu (metallo) è fisso; in 5 lo è anche il rosso (AO).
- **AO granulosa.** In 22 mappe AO su 24 ciò che si perde a metà lato non ha legame fra texel vicini (`noise_share` in `bench.py`, oltre 0,9). A occhio pare rumore di cottura, ma il numero non lo dimostra. La cura è ricuocere l'AO con più campioni: se il rumore sparisce, la metà del lato torna possibile e si recuperano fino a 53 MB sul campione (stima).
- **Mappe più grandi della loro informazione:** le ruvidità del viso e della testa di Wren (4096) stanno in 1024; le normali dei massi (2048) in 1024.
- **Spazio vuoto:** la testa dei due vestiti di Wren usa il 7-10% delle sue mappe 4096. Sono 6 mappe, 128 MB in BC7: nuove UV più compatte renderebbero più di ogni formato. Non provato.
- **Doppioni fra LOD:** 14 copie identiche byte per byte (205 MB in BC7 su 1927). Altre 6 mappe dei LOD1 (32 MB) sono in pratica il secondo livello del LOD0. Condividerle non tocca l'immagine: colore 0,8-1,0 su 255; normali 0,8-2,7 gradi di media, più ai bordi delle isole.

## Errori misurati (codificatori di Godot, solo dove il modello legge la mappa)
Colore: dB in luce lineare (più alto è meglio) / FLIP al 99° percentile (più basso è meglio). Normali: gradi medi / 99° percentile.

| Mappa | BC7 | BC1 | BC5 | BC7 metà |
|---|---|---|---|---|
| Cedro, colore | 59,4 / 0,025 | **52,4 / 0,064** | | 50,5 / 0,079 |
| Carro, colore | **51,6 / 0,036** | 43,4 / 0,075 | | 39,5 / 0,168 |
| Viso di Wren, colore | **57,6 / 0,037** | 54,1 / 0,051 | | 56,3 / 0,045 |
| Calcare, colore | **46,3 / 0,042** | 38,0 / 0,086 | | 31,0 / 0,180 |
| Cedro, normali | 1,17 / 9,3 | 3,35 / 28 | **1,18 / 10,5** | 6,1 / 57 |
| Balestra, normali | 0,47 / 2,5 | 1,33 / 8,1 | **0,28 / 2,8** | 1,6 / 21 |
| Massi, normali | 0,17 / 1,3 | 0,55 / 2,6 | 0,04 / 1,0 | 0,35 / 3,0 (**BC5 metà: 0,27 / 2,8**) |
| Calcare, normali | 5,35 / 22 | 12,3 / 37 | **4,14 / 18** | 19 / 64 |

Ruvidità, errore quadratico medio su 1: balestra BC7 0,002, BC1 0,011, BC7 metà 0,006; viso di Wren BC1 a un quarto 0,004. BC4 (solo ruvidità) resta sotto 0,004.

**A occhio** (`confronto.jpg`: i 64x64 punti peggiori, ingranditi 4 volte):
- BC1 su cedro e pino: grana appena percepibile a 4x. Sul carro è evidente nelle sfumature: scartato.
- Colore a metà lato: sempre più molle, anche con numeri buoni (capelli di Wren). Scartato ovunque.
- BC1 sulle normali: blocchi in luce. Scartato.
- BC1 sulla balestra: la grana dell'AO sporca la ruvidità a blocchi. Scartato.
- AO a metà: resta l'ombra, sparisce la grana. Fuori dal limite, quindi scartata finché non si ricuoce.

## La regola (`choose.py`)
Prende l'opzione più leggera che rispetta i limiti e stampa per ogni mappa formato, lato, peso, errore e impostazioni di importazione. I limiti sono in testa al file, tarati guardando i ritagli: non sono uno standard. Per personaggi e armi, visti da vicino: niente BC1 sui colori, niente normali ridotte.

**Senza toccare gli shader:** tutto quanto sopra (`compress/*` e `process/size_limit`). Per BC5, Godot 4.7.2 ricostruisce da sé la terza componente delle normali. Unica eccezione trovata cercando negli shader: `storybook_water.gdshader` usa anche il blu, quindi le sue due mappe non vanno in BC5.

**Con modifiche agli shader:** nessuna conviene ora. BC4 pesa quanto BC1 e perde l'AO. Normali, AO e ruvidità in una sola BC7 risparmierebbero circa l'11-20% di quella coppia (stima, non misurata), a scapito delle normali.

## Disco e lettura (8 ritagli 2048x2048, 32 MB di blocchi BC7/BC5)

| | Peso | Errore in più |
|---|---|---|
| Blocchi grezzi | 32,0 MB | |
| WebP senza perdita, com'è oggi | 15,9 MB | nessuno |
| zstd 19 | 15,2 MB (47%) | nessuno |
| Ottimizzazione RDO 0,5 + zstd | 11,6 MB (36%) | colori -8/-13 dB, normali +0,2 gradi |
| RDO 1 + zstd | 10,5 MB (33%) | colori -11/-16 dB, normali +0,3 gradi |

- **Un core, da Godot:** zstd rende 680-1050 MB/s, cioè 4-7 ms per una BC7 2048. Il WebP ne chiede 37-98, e poi va ancora compresso o caricato intero.
- **Consiglio:** zstd senza RDO. Su BC7, RDO 0,5 porta i colori circa alla qualità di BC1.
- **Codificatore:** a parità di memoria `bc7e` supera il BC7 di Godot di 3-15 dB (viso di Wren 72,6 contro 57,6). È qualità gratis, ma serve un passo fuori da Godot.

## Licenze
Godot: betsy e cvtt MIT, etcpak BSD-3. Fuori: bc7enc_rdo MIT o pubblico dominio, `bc7e.ispc` Apache 2.0 (con avviso), LodePNG zlib, ispc BSD-3, zstd BSD-3, texture2ddecoder MIT, FLIP BSD-3. Tutte compatibili con un gioco commerciale.

## Rifare le misure (i file restano in `/tmp`)
`extract.py <repo> img`, `uv_masks.py <repo> img`, `bench.py prepare img w`, `bench.py encode w <bc7enc>`, `godot_encode.gd -- w/godot_jobs.txt` (con schermo), `bench.py measure w`, `choose.py w`, `test_choose.py w`, `compare.py w confronto.jpg`. A parte: `lod_twins.py img w`, `disk.py img w <bc7enc>`, `godot_decode.gd -- w/disk`.

## Limiti
- Campione scelto a mano, 64 riquadri per mappa: il 13% non è il risparmio del gioco intero. File sciolti giudicati per intero, senza maschera.
- Le metà sono medie 2x2; `size_limit` di Godot usa un filtro cubico, non misurato. Il disco è misurato sul ritaglio intero, non solo dove il modello legge.
- Nessuna prova nel gioco né tempi GPU. Da guardare sul PC: cedro e pino in BC1, ruvidità di Wren a 1024.
