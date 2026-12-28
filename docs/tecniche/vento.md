# Vento e vita nell'aria

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Un solo vento per terra
- **Che cosa fa:** Un vento comune muove insieme foglie, erba, acqua, panni, fumo e nuvole.
- **Stato:** in gioco.
- **Dove sta:** `src/levels/atmosphere/wind_field.gd`, `assets/art/shaders/wind.gdshaderinc`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** nostra; confronto con altri giochi nella [ricerca sulla fisica](../ricerche/fisica/README.md).
- **Come funziona:** ogni terra ha una direzione fissa; forza e raffiche salgono e scendono piano, e crescono con la pioggia. Le raffiche corrono lungo il vento. Tutti gli shader leggono lo stesso valore.
- **Limiti:** la direzione non cambia durante il gioco: onde e nuvole salterebbero. Il passaggio di Wren non sposta l'aria.

### Foglie portate dal vento
- **Che cosa fa:** Fa volare foglie attorno a Wren, nella direzione del vento.
- **Stato:** in gioco. Nelle terre che le chiedono; sparisce dentro gli edifici.
- **Dove sta:** `src/levels/atmosphere/leaf_drift.gd`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** nostra; scheda ricavata dal codice il 28/12/2026.

### Pezzi del kit che ondeggiano per scatole
- **Che cosa fa:** Fa dondolare insegne, lanterne e corde scegliendo quale parte del modello si muove.
- **Stato:** in gioco. Nelle sette terre, circa 85 pezzi.
- **Dove sta:** `src/levels/kit/kit_sway.gd`, `assets/art/shaders/kit_sway.gdshaderinc`. Scheda dalla PR 826.
- **Costo:** Millisecondi sul PC da misurare.
- **Fonte:** inventata.
- **Esito in breve:** insegne, lanterne, drappi e corde si muovono senza riesportare i modelli
- **Problema:** stendardi, insegne, lanterne, nasse e corde sono fusi nei modelli delle case: erano di pietra, e riesportarli tutti costava memoria e rischio.
- **Come funziona:** un file per terra dice quali scatole del pezzo si muovono, attorno a quale punto fermo e come (appeso, bandiera, dondolo, muro, corda, girandola). Solo quei pezzi usano una variante dello stesso shader. Il contorno segue lo stesso calcolo.
- **Come si usa:** `src/levels/kit/data/sway/<terra>.json`; le parti staccate si trovano con `tools/pipelines/kit_parts.py`, il controllo a foto è `tools/godot/sway_shots.tscn`.
- **Misurato:** cloud: 150 pezzi guardati fermi e in moto, nessuna parte staccata. Millisecondi sul PC da misurare.
- **Limiti:** al massimo 10 scatole per pezzo; la scatola deve contenere solo la parte mobile. La collisione resta ferma.

### Vita dell'aria: stormi, pulviscolo, sciami
- **Che cosa fa:** Aggiunge stormi, polline, scintille di polvere e sciami mossi dal vento.
- **Stato:** in gioco. Nelle sette terre.
- **Dove sta:** `src/levels/life/`. Scheda dalla PR 826.
- **Costo:** Millisecondi sul PC da misurare.
- **Fonte:** inventata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/vita-ambienti/animali-nuovi.jpg)
- **Esito in breve:** le terre restano vive a Wren ferma, un disegno per gruppo
- **Problema:** a Wren ferma cielo e aria non avevano niente di vivo; il vecchio modo (particelle) nasce e muore in vista.
- **Come funziona:** ogni stormo, polline o sciame è un solo gruppo disegnato una volta, mosso tutto nello shader. Il pulviscolo sta in una scatola che si riavvolge attorno alla camera e sfuma ai lati; gli uccelli se ne vanno salendo, uno dopo l'altro. La strada fatta dal vento si somma nel codice: moltiplicare l'orologio per una forza che cambia farebbe saltare tutto.
- **Come si usa:** nodo `LandLife` nella terra, dati in `src/levels/life/data/<terra>_life.json`. Ogni voce ha il suo perché.
- **Misurato:** da 3 a 8 disegni in più a terra. Millisecondi sul PC da misurare.
- **Limiti:** gli stormi non evitano i monti: l'altezza si sceglie nei dati.
