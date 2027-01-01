# Guida ai prompt Higgsfield

Vale per ogni sessione che genera immagini (concept, riferimenti per il 3D, tavole). Completa [REGOLE](../../docs/REGOLE.md) §2, dove stanno lo standard dei prompt, le regole sui consumi e il registro in `AI_ASSET_LOG.md`.

> Aggiornata il 30/12/2026 allo stile realistico, senza contorno (D-078). Lo standard di qualità di ogni prompt è in [REGOLE](../../docs/REGOLE.md) §2.1: qui ci sono modelli, layout e testi pronti.

## 1. Quale modello e quanto costa

| Uso | Modello |
| --- | --- |
| Tavole del porto e di Wren | `gpt_image_2_6` |
| Prove economiche | `muse_image_2_0` (0,25 crediti) |
| Altri soggetti e luoghi | Si concorda con Valerio |
| Ritocco di un'immagine approvata | Lo stesso modello dell'originale, con l'immagine come `image_references`, cambiando una cosa sola |

Prima di generare si dice a Valerio quante immagini, che cosa rappresentano, con quale modello e il costo. Niente doppioni (`assets/art/concept/` e registro) e una tavola con più viste invece di più immagini. Si registrano prompt completo, job e crediti.

## 2. Come si scrive il prompt

Il prompt si scrive seguendo [REGOLE](../../docs/REGOLE.md) §2.1: che cosa decidere prima di scrivere, che cosa contiene sempre, e che cosa aggiungere per immagini, video e suoni. Questa guida non lo ripete: aggiunge i modelli da usare, le viste per tavola e i testi pronti.


Per ciò che esiste nella realtà, prima del prompt si fanno la raccolta di foto vere e la scheda dei tratti: [guida-riferimenti-reali.md](guida-riferimenti-reali.md).

## 3. Viste e riquadri per tavola

| Soggetto | Layout consigliato (16:9) |
| --- | --- |
| Creatura | Sinistra: vista 3/4 anteriore grande in posa viva. Centro: laterale e posteriore piccole, stesse proporzioni. Destra: tre riquadri (volto, tratto distintivo, mano o zampa). Per le creature grandi aggiungi una sagoma umana per la scala. |
| Corpo vestito per il 3D | Quattro figure intere affiancate: fronte, fianco sinistro, retro, fianco destro. Stessa altezza, posa neutra con le braccia staccate dal busto, proiezione ortografica, luce piatta senza ombre portate, volto libero. In più, dorso e palmo delle mani in grande. |
| Volto per il 3D | Due tavole 4K con tre teste ciascuna: fronte, tre quarti e profilo, poi l'altro lato e la nuca. Stessa scala e stessa riga degli occhi, capelli spostati dal viso, fondo grigio uniforme. |
| Ambiente | Una tavola con vista di gioco, veduta d'insieme, pianta e dettagli, descritta qui sotto. |
| Prop | Vista 3/4 grande, frontale e laterale, un riquadro di materiali e uno in uso (in mano o a terra). |
| Arma | Vista 3/4 grande, profilo a lunghezza intera con scala (lunghezza in cm), impugnatura in dettaglio, punta o lama in dettaglio, come si porta (schiena, cintura). |

**Tavola d'ambiente.** Serve a decidere come si attraversa il luogo e a costruirlo, quindi va scritta a partire dal gioco e poi dall'atmosfera.

Prima di scrivere il prompt si stabiliscono cinque cose:

1. **Funzione:** che cosa fa il giocatore lì (arriva, esplora, parla, combatte, si riposa) e che cosa deve capire appena entra.
2. **Percorso:** da dove si arriva, dove si può andare, quale punto di riferimento si vede da lontano e che cosa invita a proseguire.
3. **Misure:** in metri, rispetto a Wren (1,80 m): larghezza dei passaggi, altezza di porte, gradini e appigli, spazio libero per muoversi, combattere e far girare la telecamera.
4. **Vita del luogo:** chi lo usa, che lavoro vi si fa, dove stanno acqua, merci e rifiuti, che cosa è consumato e perché.
5. **Momento:** ora, meteo, direzione della luce e sensazione voluta. La luce non è mai cupa e il percorso si legge sempre.

La tavola contiene, in quest'ordine:

| Riquadro | Contenuto | A che cosa serve |
| --- | --- | --- |
| Vista di gioco (il più grande) | Dalla telecamera di gioco, con una figura neutra alta 1,80 m per la scala e con primo piano, piano medio e sfondo | Giudicare atmosfera, lettura del percorso e scala |
| Veduta d'insieme | Dall'alto, di tre quarti | Capire volumi, dislivelli e collegamenti |
| Pianta semplice | Ingressi, percorsi, ostacoli e punto di riferimento, con le misure principali | Costruire il blocco grigio |
| Dettagli (2 o 3) | Materiali, un edificio o un passaggio, gli oggetti che si ripetono | Modellare e texturizzare |

I modelli sbagliano spesso piante e misure: la pianta della tavola è un'indicazione e quella vera si disegna a parte. Dopo la generazione si controlla che i percorsi siano possibili, che le strutture si reggano e che le viste mostrino lo stesso luogo.

**Dalle tavole al modello** (metodo del Wren nuovo, D-083; i passi completi e i controlli sono in [REGOLE](../../docs/REGOLE.md) §3):

- **Corpo vestito:** base 3D con **Tripo** nella versione più recente e alla qualità massima; in Blender le viste approvate si riportano sul modello come pelle e stoffa.
- **Volto:** **Meshy** per la forma e **Tripo** per la pelle, unite in Blender. Il disegno del volto non si incolla sul modello (§3.10).
- Prima della base 3D le viste si approvano e si dice il costo. Il metodo è provato su un solo personaggio: per creature e oggetti va ancora verificato.

## 4. Linguaggio da concept artist

Un generatore disegna ciò che può vedere. Ogni frase del prompt deve descrivere qualcosa di visibile o una scelta di inquadratura e di luce.

**Dal grande al piccolo.** Il soggetto si descrive in tre livelli, in quest'ordine.

| Livello | Che cosa descrive | Si vede | Esempio per un barcaiolo |
| --- | --- | --- | --- |
| 1. Forma | Sagoma, proporzioni, posa e i due o tre volumi più grandi | Da lontano, anche tutto nero | *broad-shouldered man, short legs, long oilskin coat to the knees, coil of rope over one shoulder* |
| 2. Materiali | Di che cosa è fatta ogni parte, colore e usura | Alla distanza di gioco | *waxed canvas coat darkened at the hem, salt-stiffened hemp rope, cracked leather boots* |
| 3. Dettagli | Ciò che si nota solo da vicino, e la sua storia | In primo piano | *mismatched horn buttons, one patched elbow, rope burns on the palms* |

Il generatore tende a dare più peso a ciò che legge prima e a ciò che è detto con più parole. Se il prompt comincia da bottoni e cuciture, cura quelli e sbaglia la figura. Il controllo segue lo stesso ordine: prima la sagoma, poi i materiali, poi i dettagli. Se la sagoma è sbagliata si rigenera, senza ritoccare il resto.

**Parole concrete.** Ogni aggettivo generico si sostituisce con ciò che lo produce.

| Invece di | Si scrive |
| --- | --- |
| *old* | *salt-bleached oak, split along the grain, rusted iron straps* |
| *atmospheric* | *low morning sun from the left, thin sea haze, distant roofs paler than the foreground* |
| *detailed, 8k, epic, masterpiece* | niente: si nominano i dettagli che servono |
| *ink outlines, cel shading, storybook, painterly* | niente: portano al disegno. Si scrive *realistic, physically plausible materials* |

**Un'immagine, un'idea.** Ogni tavola ha una sola cosa da far capire:

- **un'azione:** il soggetto fa una cosa sola, per esempio tira una fune, e non tira, saluta e guarda indietro insieme;
- **un'emozione:** una sola sensazione, detta attraverso postura, luce e meteo;
- **un punto focale:** il primo posto dove cade l'occhio. Si indica nel prompt e si ottiene con contrasto di luce, spazio libero attorno e linee che portano lì.

Se servono due idee, servono due riquadri o due tavole. Nelle tavole per il 3D non ci sono azione né emozione: posa neutra e luce piatta (§3).

**Colore come segnale.** La base del luogo resta su toni naturali e coerenti. Il colore più acceso o più contrastato si riserva a ciò che il giocatore deve notare: un passaggio, un appiglio, un oggetto che si usa, un pericolo. Nel prompt si scrive quale elemento lo porta e di che colore è. La prova: guardando l'immagine rimpicciolita, quell'elemento si trova subito. Il colore non è mai l'unico segnale: lo accompagna una forma, un movimento o una luce, anche per chi non distingue bene i colori.

**Camera e filtri.** Il prompt fissa l'inquadratura (altezza, distanza, obiettivo), che è parte del disegno. Correzione del colore, grana, sfocature e altri filtri si scelgono per ogni livello in gioco (REGOLE §3.6): se si chiedono al generatore restano cotti nell'immagine, e il modello o la texture che ne derivano ereditano colori falsati.

## 5. Vincoli ed esclusioni

I vincoli stanno in un blocco finale, breve. Un elenco lungo di divieti toglie peso al soggetto e a volte fa comparire proprio ciò che nomina. L'ordine di preferenza è questo.

**1. Dire che cosa ci deve essere.** È il modo più affidabile.

| Invece di | Si scrive |
| --- | --- |
| *no background* | *plain warm-grey seamless background* |
| *no extra accessories* | *wears only: ochre jacket, sage quilted doublet, one leather bracer on the left arm* |
| *no people* | *empty quay at dawn, only gulls and moored boats* |
| *no weird hands* | *open relaxed hands, five separate fingers* |

**2. Fissare numeri e lati.** Ciò che si può contare o ha un lato si scrive per esteso (*one sword, on the left hip*; *seven light shafts*) e si ricontrolla nel risultato: i modelli sbagliano spesso i conteggi, e gli errori si annotano nel registro.

**3. Escludere solo ciò che il modello tende ad aggiungere.** Questa riga vale per ogni immagine:

`no text, no labels, no logos, no watermark, no existing franchise designs, original design`

Le altre esclusioni si aggiungono dopo averle viste comparire in una prova, una per volta.

**4. Nei ritocchi, dire che cosa resta uguale.** *Change only the colour of the scarf to rust red. Keep the face, pose, clothes, framing, lighting and background exactly as they are.* La parte che resta va ripetuta a ogni ritocco, altrimenti l'immagine deriva.

**Controllo.** Prima di mostrare il risultato si verificano scritte o segni casuali, oggetti non richiesti, conteggi, lati e somiglianza con opere esistenti. Se un difetto ritorna, si cambia la descrizione positiva della parte interessata invece di aggiungere un altro divieto.

## 6. Coerenza con le fonti

Prima di scrivere, apri le fonti e copia i dati, senza andare a memoria:

1. Concept approvati in `assets/art/concept/`, passati come `image_references` con un ruolo per ciascuno.
2. Direzione artistica in `design/art/` e schede del progetto in `docs/stato/`.
3. Meccaniche di oggi ([PROGETTO.md](../../docs/PROGETTO.md) §5) e livelli (`design/levels/`).
4. Per Wren: [REGOLE](../../docs/REGOLE.md) §3.7 e [docs/stato/wren.md](../../docs/stato/wren.md).

Trama, bestiario e bibbie visive della fase fantasy iniziale non si usano.

## 7. Modelli di prompt

Sostituisci i campi tra parentesi quadre; il blocco `STYLE` e il blocco `CONSTRAINTS` sono fissi.

```text
STYLE: realistic, physically plausible medieval fantasy, grounded materials with visible wear, natural light, readable silhouette, no drawn outlines, no cel shading, no painterly brush strokes, no film grain, no vignette.
CONSTRAINTS: no text, no labels, no logos, no watermark, no existing franchise designs, original design, [soggetto: es. no accessories that are not listed].
```

**Creatura**

Oggi le creature non sono in sviluppo: il modello resta per quando riprendono.

```text
Concept art character model sheet for a realistic third-person fantasy action RPG creature, one single 16:9 plate on a plain neutral mid-grey background. Subject: [nome], [taglia reale], [proporzioni e silhouette]. Anatomy: [testa, occhi con pupilla, bocca, arti, coda, tratto distintivo]. Materials: [pelle/pelo/guscio con #RRGGBB e finitura]. Pose and mood: [posa leggibile, emozione]. Layout: left large three-quarter front view full body; centre side and back views, smaller, same proportions; right three detail insets: [volto], [tratto distintivo], [mano o zampa]. Lighting: soft even studio lighting. STYLE. CONSTRAINTS.
```

**Corpo vestito per il 3D** (16:9, concept approvato come `image_references`)

```text
Orthographic character turnaround plate of a realistic third-person medieval fantasy action RPG character, the exact reference for building a 3D model, one single 16:9 image on a plain flat neutral mid-grey background (#8C8C8C), no floor, no cast shadows. Four full-body views of the SAME person in one row, left to right: front, left side, back, right side. Same height and scale, feet on one baseline, generous empty space between figures, nothing overlapping or cropped. Subject: [chi è], [altezza], [proporzioni e silhouette]. Clothing and gear: [ogni pezzo, materiale, colore #RRGGBB, lato, chiusure]. Pose: relaxed A-pose, arms away from the body, fingers separate, mouth closed, identical in every view, face completely clear of hair. Lighting: flat, even, shadowless, no rim light, no painted highlights. STYLE. CONSTRAINTS.
```

**Volto per il 3D** (due tavole 4K)

```text
Head reference plate for 3D modelling, the SAME person as the reference image, three large heads in one row on a plain flat neutral mid-grey background: [front, three-quarter left, left profile | right profile, three-quarter right, back of the head]. Same scale, eyes on the same horizontal line, neutral expression, mouth closed. Hair pulled back so that forehead, eyes, nose, cheeks and mouth are completely free. Skin: [tono, lentiggini, segni]. Eyes: [colore]. Lighting: flat, even, shadowless. STYLE. CONSTRAINTS.
```

**Ambiente**

```text
Environment design plate for a realistic third-person medieval fantasy action RPG, one single 16:9 image divided into clear panels. Largest panel: gameplay view from behind a plain neutral 1.80 m tall figure used only for scale, with foreground, middle ground and background. Second panel: three-quarter overview from above of the same place. Third panel: simple top-down plan with entrances, paths, obstacles and landmark, no written labels. Two or three detail panels: [materiali, edificio o passaggio, oggetto ricorrente]. Place: [nome e idea in una frase]. What the player does there: [azione]. Route: [ingresso, uscite, punto di riferimento]. Sizes in metres: [passaggi, porte, dislivelli]. Life of the place: [chi lo usa, lavoro, usura]. Light: [ora, meteo, direzione]. Palette: [3-5 colori #RRGGBB]. STYLE. CONSTRAINTS.
```

**Prop**

```text
Concept art prop sheet for a realistic third-person fantasy action RPG, one single 16:9 plate on a plain neutral mid-grey background. Prop: [nome], [dimensioni reali], [funzione nel mondo]. Shape language: [rotonda / angolare, perché]. Materials: [legno, metallo, tessuto con #RRGGBB, usura]. Layout: large three-quarter view, front view, side view, one inset of material details, one inset of the prop in use or on the ground. STYLE. CONSTRAINTS.
```

**Arma**

```text
Concept art weapon sheet for a realistic third-person fantasy action RPG, one single 16:9 plate on a plain neutral mid-grey background. Weapon: [tipo], total length [cm], weight feel [leggera/pesante], carried [schiena/cintura]. Parts: [lama o testa, guardia, impugnatura, pomolo] with materials [#RRGGBB, finitura] and one detail that tells its use [descrizione]. Layout: large three-quarter view, full-length profile with a scale line (cm), inset of the grip, inset of the blade or head, inset of how it is carried. STYLE. CONSTRAINTS.
```

## 8. Controllo del risultato

Ogni risultato si apre e si guarda in grande prima di mostrarlo, accanto alla richiesta e al concept approvato. L'esame critico è quello di [REGOLE](../../docs/REGOLE.md) §2.8 (scopo, uso, accesso, struttura, acqua e meteo, meccanismo, scala, coerenza, originalità, leggibilità). A questo si aggiunge il controllo tecnico.

| Che cosa si controlla | Come | Passa se | Se non passa |
| --- | --- | --- | --- |
| Completezza | Si spunta l'elenco delle cose chieste, contando quelle numerabili | Ci sono tutte, nel numero e sul lato richiesti | Si riscrive la descrizione della parte mancante |
| Sagoma e proporzioni | Immagine rimpicciolita, poi vista come sagoma piena | Il soggetto si riconosce e le misure tornano rispetto a Wren (1,80 m) | Si rigenera |
| Materiali e colori | Confronto affiancato con concept e richiesta | Ogni materiale si distingue e i colori sono quelli chiesti, senza tinte o luci aggiunte | Ritocco di una cosa sola |
| Intrusi | Lettura zona per zona | Nessun testo, marchio o oggetto non richiesto, nessuna somiglianza con opere note | Ritocco, oppure si scarta |
| Stessa identità tra le viste | Confronto di abito, lati, accessori e cuciture | Le viste mostrano lo stesso soggetto, senza particolari che cambiano | Si rigenera la tavola |
| Altezze delle viste per il 3D | `split_views.py` | Quattro figure, differenza di altezza sotto il 3% | Si rigenera |
| Volto libero nelle viste della testa | Primi piani prodotti da `face_clear_check.py`, guardati uno per uno | Nessun capello su fronte, occhi, naso, guance e bocca (§3.9) | Si corregge la tavola, non il modello |

Quando si mostra il risultato si dice che cosa è stato controllato, quali dubbi restano e quanto è costato.

**Archivio** (REGOLE §3.3). Si tiene solo ciò che serve. Il nome è `<prefisso>_<soggetto>_<variante>_<NN>`, per esempio `env_narrows_banchina_pioggia_02.jpg`. I concept vanno in `assets/art/concept/` (JPEG, qualità 88–90), il prompt completo in `assets/ai-generated/prompts/` e la riga con job e crediti in `AI_ASSET_LOG.md`. Una versione superata si segna come archiviata.
