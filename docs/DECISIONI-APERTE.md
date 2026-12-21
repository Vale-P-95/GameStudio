# Decisioni aperte per Valerio

21 dicembre 2026 · Raccolte dai documenti della notte, in ordine di urgenza (le prime bloccano più lavoro). Ognuna: opzioni, consiglio, cosa sblocca, dove leggere. Quando ne decidi una, scrivi "D-0NN" in `DECISIONS.md` e togli la riga da qui.

---

## 1. Quale trama (A, B o C)

- **Opzioni:** **A** Il Divoratore (la prima creatura del libro mangia le altre) · **B** Due libri (un re vuole le creature per la guerra) · **C** La cucitura (le ha liberate Wren per errore).
- **Consiglio:** **A con il finale di C** (i Custodi tornano alle loro sorgenti). Seconda scelta: C. B solo se vuoi un nemico umano con cui parlare.
- **Sblocca:** missioni, boss finale, Scrivenhold, trailer di lancio, ruolo di Tessel e Ostrand (domande: "Wren è una pagina" resta? Tessel e Ostrand tengono un ruolo nuovo?).
- **Leggi:** [scelta-trama-sintesi.md](../design/narrative/scelta-trama-sintesi.md) (due minuti), P-07 in [DECISIONS.md](DECISIONS.md).

## 2. Quanto fare con Higgsfield (scope e crediti)

- **Opzioni:** **A** solo la demo (11 creature, circa 360 crediti) · **B** circa 50 creature di ruolo in 3D e le altre come pagine illustrate (circa 1.490) · **C** tutte le 104 in 3D (circa 3.140). Saldo ora: 279,5.
- **Consiglio:** **B**, partendo da A. Se serve ridurre, tagliare B, non A.
- **Sblocca:** tutte le creature oltre lo slice. Senza crediti il lavoro sulle terre si ferma dopo circa 10 creature.
- **Leggi:** [roadmap-produzione.md](roadmap-produzione.md) §5.

## 3. Voce, compositore, budget audio

- **Opzioni:** voce che legge il libro **umana** o **sintetica**; musica da **compositore** o **generata**; budget per generare audio (API come Lyria).
- **Consiglio:** voce umana per Wren e per la lettura (è il suono firma); musica provvisoria generata per il prototipo, compositore più avanti; budget solo per effetti locali gratuiti finché non scegli.
- **Sblocca:** musiche, doppiaggio, teaser, effetti delle creature.
- **Leggi:** [direzione-audio.md](../design/audio/direzione-audio.md), [sfx-e-firme-sonore.md](../design/audio/sfx-e-firme-sonore.md).

## 4. Nomi: titolo, Wren e termini

- **Opzioni:** tenere **The Last Word of the Bestiary** e Wren (nessun omonimo su Steam) o cambiare. Se la parola "Bestiary" confonde con i giochi di raccolta, alternativa: **The Binder's Bestiary**. Confermare **Inkwell** per le sorgenti. Redactor, Chancery e la moneta "chancery marks" aspettano la trama.
- **Consiglio:** tenere titolo e Wren, confermare Inkwell, rimandare il resto alla scelta del punto 1.
- **Sblocca:** pagina Steam, teaser, testi in inglese, copioni.
- **Leggi:** [glossario.md](glossario.md) §7, [pitch.md](pitch.md).

## 5. Genere e pronomi di Wren

- **Opzioni:** pronomi fissi (lui o lei) · neutri (they) · scelta del giocatore.
- **Consiglio:** neutro o scelta del giocatore, coerente con "aspetto scelto dal giocatore" e con la variante H (D-047). Nei testi italiani si usa già la forma neutra.
- **Sblocca:** dialoghi, doppiaggio, localizzazione.
- **Leggi:** [glossario.md](glossario.md) §6 (incoerenza 6).

## 6. Makara a Stillmere e selkie al Floe

- **Opzioni:** (a) aggiungere il **makara** (benevolo, prova) come guardiano del lago a Stillmere, o la **naga** se serve più grande; (b) spostare la **selkie** dai Narrows al Floe, dove oggi ci sono solo ostili.
- **Consiglio:** sì a entrambe: Stillmere insegna i verbi e le manca una prova benevola; il Floe ha come tema la doppia natura.
- **Sblocca:** bestiario, schede delle terre, concept delle due creature.
- **Leggi:** [audit-coerenza.md](../design/bestiary/audit-coerenza.md) §2.

## 7. Quando aprire la pagina Steam "Coming Soon"

- **Opzioni:** aprire dopo lo slice (obiettivo Next Fest di **ottobre 2027**) · rimandare fino alla Beta come da ROADMAP · puntare a giugno 2027 (registrazione entro il 25 aprile, poco realistico).
- **Consiglio:** decidere a fine M1 (slice giocabile), non prima: con una pagina pubblica servono trailer e screenshot veri.
- **Sblocca:** marketing, wishlist, calendario della demo. La pubblicazione resta in pausa (D-003).
- **Leggi:** [roadmap-produzione.md](roadmap-produzione.md) §2, [ROADMAP.md](ROADMAP.md) fase 6.

## 8. Politica sull'IA per Steam e marketing

- **Opzioni:** dichiarare tutto (creature, immagini, audio generati) e tenere il registro completo · dichiarare solo ciò che finisce nel gioco.
- **Consiglio:** dichiarare tutto e tenere `AI_ASSET_LOG.md` aggiornato; le regole Steam vanno riverificate quando c'è la pagina.
- **Sblocca:** questionario IA, uso dei clip Higgsfield nel teaser.
- **Leggi:** [trailer-stillmere-60s.md](marketing/trailer-stillmere-60s.md) (principi), `AI_ASSET_LOG.md`.

## 9. Branch `claude/*` già uniti (P-05)

- **Cosa:** cancellarli da GitHub o dal PC; le sessioni cloud non possono.
- **Consiglio:** farlo con un clic dopo il merge delle PR in corso. I branch senza PR vanno guardati a mano.
- **Leggi:** P-05 in [DECISIONS.md](DECISIONS.md).

## 10. Domande di dettaglio (quando c'è tempo)

| Tema | Domanda | Consiglio | Dove |
| --- | --- | --- | --- |
| Eight Vales | Troppi grandi alati: tenere Simurgh e uno solo tra grifone e Anzû | Sì | [audit-coerenza.md](../design/bestiary/audit-coerenza.md) §3 |
| Hollow Plains | Haetae e qilin insieme solo se le prove sono diverse | Sì, già distinte | idem |
| Cedar Deep | Una terra dura 110-125 minuti? Gli inkwell minori salvano? La tempesta cade qui o nella prima terra giocata? | Sì ai 110-125; inkwell minori solo come landmark | [cedar-deep-pacing.md](../design/levels/cedar-deep/cedar-deep-pacing.md) |
| Ciclo giorno-notte | Nel gioco completo? (conflitto con D-032, solo scene scritte) | No, restare con i preset di scena | I-20 in [IDEAS.md](IDEAS.md) |
| Cedar Deep | Tenere curupira e basajaun come incontri facoltativi (non sono nello script)? | Sì: il curupira insegna a non fidarsi delle voci, il basajaun lega la tempesta a una creatura che avvisa | [incontri-cedar-deep.md](../design/mechanics/incontri-cedar-deep.md) §4-5 |
| Ḫumbaba | Resolve doppia rispetto alla tabella (1120 invece di 560) per i sette fuochi? | Sì: la forza resta la via lunga, il racconto la accorcia del 60% | idem §6 |
| Ḫumbaba | Nome del Passage: *Keeper's ward* (protegge nel patto, spaventa nella forza)? | Sì | idem §6 |
| Terra senza trama | Dove mettere un Custode "senza terra" | Riserva per le secondarie | [audit-coerenza.md](../design/bestiary/audit-coerenza.md) |

## 11. Lingua sorgente dei testi e lingue al lancio

- **Opzioni:** testi scritti in inglese come lingua sorgente, italiano come prima traduzione · restare in italiano e tradurre in inglese prima del vertical slice. Per il lancio: EN + IT per la demo, poi ZH-Hans, RU, ES (dati Steam ottobre 2026: EN 39,04%, ZH-Hans 21,98%, RU 10,14%, ES 4,83%) e le altre da verificare.
- **Consiglio:** sorgente in inglese, chiavi stabili, PO; allargare le lingue solo dopo aver visto il conteggio parole del Bestiario.
- **Sblocca:** chiavi di traduzione nel prototipo, budget di traduzione.
- **Leggi:** [localizzazione.md](tech/localizzazione.md).

## 12. Terrain3D: restare sulla 1.1.0 o passare alla 1.2.0

- **Opzioni:** restare sulla 1.1.0 del repo (la documentazione letta descrive la 1.2.0, i nomi delle proprietà possono differire) · aggiornare l'addon con una prova a parte nel prototipo.
- **Consiglio:** restare sulla 1.1.0 fino alla fine del vertical slice, salvo un problema bloccante; aggiornare solo con una prova e le misure di prestazioni.
- **Sblocca:** impostazioni di vegetazione e collisione del terreno.
- **Leggi:** [ottimizzazione-godot-gtx1660.md](tech/ottimizzazione-godot-gtx1660.md) §0 e §9.

## Già chiuse (non servono più)

P-01 (annotare rende più vera una creatura): superata da D-046. Nome arena di Tarantasio: ora **The Sink**. Passage e Warden nei testi italiani: applicati (PR 153).
