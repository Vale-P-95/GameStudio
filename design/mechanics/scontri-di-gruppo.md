# Scontri di gruppo

25 dicembre 2026 · Attua il punto B5 di [piano-sistema-combattimento.md](piano-sistema-combattimento.md) (I-137, D-058, approvato). Valerio ha dato l'ok alla tecnica il 25/12/2026.

**In breve:** contro Wren attacca una creatura alla volta (due dalla quarta terra). Le altre non aspettano in fila: girano, minacciano, le vanno alle spalle o entrano e scappano, ognuna secondo il proprio carattere.

Fonte: [Evolving Combat in God of War](https://www.youtube.com/watch?v=hE5tWF-Ou2k) (GDC), appunti in [video-youtube](../../docs/ricerche/video-youtube/README.md). Ne prendiamo il principio (gettoni di aggressività, precedenza a chi è inquadrato, nemici disposti per non coprirsi). I caratteri vengono dal nostro bestiario.

## 1. Regole

| Regola | Valore |
| --- | --- |
| Attaccanti insieme | 1 a Stillmere, Cedar Deep e Hollow Plains; 2 a Eight Vales, Narrows, Floe e Scrivenhold |
| Pausa tra un turno e il successivo | da 0,3 a 1,1 s, a caso: niente ritmo da imparare a memoria |
| Turno preso ma non usato | si perde dopo 5 s |
| Attacco che parte fuori schermo | preavviso più lungo di 0,25 s, oltre all'arco sul bordo dello schermo |
| Tra due versi di minaccia | almeno 3 s: mai in coro |
| Creatura da sola | attacca subito, come prima |

Il turno copre il preavviso e il colpo. Mentre chi ha attaccato recupera, la prossima può già avvicinarsi: la pressione resta, i colpi non si sommano. Torna libero da solo: colpo finito, barcollo, resa, bersaglio perso, creatura scomparsa. Contano anche gli attacchi che un boss fa di testa sua.

**Chi va dopo.** Vince chi ha più punti: è inquadrato (1,2), è vicino (fino a 0,8), è stato appena colpito mentre aspettava (1,5), aspetta da tempo (0,25 al secondo). Chi ha avuto l'ultimo turno perde 0,6 punti, e la fortuna ne dà fino a 1,6: così l'ordine non è mai fisso. I coraggiosi partono in vantaggio.

Colpire una creatura che aspetta ha quindi una conseguenza: di solito è lei la prossima.

## 2. Che cosa fa chi aspetta

| Azione | Come si vede |
| --- | --- |
| Gira | cammina ad arco attorno a Wren, dal lato dove c'è più spazio |
| Va alle spalle | fa il giro e si ferma dietro di lei |
| Entra e scappa | corre fino a pochi metri, poi si allontana |
| Minaccia | si ferma, si gira verso Wren e fa il suo verso |
| Osserva | sta ferma da 0,7 a 1,6 s e la segue con lo sguardo |

Non sceglie mai due volte di fila la stessa azione, tranne girare. Se Wren le va addosso si sposta, se sbatte contro qualcosa torna indietro. Cammina sempre nella direzione in cui guarda: nessun passo laterale, quindi i piedi non scivolano.

## 3. Il carattere di ognuna

| Creatura | Dal bestiario | In gruppo | Distanza |
| --- | --- | --- | --- |
| Hodag | versi forti e minacciosi, si tiene lontano | gira al largo e muggisce spesso | 7,5 m |
| Kappa | ama la lotta corpo a corpo, dispettoso | sta vicino, entra e scappa di continuo | 4,2 m |
| Mapinguari | sta in agguato, poi si lancia | va alle spalle in silenzio e osserva; pochi urli | 9 m |
| Sasabonsam | preferisce i cacciatori solitari | a terra gira alle spalle, molto deciso | 8 m |
| Tarantasio, Ḫumbaba | boss | hanno quasi sempre la precedenza | 13 e 12 m |

Proposte per le nidiate di [creature-di-contorno.md](creature-di-contorno.md), da mettere nella scheda quando avranno un modello:

| Nidiata | In gruppo |
| --- | --- |
| Ahuizotl | restano sulla riva, si muovono poco, uno piange per attirarla mentre l'altro afferra |
| Eloko | si nascondono e suonano da lati diversi; escono solo alle spalle |
| Chupacabra | girano larghi e veloci, scappano se Wren li guarda |
| Adze | uno sciame solo: non usa i turni |

## 4. Dove si regola

- Numeri comuni: `src/resources/creatures/group_rules.tres`.
- Carattere: `group_temper` nella scheda di ogni creatura (`src/resources/creatures/*.tres`).
- Codice: `src/gameplay/creatures/group/` e `src/gameplay/creatures/tasks/bt_wait_turn.gd`.
- Prova e misura: `tools/godot/group_fight.tscn` (`attackers=99` riproduce il comportamento di prima).

## 5. Criteri di accettazione

- Mai più attacchi insieme del limite della terra.
- Con tre creature uguali, tutte attaccano entro 25 s.
- Chi aspetta si muove per la maggior parte del tempo.
- Una creatura da sola si comporta come prima.
- Una creatura che barcolla o si arrende libera subito il turno.

## 6. Limiti di oggi

Nel gioco le creature con cui si combatte sono ancora tutte solitarie: gli scontri di gruppo si vedranno con le nidiate o se due creature si incontrano. Il cedimento dei piccoli dopo 3-4 colpi e l'azione del racconto che calma tutto il gruppo (B5) si fanno insieme alle nidiate.
