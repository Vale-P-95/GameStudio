# Piano: come spostarsi senza andare sempre a piedi

> **Stato: APPROVATO da Valerio il 23/12/2026 (D-062): A1 guide dei rifugi, A2 strada conosciuta, T1 pagina del viaggio.** Le altre idee restano proposte. A1, A2 e T1 sono costruite in `src/` (A2 si attiva quando c’è la corsa veloce di Wren); le altre idee non sono costruite. La trama è sospesa: si usa solo quello che i documenti contengono già.

## 1. Com'è oggi

| Cosa | Valore o stato | Fonte |
| --- | --- | --- |
| Corsa / sprint di Wren | 4,5 m/s / 6,0 m/s (sprint solo 1,3 volte più veloce) | `src/data/player_stats.gd` |
| Percorso principale | Stillmere 3174 m (circa 9 minuti di solo sprint), Cedar Deep 2198 m (circa 6), Eight Vales 552 m, Floe 616 m | layout in `design/levels/` |
| Viaggio rapido tra rifugi già letti | **Già approvato, non ancora costruito** (il riposo c'è, lo spostamento no) | meccaniche §2, livello Stillmere §2.6 |
| Barchino a Stillmere | Previsto, rimandato (260 m invece di 440) | I-45, livello Stillmere |
| Un mezzo per terra (funi, carovane, ponti sospesi) | Previsto, non costruito | meccaniche §2 |
| Passare da una terra all'altra | Solo dal menu principale | `src/ui/menu/main_menu.gd` |
| Prezzo del barcaiolo | 5 monete a viaggio, già nel bilanciamento | armi-oggetti-valuta §9 |

## 2. Dentro una terra

Lavoro relativo: **piccolo** (codice e dati), **medio** (un modello o un'animazione nuovi), **grande** (modelli, animazioni e ritocco di tutti i livelli). Nessuna durata è stata stimata.

| # | Idea | Come funziona | Animazioni e livelli di oggi | Lavoro | Prestazioni |
| --- | --- | --- | --- | --- | --- |
| A1 | **Le guide dei rifugi** (già approvata) | Da un rifugio si va a un rifugio già letto: barcaiolo a Stillmere, teleferica a Cedar Deep, carro nelle Hollow Plains, portatore nelle Eight Vales. Dissolvenza e disegno del percorso sulla mappa | Nessuna animazione nuova; usa i rifugi e la mappa esistenti | Piccolo | Nessun costo in corsa: si riempie l'erba durante la dissolvenza |
| A2 | **La strada conosciuta** (originale) | I sentieri che hai già percorso si segnano a inchiostro sulla mappa; correndoci sopra, fuori dal combattimento, Wren va a circa 9 m/s. Sui sentieri nuovi e nell'erba resta com'è: esplorare si fa a piedi, tornare si fa in fretta | I layout hanno già i sentieri (`paths`). Serve una corsa lunga senza piedi che scivolano, più una scia d'inchiostro | Piccolo o medio | A 9 m/s l'erba fitta dovrebbe reggere (riempie a budget di 3 ms per frame): **da misurare** |
| B1 | **Barchino** a Stillmere | Si spinge a pertica su canali e lago | Modello della barca (Blender, 0 crediti), animazione di Wren alla pertica | Medio | Basso: velocità modesta |
| B2 | **Teleferica** tra i cedri a Cedar Deep | Si appende e scende lungo funi tese tra le piattaforme, solo in discesa | Appiglio già presente, serve la posa appesa e le funi nei livelli | Medio | **Rischio alto**: vista dall'alto in una terra già a 20,7-22,6 ms (limite 16,7) |
| B3 | **Carro** nelle Hollow Plains | Si sale su un carro che fa il giro della strada; si può scendere quando si vuole | Carro già tra gli oggetti; serve guida, ruote e posa seduta | Medio | Basso |
| B4 | **Ponti sospesi** nelle Eight Vales | Scorciatoie che si aprono dal lato lontano | Solo livello: il ponte di corda esiste | Piccolo | Basso |
| B5 | **I cerchi delle fate** come passaggi nascosti | Entrando con un inchino in un cerchio si esce da un altro | Il cerchio di Stillmere esiste; oggi calpestarlo offende le fate, quindi va verificato sulla scheda | Piccolo | Nessuno |
| C1 | **Il kelpie e la briglia** | Chi prende la briglia lo comanda, come nel mito e come nella missione M-03. Si cavalca a Stillmere, anche in acqua bassa | Il modello riggato del kelpie c'è. Mancano galoppo, salita e discesa, Wren in sella, camera, collisioni su moli, ponti e scale; M-03 non è nella prima versione giocabile | Grande | Medio |
| C2 | **Cavalcatura che si chiama ovunque** (come in Elden Ring) | Un fischio e arriva, in tutte le terre | Come C1 più il ritocco di tutti i livelli | Molto grande | Medio o alto |

C2 cambierebbe una regola approvata: un Passage non è la creatura e **non si richiama** (meccaniche §5). Per questo non è tra le scelte consigliate.

## 3. Tra una terra e l'altra

Ogni terra si carica intera, come scena a sé: serve comunque una schermata di passaggio, che può diventare un momento del gioco.

| # | Idea | Come funziona | Lavoro |
| --- | --- | --- | --- |
| T1 | **La pagina del viaggio** (consigliata) | La mappa si apre, una linea d'inchiostro disegna la strada verso la terra nuova mentre la scena si carica in sottofondo. Il mezzo disegnato cambia: barca, carro, sentiero | Piccolo o medio |
| T2 | **Il tratto in barca o in carro** | Breve scena giocabile o guardata, con chi accompagna che parla | Medio per ogni tratta |
| T3 | **In volo su una grande creatura** | Scena cinematografica, ripresa dal racconto di chi si aggrappa al rukh | Grande; il rukh non è assegnato a una terra |

## 4. Scelta approvata (D-062)

**A1 + A2 + T1**, poi un mezzo per terra quando la terra si rifinisce (B4, B1, B3; B2 solo dopo che Cedar Deep sta sotto 16,7 ms).

- Risolve il problema in tutte le terre con poco lavoro e senza crediti Higgsfield.
- Tiene la regola "il tracciamento è il gioco": la prima volta si va a piedi, i ritorni diventano rapidi.
- Niente viaggio rapido e niente strada veloce durante un combattimento.
- Il kelpie (C1) resta un'aggiunta possibile quando si farà M-03.

Ordine: A1 (vale subito per la prova di Stillmere), poi A2 con misura delle prestazioni, poi T1.

Criteri di accettazione: da un rifugio si raggiunge ogni altro rifugio letto e nessuno non letto; la strada veloce non si attiva su sentieri non percorsi né in combattimento; i piedi non scivolano; il tempo per frame a 9 m/s non peggiora rispetto allo sprint di oggi sulla GTX 1660 Super.

## 5. Cosa si prende dagli altri

Principio, non forma. Le descrizioni dei giochi vengono da conoscenza generale e dai rimandi in `research_notes/Modi di viaggio/`: **non verificate riga per riga**.

| Gioco | Principio | Cosa cambia da noi | Rischio di somiglianza |
| --- | --- | --- | --- |
| Death Stranding | Le vie percorse rendono più facile tornare | Niente costruzione né rete tra giocatori: è la mappa del Bestiario che ricorda i sentieri | Basso |
| Elden Ring (Torrent) | Una cavalcatura richiamabile dimezza i tempi | Scartata come richiamo: resta solo l'animale vero del mito | Alto per C2, basso per C1 |
| The Legend of Zelda | Si viaggia solo verso luoghi raggiunti | Servono persone e mezzi del posto, a pagamento | Basso |
