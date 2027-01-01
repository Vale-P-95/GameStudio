# Primi piani di Wren: dagli stampi al pacchetto per Godot

Questi script portano il modello approvato di Wren (`tools/blender/wren/corpo`, PR 890) al livello dei primi piani e ne esportano il pacchetto in
`assets/art/3d/characters/wren/definitivo/`. Ogni script dice in testa come si usa. I `.blend` di partenza non sono nel repository, che è pubblico: stanno nella cartella condivisa del progetto.

| Passo | Script |
| --- | --- |
| Texture di volto, sopracciglia, occhi e mani | `00_posizioni`, `50_sopracciglia`, `50b_textures`, `51_volto_texture`, `52_occhio_texture`, `61_mani_texture`, `63_iride_fibre` |
| Collo cucito alla testa | `72_collo` |
| Vita delle braghe e orlo del farsetto | `73_vita_braghe` |
| Risvolto dello stivale e ginocchio | `74_risvolto_stivale`, poi `75_ginocchio_tondo` |
| Avambraccio che continua dentro la manica | `76_avambraccio` |
| Orlo e cintura del farsetto | `77_orlo_liscio` |
| Risvolto e bracciale aderenti al braccio | `78_polsino_aderente` |
| Ascella alta della giacca | `80_ascella` |
| Braccio anatomico sotto la manica | `braccio_guida`, poi `81_braccio_manica` |
| Pelle e ciocche dietro l'orecchio | `79_dietro_orecchio` |
| Forma di palpebre, ciglia, orecchio, capelli, occhielli | `59_palpebre_ciglia` (usa `orlo`), `60_riposo_e_orecchio`, `55_capelli_fini`, `57_occhielli` |
| Luce del cielo cotta nel modello | `53_luce_vertici`, `62_luce_occhio`, `69_luce_abiti_margini` |
| Dettaglio dei vestiti | `56_abiti_dettaglio`, `64_farsetto_uv` |
| Prova di un pezzo solo in Godot | `54_esporta_pezzo`, `58_esporta_abiti` |

Montaggio finale, in quest'ordine: `30_farsetto_coperto`, `65_monta_definitivo prepara`, `64_farsetto_uv`, `66_polsini`, `67_radici`, `65_monta_definitivo abiti`, `24_lod`, `71_ombra`, `65_monta_definitivo esporta`, `72_collo` (sul GLB e sulle texture già pronti), `73_vita_braghe`, `74_risvolto_stivale`, `75_ginocchio_tondo`, `76_avambraccio`, `77_orlo_liscio`, `78_polsino_aderente` (sul GLB), `79_dietro_orecchio` (GLB e texture), `80_ascella` (sul GLB), di nuovo `80_ascella` con 0.024 e `81_braccio_manica` (vuole anche il GLB di prima di `78`).
`30_farsetto_coperto` e `24_lod` sono copie ritoccate di quelli della PR 890.
