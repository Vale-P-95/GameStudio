# Quarto giro in cerca di sprechi nel porto (2/1/2027)

Chiesto da Valerio. Numeri presi in cloud sulla mappa intera; sul PC non è ancora stato misurato niente.

| Cosa | Trovato | Esito |
| --- | --- | --- |
| Memoria all'avvio | 50 espressioni del viso di Wren su 52 non si usano mai: 43 MB | tolte all'importazione, stessa immagine ([scheda](../../TECNICHE.md#solo-le-espressioni-del-viso-che-si-usano)) |
| Errore `uniform_set is null` | lo provocava il banco di misura, che accendeva FSR 2 a porto aperto: le scintille dei camini restavano con un riferimento vecchio | banco corretto, zero errori ([errore](../../errori/E-270102-il-banco-di-misura-accende.md)). Non spiega il crollo in QHD |
| Velo d'acqua | 140 pezzi su 704 lo portano senza potersi bagnare | tolto in prova; guadagno atteso sotto 1 fps, decide il PC ([scheda](../../TECNICHE.md#velo-bagnato-solo-su-chi-si-può-bagnare)) |
| Altre trasparenze | mare 100.000 triangoli, ciglia di Wren 17.000, orli del terreno fino a 42.000 | niente da togliere |
| Terre, creature e personaggi vecchi | il porto non li carica, tranne due uccelli e un'immagine piccola | niente da togliere |
| Immagini del fumo, circa 50 MB | le usa la torre | niente da togliere |
| Mani di Wren | immagini di ruvidità uguali fra loro, 5,6 MB | da fare quando la cartella di Wren è libera |
| Spada e fodero | sei immagini da 4096, 134 MB | si vede: da scegliere con Valerio, con il confronto da vicino |

Togliere il velo del tutto farebbe scendere i triangoli nella vista da 3,07 a 2,29 milioni alla banchina e da 3,40 a 2,85 alla spiaggia: è il massimo che si può
guadagnare da questa strada, e costerebbe il bagnato.

Non guardato: livelli leggeri di rocce di riva, cava e cantina, già stimati poco utili per le ombre ([scheda](../../TECNICHE.md#il-sole-basso-non-ridisegna-ciò-che-è-già-al-buio)).
