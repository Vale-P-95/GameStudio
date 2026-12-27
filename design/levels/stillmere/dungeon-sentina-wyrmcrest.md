# La Sentina di Wyrmcrest (The Bilge of Wyrmcrest)

> **Stato: PROPOSTA (23/12/2026), chiesta da Valerio. Non è canone finché non la approva.**
> Dungeon sotto la [rocca di Wyrmcrest](../../../assets/art/concept/environments/stillmere-rocca-wyrmcrest-concept.jpg) (S06 del [catalogo](../catalogo-strutture-e-oggetti.md)): nessun castello nuovo.
> Fonti: [lore di Stillmere](../../narrative/lore-stillmere.md), [scena 9.4](../../narrative/act3-pulpwater-stillmere-script.md), [meccaniche](../../mechanics/meccaniche-di-gioco.md) §2 e §3, [livello di Stillmere](stillmere-level-design.md) §5.1, schede di Tarantasio e kappa nel [bestiario](../../bestiary/bestiario.md).
> Tavole 301-324 (muse, 23/12/2026): [`assets/art/concept/environments/sentina-wyrmcrest/`](../../../assets/art/concept/environments/sentina-wyrmcrest/). Prompt e job: [registro dei prompt](../../../assets/ai-generated/prompts/dungeon-sentina-wyrmcrest-2026-12-23.md).

## 1. L'idea

Il motto della casata è **ONCE IS PROOF**: il drago è stato ucciso una volta, e basta. Sotto il castello, però, la casata **aggotta il lago ogni notte da quattrocento anni**, come si vuota la sentina di una barca che perde. Nessuno che creda alla propria prova farebbe girare una ruota tutte le notti.

- **Fantasia del giocatore:** leggere l'acqua. Il dungeon si capisce guardando a che altezza è il lago.
- **Cosa si scopre senza testi obbligatori:** le tacche di gesso di ogni notte, gli scudi ridipinti (il drago vivo, poi il santo, poi il cavaliere, poi solo la testa), i letti dei turni, la spilla col serpente girata verso la coperta.
- **Cosa non decide:** chi fermò il drago. Le due versioni restano entrambe possibili, come nel bestiario.
- **Nessuna magia oltre all'inchiostro vivo:** tutto è legno, ferro, corda e acqua.

## 2. Quando

Gioco completo, **capitolo 9, tra la scena 9.3 e la 9.4**: il drago è tornato nel lago, l'acqua sale, la ruota non ce la fa più. Wren scende perché sotto c'è gente. Si esce dal camino della sala grande e parte la scena 9.4 già scritta: la scelta sull'hodag non cambia. Durata stimata (non ancora provata): 45-60 minuti.

## 3. La regola del dungeon: tre altezze d'acqua

Un solo livello per tutto il dungeon, cambiato dai tre volantini della Galleria delle chiuse. Ogni parete ha la riga di marea, così l'altezza si legge ovunque.

| Acqua | Apre | Chiude o rischia |
|---|---|---|
| **Bassa** | porte basse, fondo delle vasche, cunicoli | il fango scoperto libera il fiato di febbre; barche in secca |
| **Media** | guadi (65% di velocità) e passaggi normali | niente di nuovo: è lo stato sicuro |
| **Alta** | le barche salgono fino ai ballatoi e fanno da gradino | porte basse allagate; si nuota (stamina, doppia per Wren) |

## 4. Pianta

Misure a scala di Wren (1,70 m): porte di almeno 1,4 × 2,4 m, passaggi di almeno 3 m, soffitti di almeno 3,5 m, stanze da almeno 6 × 6 m (la camera sta a 4 m, minimo 2,2). Niente doppio salto: si sale con scale, barche e secchi; si scavalca fino a 1,2 m.

| # | Stanza | Cosa si fa | Misure | Ritmo (0-1) |
|---|---|---|---|---|
| 1 | **Porta dell'approdo** (ingresso dal molo) | si impara la riga di marea | 10 × 8 m | insegna 0,1 |
| 2 | **Scala bagnata** | discesa; quattrocento anni di tacche | pozzo 12 m, scala 3 m | riposo 0,1 |
| 3 | **Dormitorio dei turni** | fuoco di lettura (salvataggio) | 18 × 7 m | riposo 0,1 |
| 4 | **Sala della ruota** (centro) | si incontra chi cammina nella ruota | 24 × 24 × 18 m | vista 0,3 |
| 5 | **Galleria delle chiuse** | i tre volantini, prima prova sicura | 16 × 14 m, vasca 10 m | insegna 0,4 |
| 6 | **Pozzo del kappa** (ramo nord) | kappa incastrato nella griglia: patto o lotta | 14 m di diametro | prova 0,5 |
| 7 | **Sala di sotto** (ramo est, facoltativo) | gli scudi e il registro di casa di Ilda | 22 × 10 m | riposo 0,2 |
| 8 | **Volte della febbre** | nebbia: aprire sfiatatoi o bruciare canne | 3 campate, passerella 3 m | prova 0,7 |
| 9 | **La ruota in fuga** (boss) | la sala 4, con l'acqua che impazzisce | 24 m | culmine 1,0 |
| 10 | **La Gola** | la grande chiusa, l'occhio del drago | 12 × 30 m | rilascio 0,2 |
| 11 | **Camino della sala grande** | uscita e scorciatoia | scala 3 m | 0 |

```text
                    [11 Camino]  <- sala grande del castello
                         |
[1 Approdo] - [2 Scala] - [3 Dormitorio] - [4 RUOTA] - [5 Chiuse] - [6 Kappa]
                                              |   \
                                    [7 Sala di sotto] [8 Febbre] - [10 La Gola]
```

**Scorciatoie:** il montacarichi a secchi (4 → 1) si sblocca alla prima visita della ruota; la barca lasciata sotto il ballatoio (5 → 4) resta con l'acqua alta; il camino (3 → sala grande) si apre dall'interno e resta aperto.

**Porte e chiavi:** non ci sono chiavi. Si passa con l'altezza dell'acqua, con il peso (montacarichi) e con la presa del kappa (*River grip*).

| Passaggio | Richiede |
|---|---|
| 5 → 6 | acqua **alta** (barca fino al ballatoio) |
| 6 → porta sommersa | promessa del kappa, oppure *River grip* |
| 4 → 7 | acqua **bassa** (porta bassa) |
| 4 → 8 | acqua **bassa** e porta sommersa del pozzo aperta |
| 8 → 10 | ruota riparata (boss battuto) |

## 5. Enigmi

1. **La barca e il ballatoio** (stanza 5): alzare l'acqua per salire. Si sbaglia senza danno.
2. **Il prezzo del fango** (4 → 7 e 8): abbassare apre la porta ma libera la febbre; si torna sugli sfiatatoi già visti.
3. **La promessa** (stanza 6): inchino, cetriolo, liberazione. Il kappa mantiene la parola e apre la porta sott'acqua (è il suo mito). La lotta resta possibile e la porta si apre con la presa.
4. **Il vento** (stanza 8): aprire i portelli in ordine perché il cono d'aria accompagni fino all'uscita.

## 6. Incontri

Nessuna creatura inventata e nessuna creatura contro il suo mito. Sanguisughe, anguille e fiato di febbre sono pericoli d'ambiente; il kappa è l'unica creatura, con il modello che esiste già. L'hodag di guardia resta fuori, alla porta, come da sceneggiatura.

## 7. Boss: la ruota in fuga

È una macchina, quindi il boss è **non letale per natura**: il piolo del freno si spezza e la ruota di 14 m corre da sola.

| Fase | Domanda al giocatore | Mosse, con segnale → finestra | Come si passa |
|---|---|---|---|
| 1 | leggere il ritmo | pale che spazzano (cigolio → 1,2 s dopo il passaggio); secchio che si rovescia (ombra a terra → pozza per 3 s) | spezzare i due perni del freno |
| 2 | usare l'acqua | il livello sale e scende da solo (campana della catena → nuovo livello in 4 s); i secchi diventano piattaforme | raggiungere il volantino sul ballatoio e fermare l'acqua alta |
| 3 | unire le due | la ruota esce dal cuscinetto e ara il pavimento (schianto → 2 s incagliata); nebbia dalla grata | piantare la pertica a gancio nel tamburo, tirando con *River grip* |

Regole: gli attacchi da schivare brillano di rosso inchiostro, il cambio di fase arriva a fine giro, c'è sempre una via di almeno 3 m, lo studio fatto prima (tacche della ruota nella stanza 4) accorcia la fase 1. Se si muore si riparte dalla fase raggiunta.

## 8. La Gola e la scelta

Davanti alla grande chiusa il Tarantasio guarda, non attacca. **Proposta facoltativa** (da approvare con la trama): lasciare la leva chiusa (la casata continua ad aggottare, ma ora sapendo con chi) oppure aprirla (il lago riprende la sua altezza, la Sala di sotto si allaga e si visita a nuoto, i canali dei barcaioli si alzano). Senza approvazione, la stanza resta un momento di silenzio.

## 9. Ricompense

| Cosa | Dove | A cosa serve |
|---|---|---|
| Registro di casa di Lady Ilda (già citato nella [lore](../../narrative/lore-stillmere.md): «Read in the full game, at the keep») | 7 | lore |
| Piombo a serpente | 7 | innesto per le armi in asta |
| Pertica col gancio | dopo il boss | pezzo per la famiglia in asta |
| Cappuccio di tela cerata dei turni | 3, a fine dungeon | aspetto di Wren |
| Montacarichi e camino | 4 e 11 | scorciatoie che restano |

## 10. Le tavole

| Tema | Tavole |
|---|---|
| Castello fuori (lati, ore, dettagli), fedele al concept approvato | 322, 323, 321 |
| Ingressi: porta dell'approdo, camino della sala grande | 305 (a sinistra), 324 |
| Sezione e pianta | 301, 320 |
| Stanze 2-5 | 306, 307, 302, 308 |
| Stanze 6-8 e 10 | 309, 303, 310, 319, 311, 312 |
| Boss e scena di Ilda | 313, 318 |
| Kit, meccanismi, arredi, ricompense | 314, 315, 316, 317 |

La parte destra della 305 (sala gotica) è superata dalla 324. Il grafo delle stanze con le tre altezze è stato controllato con la prova di raggiungibilità della skill `level-design`: tutte le stanze si raggiungono, il boss si chiude e da ogni stato si torna al fuoco di lettura.

## 11. Da decidere con le altre sessioni

- **Trama:** Lady Ilda cammina di notte nella ruota (tavola 318). È l'idea più forte e tocca il suo personaggio: serve l'approvazione. L'alternativa è un turno di barcaioli che pagano così il pedaggio.
- **Trama:** il nome (*The Bilge*) va in `nomi.md` solo se approvato; la leva della Gola (§8).
- **Meccaniche:** l'acqua a tre altezze è una regola nuova, locale al dungeon; il prototipo va fatto in grigio prima di modellare.
- **Prototipo:** misure da verificare col controller reale (skill `level-design`, test del salto).
- **Art direction:** le tavole sono concept, non modelli 3D; il 3D parte solo dopo la scelta di Valerio.

## 12. La versione in grigio (23/12/2026)

Scena `src/levels/sentina/sentina_graybox.tscn` (si avvia dall'editor con F6; muoversi come sempre, «interagisci» per volantini e leve). Misure in `src/levels/sentina/data/sentina_layout.json`. La prova `tests/integration/levels/test_sentina_walkthrough.gd` fa percorrere a Wren vera tutto il percorso, dall'approdo al camino.

Cosa la prova ha confermato e le scelte fatte costruendola:

- Acqua a -2,3 (bassa), -0,1 (media), +2,0 (alta) rispetto al pavimento della sala della ruota; cambia in 3 s dopo 1 s di campana.
- Con l'acqua media le porte basse sono chiuse dall'architrave (Wren a galla non ci passa sotto).
- La barca sta accanto al volantino ALTA: si tira la leva e si sale a bordo mentre suona la campana.
- Il dormitorio è a +2,4, così il fuoco di lettura resta asciutto anche con l'acqua alta.

Ancora segnaposto: boss, kappa, fiato di febbre e sfiatatoi, barca di ritorno sotto il ballatoio, montacarichi (per ora è un punto che porta all'approdo).

### I primi meccanismi (24/12/2026)

`tools/blender/sentina_mechanisms.py` scrive in `assets/art/3d/environments/sentina/` la ruota a pedana (14 m), i suoi cavalletti, la catena a secchi, il volantino delle chiuse e la barca (tavole 302 e 315), senza crediti. I GLB portano solo i nomi dei materiali: `SentinaProps` li veste nel gioco con copie delle superfici condivise (`sentina/textures/`, perché la cartella delle superfici non viene importata da Godot) e col contorno seppia. Foto: `production/qa/evidence/levels/sentina-meccanismi.jpg`.

### La rocca, la porta dell'approdo e il camino (24/12/2026)

- Modelli in Blender (`tools/blender/sentina_castle.py`, base comune `tools/blender/sentina_model.py`): `castle.glb` (rupe, mura, torri, mastio, portone, ponte, approdo orientale, scarichi), `water_gate.glb` e `hearth.glb`. Tavole 305, 314, 321-324.
- La porta dell'approdo e il camino sono già nella versione in grigio. La rocca è un modello a sé: entra in scena quando il livello si collega a Stillmere.
- Il soffitto della sala grande passa da 12 a 15,5 m per la cappa del camino.
- Evidenza: `production/qa/evidence/levels/sentina-rocca.jpg`.
- Da rifinire: ponte e rupe contro il terreno vero di Stillmere, fluidità (rocca 231 mila triangoli, senza livelli di dettaglio).

### Stanze e arredi (24/12/2026)

- Muri, pavimenti e soffitti hanno le superfici dipinte (proiettate sui tre assi, quindi le pietre restano a misura): muschio nelle stanze basse e bagnate, pietra asciutta in alto.
- Le rampe si vedono come scale di pietra; sotto resta il piano inclinato liscio. Ogni soglia ha il suo portale.
- Kit e arredi in Blender (`tools/blender/sentina_furnishings.py`, tavole 307, 314, 316): letti a castello, tavolo, stufa, attaccapanni, botti, casse, funi, secchi, bracieri, lanterne, scudi, stendardi, lavagne dei turni, pilastri, grata, vasca e capriate.
- La disposizione sta in `sentina_layout.json` (`dressing` e `dressing_solids`). Lanterne, bracieri e stufa fanno luce, senza ombre.
- Evidenza: `production/qa/evidence/levels/sentina-stanze.jpg`. Percorso completo di Wren riprovato (3 casi).
- Mancano: volte a botte vere, la Gola, il boss, la fluidità misurata sul PC.

### Il boss e la Gola nel gioco (24/12/2026)

- La ruota in fuga (`sentina_boss.gd`, numeri in `data/sentina_boss.json`): fase 1 pala che spazza (si salta) e secchio rovesciato, con i due perni da spezzare con la pertica; fase 2 l'acqua cambia da sola e i secchi a galla portano al ballatoio con il fermo; fase 3 la ruota ara la corsia di Wren, resta incagliata e si aggancia tre volte.
- Ogni colpo è annunciato in rosso a terra e non si para. Se Wren cade si riparte dalla fase raggiunta.
- Alla vittoria l'acqua scende e la via per la Gola è asciutta.
- La Gola ha la grande chiusa e il Tarantasio che guarda dall'acqua: modello e clip `Idle` esistenti, senza cervello e senza danni.
- Differenze dalla scheda di sezione 7, da rifinire: niente nebbia dalla grata, la fase 1 non si accorcia con le tacche, mancano suoni e animazioni della rottura. La scelta di sezione 8 resta da approvare.
- Prove: `test_sentina_boss.gd` (7 casi) e il percorso completo. Evidenza: `production/qa/evidence/levels/sentina-boss-gola.jpg`.

### Come ci si arriva da Stillmere (27/12/2026)

| Passaggio | Da | A | Come |
|---|---|---|---|
| Strada della rocca | Dove la strada di Stillmere lascia l'acqua, ai piedi della rupe | Inizio della strada sull'acqua, davanti al castello | a piedi, con la pagina del viaggio |
| Barca | Pontile del villaggio | Banchina destra, dove è legata la chiatta | in barca, con la pagina del viaggio |
| Porte delle torri d'acqua | Banchina sinistra e banchina destra | Porta dell'approdo della Sentina | una porta, schermo scuro |

Chi supera l'inizio della strada e sale fino alla rocca vista da lontano trova lì lo stesso passaggio. Le porte del cortile e del mastio restano chiuse. Nessuna scena nuova: i passaggi sono sempre aperti, mentre nel gioco completo seguiranno M-03 e il capitolo 9 (§2). Dati: `src/levels/travel/data/passages.json`.

### Porto e cortile (25/12/2026, tavole 329 e 330)

Sponda e cortile ovest sono rifatti sulle tavole approvate da Valerio il 25/12, con la sua condizione: ogni elemento deve funzionare davvero. Prima di modellare, per ogni pezzo:

| Elemento | A cosa serve, chi lo usa | Come ci si arriva | Cosa lo regge | Dove va l'acqua o il peso |
|---|---|---|---|---|
| Darsena e arco d'acqua | La barca entra a remi dal lago fino alla cala coperta | Dal lago; marciapiede e porticina nella cala | Muri di sponda di pietra | È aperta sul lago |
| Gru a bandiera | Solleva gli scafi per ripararli e i carichi pesanti | Casa della gru, dal pianerottolo dietro | Ritto girevole fra una ralla puntellata al muro e un collare fra le travi | La fune va dal tamburo alla puleggia sull'asse del ritto (girando non si accorcia), alla punta, al gancio |
| Due ruote | Chi manovra cammina dentro e avvolge la fune | Dal fianco aperto, con un gradino, da corsie di 1,2 m | Asse di ferro su quattro ritti | Alla struttura della casa, poi alle mensole |
| Scalo in secca | Il calafato ripara gli scafi; ha fasciame, pece, cavalletti | Banchina sinistra | Tre selle col feltro, sullo stesso raggio della gru (75 gradi a sinistra) | L'acqua dello scafo torna in darsena con una canaletta |
| Ingresso a piedi | Guardie e servitù, mai sotto il carico | Scala di pietra a destra, pianerottolo, ponte coperto, postierla | Rampe piene, saettoni alle due spalle | |
| Scala dal ponte | Collega la strada del castello alla banchina | Varco nel parapetto del ponte | Muratura piena | |
| Fanale | Segna l'imbocco di notte; il guardiano accende il lume | Pioli sul lato di terra | Torretta ottagona | |
| Rampa A | Abitanti: ballatoio delle torri d'angolo, poi porta del mastio | Base a est | Otto pilastri fuori, otto colonnine attorno al vuoto | |
| Rampa B | Guardie: cammino di ronda, poi vedetta sotto la lanterna | Base a ovest | Come sopra | |
| Ballatoi | Uniscono le due torri d'angolo, a due piani | Ponticelli dalla torre | Pilastrini di pietra, travi nel muro | |
| Archi fioriti sotto la porta del mastio | Tengono la rupe e reggono il pianerottolo del mastio; il giardiniere cura le vasche e tiene gli attrezzi dietro la porticina del primo arco | Dal cortile; le vasche alte dal pianerottolo | Pilastri, due ordini di archi di pietra, muro contro la rupe | Gronda del mastio, pluviale di rame, vasca in cima, airone, vasca a terra dove si riempiono gli annaffiatoi, grata |
| Mensole curve e intagli della casa della gru | Portano lo sporto della casa sul muro di sponda; reggette chiodate serrano i nodi | | Beccatelli di pietra nel muro | Al muro di sponda |
| Sporto col vetro | Il capomastro vede il carico e chiama chi cammina nelle ruote | Dal solaio sopra le ruote | Due mensoline intagliate | Alla trave del timpano |
| Aironi, fontana, orto | Acqua per l'orto e per il cortile | | Staffe sulla grondaia | Falda e cisterna, grondaia, aironi, canaletta, fontana, troppopieno, grata nel muro, scarico nel lago |

Misure su Wren (1,70 m): rampe larghe 1,9 m con 2,4 m di altezza libera e pendenza di 23 gradi a metà passo; ponticelli 1,75 m; scale del porto 1,8 m; luce delle ruote 1,9 m. I percorsi sono stati provati con una capsula di 0,35 m di raggio che cammina sulle collisioni.
Modelli in `tools/blender/sentina_ext_landmarks.py`; pose, luci e collisioni in `src/levels/sentina/data/exterior/porto.json` e `cortile.json`. Usciti di scena: vecchio molo, pozzo, carri, panni stesi, forgia, botti e casse sparse.

Luce e colori (25/12/2026): la luce di partenza è `golden`, il pomeriggio limpido delle tavole 329 e 330; restano `day`, `dawn`, `night` e `rain`. Fuori, le pietre umide usano `ashlar_lichen` e la casa della gru `oak_dark`, così i colori delle stanze non cambiano.
Fuochi: camino, bracieri e coppa del dormitorio hanno le fiamme di `src/vfx/hearth_fire.gd` (`FIRES` in `sentina_props.gd`); i modelli tengono solo le braci.
Texture: tutte in BC7 con mipmap. Memoria video misurata a 960x540 con Wren, armi e Tarantasio in scena: interni da 3764 a 2471 MB, esterni da 3700 a 2535 MB. Circa 0,5 GB sono del castello e delle armi condivise; il calo viene dalle texture estratte dai modelli di Wren, delle armi e del Tarantasio, da comprimere su ogni computer con `tools/godot/memory_lens/import_compresso.bat` (`docs/tech/memoria-texture.md`).
Prova dei percorsi: `tests/integration/levels/test_sentina_exterior.gd`. Foto: `production/qa/evidence/sentina-ambienti/`.
