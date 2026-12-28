# Fisica del gioco: acqua, stoffa, corde, vegetazione, oggetti, movimento

> Che cosa di questa ricerca è nel gioco, in prova o scartato: schede [fisica](../../tecniche/fisica.md), [vento](../../tecniche/vento.md) e [indice delle tecniche](../../TECNICHE.md).

Ricerca del 25/12/2026, chiesta da Valerio. **Niente installato o provato.**

## Che cosa facciamo già (letto nel codice)

- Motore **Jolt** con **interpolazione** accesa (`project.godot`).
- **Acqua:** tre onde con velocità dalla lunghezza, ruotate col vento, uguali nello shader e nel codice (`water_waves.gd`).
- **Galleggiamento:** `buoyancy.gd` (spinta di Archimede per punti), provato nei test ma **non risulta usato in nessun livello**.
- **Vento unico** per foglie, erba, acqua e panni (`wind.gdshaderinc`: ondeggio, raffiche che corrono, fremito).
- **Stoffa:** mantelli con catene `SpringBoneSimulator3D` e capsule sulle braccia (`cloth_rig.gd`); panni stesi con la sola forma e il vento.
- **Erba:** si muove col vento; **non risulta che reagisca a Wren**.

## Che cosa dicono le fonti

- **Acqua (GPU Gems, cap. 1):** onde di Gerstner, con creste appuntite senza anelli se la ripidezza totale resta sotto 1; lunghezze casuali tra metà e doppio di una
  mediana; velocità dalla lunghezza, come facciamo.
- **Vegetazione (Crysis, GPU Gems 3 cap. 16):** piega principale della pianta più dettaglio delle foglie; colori dei vertici per rigidezza del bordo, fase di ogni
  foglia, rigidezza; onde a triangolo smussate, più economiche dei seni; limite alla piega, altrimenti sembra finta.
- **Vento in Ghost of Tsushima (GDC 2021):** un vettore di base con rumore che varia nel tempo; le perturbazioni del passaggio (passi, colpi) sono ingressi
  separati dal vento; piccole "sfere di vento" per effetti locali; foglie vive solo vicino a Wren e texture lontano.
- **Corde e stoffa (Jakobsen):** ogni punto tiene posizione attuale e precedente; si impongono le distanze ripetendo poche volte (1-10; 3-4 per corpi rigidi, spesso 1 per la stoffa).
- **Erba interattiva:** il video in Godot la piega con un'animazione a ogni contatto (in 2D); in 3D conviene passare allo shader la posizione di Wren.
- **Jolt in Godot:** diverse proprietà dei giunti non sono supportate; il margine di collisione dipende dalla dimensione della forma.
- **Interpolazione:** la fisica a 60 passi e il disegno ad altra frequenza scattano senza interpolazione; dopo uno spostamento istantaneo va azzerata.

## Tre prove

| # | Prova | Dove | Guadagno atteso | Come si misura |
|---|---|---|---|---|
| 1 | **Erba che si apre al passaggio di Wren**: posizione di Wren come valore globale dello shader, piega verso l'esterno solo entro circa 1 m | un prato delle Pianure | Il mondo risponde, costo quasi nullo (una distanza per vertice) | Video prima e dopo; millisecondi nella stessa vista |
| 2 | **Oggetti che galleggiano** con `buoyancy.gd`, già scritta: casse, barche ormeggiate, tronchi | Stillmere | Acqua più credibile, pochi corpi rigidi | Seguono le onde senza tremare; millisecondi con 10 oggetti |
| 3 | **Una corda a punti di Jakobsen** (catena di 16-24 punti, 3-4 giri) tesa tra due pali, mossa dal vento e da chi la tocca | un ormeggio o un ponte delle Narrows | Oggetto vivo senza corpi rigidi | Stabilità a 30 e 120 fps; costo per corda |

## Fonti: che cosa ho letto davvero

Lette (le parti sul tema):
- [Acqua da modelli fisici](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models) (GPU Gems, sezione sulle onde di Gerstner)
- [Vegetazione in Crysis](https://developer.nvidia.com/gpugems/gpugems3/part-iii-rendering/chapter-16-vegetation-procedural-animation-and-shading-crysis) (GPU Gems 3, parte sull'animazione)
- Godot 4.7: [Jolt](https://docs.godotengine.org/en/4.7/tutorials/physics/using_jolt_physics.html) e [interpolazione](https://docs.godotengine.org/en/4.7/tutorials/physics/interpolation/physics_interpolation_introduction.html) (inizio di entrambe)
- Video [vento in Ghost of Tsushima](https://www.youtube.com/watch?v=d61_o4CGQd8) (trascrizione fino a circa 10:00 e un fotogramma)
- Video [erba interattiva in Godot](https://www.youtube.com/watch?v=H_4vSwaTpjU) (trascrizione intera, senza fotogrammi)

Lette solo in riassunto automatico: [Advanced character physics](https://gamedeveloper.com/programming/advanced-character-physics) (Jakobsen).

Il movimento di Wren (corsa, salto, nuoto, scalata) non l'ho approfondito in questo giro: le scivolate sono nella [ricerca sulle animazioni](../animazioni/README.md).
