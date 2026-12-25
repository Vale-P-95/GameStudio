# Fonti: luce attraverso foglie, pelo, piume e stoffa

Ricerca del 25/12/2026.

**Come leggere lo stato**
- **Letta (estratto)**: pagina o PDF aperto con WebFetch, che restituisce un riassunto con citazioni e non il testo integrale. Dove le formule erano rovinate dall'estrazione è scritto.
- **Letta (testo)**: testo scaricato e consultato direttamente.
- **Parziale**: aperta, ma la parte utile mancava.
- **Solo trovata**: comparsa nei risultati di ricerca (titolo e indirizzo), contenuto non letto. Da aprire prima di citarla.

Prima di scrivere uno shader va ricontrollata ogni formula sul PDF originale. Titoli, autori e anni sono in parte completati da conoscenza generale: verificarli prima di citarli, in particolare alle voci 5, 13, 14, 15, 16, 28 e 33.

## Foglie e chiome

| # | Titolo | Autori, anno | Indirizzo | A cosa serve | Stato |
|---|---|---|---|---|---|
| 1 | Physically Based Real-Time Translucency for Leaves | Habel, Kusternig, Wimmer, 2007 | https://www.cg.tuwien.ac.at/research/publications/2007/Habel_2007_RTT/Habel_2007_RTT-Preprint.pdf | Trasmissione direzionale in base Half-Life 2, parametri ottici a 510 nm, circa 15 istruzioni | Letta (estratto) |
| 2 | Real-Time Rendering of Plant Leaves | L. Wang, W. Wang, Dorsey, Yang, Guo, Shum, 2005 | https://graphics.cs.yale.edu/sites/default/files/leaf2005.pdf | BRDF e BTDF con mappe di spessore e albedo | Letta (estratto) |
| 3 | PROSPECT: A Model of Leaf Optical Properties Spectra | Jacquemoud, Baret, 1990 | https://www.ipgp.fr/~jacquemoud/publications/jacquemoud1990.pdf | Modello a N lastre, da pigmenti a riflettanza e trasmittanza | Letta (estratto, formule rovinate) |
| 4 | prosail (pacchetto Python 2.0.5) | J. Gómez-Dans e collaboratori | https://pypi.org/project/prosail/ | Implementazione di PROSPECT-D, eseguita per ricavare i valori RGB del rapporto | Eseguita |
| 5 | Leaf Optical Properties: A State of the Art | Jacquemoud, Ustin, 2001 | https://sites.bu.edu/cliveg/files/2023/10/leaf-optics-jacquemoud-ustin.pdf | Panorama dei modelli: lastre, Kubelka-Munk, quattro flussi | Letta (estratto, formule assenti) |
| 6 | Spectral Properties of Plants | Gates e altri, 1965 | https://forestwatch.sr.unh.edu/pdfs/Gatesetal_1965.pdf | Spettri misurati di foglie giovani, mature e autunnali, solo in grafici | Letta (estratto) |
| 7 | Rendering Trees with Indirect Lighting in Real Time | Boulanger, Pattanaik, Bouatouch, 2008 | https://diglib.eg.org/items/ef12e763-1664-444f-b9ae-b51bfcd58cee/full | Distribuzione statistica delle foglie per la luce indiretta | Solo riassunto |
| 8 | Real-Time Realistic Rendering of Nature Scenes with Dynamic Lighting (tesi) | Boulanger, 2008 | https://core.ac.uk/download/236256462.pdf | Il capitolo 5 contiene le formule della voce 7 | Parziale: capitolo 5 non raggiunto |
| 9 | GPU Gems 3, cap. 16: Vegetation Procedural Animation and Shading in Crysis | Sousa, 2007 | https://developer.nvidia.com/gpugems/GPUGems3/gpugems3_ch16.html | Controluce economico: diffusa avvolta e termine occhio-luce | Letta (estratto) |
| 10 | GPU Gems 3, cap. 4: Next-Generation SpeedTree Rendering | Kharlamov, Cantlay, Stepanenko, 2007 | https://developer.nvidia.com/gpugems/GPUGems3/gpugems3_ch04.html | Colore trasmesso giallo-verde e ombra spostata per foglia | Letta (estratto) |
| 11 | Real-Time Rendering of Vegetation and Trees in Urban Environments | Kusternig, 2008 (CESCG) | https://www.old.cescg.org/CESCG-2008/papers/VUT-Kusternig-Alexander.pdf | Occlusione per vertice che tiene conto della traslucenza | Letta (estratto) |
| 12 | Fast Subsurface Scattering in Unity, dalla tecnica di Barré-Brisebois e Bouchard (GDC 2011) | Zucconi, 2017 | https://www.alanzucconi.com/2017/08/30/fast-subsurface-scattering-1/ | Formula del controluce con distorsione e potenza | Letta (estratto) |
| 13 | Between Tech and Art: The Vegetation of Horizon Zero Dawn | Sanders, 2018 (GDC) | https://www.gdcvault.com/play/1025530 | Vegetazione in produzione | Solo trovata |
| 14 | On Radiation Penetration in Canopies (documento Wageningen) | Chen | https://edepot.wur.nl/217665 | Strati di foglie trattati alla Kubelka-Munk; cita Goudriaan 1977. Titolo da verificare | Letta (estratto) |
| 15 | Solar Radiation Transfer Through Vegetation, lezione 9 | Baldocchi, 2014 | https://www.cnr.berkeley.edu/biometlab/espm129/notes/Lecture_9_Solar_Radiation_Transfer_Through_Vegetation_part_2_Notes_2014.pdf | Beer-Lambert nelle chiome, funzione G, addensamento | Solo trovata |
| 16 | Calculation of canopy bidirectional reflectance using the Monte Carlo method | Ross, Marshak, 1988 | https://webarchive.library.unt.edu/eot2008/20090511192739/http:/climate.gsfc.nasa.gov/publications/fulltext/RossMarshak_RSE88.pdf | Effetto hot spot nelle chiome | Solo trovata |

## Profondità ottica direzionale

| # | Titolo | Autori, anno | Indirizzo | A cosa serve | Stato |
|---|---|---|---|---|---|
| 17 | Real-Time Soft Shadows in Dynamic Scenes Using Spherical Harmonic Exponentiation | Ren e altri, 2006 | https://microsoft.com/en-us/research/wp-content/uploads/2006/08/shexp.pdf | Somma in spazio logaritmico ed esponenziale in armoniche sferiche | Letta (estratto) |
| 18 | Brevetto US 8,723,865: System and Method for Rendering a Volumetric Shadow (stesso metodo di Fourier Opacity Mapping, Jansen e Bavoil 2010) | NVIDIA, 2014 | https://patentimages.storage.googleapis.com/77/99/aa/c45ef43e311087/US8723865.pdf | Formule complete dei coefficienti di Fourier. È un brevetto: valutarne lo stato prima di usarlo | Letta (testo) |
| 19 | Convolution Shadow Maps | Annen, Mertens, Bekaert, Seidel, Kautz, 2007 | https://jankautz.com/publications/csmEGSR07.pdf | Ombre filtrabili con serie di Fourier e smorzamento delle oscillazioni | Letta (estratto) |
| 20 | Real-Time Samurai Cinema (Ghost of Tsushima) | Patry, 2021 | https://www.advances.realtimerendering.com/s2021/jpatry_advances2021/index.html | Visibilità del cielo in armoniche di grado 2, costi su PS4. Non parla di foglie | Letta (estratto) |

## Pelo, capelli e piume

| # | Titolo | Autori, anno | Indirizzo | A cosa serve | Stato |
|---|---|---|---|---|---|
| 21 | Dual Scattering Approximation (nota di implementazione) | Sadeghi, Tamstorf, 2010 (Disney) | https://media.disneyanimation.com/uploads/production/publication_asset/24/asset/2_DualScatteringImplementation.pdf | Tutte le formule di Zinke 2008 in forma di shader | Letta (estratto, alcuni esponenti da verificare) |
| 22 | Physically Based Hair Shading in Unreal | Karis, 2016 | https://blog.selfshadow.com/publications/s2016-shading-course/karis/s2016_pbs_epic_hair.pdf | Motivazioni delle approssimazioni R, TT, TRT | Letta (estratto, formule nelle immagini) |
| 23 | Analisi del sistema capelli di UE (in cinese) | Heskey0, 2022 | https://www.cnblogs.com/Heskey0/p/16539845.html | Costanti numeriche dei lobi TT e TRT. Fonte secondaria | Letta (estratto) |
| 24 | An Efficient and Practical Near and Far Field Fur Reflectance Model | Yan, Jensen, Ramamoorthi, 2017 | https://cseweb.ucsd.edu/%7Eravir/lingqi_fur2.pdf | Midollo, cinque lobi, tabella misurata di nove animali | Letta (estratto) |
| 25 | A BSSRDF Model for Efficient Rendering of Fur with Global Illumination | Yan e altri, 2017 | https://sites.cs.ucsb.edu/~lingqi/publications/paper_furbssrdf.pdf | Pelo trattato come volume diffondente | Letta (estratto) |
| 26 | A Practical and Controllable Hair and Fur Model for Production Path Tracing | Chiang e altri, 2015-2016 | https://media.disneyanimation.com/uploads/production/publication_asset/147/asset/siggraph2015Fur.pdf | Da colore ad assorbimento | Letta (estratto) |
| 27 | Real-Time Level-of-Detail Strand-Based Hair Rendering | Huang e altri, 2024 | https://arxiv.org/pdf/2405.10565 | Lobi aggregati per ciocca, mascheramento | Letta (estratto) |
| 28 | Real-time fur with precomputed radiance transfer | UMBC (J. Kloetzli) | https://userpages.cs.umbc.edu/jk3/papers/fur_SH.pdf | Pelo a gusci con armoniche sferiche; mostra perché farlo per pixel costa | Letta (estratto) |
| 29 | A Surface-based Appearance Model for Pennaceous Feathers | Padrón-Griffe e altri, 2024 | https://zaguan.unizar.es/record/145695/files/texto_completo.pdf | Piuma come superficie: barba, barbule e trasparenza | Letta (estratto) |

## Stoffa e Kubelka-Munk

| # | Titolo | Autori, anno | Indirizzo | A cosa serve | Stato |
|---|---|---|---|---|---|
| 30 | A Practical Microcylinder Appearance Model for Cloth Rendering | Sadeghi e altri, 2013 | https://datarepo.eng.ucsd.edu/visiondata/obisker/public_html/cloth/microcylinder-sg13.pdf | Fili come cilindri, frazione di vuoti, tabella dei tessuti | Letta (estratto) |
| 31 | Specular Reflection from Woven Cloth | Irawan, Marschner, 2012 | https://www.cs.cornell.edu/~srm/publications/TOG12-cloth.html | Riflessi della trama; non tratta la trasmissione | Solo riassunto |
| 32 | Production Friendly Microfacet Sheen BRDF | Estevez, Kulla, 2017 | https://blog.selfshadow.com/publications/s2017-shading-course/imageworks/s2017_pbs_imageworks_sheen.pdf | Lucentezza "Charlie" con costanti | Letta (estratto) |
| 33 | Woven Fabric Capture with a Reflection-Transmission Photo Pair | Tang e altri, 2024 | https://arxiv.org/html/2406.19398v3 | Modello con trasmissione diffusa e passaggio nei vuoti | Letta (estratto) |
| 34 | Rendering the Pigmented Layers (da Curtis e altri, 1997) | pagina di corso WPI | https://davis.wpi.edu/~matt/courses/watercolor/rendering.html | Formule di Kubelka-Munk per spessore e composizione di strati | Letta (estratto) |

## Mancanze

- Nessuna tabella di valori RGB misurati è stata trovata: i numeri del rapporto sono **simulati** con PROSPECT-D.
- Il testo originale di Zinke 2008, Marschner 2003 e d'Eon 2011 non è stato letto (limite di richieste web esaurito).
- Non è stata trovata documentazione sulle foglie di Assassin's Creed né sulla formula Two Sided Foliage di Unreal.
