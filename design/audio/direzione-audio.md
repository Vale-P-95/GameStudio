# Direzione audio e asset audio dello slice di Stillmere

> **Archiviato il 30/12/2026 (D-099).** Descrive la fase iniziale superata e non fa testo. Oggi vale la [guida ai suoni](guida-prompt-suoni.md).

21 dicembre 2026 · **Proposta, non canone.** Nessuna sessione Audio esiste ancora: il documento nasce dalla sessione Ispirazioni e vale finché Valerio o una sessione Audio non lo correggono. Fonti: idee I-10, I-11, I-31, I-40, I-41, I-42, I-43, I-77, I-78 in [IDEAS.md](../../docs/IDEAS.md), note di [market-notes.md](../../docs/market-notes.md), stile in `design/art/art-direction.md`, livello in `design/levels/stillmere/`.

Skill usata: `audio-design` (bus, decibel, ducking, loudness, musica adattiva, varietà degli effetti). La parte tecnica è lì; qui ci sono le scelte di gioco.

## Cosa fanno gli altri giochi (sintesi)

- **Tunic, Kena, Hollow Knight, Spiritfarer:** colonna sonora citata come prima lode nelle recensioni. Un tema riconoscibile per luogo e momenti di silenzio contano più della quantità di brani.
- **Zelda BotW:** musica rada in esplorazione, il mondo fa il resto. Costa poco e dà respiro.
- **Shadow of the Colossus, Hollow Knight:** il grande avversario si annuncia con il silenzio, poi la musica parte al contatto.
- **Final Fantasy:** leitmotiv legato a personaggi e luoghi, che torna in forme diverse.
- **Sekiro, Elden Ring:** il suono che precede un attacco pericoloso insegna a reagire, e aiuta chi non vede bene.
- **Bastion:** una sola voce che racconta e commenta. Un attore, tanta identità.

Sono impressioni dalla memoria, non ascolti analizzati: vanno confrontate con ascolti veri prima di fissare i temi.

## Principi per questo gioco

1. **Il suono firma è la pagina.** Carta che si gira, penna che scrive, inchiostro che cola, carta che si strappa dove una pagina è tagliata. Sono le stesse quattro famiglie di suono ovunque (UI, Catalogue, Passage, pagine bianche sul corpo, I-39).
2. **Musica rada in esplorazione** (I-40): pochi brani brevi che partono ogni tanto, il resto è ambiente. In combattimento la musica entra a strati.
3. **Un tema per terra, a strati che si completano con la pagina** (I-11): pochi strumenti con la pagina Catalogued, più strumenti con Annotated, tutti con Rewritten. Nello slice solo il primo stato.
4. **Silenzio prima del Warden e dopo la formula** (I-10, I-78): il mix cala, si sente solo la carta.
5. **Il grande avversario si sente prima di vederlo** (I-77): un basso unico e riconoscibile che cresce con la vicinanza.
6. **Ogni attacco pericoloso ha un suono prima del colpo** (I-43), più il segnale visivo, mai al posto suo.
7. **Una sola voce che legge il libro** (I-41), con creature benevole che parlano in versi e canti (I-31).
8. **Poca musica da produrre.** Per un solo sviluppatore la lode di arte e musica (market-notes) si ottiene con coerenza e pochi brani curati, non con ore di partitura.

## Strumenti proposti per Stillmere

Stillmere è una pianura paludosa con nebbia e barcaioli (vedi `design/levels/stillmere/`). Proposta, da rivedere con Valerio:

| Ruolo | Strumento | Perché |
| --- | --- | --- |
| Base dell'esplorazione | Arpa o cetra a pizzico, con lunghi riverberi | Suono di acqua e nebbia, poche note |
| Colore popolare | Flauto di canna e ghironda (hurdy-gurdy), uno per volta | Evoca i barcaioli senza citare un popolo reale |
| Profondità | Contrabbasso con archetto e un coro basso senza parole | Per il basso dell'avversario e per Tarantasio |
| Percussioni | Legno, corde pizzicate, battito su cassa di barca | Nessuna batteria: il combattimento si regge su ritmi di legno |
| Pagina e libro | Carta, penna, inchiostro registrati dal vero | Suono firma (principio 1) |

Le altre sei terre avranno la loro palette dopo le sette terre di `art-direction.md`; il tema di Stillmere va scritto come caso di prova.

## Motivi per le tre creature dello slice

| Creatura | Famiglia sonora | Motivo | Segnale prima dell'attacco |
| --- | --- | --- | --- |
| Hodag | Legno e basso, ritmo pesante in tre tempi | Due note discendenti, ripetute, con un colpo di legno | Un respiro roco prima di ogni carica |
| Kappa | Acqua e vetro, flauto di canna | Tre note che salgono e scendono come l'inchino | Il suono del piatto che si svuota e quello dell'acqua che torna |
| Tarantasio | Basso profondo e coro, acqua bassa | Una nota lunga che cala di tono, con il coro che si apre in fase 3 | Un'ondata sorda prima di ogni attacco d'acqua |

Il tema di terra ha il colore della palude; i motivi delle creature si aggiungono come strato, non come brano a parte.

## Mix e specifiche (da `audio-design`)

- **Bus:** `Master ← Music ← MusicDuck`, `SFX`, `Ambience`, `UI`, `Voice`. Cursori in decibel con curva al quadrato, muto a zero. Nessun suono su Master.
- **Loudness:** circa -24 LUFS integrati (±2) per PC e TV, true peak non oltre -1 dBTP. Misura su una cattura di 2-5 minuti di partita con `ffmpeg ebur128`.
- **Prima misura (21/12/2026):** tre catture di 45 secondi nel campo di prova, una per creatura, con tema e palude. Prima: hodag -18,9, Kappa -21,6 (tranquillo), Tarantasio -18,6 LUFS. Dopo aver abbassato tema, palude e versi di 4 dB (7 per il Tarantasio): -23,0, -23,8 (in lotta) e -22,0 LUFS, picco massimo -1,6 dBFS. Mancano passi, colpi e voce: quando arrivano, si rimisura su una partita di 2-5 minuti.
- **Ambiente sotto tutto (27/12/2026, dopo la prova di Valerio nel gioco):** la bus Ambience ha un taglio di -6 dB (`Trim`), il letto di ogni terra suona a -9 dB, nessun punto sonoro supera -6 dB (`LandSpot.CEILING_DB`) e i suoni singoli stanno 4 dB più indietro e riposano il doppio. Lo stesso tetto vale per mestieri degli abitanti e animali piccoli.
- **Ducking:** la musica scende quando parla la voce. Compressore con sidechain sulla bus Voice, rilascio 300-500 ms.
- **Musica adattiva:** `AudioStreamInteractive` con file Ogg Vorbis (solo Ogg e MP3 portano `bpm` e `bar_beats`) e stati esplorazione, studio, combattimento.
- **Effetti ripetuti:** `AudioStreamRandomizer` con 3-4 take e variazione di tono di circa un semitono.
- **Accessibilità:** sottotitoli con descrizione dei suoni importanti, cursori separati per Musica, Effetti, Voce e Ambiente, audio mono opzionale (vedi la nona tornata di IDEAS.md).

## Asset audio necessari allo slice

Numeri stimati per un solo slice di 60-90 minuti. Priorità: **A** serve per giocarlo, **B** serve per la rifinitura, **C** si può rimandare.

| ID | Asset | Quantità | Priorità | Note |
| --- | --- | --- | --- | --- |
| M-01 | Tema Stillmere (esplorazione) | 1 brano, 3 loop da 2-3 min | A | Rado, arpa e flauto, lunghi silenzi |
| M-02 | Tema del rifugio e della lettura | 1 loop da 2 min | A | Il più semplice, voce e arpa |
| M-03 | Tema dello studio (tracce) | 1 loop da 1-2 min | B | Poche note, tensione bassa |
| M-04 | Strato combattimento hodag | 1 strato (più stinger) | A | Legno e basso, entra a strati |
| M-05 | Motivo e strato del kappa | 1 motivo, 1 strato | B | Flauto e acqua, tre note |
| M-06 | Tarantasio in 3 fasi | 1 brano a 3 strati | A | Basso e coro che si apre in fase 3 |
| M-07 | Stinger di catalogazione | 1 | A | Poche note, poi silenzio (I-78) |
| M-08 | Scena finale dello slice | 1 brano breve | B | Dipende dalla trama, ora in revisione |
| A-01 | Ambiente della palude (giorno) | 1 loop da 2 min | A | Insetti, canne, acqua bassa |
| A-02 | Ambiente del bosco dell'uomo selvatico | 1 loop | A | Vento, legno, uccelli radi |
| A-03 | Ambiente del lago e dell'acqua bassa | 1 loop | A | Acqua, nebbia, barche lontane |
| A-04 | Ambiente del villaggio dei barcaioli | 1 loop | B | Corde, legno, voci lontane senza parole |
| A-05 | Ambiente dell'Archivio | 1 loop | B | Silenzio, carta, polvere |
| S-01 | Passi su 5 superfici (erba, fango, legno, acqua bassa, pietra) | 5 x 4 take | A | AudioStreamRandomizer |
| S-02 | Schivata, parata, colpo leggero, colpo pesante | 4 x 3 take | A | Il parabile ha un suono diverso dallo schivabile |
| S-03 | Colpo sul punto giusto (schizzo dorato, I-50) | 3 take | A | Con fermo immagine di 4 fotogrammi |
| S-04 | Rottura della parte rompibile | 2 | B | Una per creatura |
| S-05 | Catalogue: inizio, interruzione, chiusura della formula | 3 | A | Si ferma se colpito |
| S-06 | Pagina: si gira, si scrive la riga, si strappa (bianco) | 3 x 3 take | A | Suono firma, anche per I-39 |
| S-07 | Quaderno: apri, chiudi, segnalibro | 3 | B | UI del libro |
| S-08 | Nuoto, remo del barchino | 2 | B | Se il barchino resta nello slice (I-45) |
| S-09 | Uso della benda, esca | 2 | B | Gesto di circa 1 secondo (I-51) |
| S-10 | UI: conferma, errore, cambio scheda, mappa | 6 | B | Pochi, uniformi |
| C-01 | Hodag: ruggito, respiro, 3 segnali d'attacco, passi, dolore, fuga | 9 | A | Include il segnale d'attacco (I-43) |
| C-02 | Kappa: verso, piatto che si svuota, reazione all'inchino, acqua | 5 | A | Legato al patto |
| C-03 | Tarantasio: basso firma, 3 segnali, emersione, transizioni di fase | 8 | A | Il basso si sente da lontano (I-77) |
| C-04 | Uomo selvatico: versi e canti | 4 | B | Poche parole nel testo (I-31) |
| P-01 | Passage Bellow e River grip: uso e fine | 4 | B | Marsh breath solo sulla pagina |
| V-01 | Voce che legge il libro: tre pagine e le righe viste | circa 40 righe | A | Un attore o una voce di sintesi (I-41), controllare con I-31 |
| V-02 | Voci di Pim e dei barcaioli | 10-15 righe | C | Per ora solo testo |

Totale indicativo: 8 musiche, 5 ambienti, circa 25 gruppi di effetti, 26 suoni di creature e Passage, 40-55 righe di voce.

## Produzione e rischi

- **Strumenti consigliati:** la skill `asset-gen` genera effetti e voci in locale e gratis (godogen_assets) e musica con Lyria, ma solo con budget esplicito di Valerio. Ogni file generato va registrato in `assets/ai-generated/AI_ASSET_LOG.md` con il prompt completo (regola di Valerio) e conta per la dichiarazione dell'uso di AI su Steam.
- **Dove vanno i file:** `audio/music`, `audio/ambience`, `audio/sfx`, `audio/voice`; nomi come in `.claude/rules` e `audio/README.md`.
- **Rischio principale:** ritmo di produzione dell'audio in mano a un solo sviluppatore. Mitigazione: tenere A in tre settimane, rimandare tutto il resto.
- **Rischio di somiglianza:** i leitmotiv e il basso dell'avversario non devono imitare temi famosi; si scrivono da zero e si controllano all'ascolto.
- **Da decidere con Valerio:** voce umana o sintetica per la lettura; se l'audio dello slice si fa con AI o con un compositore; se Stillmere resta il caso di prova per le palette.
