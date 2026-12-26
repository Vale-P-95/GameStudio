# Giudice alla cieca: prova sulle sette terre (26/12/2026)

Metodo preso da [blender-to-web](https://github.com/cth9191/blender-to-web) (sesto giro). Un solo agente nuovo (circa 94 mila token, meno di mezzo minuto) riceve sette coppie A e B, concept e schermata in ordine casuale, ritagliate con [coppie_giudice.py](coppie_giudice.py). Non sa come sono fatte e non legge altro. Gli si chiede quale sembra di un professionista più bravo e le tre cose più evidenti che tradiscono la più debole, con oggetto e zona.

Immagini: colonna "dopo" di `ambienti/luce-e-colori/luce-tutte-le-terre-2026-12-26.jpg`; per Cedar Deep il quarto giro del villaggio.

"Nuovo" vuol dire: non trovato nella pagina di quella terra in [docs/stato](../../../stato/README.md). Non ho riletto tutte le revisioni passate.

| Terra | Tre differenze, in ordine | Nuovo |
|---|---|---|
| Stillmere | Luce spenta, tutto marrone-oliva; acqua piatta senza riflessi e barche appoggiate sopra; troppi paletti e canne uguali al centro, torre quasi dritta | tutte e tre |
| Cedar Deep | Raggi a bande lattiginose davanti a casa e tronchi; strada liscia con solchi uguali ed erba a ciuffi; tronchi, tetti e terra dello stesso arancio, rocce lisce e scivolo di assi lisce | strada e suolo |
| Narrows | Scogliera liscia color sabbia senza strati; case piccole e distanziate, scale come nastri; mare piatto, schiuma uniforme, orizzonte vuoto | quasi niente |
| Hollow Plains | Pietra a rumore uniforme, edera a placche, arco di destra sottile e informe; collina di sabbia piatta e ruscello a nastro spezzato; ombre deboli, volumi piatti | torre e arco, terreno e ruscello |
| Scrivenhold | Ponte in primo piano come un blocco di muratura che finisce nel vuoto, senza mensole né cornici; selciato liscio con due righe rossastre; palazzo di fondo piatto | ponte e selciato |
| Eight Vales | Edera a cordone continuo su ogni terrazza; case piccole tra muri grigi ripetuti; acqua a strisce piatte e montagne poco definite | edera e case |
| Floe | Scena blu scura, nuvole a bande, aurora a righe regolari; ingresso della grotta ad anello piatto e rupe liscia; oggetti scuri e sottili, fuoco piccolo, niente neve alla base | oggetti, fuoco e neve |

**Ricorrenti (almeno tre terre):** luce senza direzione; grandi superfici uniformi (acqua, scogliere, sabbia, selciato, neve); strade e ruscelli a nastro; piccoli oggetti sparsi invece che a gruppi; muri e rocce senza strati, spigoli e cornici; sfondo senza punto focale.

## Giudizio sul metodo

Funziona: circa metà delle 21 segnalazioni non era nelle pagine di stato, e due controllate a occhio sono vere (il ponte di Scrivenhold senza mensole, le due righe rossastre sul selciato).

Limiti:
- ha indicato il gioco come più debole 7 volte su 7: il concept dipinto si riconosce, quindi è "cieco" solo sull'autore;
- ritagli piccoli: i dettagli fini e "montagne a pixel" possono dipendere dalle immagini;
- a volte la camera è diversa dalla tavola, e alcune differenze vengono da lì;
- una sola passata.

**Quando usarlo:** prima di chiudere il giro su un luogo, con schermata grande e tavola, un agente nuovo, e poi si controlla a occhio ogni segnalazione.
