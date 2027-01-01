# Suono e musica

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Un solo lettore audio per tutte le tende
- **Che cosa fa:** Il fruscio va alla tenda mossa più vicina e sfuma prima di spostarsi.
- **Stato:** in gioco.
- **Dove sta:** `src/levels/audio/air_sounds.gd`. Scheda dalla PR 835.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Problema:** un lettore audio per ogni tenda che si muove sarebbe costato molti lettori in una terra.
- **Come funziona:** Un solo lettore audio per tutte le tende (e uno per le api).
- **Esito:** Il suono va al pezzo mosso più vicino e sfuma prima di spostarsi: una terra intera costa tre lettori.
- **Misurato:** non misurato: manca il confronto di tempi e memoria con un lettore per tenda.
- **Verdetto:** **Non ancora giudicabile:** una terra intera usa tre lettori, ma non c'è un confronto di tempi o di memoria.

### Suono di una linea che segue chi ascolta
- **Che cosa fa:** Il suono di un crepaccio lungo sta sempre nel suo punto più vicino a Wren.
- **Stato:** in gioco.
- **Dove sta:** `src/levels/audio/air_sounds.gd` (`add_crack`). Scheda dalla PR 835.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Come funziona:** Suono di una linea (crepaccio) che scorre sotto chi ascolta.
- **Esito:** Un solo lettore sta nel punto della linea più vicino e lo segue: niente catena di lettori lungo 200 m.

### Colpi di un gesto presi dalla sua animazione
- **Che cosa fa:** Il suono del martello o dell'ascia cade nel momento esatto del colpo.
- **Stato:** in gioco.
- **Dove sta:** `src/gameplay/villagers/work_sounds.gd` (`STROKES`). Scheda dalla PR 835.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Come funziona:** Fasi dei colpi di un gesto prese dallo script che lo anima.
- **Esito:** La mano più veloce dà un solo momento per giro; i gesti hanno da 2 a 7 colpi e le loro fasi sono già scritte nello script Blender.

### Musica dal filmato delle tavole
- **Che cosa fa:** Fa comporre la musica di un luogo a partire da un filmato delle sue tavole.
- **Stato:** strumento in uso. Metodo approvato da Valerio il 26/12.
- **Dove sta:** [identità dei brani](../../design/audio/identita-musicale.md), [Cedar Deep](../../assets/ai-generated/prompts/musica-cedar-deep-prova-2026-12-26.md), [altre terre](../../assets/ai-generated/prompts/musica-terre-2026-12-26.md). Scheda dalla PR 834.
- **Costo:** 7,5 crediti al secondo.
- **Fonte:** trovata
- **Esito in breve:** il filmato dà melodia e sviluppo; il solo testo è rimasto fermo
- **Problema:** i modelli di musica non accettano immagini, quindi il luogo si poteva solo descrivere.
- **Come funziona:** sei tavole diventano un filmato; ElevenLabs (`eleven_video_to_music_v1`) lo riceve insieme al prompt. Il brano dura quanto il filmato.
- **Come si usa:** `tools/audio/music_film.py <brano> 60 <uscita.mp4>`, filmato dato con un indirizzo https (`creative_attach_reference_file`), poi `tools/audio/music_measure.py`. Sempre `generations_count: 1`: senza, ne parte e se ne paga quattro. Nel prompt: tonalità, battiti, misura, strumenti, note della firma, e un gruppo che suona «from the first second to the last». Evitare «alone», «pauses», «silence».
- **Misurato:** cloud, 26/12, 11 generazioni. Con 60 s nessun buco muto in 3 su 4 (Narrows ha 18 s di fruscio e due buchi, E-191); con 75 s uno su 4; con 100 e 120 s due su 3. Con le note e la tonalità scritte così, 9 brani su 10 stanno nella tonalità chiesta. 7,5 crediti al secondo.
- **Limiti:** non segue sempre gli strumenti (bassi mancanti a Floe e Scrivenhold). Le misure non sostituiscono l'ascolto. Il piano Starter ha 17 minuti di musica al mese ([condizioni](https://elevenlabs.io/music-terms), 9/10/2026). Lo stesso metodo c'è su Higgsfield (`elevenlabs_video_to_music`, modello `music_v2_5`), circa 9 crediti al minuto da preventivo, non ancora provato.

### Varianti ricavate dal suono che piace
- **Che cosa fa:** Crea varianti di un suono approvato senza cambiarne il carattere.
- **Stato:** strumento in uso.
- **Dove sta:** `assets/ai-generated/prompts/audio-lotto-2026-12-26-5.md`. Scheda dalla PR 835.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** provata.
- **Come funziona:** Varianti di un suono che piace, ricavate dal suono stesso.
- **Esito:** Rigenerare con un prompt nuovo cambia carattere (due lotti scartati); altezza, durata e sovrapposizione dei file buoni, o lo stesso prompt con lo spettro portato su quello di partenza, restano vicini.

### Suoni misurati nel gioco vero
- **Che cosa fa:** Registra nel gioco quanto un gesto si sente sopra l'ambiente.
- **Stato:** strumento in uso.
- **Dove sta:** `/mnt/project-files/audio/prova-gioco/`. Scheda dalla PR 842.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** provata.
- **Come funziona:** Suoni misurati nel gioco vero, senza schermo.
- **Esito:** Un registratore per bus, Wren messo accanto a chi lavora, volume del gesto contro l'ambiente; si lancia come scena, perché con `-s` i caricamenti automatici mancano e Wren non si compila.

### Suono d'ambiente misurato contro musica e sottofondo
- **Che cosa fa:** Dice di quanto un suono della scena sta sopra o sotto il sottofondo.
- **Stato:** strumento in uso.
- **Dove sta:** `/mnt/project-files/audio/prova-ambienti/`. Scheda dalla PR 849.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** provata.
- **Come funziona:** Suono d'ambiente su un bus di prova, registrato insieme all'ambiente e alla musica.
- **Esito:** Dice di quanti dB un suono della scena sta sopra o sotto il sottofondo a 9 m da Wren, per tutte le terre in pochi minuti.

### Suoni del porto che respirano e dipendono dal posto
- **Che cosa fa:** nel porto si sente solo ciò che c'è vicino a Wren, e mare e vento salgono e quasi si spengono invece di restare sempre uguali.
- **Stato:** nel porto di prova. Suoni di base; lo studio del suono è da fare dopo il 1/1/2027.
- **Dove sta:** `src/levels/narrows_porto/harbour_audio.gd`, luoghi e livelli in `data/porto_suoni.json`; prove in `tests/unit/levels/test_harbour_audio.gd` e `tests/integration/levels/test_harbour_play.gd`.
- **Costo:** nessuna texture; non misurato sul processore.
- **Fonte:** inventata, con registrazioni ElevenLabs già nel repo: nessun suono nuovo.
- **Esito in breve:** nessun sottofondo fisso, volumi separati per gruppo
- **Problema:** un letto d'ambiente uguale dappertutto stanca e copre passi e musica.
- **Come funziona:** punti lungo la riva, sulle alture, fra i pini, in cantina, al relitto e a ogni fuoco. Due onde lente di durata diversa muovono il livello (`breath`), così il giro non si ripete a orecchio. Dentro una casa l'aria aperta scende di 15 dB in 0,8 secondi. Di notte il mare è quieto e i gabbiani tacciono. Livelli misurati con la registrazione del gioco, musica spenta: onde e vento fra −33 e −41 LUFS a seconda del posto, tema a circa −33 LUFS quando suona, con 90–180 secondi di silenzio fra una ripresa e l'altra (prima la musica copriva il mare di 35 dB sulla spiaggia).
- **Come si usa:** si aggiunge un punto nel file dei dati. Il campo `gruppo` sceglie il volume delle opzioni (`Sea`, `Gulls`, `Wind`, `Pines`, `Fire`, `Creaks`, `Laundry`, `Cellar`, `Wreck`; la pioggia va su `Rain`). Tutti passano dal bus `Ambience`, che li regola insieme (30/12).
- **Limiti:** i muri non fermano il suono, conta solo se chi ascolta è in una stanza elencata in `chiusi`.

### Passi letti dal nome del pezzo
- **Che cosa fa:** i passi di Wren suonano sabbia, pietra, legno, erba, ghiaia o aghi secondo il pezzo del porto che ha sotto.
- **Stato:** nel porto di prova.
- **Dove sta:** `src/levels/narrows_porto/harbour_floors.gd`, tabella `passi` in `data/porto_suoni.json`.
- **Costo:** un raggio per passo.
- **Fonte:** inventata.
- **Esito in breve:** una tabella sola per 1.687 pezzi
- **Problema:** tutto il porto è un corpo unico con una forma per pezzo: ogni passo suonava come erba.
- **Come funziona:** un raggio trova la forma, la forma porta il nome del pezzo; il nome vince sul materiale dove erba o ghiaia coprono la roccia.
- **Come si usa:** un pezzo nuovo prende il passo del suo materiale; se è coperto da altro si aggiunge il nome in `pezzi`.
- **Limiti:** segue i pezzi, non le macchie dipinte sul terreno.

### Suono agganciato all'onda disegnata
- **Che cosa fa:** contro scogli e banchine si sente ogni onda che si rompe, e sulla spiaggia la risalita sulla sabbia, quando la cresta arriva.
- **Stato:** nel porto di prova.
- **Dove sta:** `src/levels/narrows_porto/harbour_audio.gd` (`wave_due`, `break_spot`), voci `frangenti` e `battigia` in `data/porto_suoni.json`.
- **Costo:** un conto per punto per fotogramma; un lettore per punto.
- **Fonte:** inventata, sulla formula del mare (`harbour_sea.gdshader`, `lapping_at`).
- **Esito in breve:** il botto parte in anticipo di quanto serve al file per arrivare al colpo
- **Problema:** il mare era un giro di 20 secondi senza legame con le onde viste.
- **Come funziona:** l'orologio del mare e la mappa delle onde dicono quando la cresta tocca un punto; il suono parte 0,5-0,7 s prima, con volume secondo l'altezza dell'onda nel suo gruppo.
- **Come si usa:** i punti si cercano da soli vicino a quelli di `mare`; `cerca` e `spazio` li regolano.
- **Limiti:** i sei punti della battigia sono scritti a mano (una prova controlla che siano sul bagnasciuga). Da ascoltare nel gioco.
