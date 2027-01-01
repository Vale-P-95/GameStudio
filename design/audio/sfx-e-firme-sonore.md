# Effetti sonori e firme sonore: Stillmere, Cedar Deep e le mosse di Wren

> **Archiviato il 30/12/2026 (D-099).** Descrive la fase iniziale superata e non fa testo. Oggi vale la [guida ai suoni](guida-prompt-suoni.md).

21 dicembre 2026 · **Proposta, non canone** della sessione Ispirazioni, coerente con `design/audio/direzione-audio.md` (principi, bus, motivi dei tre mostri dello slice, elenco asset M/A/S/C/P/V). Questo file lo estende: dettaglia le firme delle creature di Stillmere e di Cedar Deep, gli effetti per le mosse di Wren (`design/mechanics/meccaniche-di-gioco.md` §3), e dice dove trovare suoni liberi e cosa generare. Nessun suono è stato scaricato o generato.
Skill usate: `audio-design` (bus, varietà con `AudioStreamRandomizer`, loudness), `verifica-fonti` (licenze lette sulle pagine ufficiali), `asset-gen` (descrizione di cosa genera in locale e a che costo), `design-fictional-creature` (come una creatura "suona" dal suo mito).

## 1. Regole per una firma sonora

Ogni creatura ha tre suoni che il giocatore impara a leggere (I-43, I-77):

| Elemento | Cosa è | Perché |
| --- | --- | --- |
| **Radice** | La voce o il materiale che la identifica, sempre presente (respiro, acqua, legno, canto) | Si riconosce a occhi chiusi |
| **Segnale** (*tell*) | Il suono prima di un attacco pericoloso, sempre prima del colpo e mai al posto del segnale visivo | Aiuta chi gioca e chi vede male |
| **Motivo** | Tre o quattro note del tema che ritornano quando la creatura è catturata o placata | Lega il combattimento alla musica |

**Regola del colore dell'attacco:** il bagliore bianco (parabile) ha un suono secco e alto, quello rosso inchiostro (da schivare) uno grave che sale. Vale per tutte le creature, così il giocatore impara una sola regola (meccaniche §3).
**Regola dell'inchiostro:** le magie e gli stati sono sempre carta e inchiostro (cola, penna, strappo): una creatura non ha mai un suono "magico" diverso da questo.
**Varietà:** ogni suono ripetuto ha 3-4 take e variazione di circa un semitono (`AudioStreamRandomizer`).
**Distanza:** ogni creatura ha tre livelli (lontano, medio, vicino) per I-77; il basso di Tarantasio parte molto prima di vederla.

## 2. Mosse di Wren

Wren usa un coltellino da copista e un'arma costruita; i suoni di arma dipendono dalla testa (taglio, punta, botta) e dalla legatura, non dalla famiglia: così il banco armi non obbliga a registrare ogni arma.

| N. | Suono | Take | Descrizione | Sorgente proposta | Priorità |
| --- | --- | --- | --- | --- | --- |
| W-01 | Passi su erba, fango, legno, acqua bassa, pietra, foglie di cedro | 5-6 x 4 | Il cuoio del cappotto fruscia; fango e acqua con "risucchio" | CC0 (Kenney RPG audio per passi; Freesound per il fango) | A |
| W-02 | Sprint, salto basso, scavalco | 3 x 3 | Respiro e stoffa, mai urla | Registrazione propria (stoffa, cuoio) | A |
| W-03 | Schivata (con finestra di 0,25 s) | 3 | Un frusciare breve e secco, la carta del taccuino che sbatte | Registrazione propria | A |
| W-04 | Guardia e parata | 3 + 3 | Guardia: legno sul legno. Parata riuscita: un tocco di campanella di carta e un "tic" (con il lampo bianco) | Registrazione propria, CC0 per il legno | A |
| W-05 | Attacco leggero, pesante (carica e rilascio) | 4 + 3 | Fischio breve; la carica ha un respiro che sale, il rilascio un colpo sordo | CC0 per base, registrazione per la carica | A |
| W-06 | Colpo sul punto giusto | 3 | Schizzo d'oro d'inchiostro: una goccia e un tintinnio, con fermo immagine di 4 fotogrammi (I-50) | Registrazione propria (goccia, vetro) | A |
| W-07 | Fionda: tendere, tiro, impatto | 3 + 3 + 3 | Cuoio che si tende, schiocco, sasso su legno, su pelle, su canna | CC0 (cuoio, schiocco), registrazione | A |
| W-08 | Strumenti: esca, fumo, cetriolo, benda | 3 x 4 | Gesti da un secondo; la benda è carta e stoffa | Registrazione propria | B |
| W-09 | Passage: Bellow (uso e fine), River grip, Marsh breath | 3 x 3 | L'uso è il verso della creatura **in mano a Wren**, più leggero e coperto da fruscio di pagina; la fine è una pagina che si chiude | Generato dal verso della creatura, poi trattato | B |
| W-10 | Catalogue: inizio, interruzione, chiusura della formula | 3 | Una penna che scrive, il suono si ferma se Wren è colpita; alla chiusura la pagina assorbe | Registrazione (penna), mix | A |
| W-11 | Scrittura di una riga, pagina che gira, carta che si strappa (bianco), quaderno apri-chiudi | 3 x 3 + 3 | Suono firma di tutto il gioco | Registrazione propria (carta, penna) | A |
| W-12 | Danno e inchiostro che cola | 3 + 3 | Ferita: un colpo sordo più un "gocciolio" scuro. Vita bassa: respiro corto, un tic di penna | Registrazione propria | A |
| W-13 | Nuoto, remo del barchino, acqua alta e bassa | 3 + 3 + 3 | Stamina doppia in acqua: respiro più pesante | CC0 (acqua), registrazione | B |
| W-14 | Sosta e lettura al rifugio | 2 | Fuoco, carta, un respiro; la musica scende (principio 4) | Registrazione, CC0 per il fuoco | A |
| W-15 | UI: conferma, errore, cambio scheda, mappa | 6 | Pochi, uniformi, tutti carta | Kenney UI audio se la licenza è CC0 (pagina non letta: da verificare), altrimenti registrazione | B |

## 3. Creature di Stillmere

Radici e segnali per le tre creature dello slice, con i motivi già in `direzione-audio.md` (qui si aggiungono i dettagli di produzione). Le altre della terra sono segnate in sintesi per i suoni ambientali (A-01..A-04).

| Creatura | Radice | Segnale d'attacco | Parabile / da schivare | Altri suoni | Produzione |
| --- | --- | --- | --- | --- | --- |
| **Hodag** (ostile, grande) | Respiro roco, legno che scricchiola, due note discendenti | Un respiro lungo e un grattare di zoccolo prima della carica; il bagliore rosso inchiostro è un basso che sale | Carica: schivare. Colpo di spine: parabile | Ruggito (due toni), passi pesanti, spine che si spezzano (parte rompibile), dolore, fuga; il verso è la base di *Bellow* | Verso: **da generare** (miscela di grugnito di animale e legno), poi trattato; passi: CC0 + registrazione; spine: legno spezzato CC0 |
| **Kappa** (ambiguo, piccola) | Acqua, vetro, flauto di canna di tre note | Il piatto che si vuota (acqua che cade) e l'acqua che torna | Presa: da schivare. Inchino: nessun attacco | Verso breve, passetti bagnati, reazione all'inchino (tre note che salgono e scendono, il motivo) | Verso: **da generare** o voce alterata; acqua: CC0 |
| **Tarantasio** (ostile, enorme) | Basso profondo e coro senza parole (fase 3: il coro si apre) | Un'ondata sorda prima di ogni attacco d'acqua; la nebbia gialla ha un sibilo sottile (fase 2) | Morso e coda: da schivare. Nebbia: nessuna parata, si disperde col fumo | Emersione (acqua che si ritira, scricchiolio di canne), transizioni di fase, collasso sulle thin flats | Basso e coro: **da comporre/generare**; acqua: CC0; la parte a basso rischio è l'ambiente |
| **Uomo selvatico** | Voce roca e canto breve | Nessun attacco | | Versi e canti poco parlati, passi nel bosco | Voce: attore o sintesi (decisione aperta) |
| Anguana, rusalka, cuero, kelpie | Acqua e voce umana o animale | Ognuna ha un solo segnale | | Rusalka: canto lontano che si placa con le ghirlande; kelpie: nitrito d'acqua | Dopo lo slice |

**Ambienti:** A-01 palude (insetti, canne), A-02 bosco dell'uomo selvatico (vento, legno), A-03 lago e acque basse, A-04 villaggio (corde, voci lontane senza parole).

## 4. Creature di Cedar Deep

Cedar Deep ha un'identità sonora opposta: verticale, chiusa, con quasi niente cielo. Riferimenti: `design/levels/cedar-deep/cedar-deep-pacing.md` (la domanda di Ḫumbaba come tensione più alta senza colpo, "il suono si ritira", i sette fuochi), `design/art/art-direction.md` (raggi d'oro tra i tronchi).

| Creatura | Via | Radice | Segnale | Suoni | Produzione |
| --- | --- | --- | --- | --- | --- |
| **Ḫumbaba** (ostile, enorme, guardiano) | Prova e patto | Basso largo di legno e vento tra i tronchi; **sette note**, una per splendore, che si spengono una a una (se si usa la forza) | La foresta si ritira nel silenzio: ambiente che cala, poi una nota alta | La domanda: voce profonda e lenta, quasi senza musica; i sette figli come sette piccoli echi | Basso e sette note: **da comporre**; voce: attore o sintesi |
| **Leshy** (ambiguo) | Prova (offerte) | Foglie e voce che sembra venire da ogni parte | Il rumore dietro, poi il silenzio (fa girare in tondo) | Passi che non c'erano, fischio di foglia | Registrazione (fogliame), generato |
| **Curupira** (ambiguo) | Prova | **Imita voci**: suoni familiari (Pim, un richiamo) alterati | Un richiamo sbagliato di una frazione di tono | Imitazione, risata di legno | Generato da voci, poi sporcato |
| **Squonk** (benevolo) | Non si può catturare | Singhiozzo e gocce | Nessuno | Si scioglie in lacrime: una pioggia fine che copre la sua voce | Generato, CC0 per pioggia |
| **Basajaun** (benevolo) | Patto | Fischio lungo, voce larga | Nessuno | Il suo avviso prima di una tempesta: fischio che risuona nei cedri | Registrazione propria (fischio) |
| **Mapinguari** (ostile) | Caccia | Fiato pesante e odore (sibilo di nebbia) | Un grugnito prima della carica | Urlo, passi, tonfo | Generato, CC0 per passi |
| **Volpe a nove code** (ambigua) | Prova | Nove piccoli campanelli di carta, uno per coda | Un tintinnio che si ferma | Risata acuta, passi leggeri | Registrazione (carta), generato |
| **Sasabonsam** (creatura corretta, dipende dalla trama) | Caccia | Ali e catene sulle cime | Un fruscio sopra | Non progettare finché P-07 non si chiude | Rimandato |

**Ambienti di Cedar Deep:** A-C1 foresta fitta (vento in alto, quasi silenzio sotto), A-C2 i raggi d'oro (un tono armonico che compare solo dove cade la luce), A-C3 i sette fuochi (un suono diverso per ogni fuoco), A-C4 il confine dove si taglia (seghe lontane).

## 5. Dove trovare suoni liberi: licenze lette sulle pagine ufficiali (21/12/2026)

| Fonte | Licenza letta | Cosa fare | Note |
| --- | --- | --- | --- |
| **Freesound** (freesound.org) | Esistono suoni CC0, CC-BY e licenza non commerciale. Il FAQ dice che con CC0 si può usare e vendere, senza dire di esserne autore; per scaricare serve un account | Filtrare per **CC0** nell'archivio; accettare CC-BY solo con crediti | Un suono CC0 senza autore tracciabile va comunque registrato |
| **Kenney, RPG Audio** (kenney.nl/assets/rpg-audio) | Pagina letta: 50 file, **CC0**, tag foley, rpg, passi, armi | Passi, colpi, cuoio, armi leggere | Altre raccolte di Kenney (UI audio, digital audio, music jingles, casino audio) risultano in elenco ma **non ho letto la licenza**: da verificare; la pagina `assets` non è accessibile a un lettore automatico |
| **OpenGameArt** | Il FAQ spiega le licenze: CC0 senza crediti; CC-BY con crediti e indicazione delle modifiche; CC-BY-SA e GPL con obblighi sulle opere derivate | Usare solo CC0 per evitare obblighi di crediti e di condivisione | Non è possibile filtrare per licenza dalla pagina letta; controllare la scheda di ogni file |
| **Sonniss GDC** (sonniss.com/gameaudiogdc) | **Non è CC0**: royalty free, uso commerciale, senza crediti; non si possono rivendere o ridistribuire i suoni come libreria; **vietato l'uso per l'addestramento di IA**; ultima edizione letta GDC 2024 (23,5 GB, nove parti) | Ottimo per ambienti e creature, a patto di leggere la licenza | Serve spazio su disco (la cartella di lavoro è limitata) |
| **Pixabay** | Contenuto gratis, senza crediti, modificabile; non si può rivendere "così com'è"; non è CC0 e la licenza completa (condizioni d'uso) è il documento vincolante | Solo per bozze e ambienti, dopo aver letto le condizioni per l'audio | La pagina letta non parla di Content ID né di IA |

Regole: **non usare** sorgenti con licenza non letta; per ogni file scaricato annotare fonte, indirizzo, autore, licenza e data in un file proposto `audio/SOURCES.md`; i suoni creati con IA vanno invece in `assets/ai-generated/AI_ASSET_LOG.md` con il prompt completo.

## 6. Cosa va registrato o generato

| Tipo | Cosa | Come |
| --- | --- | --- |
| **Registrazione propria** (a costo zero) | Carta, penna, inchiostro, cuoio, stoffa, legno, goccia, vetro, fischio, respiro, tintinnio di carta, fuoco | Un'ora con un registratore; è il suono firma e non va comprato |
| **Libreria CC0** | Passi, acqua, legno spezzato, vento, pioggia, insetti, fuoco | Freesound CC0 e Kenney RPG Audio, con registro |
| **Da generare** (voci e versi di creature) | Hodag, kappa, curupira, leshy, mapinguari, versi delle creature minori, basso e coro di Tarantasio, sette note di Ḫumbaba | La skill `asset-gen` dichiara effetti e voci generabili in locale e senza costo (godogen_assets) e musica con Lyria; Lyria o altre API richiedono **budget esplicito di Valerio**. Ogni file va in `AI_ASSET_LOG.md` |
| **Da scrivere con un compositore o con generazione** | Temi di terra, motivi di creatura, strati di combattimento | Decisione aperta per Valerio (compositore o IA) |
| **Voci** | Voce che legge il libro, uomo selvatico, domanda di Ḫumbaba | Decisione aperta: voce umana o sintetica |

## 7. Conteggio e priorità

| Gruppo | Gruppi di suoni | Priorità A | Priorità B-C |
| --- | --- | --- | --- |
| Mosse di Wren (W-01..W-15) | 15 gruppi | 9 | 6 |
| Stillmere: hodag, kappa, Tarantasio, uomo selvatico | 4 creature, circa 26 suoni | tutte e tre | uomo selvatico |
| Cedar Deep | 7 creature, circa 24 suoni | Ḫumbaba e leshy | il resto |
| Ambienti di Cedar Deep | 4 | 2 | 2 |

Totale indicativo oltre al piano dello slice: circa 15 gruppi di Wren, circa 50 suoni di creature, 4 ambienti. Il 70% si ottiene con registrazioni proprie e librerie CC0; il resto va generato.

## 8. Rischi e controlli

- **Licenza non letta o cambiata:** rileggere la pagina di ogni fonte al momento del download e registrare la data.
- **IA e Sonniss:** la licenza vieta l'uso per addestramento; non importare quei file in strumenti che li usano per addestrare.
- **Somiglianza:** i versi delle creature non devono imitare mostri famosi di altri giochi: si ascoltano contro i riferimenti prima di approvarli (Hollow Knight, Monster Hunter, Elden Ring per i versi grandi).
- **Creature che dipendono dalla trama** (sasabonsam corretto): non si progettano ora.
- **Volume:** i suoni delle creature e dei Passage sono in un unico bus SFX con ducking sotto la voce (vedi `direzione-audio.md`).
- **Da decidere con Valerio:** voce umana o sintetica; compositore o IA; budget per generazione.
