# Quarto giro in cerca di sprechi nel porto (2/1/2027)

Chiesto da Valerio. Numeri presi in cloud sulla mappa intera, salvo dove è scritto PC.

| Cosa | Trovato | Esito |
| --- | --- | --- |
| Memoria all'avvio | 50 espressioni del viso di Wren su 52 non si usano mai: 43 MB | tolte all'importazione, stessa immagine; PC: 41 MB in meno ([scheda](../../TECNICHE.md#solo-le-espressioni-del-viso-che-si-usano)) |
| Errore `uniform_set is null` | lo provocava il banco di misura, che accendeva FSR 2 a porto aperto: le scintille dei camini restavano con un riferimento vecchio | banco corretto, zero errori anche sul PC ([errore](../../errori/E-270102-il-banco-di-misura-accende.md)). Non spiega il crollo in QHD |
| Velo d'acqua | 140 pezzi su 704 lo portano senza potersi bagnare | provato e scartato: nessun guadagno sul PC ([scheda](../../TECNICHE.md#velo-bagnato-solo-su-chi-si-può-bagnare)) |
| Altre trasparenze | mare 100.000 triangoli, ciglia di Wren 17.000, orli del terreno fino a 42.000 | niente da togliere |
| Terre, creature e personaggi vecchi | il porto non li carica, tranne due uccelli e un'immagine piccola | niente da togliere |
| Immagini del fumo, circa 50 MB | le usa la torre | niente da togliere |
| Mani di Wren | immagini di ruvidità uguali fra loro, 5,6 MB | da fare quando la cartella di Wren è libera |
| Spada e fodero | sei immagini da 4096, 134 MB | dimezzate con il sì di Valerio (D-140); PC: 96 MB in meno ([scheda](../../TECNICHE.md#immagini-di-spada-e-fodero-a-metà-lato)) |

Togliere il velo del tutto farebbe scendere i triangoli nella vista da 3,07 a 2,29 milioni alla banchina e da 3,40 a 2,85 alla spiaggia: è il massimo che si può
guadagnare da questa strada, e costerebbe il bagnato.

## Spada e fodero dimezzati (D-140)

Cloud, nitidezza del QHD, su sfondo neutro e non nel porto: [da vicino](../../../production/qa/evidence/narrows-porto/spada-fodero-dimezzate-vicino-2027-01-02.jpg),
[a distanza di gioco](../../../production/qa/evidence/narrows-porto/spada-fodero-dimezzate-gioco-2027-01-02.jpg). Punti che cambiano di oltre 8 livelli su 255, su 921.600
(la parte centrale dello schermo); rifacendo la stessa foto ne cambiano zero.

| Distanza | Al fianco | In mano |
| --- | --- | --- |
| Gioco, circa 5 m | 2 | 1 |
| 2,2 m | 18 | 18 |
| 50 cm | 2.179-3.011 | 2.695-3.020 |

Per tornare indietro: `process/size_limit=0` nei sei file `.png.import` della cartella `spada`.

Non guardato: livelli leggeri di rocce di riva, cava e cantina, già stimati poco utili per le ombre ([scheda](../../TECNICHE.md#il-sole-basso-non-ridisegna-ciò-che-è-già-al-buio)).
