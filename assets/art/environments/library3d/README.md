# Libreria di materiali 3D

Materiali ripetibili con rilievo vero, fatti con Material Maker da ricette in Python. **Prima di creare
una superficie nuova, cercala qui.** Nessuna terra li carica da sola: finché un livello non li usa, non
occupano memoria.

| File | Contenuto |
| --- | --- |
| `<nome>_albedo_height.webp` | colore, con le fessure già scurite; altezza lineare in alfa (1 = punto più sporgente) |
| `<nome>_normal_rough.webp` | normali OpenGL (+Y); rugosità in alfa |
| `<nome>_shade_low.webp`, `_shade_high.webp` | orizzonti del rilievo in 8 direzioni (512 px): con questi il rilievo getta la propria ombra |
| `<nome>.json` | `tile_m` metri per tassello, `depth_m` metri di rilievo fra altezza 0 e 1, terre, nota |
| `pieces/*.glb` | pezzi modulari con geometria vera, senza UV né texture: il materiale si applica in Godot |

## Uso

```gdscript
wall.material_override = Library3D.material("hollow_fieldstone")
rock.material_override = Library3D.material("rock_mountain", {"cover": "moss_thick", "cover_amount": 0.5})
```

Le opzioni sono i parametri di `assets/art/shaders/library3d.gdshader`: `object_space` per oggetti che si
muovono o sono ruotati, `tint`, `wet`, `cover` (muschio, neve, foglie che si posano su ciò che guarda in
alto e nelle fessure). Lo shader proietta su tre assi (niente UV), scava il rilievo fino a 14-24 m, gli fa gettare
l'ombra propria (`shade_strength`, 0 per spegnerla), moltiplica
il colore dei vertici e da lontano rompe la ripetizione. Come strato di **Terrain3D** si usano gli stessi due
file: tutti gli strati di una terra devono avere la stessa misura, quindi quelli da 2048. In `ground.json` si scrive **metà** di `tile_m`: Terrain3D dimezza la scala.

## Memoria sulla scheda video

Importazione in BC7 con mipmap, un byte per pixel, due texture per materiale più gli orizzonti (0,7 MB):

| Lato | Per materiale | Chi |
| --- | --- | --- |
| 2048 px | 11,3 MB | terreni, rocce, tasselli sopra i 2 m |
| 1024 px | 3,3 MB | tasselli fino a 2 m (almeno 512 px per metro) |

La scheda di Valerio ha 6 GB: un materiale nuovo **sostituisce** quello vecchio, non si aggiunge.

| Terra | Entra | Al posto di |
| --- | --- | --- |
| Piana Cava | `hollow_gold_grass`, `hollow_red_earth` | `straw_grass`, `cracked_earth` |
| Piana Cava | `hollow_sandstone`, `hollow_plaster`, `hollow_fieldstone` | `cliff_sandstone`, `cracked_lime_plaster`, `drystone_wall` |
| Stillmere | `stillmere_marsh_turf`, `stillmere_dark_pebbles`, `stillmere_cracked_mud` | `meadow_tufts`, `pebble_shore` e `river_cobbles`, `marsh_mud` |
| Cedar Deep | `cedar_needles`, `cedar_path`, `cedar_cleft_rock` | `needle_litter`, `dirt_path`, `boulder_mossy` |
| Eight Vales | `vales_meadow`, `vales_gravel`, `vales_terrace_wall` | `meadow_tufts`, `gravel_scree`, `drystone_wall` |
| Narrows | `narrows_tide_pebbles` | `pebble_shore` |
| Floe | `floe_combed_snow` | `wind_snow` |

I materiali comuni restano di riserva, per i luoghi che non ne hanno uno proprio.

## Rifare o aggiungere un materiale

Ricette in `tools/art/material_maker/lib3d/family_*.py`, una famiglia per file. Servono Godot 4.7, i sorgenti
di Material Maker importati una volta e, senza scheda video, `xvfb-run` con lavapipe.

```bash
export GODOT=<godot> MM_PROJECT=<material-maker>
python3 tools/art/material_maker/lib3d/build.py /tmp/lib3d <nomi> --sheet /tmp/lib3d/tavola.jpg
tools/godot/material_lab/lab.sh /tmp/foto <nomi>     # vicino e lontano, in un progetto a parte
```

`build.py` ripete l'esportazione se Material Maker scrive normali piatte (succede a macchina carica) e segnala
`CHECK` se altezza e normali non concordano: l'esportazione per Godot scrive la profondità, non l'altezza.
`--size 4096 --master <cartella>` fa anche la copia grande, da tenere fuori dal repository.
`horizon.py` rifà i soli orizzonti, `readme_list.py` l'elenco qui sotto.
I pezzi si rifanno con `tools/blender/library3d_pieces.py` e si fotografano con `pieces_show.tscn`, che contiene
anche gli abbinamenti consigliati fra pezzi e materiali.

## Elenco

### Piana Cava (10 materiali, 113 MB se caricati tutti)

| Nome | Tassello | Rilievo | Lato | Che cos'è |
| --- | --- | --- | --- | --- |
| `hollow_cutbank` | 4 m | 16 cm | 2048 | Scarpata tagliata a bande crema e ruggine, con ciottoli: argini, pareti dei pozzi naturali, trincee. |
| `hollow_fieldstone` | 2.4 m | 10 cm | 2048 | Blocchi color miele in corsi irregolari con giunti stretti: muretti, pozzi, basamenti e scale. |
| `hollow_gold_grass` | 3 m | 5 cm | 2048 | Erba dorata pettinata dal vento in ciocche curve, con ciuffi di salvia grigio-azzurra: prateria aperta. |
| `hollow_pale_path` | 3 m | 4 cm | 2048 | Sabbia chiara battuta con paglia caduta e pochi ciottoli: sentieri e spiazzi dei villaggi. |
| `hollow_plaster` | 2.8 m | 6 cm | 2048 | Calce crema caduta a scaglie sopra terra cruda e paglia: muri di case e fornaci. |
| `hollow_red_earth` | 3 m | 7 cm | 2048 | Terra rosso-ocra spaccata in zolle di misure diverse, con punti sbriciolati: conche secche e calanchi. |
| `hollow_rutted` | 4 m | 20 cm | 2048 | Terra ocra solcata dalle ruote, con zolle, sassi e paglia: piste e carrarecce (solchi lungo v). |
| `hollow_sandstone` | 4 m | 30 cm | 2048 | Arenaria color miele a cenge ondulate, con strati sottili e sottosquadri ruggine: rupi, archi e massi. |
| `hollow_slabs` | 2.4 m | 18 cm | 2048 | Lastre piatte impilate viste di taglio: cataste, gradoni e bordi di pietra. |
| `hollow_stone_chips` | 3 m | 7 cm | 2048 | Schegge di pietra rossa e crema su sabbia, con ombre azzurrate: piedi delle rupi e greti asciutti. |

### Stillmere (6 materiali, 68 MB se caricati tutti)

| Nome | Tassello | Rilievo | Lato | Che cos'è |
| --- | --- | --- | --- | --- |
| `stillmere_cracked_mud` | 3.6 m | 12 cm | 2048 | Fango spaccato a grandi placche, con crepe viola e piccole pozze |
| `stillmere_dark_pebbles` | 2.4 m | 12 cm | 2048 | Ciottoli di fiume scuri, ardesia e ruggine, incastrati fitti |
| `stillmere_duckweed` | 2.4 m | 4 cm | 2048 | Lenticchia d'acqua a chiazze sull'acqua nera e ferma |
| `stillmere_grey_erratic` | 3 m | 20 cm | 2048 | Masso erratico grigio azzurro a piani larghi, con muschio ed erba |
| `stillmere_marsh_turf` | 3.2 m | 14 cm | 2048 | Erba di palude piegata a ciuffi, trifoglio e chiazze di torba nuda |
| `stillmere_peat_bank` | 2.4 m | 18 cm | 2048 | Taglio verticale della torba: strati bruni, ocra e una vena nera |

### Cedar Deep (7 materiali, 71 MB se caricati tutti)

| Nome | Tassello | Rilievo | Lato | Che cos'è |
| --- | --- | --- | --- | --- |
| `cedar_cleft_rock` | 4 m | 30 cm | 2048 | Granito a grandi facce spaccate, caldo e viola, con muschio sulle sporgenze |
| `cedar_creek` | 4 m | 14 cm | 2048 | Torrente basso: ciottoli viola sotto l'acqua blu, sassi asciutti, schiuma (scorre lungo U) |
| `cedar_moss` | 2.8 m | 12 cm | 2048 | Muschio folto con felci, sassi grigio-viola e qualche ago rosso |
| `cedar_needles` | 2.4 m | 7 cm | 2048 | Tappeto di aghi color ruggine con pigne: il suolo principale del bosco |
| `cedar_path` | 3.2 m | 6 cm | 2048 | Sentiero di terra bruna battuta, con ciottoli e aghi sparsi |
| `cedar_root_bank` | 3.2 m | 20 cm | 2048 | Scarpata di argilla rossa trattenuta dalle radici dei cedri (radici lungo V) |
| `cedar_shingles` | 1.6 m | 8 cm | 1024 | Scandole di cedro sovrapposte con punte sollevate, alcune argentate e muschiose |

### Eight Vales (6 materiali, 68 MB se caricati tutti)

| Nome | Tassello | Rilievo | Lato | Che cos'è |
| --- | --- | --- | --- | --- |
| `vales_cliff` | 4 m | 30 cm | 2048 | Parete di ardesia a lastre inclinate, con ombre viola e macchie ocra |
| `vales_gravel` | 3 m | 16 cm | 2048 | Ghiaia di torrente grigio-azzurra su sabbia ocra, con germogli |
| `vales_meadow` | 3 m | 10 cm | 2048 | Prato alto delle terrazze: ciuffi arcuati, trifoglio, fiori gialli e bianchi, chiazze viola |
| `vales_paddy` | 3 m | 12 cm | 2048 | Risaia allagata: acqua turchese, lingue di limo, piantine di riso in file irregolari |
| `vales_slab` | 4 m | 12 cm | 2048 | Lastrone di roccia grigio-azzurra a grandi placche, muschio nelle fessure |
| `vales_terrace_wall` | 2.4 m | 14 cm | 2048 | Muro di terrazza a secco in blocchi squadrati grigio-azzurri |

### Narrows (6 materiali, 68 MB se caricati tutti)

| Nome | Tassello | Rilievo | Lato | Che cos'è |
| --- | --- | --- | --- | --- |
| `narrows_clifftop_turf` | 3.6 m | 16 cm | 2048 | Prato di scogliera pettinato dal vento, con lastre viola e piante a foglia larga |
| `narrows_gorge_cliff` | 4 m | 28 cm | 2048 | Parete della gola: pilastri bruni a blocchi scheggiati, indaco nelle fenditure |
| `narrows_kelp_shelf` | 3.2 m | 12 cm | 2048 | Scoglio di bassa marea indaco con alghe, pozze turchesi e balani bianchi |
| `narrows_salt_crust` | 3.6 m | 9 cm | 2048 | Crosta di sale a placche color crema che affonda nella salamoia verde acqua |
| `narrows_slipway_slabs` | 3 m | 9 cm | 2048 | Lastre d'ardesia dello scalo, con sabbia ocra ed erba nelle fughe |
| `narrows_tide_pebbles` | 2.4 m | 13 cm | 2048 | Battigia: sabbia ocra con ciottoli blu e verde mare, conchiglie e stelle marine |
| `shore_silt` | 5 m | 6 cm | 2048 | Sabbia umida di marea: increspature, cumuletti di arenicola, conchiglie rotte, solchi e veli d'acqua |
| `shore_cliff` | 9 m | 60 cm | 2048 | Falesia ocra bruna a blocchi alti spezzati e cenge, viola nelle fenditure, muschio su poche cenge |
| `trod_snow` | 6 m | 13 cm | 2048 | Neve battuta: impronte sovrapposte, solchi di slitta, grumi e conche azzurre |
| `earth_mud` | 5 m | 15 cm | 2048 | Fango scuro battuto dai carri: solchi, orme di zoccoli e stivali, fondi umidi, ciottoli e aghi |
| `earth_red` | 4.5 m | 13 cm | 2048 | Terra rossa di bosco: zolle, radichette mezze fuori, sassi, squame di pigna |
| `peat_mud` | 5 m | 12 cm | 2048 | Fango bruno di palude: gobbe morbide di torba, canne spezzate, conche bagnate, piccole orme |
| `vale_mud` | 6 m | 14 cm | 2048 | Fango di risaia: ceppi di riso, tracce di solchi, acqua ferma nelle righe |
| `city_setts` | 4 m | 6 cm | 2048 | Selciato del viale: cubetti d'ardesia posati a mano in corsi ondulati, fughe profonde con ghiaino |
| `city_flags` | 5 m | 5.5 cm | 2048 | Mosaico a losanghe blu, ardesia e rosso spento: lastre smussate, crepate e assestate |
| `city_turf` | 5 m | 7 cm | 2048 | Prato basso delle terrazze: ciuffi, trifoglio, tratti calpestati e qualche foglia caduta |

### Floe (6 materiali, 68 MB se caricati tutti)

| Nome | Tassello | Rilievo | Lato | Che cos'è |
| --- | --- | --- | --- | --- |
| `floe_basalt_columns` | 3 m | 32 cm | 2048 | Colonne di basalto viste di fianco: prismi spezzati, giunti profondi e neve sui gradini |
| `floe_black_ice` | 3 m | 3 cm | 2048 | Ghiaccio nero trasparente con file di bolle intrappolate, crepe bianche e veli |
| `floe_combed_snow` | 4 m | 16 cm | 2048 | Neve pettinata dal vento: creste sinuose color crema, fianchi azzurri e conche viola |
| `floe_gravel_kelp` | 3 m | 14 cm | 2048 | Spiaggia ghiacciata di ghiaia e ciottoli, con pellicola di ghiaccio e fuco brinato |
| `floe_lichen_rock` | 3 m | 24 cm | 2048 | Roccia grigio-azzurra fratturata con croste di licheni, macchie di ruggine e neve |
| `floe_pack_ice` | 4 m | 30 cm | 2048 | Banchisa spezzata: lastroni innevati, schegge affondate e fenditure di ghiaccio blu |

### Scrivenhold (5 materiali, 49 MB se caricati tutti)

| Nome | Tassello | Rilievo | Lato | Che cos'è |
| --- | --- | --- | --- | --- |
| `scriven_chevron_band` | 2 m | 9 cm | 1024 | Fascia scolpita a rombi e galloni con intarsio blu e ottone: vasche, basamenti, parapetti. |
| `scriven_mosaic` | 4 m | 6 cm | 2048 | Piazza a lastre blu, rosse e grigie con riquadri di cubetti: piazze e cortili. |
| `scriven_quay_wall` | 2.4 m | 12 cm | 2048 | Muro di banchina: cimasa, conci, cordolo, alghe e piede bagnato; l'alto del tassello è il bordo del molo. |
| `scriven_ruin` | 4 m | 10 cm | 2048 | Lastricato in rovina: lastroni spaccati, terra sabbiosa, erbacce, ciottoli e cocci di mattone. |
| `scriven_street` | 3.6 m | 5 cm | 2048 | Selciato a colonne sfalsate con liste d'ottone incassate: strade principali della città. |

### Comuni (43 materiali, 343 MB se caricati tutti)

| Nome | Tassello | Rilievo | Lato | Che cos'è |
| --- | --- | --- | --- | --- |
| `boulder_mossy` | 2.4 m | 22 cm | 2048 | Massi tondeggianti con muschio nelle fughe |
| `bronze_riveted` | 1.6 m | 5 cm | 1024 | Lastre di bronzo martellato e rivettato con verderame |
| `canvas_patched` | 2.4 m | 5 cm | 2048 | Tela grezza con cuciture e toppe, per tende, vele e teloni |
| `carved_frieze` | 1.2 m | 6 cm | 1024 | Fascia scolpita con tralcio a girali, toro e dentelli: una ripetizione in altezza copre 1,2 m di muro. |
| `carved_painted_panel` | 1.6 m | 4 cm | 1024 | Pannelli di legno intagliati e dipinti, con la vernice consumata sui rilievi |
| `city_ashlar` | 2.4 m | 5 cm | 2048 | Conci squadrati di pietra chiara con giunti sottili e spigoli scheggiati: mura, torri e palazzi di città. |
| `cliff_sandstone` | 4 m | 22 cm | 2048 | Parete di arenaria a strati orizzontali, con cenge e giunti verticali |
| `conifer_bark` | 1.2 m | 7 cm | 1024 | Corteccia di conifera a solchi profondi, per tronchi giganti e radici |
| `cracked_earth` | 3 m | 7 cm | 2048 | Terra arsa e crepata a placche, con sassolini |
| `cracked_lime_plaster` | 2.8 m | 6 cm | 2048 | Intonaco a calce crepato, caduto a chiazze su pietre e listelli di legno: pareti di case, anche interne. |
| `dirt_path` | 3.2 m | 10 cm | 2048 | Sentiero di terra battuta con pietre affondate e due solchi lungo l'asse V |
| `drystone_wall` | 2.4 m | 11 cm | 2048 | Muro a secco di pietre piatte e irregolari, con licheni e muschio nelle fessure: confini, terrazze, basamenti. |
| `forest_humus` | 3.5 m | 13 cm | 2048 | Terriccio scuro con radici affioranti e foglie morte: bosco fitto |
| `glazed_tiles_dark` | 1.6 m | 11 cm | 1024 | Tegole curve invetriate grigio ardesia, per padiglioni e portali |
| `granite_setts` | 3 m | 5 cm | 2048 | Selciato di granito a ventaglio, con muschio nelle fughe |
| `gravel_scree` | 3.2 m | 16 cm | 2048 | Ghiaione di pietre spigolose con licheni, per pendii e frane |
| `ice_glacier` | 4 m | 22 cm | 2048 | Ghiaccio di ghiacciaio con crepacci, venature e brina |
| `iron_riveted` | 1.6 m | 5 cm | 1024 | Lamiere di ferro martellate e rivettate con ruggine |
| `leaves_autumn` | 1.2 m | 5 cm | 1024 | Tappeto di foglie cadute d'autunno, usabile come copertura |
| `log_ends` | 1.6 m | 10 cm | 1024 | Catasta di legna vista di testa: anelli, spacchi radiali e corteccia |
| `log_wall` | 2.1 m | 13 cm | 2048 | Parete di tronchi tondi sovrapposti, con resti di corteccia, muschio e argilla nelle fughe |
| `marsh_mud` | 3.5 m | 10 cm | 2048 | Fango di palude con pozze d'acqua e ceppi di canne: rive e acquitrini |
| `meadow_tufts` | 3.2 m | 12 cm | 2048 | Prato a ciuffi d'erba con chiazze di trifoglio e fiorellini |
| `mortared_fieldstone` | 2 m | 8 cm | 1024 | Pietre di campo tondeggianti annegate in malta sabbiosa: case rustiche, camini, muretti. |
| `moss_thick` | 1 m | 5 cm | 1024 | Muschio folto a cuscini, usabile come copertura |
| `mossy_flagstones` | 2.8 m | 6 cm | 2048 | Grandi lastre consumate con muschio a cuscinetti nei giunti: piazze, cortili, santuari, pavimenti. |
| `needle_litter` | 3 m | 9 cm | 2048 | Lettiera di aghi color ruggine con rametti, pigne e muschio: sotto i cedri |
| `old_brick` | 1.6 m | 4 cm | 1024 | Mattoni vecchi scheggiati, con qualche vuoto, efflorescenze e fuliggine: case, forni, magazzini. |
| `pebble_shore` | 3 m | 12 cm | 2048 | Riva di ciottoli bagnati con conchiglie e alghe: costa e moli |
| `pier_decking` | 2 m | 4 cm | 1024 | Tavolato bagnato per pontili, passerelle e palafitte, con pozze lucide e alghe nelle fughe |
| `ploughed_furrows` | 3.2 m | 18 cm | 2048 | Solchi arati con zolle e stoppie, per i campi |
| `ripple_sand` | 3 m | 6 cm | 2048 | Sabbia umida increspata dalla marea, con ghiaino e conchiglie |
| `river_cobbles` | 2 m | 6 cm | 2048 | Ciottoli di fiume nella terra |
| `rock_mountain` | 3 m | 20 cm | 2048 | Roccia grigia di montagna fratturata a spigoli, con licheni |
| `rock_sea_barnacles` | 2.4 m | 14 cm | 2048 | Scoglio scuro e bagnato con colonie di balani e alghe |
| `slate_scales` | 1.6 m | 7 cm | 1024 | Lastre di ardesia irregolari grigio-azzurre, con venature ruggine e muschio, per tetti di città |
| `straw_grass` | 3 m | 12 cm | 2048 | Erba secca color paglia a ciuffi, con chiazze di terra nuda |
| `terracotta_tiles` | 1.6 m | 11 cm | 1024 | Coppi di terracotta con muschio nei canali |
| `thatch_layered` | 2 m | 16 cm | 1024 | Paglia spessa a strati, per tetti di capanne e fienili |
| `timber_beams` | 1.8 m | 7 cm | 1024 | Travi squadrate a colpi d'ascia, con crepe, nodi e pioli, chiuse da argilla |
| `weathered_planks` | 2 m | 4 cm | 1024 | Assi larghe e stagionate con fessure, nodi e teste di chiodo, per pareti, porte e staccionate |
| `wicker_weave` | 1.2 m | 7 cm | 1024 | Vimini intrecciato su paletti, per recinti, graticci e ceste |
| `wind_snow` | 4 m | 16 cm | 2048 | Neve compatta dal vento, con dune, creste e ghiaccio vivo |
