# Guida ai suoni: scegliere, generare, controllare

Aggiornata al 30/12/2026. Lo standard di un buon suono e del suo prompt è in [REGOLE](../../docs/REGOLE.md) §2.7. Qui c'è il procedimento: quando generare, con quale strumento, come lavorare il file e quando accettarlo.

> **Che cosa vale oggi.** Il gioco attuale è The Narrows: mare, vento, legno, corda, pietra, fuoco e i movimenti di Wren. Regole di posa e volumi del porto sono nel ramo del gioco, `claude/project-thread-so3ybj` (`src/levels/narrows_porto/data/porto_suoni.json`). Gli altri documenti di questa cartella descrivono in gran parte la fase iniziale e non fanno testo.

## 1. Prima di generare

1. **Si ascolta e si misura ciò che c'è già.** Un suono che non convince in gioco può essere sano e usato male. È successo con la gru: un file di 1,3 s veniva fatto ripartire 9 volte al secondo, e lo scatto vero non arrivava mai.
2. **Si trova la causa.** Ognuna ha un rimedio diverso.

| Che cosa si sente | Causa probabile | Rimedio |
| --- | --- | --- |
| Il suono è tagliato o ridotto a un ticchettio | Riparte prima di arrivare al punto forte | File più corto con attacco immediato, oppure meno ripetizioni |
| Sempre uguale | Una sola presa | Varianti (§5) |
| Cupo, senza materia | Manca energia sopra 1 kHz: nei nostri passi su pietra il 99% stava sotto 0,8-1,4 kHz | Nuove prese, chiedendo la parte secca: tacco, graniglia, scheggia |
| Staccato da ciò che si vede | Il suono non parte con l'evento | Agganciarlo all'evento nel codice |
| Fuori posto | È preso in prestito da un altro oggetto | Suono proprio |
| Non si sente, o copre tutto | Volume o distanza | Mix, non un file nuovo |

3. **Si scrive la scheda del suono:** evento che lo fa partire, che cosa deve capire il giocatore, quante volte al minuto si sente, distanza massima, suoni che ha intorno, gruppo di volume.

**Esempio.** *Passo sul pontile. Parte quando il piede tocca. Dice "legno vuoto sotto di te". Circa 100 volte al minuto camminando, quindi varianti e volume basso. Vicino. Sta sopra il mare e sotto la spada. Gruppo Steps.*

## 2. Quale strumento

| Che cosa serve | Strumento | Limiti noti |
| --- | --- | --- |
| Effetti brevi, passi, meccanismi, onde singole, ambienti | ElevenLabs `eleven_text_to_sound_v3` | Da 0,5 a 30 s, prompt fino a 450 caratteri, opzione per il ciclo continuo; non accetta immagini |
| Suono legato all'aspetto di un soggetto o di un luogo | Higgsfield `seed_audio`, con una immagine allegata | Nasce per la voce: può leggere il prompt ad alta voce. Il costo cresce con la lunghezza del testo |
| Effetto senza immagine, in alternativa | Higgsfield `mirelo_text_to_audio` | Non accetta immagini |
| Musica di un luogo | ElevenLabs `eleven_video_to_music_v1`, da un filmato delle tavole | Metodo e limiti nella [scheda](../../docs/tecniche/suono.md#musica-dal-filmato-delle-tavole) |
| Varianti di un suono già approvato | Lavorazione del file stesso: altezza, durata, sovrapposizione | [Scheda](../../docs/tecniche/suono.md#varianti-ricavate-dal-suono-che-piace). Un prompt nuovo cambia carattere |

Limiti di ElevenLabs riletti il 30/12/2026; `seed_audio` e `mirelo` provati a dicembre. Modelli e prezzi cambiano: prima di ogni lotto si leggono i parametri e il preventivo, che si comunica a Valerio. I costi non si scrivono qui.

**Impostazioni che hanno funzionato** con `eleven_text_to_sound_v3`: aderenza al prompt 0,5-0,6 per passi e onde, 0,7 per uno scatto secco; durata poco più lunga dell'evento.

## 3. Il prompt

Struttura in REGOLE §2.7. In 450 caratteri entra tutto solo se si scrive nell'ordine giusto:

1. **Numero e soggetto:** `One single footstep of a leather boot on...`
2. **Che cosa si sente, nell'ordine in cui accade:** attacco, corpo, coda.
3. **Timbro:** che cosa deve essere chiaro e che cosa non deve prevalere.
4. **Ripresa:** vicina o lontana, asciutta o con ambiente.
5. **Esclusioni:** solo quelle probabili per quel suono.

**Prompt riusciti, scelti da Valerio il 30/12/2026**

```text
One single footstep of a leather boot on a dry rough stone quay: sharp clear heel click first, then sole slap and crisp grit crunching on the rock, bright detailed highs, little low end. Realistic foley, very close, dry, outdoors, instant attack, one step only, no music, no voice.
```

```text
One single hard click of a ratchet pawl dropping onto a tooth of a big old wooden crane winch with an iron pawl: immediate sharp clack of iron on oak, very short body, no ringing, no squeak. Dry close isolated game SFX, instant attack, one click only, no music, no voice.
```

**Prompt scartati, e che cosa correggere**

| Richiesta | Difetto | Correzione da provare |
| --- | --- | --- |
| Onda che sale sulla sabbia, "soft", "gentle", "thin", "tiny" | L'evento non si riconosce | Tre tempi netti: tonfo, risalita, ritiro; "clear beginning and end" |
| Casotto della gru che ruota, "heavy", "iron collar squeal" | Sembra una gru meccanica | Dire chi lo muove e con che cosa: spinto a mano, solo quercia e canapa; escludere motore, ingranaggi, metallo |

Da qui due regole pratiche. **La sorgente si descrive con l'azione che la muove**, perché "gru" o "macchina" portano suoni moderni. **Un suono delicato ha bisogno di eventi, non di aggettivi deboli.**

Con `seed_audio` il prompt comincia da `Sound effect only, wordless, no speech, no narration, no music.` e resta intorno ai 400 caratteri.

## 4. Lavorazione del file

1. Si conserva l'originale e si lavora su una copia.
2. Si toglie il silenzio iniziale, così il suono parte con l'evento, e si sfuma la coda.
3. **Mono** a 44,1 kHz per ciò che ha un posto nel mondo, **stereo** per ambienti senza direzione e musica.
4. Si porta il volume a quello della famiglia:
   - **sopra 0,4 s** si confronta il volume percepito (LUFS);
   - **sotto 0,4 s** la misura LUFS non è valida e può dare -70: si confronta il picco e poi si decide in gioco.
5. Per un gesto si annota dove cade il punto più forte e lo si allinea al contatto dell'animazione.
6. Nome secondo REGOLE §3.3, prompt e licenza nel registro degli asset.

**Volumi di partenza**, misurati su suoni già accettati:

| Famiglia | Valore |
| --- | --- |
| Passi | picco -12 dBFS |
| Schivata, fendente | picco -9 dBFS |
| Gesti di lavoro | da -29 a -37 LUFS, secondo il peso |
| Mare e vento, in gioco | da -33 a -41 LUFS, secondo il posto |
| Tema musicale, in gioco | circa -33 LUFS, con 90-180 s di silenzio fra una ripresa e l'altra |
| Partita intera, 2-5 minuti registrati | -24 LUFS ± 2, picco reale sotto -1 dBTP |

I volumi si regolano per gruppo (mare, vento, passi, fuochi e gli altri del porto): un gruppo troppo forte si abbassa lì, senza rifare i file.

## 5. Varianti e ripetizione

| Quanto spesso si sente | Prese minime |
| --- | --- |
| Di continuo: passi, pioli, scatti | 4 (REGOLE §2.7), meglio 6-8 **(proposta)** |
| Spesso: spada, atterraggio, presa | 4 |
| Ogni tanto: porta, corno, tuffo | 1-2 **(proposta)** |
| Ambiente continuo | 1 ciclo, con livello che sale e scende; dove lo si sente a lungo, 2 cicli di durata diversa **(proposta)** |

La stessa presa non suona mai due volte di seguito. Le varianti cambiano nel dettaglio, non nel materiale: se una sembra un'altra scarpa o un'altra pietra, si toglie.

Un ambiente non riempie tutto: ogni suono ha un punto nel mondo e una distanza, e fra un evento e l'altro c'è silenzio.

## 6. Controllo e scelta

| Fase | Che cosa si controlla | Passa se |
| --- | --- | --- |
| File | Durata, picco, inizio, coda, parlato | Durata richiesta, nessuna distorsione o voce, attacco immediato. Un file molto più lungo del richiesto di solito contiene parlato |
| Confronto | Accanto alla presa attuale e, quando c'è, a una registrazione vera | È più riconoscibile o più ricco, senza cambiare materiale |
| Ascolto | Pagina con le prese numerate, scelta di Valerio | Ha scelto le prese da tenere |
| In gioco, da vicino | Il gesto ripetuto per un minuto | Nessuna ripetizione evidente, suono e contatto coincidono |
| In gioco, con tutto acceso | Mare, vento, musica e meteo attivi | Si capisce che cosa succede senza guardare e non copre ciò che conta di più |
| Mezzi diversi | Cuffie e altoparlanti piccoli | Il suono si riconosce in entrambi: se è solo sotto i 100 Hz sui piccoli sparisce |

**Quando due suoni si coprono** si dà la precedenza in quest'ordine **(proposta)**: pericolo e colpi, azioni di Wren, oggetti che si usano, voci del luogo, ambiente, musica.

Le misure trovano i guasti, non dicono se un suono è bello: chi non ha potuto ascoltare lo dichiara. Il giudizio finale è di Valerio.

## 7. Che cosa manca nel porto

Stato e priorità sono nella pagina [interfaccia e audio](../../docs/stato/interfaccia-audio-gioco.md).
