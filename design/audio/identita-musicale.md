# Identità musicale: un solo gioco, otto brani riconoscibili

26 dicembre 2026. Nasce dalla richiesta di Valerio (26/12): visione d'insieme sui brani, perché non sembrino di giochi diversi, ma ognuno riconoscibile e ben caratterizzato. Metodo approvato da Valerio: prompt ottimizzato più il filmato delle tavole. Le scelte musicali di questa pagina sono di Claude e si correggono dopo l'ascolto.

Completa [direzione-audio.md](direzione-audio.md). Prompt e misure: [`assets/ai-generated/prompts/`](../../assets/ai-generated/prompts/).

## Che cosa resta uguale in tutti i brani

Parte dai due brani scelti da Valerio: Stillmere (nel gioco) e Cedar Deep.

| Costante | Regola | Perché |
| --- | --- | --- |
| **Firma melodica** | Cinque note che salgono di due gradi e tornano al punto di partenza. **Dal 26/12 è un cenno, non il tema:** al massimo all'inizio e alla fine, e non in tutte le terre (non a Floe). Ripetuta in ogni brano li rendeva uguali | A Cedar Deep si misura così (La, Si, Do, Si, La); il tema di Stillmere è stato chiesto con cinque note che salgono e ricadono. Negli altri è scritta nel prompt; se si riconosce lo dice l'ascolto |
| **Gruppo** | Pochi strumenti acustici, sempre con violoncello e contrabbasso | È la voce comune: cambia il solista, non il gruppo |
| **Sala** | La stessa sala di legno, calda e vicina | Unisce timbri lontani tra loro |
| **Tonalità** | Minori vicine: Re, La, Mi, Si | Si passa da una terra all'altra senza urti |
| **Misura** | Musica rada, dinamica morbida, spazio per passi e voci | I-40 |
| **Fuori** | Sintetizzatori, batteria moderna, orchestra epica, voci e cori | Il coro resta a Tarantasio |

## Che cosa distingue ogni brano

Ogni terra ha un solista, un passo e un gesto che nessun'altra usa come protagonista.

| Brano | Solista | Passo | Gesto riconoscibile | Che cosa racconta |
| --- | --- | --- | --- | --- |
| **Stillmere** (nel gioco) | Arpa, risposta del flauto di canna | 3/4, 66 | Note che cadono come acqua | Nebbia e una lanterna |
| **Cedar Deep** (scelto) | Violoncello grave | 4/4, 60 | Colpi di legno lontani | Un guardiano temuto che fa il suo dovere |
| **Hollow Plains** | Violino popolare | 6/8 lento, 72 | Una melodia che ondeggia larga | La gentilezza di chi non c'è più |
| **Eight Vales** | Salterio pizzicato, flauto di legno | 4/4, 88 | Giri di otto note | Bellezza che nasconde un patto crudele |
| **The Narrows** | Organetto e ghironda che si rispondono | 6/8, 92 | Due voci ai due lati, poi insieme | Due rive che si ritrovano |
| **The Floe** (nuova versione) | Armonica a bicchieri e clarinetto basso | 5/4, 56 | Una voce altissima e una bassissima | Un essere che è due cose |
| **Scrivenhold** | Clavicembalo e archi pizzicati | 4/4 esatto, 76 | Orologio e penne, senza respiro | L'ordine che ammala |
| **Combattimento** | Violoncelli ostinati e ghironda | 4/4, 120 | Tamburi di legno e di pelle | Il doppio esatto di Cedar Deep: pericolo, mai trionfo |

Il combattimento vale per tutte le terre, quindi usa solo gli strumenti del gruppo comune.

## Stato al 26/12/2026

| Brano | Tonalità | Stato |
| --- | --- | --- |
| Stillmere | Re minore | nel gioco; versione B chiesta da Valerio per confronto |
| Cedar Deep | La minore | scelto, nel gioco |
| Hollow Plains | Mi minore | scelto, nel gioco |
| Eight Vales | Si minore | versione A scelta da Valerio, nel gioco |
| Narrows | Re minore | scelta la versione ripulita di 35 s, nel gioco |
| Floe | Mi minore | nel gioco in via provvisoria: troppo simile a Cedar Deep (Valerio), si rifà con un prompt nuovo |
| Scrivenhold | Si minore | da rifare: ripete sempre le stesse note. Nuovo prompt con una melodia diversa per ogni scena |
| Combattimento | La minore | va bene per ora, Valerio lo riprende più avanti; serve anche un sistema che lo faccia partire |

## Metodo

1. Sei tavole approvate della terra diventano un filmato di **60 secondi**: `tools/audio/music_film.py`. Con filmati più lunghi il modello ha lasciato buchi muti.
2. Prompt compatto: tonalità, passo, strumenti, firma melodica con le note, gesto riconoscibile, sviluppo, umore, sala. Il gruppo suona dal primo all'ultimo secondo.
3. Una sola generazione (`generations_count: 1`), poi misure con `tools/audio/music_measure.py`. Lo strumento segnala fruscio e buchi muti secondo per secondo. Le misure non sostituiscono l'ascolto di Valerio.
4. Per il gioco: coda muta tagliata, volume a -20 LUFS come il tema di Stillmere, Ogg Vorbis.
5. Un brano per terra deve cambiare: scene diverse per strumento, registro e forza. Anche la melodia cambia: la firma di cinque note si sente all'inizio e alla fine, non in ogni frase (Scrivenhold, primo giro: «sempre le stesse note»).
6. Prima di scrivere un prompt si confronta con quelli già scelti: solista, registro, misura, passo e disegno della melodia devono essere diversi. Due archi gravi e lenti con la stessa firma suonano uguali (Cedar Deep e Floe).
7. La pagina d'ascolto ha sempre la casella Tieni, le note per brano e il pulsante per copiare le scelte (richiesta di Valerio, 26/12).
