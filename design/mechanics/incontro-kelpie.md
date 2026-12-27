# L'incontro con il kelpie

23 dicembre 2026 · Specifica dell'incontro libero costruito in Godot alle Whisper Reeds di Stillmere

**In una frase.** Di notte un cavallo grigio bruca in fondo a una lingua di fango, si inginocchia davanti a Wren per farsi montare, trascina nella polla chi sale e obbedisce a chi gli prende la briglia.

Fonti: la scheda del kelpie in [stillmere.md](../bestiary/schede-dettaglio/stillmere.md). La missione M-03 e Lady Ilda restano ferme finché la Cancelleria non è decisa (D-046): qui non compaiono.

## Il luogo

North Reeds, attorno a F03 (250, -230): una lingua di fango dalla riva nord fino al prato dove bruca (246, -239), zolle e canali nei bassi fondali, una polla profonda circa 2,5 m (232, -224). Il terreno è in `gen_layout.py` (`whisper_reeds`).

## Il giro

| Quando | Cosa succede |
| --- | --- |
| Di giorno | Solo le orme a ferro di cavallo, piene d'acqua, che salgono dalla polla (appunto `hoof_pools`) |
| Dalle 19:30 alle 5:30 | Bruca. A 14 m alza la testa, viene piano e si inginocchia di fianco; la criniera smette di gocciolare (è il suo unico avviso) |
| Ci si allontana | Si rialza e torna a brucare |
| Si sale, o si tocca il fianco | La pelle trattiene. Si esce con 8 colpi rapidi (attacco, salto o schivata) prima che l'acqua si chiuda |
| Non si sale per 9 s, o lo si colpisce | Si rialza, si impenna e carica dritto verso dove si trova Wren: basta un passo di lato |
| Dopo la carica | Si scrolla a testa bassa per 2,6 s: si può prendere la briglia |
| Briglia presa | Piega il collo. Al muso: «Scrivi il kelpie nel Bestiario» |
| Scritto, o dopo 45 s | Entra nella polla e va sotto. Se scritto non torna; altrimenti torna la notte dopo |

La carica toglie 22 di Ink, l'annegamento 45 e riporta Wren sul fango. Non si allontana mai più di 26 m dal suo posto. Non rimpicciolisce e non sfuma: sparisce solo andando sott'acqua.

## La pagina

As found: «Gentle horse. Drowns riders.»

| Riga | Come si scrive oggi |
| --- | --- |
| mane | Guardarlo brucare per 1,5 s |
| gentle | Guardarlo mentre si inginocchia |
| sticks | Farsi trascinare, che ci si liberi o no |
| bridle | Prendere la briglia |

## Dove si regola

`src/gameplay/creatures/kelpie/kelpie_mind.gd` (tempi, distanze, strattoni), `src/levels/stillmere/kelpie_scenes.gd` (ore, velocità, danni, luoghi), `kelpie.gd` (scala, gocce, suoni), `tools/creature_pipeline/clip_kelpie.py` (i dodici gesti, scritti in `kelpie_gesti.glb`).

Suoni: `sfx_kelpie_breath_01` e `_neigh_01`; per zoccoli e tuffo per ora `sfx_kappa_step_01` e `sfx_tarantasio_emerge_01`.

## Differenze dalla scheda, da decidere

- **Il dorso non si allunga** per portare più cavalieri: c'è solo Wren.
- **Non ha salute**: non si abbatte, si ferma solo con la briglia. I colpi mentre si scrolla lo tengono giù un poco di più.
- **Le vie "ascoltare"** (madri, barcaioli, storia dei bambini) non hanno ancora chi le racconta.
- **Suoni** di zoccoli, acqua e pelle che trattiene: da generare quando ci sarà il credito.

## Visto nel livello (25/12/2026)

Foto e filmato fatti nel cloud, in Forward+ con la grafica alta del gioco:

- `tools/godot/kelpie_shots.tscn -- <cartella> size=960x540 stills`: un'immagine per ogni momento;
- `tools/film/incontro_kelpie.tscn` con `--write-movie`: l'incontro intero, inquadratura per inquadratura.

Corretto dopo averlo guardato: le impronte di giorno erano coperte dall'erba e quasi invisibili (ora sono
decalcomanie di fango bagnato, `hoof_print.gd`, su una pista senza piante); la scritta mentre trascina Wren era
seppia sul buio (ora color carta); Wren compariva di colpo in groppa e, liberandosi, a riva (ora sale mentre il
kelpie si rialza, e ricade con un arco).

## Zoccoli sul terreno (25/12/2026)

Il kelpie usa `CreatureFooting`: lo zoccolo appoggiato resta fermo dove è caduto, trova l'altezza del terreno e il tronco
segue la pendenza (il nodo resta in piano; chi gli sta in groppa segue `_lean`). Quando si inginocchia le zampe davanti non
affondano più. Provato su un pendio al 16% con passo, inchino, impennata e galoppo: lo zoccolo appoggiato
scivola in media meno di 2 mm a fotogramma al passo e resta fermo nell'inchino; al galoppo può affondare fino a 6 cm per
un istante. Immagine: `production/qa/evidence/appoggio-creature/kelpie_pendio.jpg`. Con l'acqua sopra le zampe (`LEGS_HIDDEN`) l'appoggio si spegne.

**Prossimo passo (25/12, in pausa):** guardare il filmato in 1080p (`tools/film/incontro_kelpie.tscn`, tenere solo i
fotogrammi "FILM KEEP"), misurare i tempi sul PC con `kelpie_shots.tscn`, unire la PR 532 e avvisare la sessione
"Inventare tecniche di animazione per Godot", che aggiunge la memoria della posa.
