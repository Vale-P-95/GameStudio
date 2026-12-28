# Luce e fuoco in una stanza: che cosa li rende veri

Lista di controllo per le stanze del porto (R-030), chiesta da Valerio il 28/12/2026. Continua le
[13 proprietà della luce all'aperto](https://claude.ai/artifact/17wLpwdtcTCAwZN445yCEF).
Si spunta ogni riga nel confronto con le tavole. La colonna "Come" è la scelta per Godot su GTX 1660 Super.

## Luce

| N. | Proprietà | Che cosa si vede | Come |
|---|---|---|---|
| L1 | Finestra molto più chiara del fondo | Il vano abbaglia, l'angolo lontano è 10-20 volte più scuro ma si legge | Luce calcolata in Blender da cielo e sole veri, non luci di riempimento |
| L2 | Due luci dalla stessa finestra | Sole caldo e netto a terra, cielo azzurro e largo sulle spalle del vano | Sole in tempo reale con la sua ombra; cielo calcolato a parte |
| L3 | La macchia di sole illumina la stanza | Vicino alla macchia il soffitto e la parete si scaldano dal basso | Rimbalzo del sole calcolato a parte, per più ore, pesato con l'orologio |
| L4 | Il colore passa da una cosa all'altra | Vicino alle assi l'intonaco diventa miele, vicino alla coperta azzurro | Rimbalzi a colori |
| L5 | Ombre che si allargano | Nitida ai piedi del telaio, morbida a due metri | Bordo dell'ombra del sole; ombre del cielo già morbide nel calcolo |
| L6 | Tutto poggia | Scuro sottile sotto sgabelli, dietro le brocche, fra trave e soffitto | Calcolo fitto vicino ai contatti e occlusione dei materiali |
| L7 | Luce radente | L'intonaco accanto alla finestra mostra ogni onda della spatola | Rilievo vero e normali; la luce calcolata conserva la direzione |
| L8 | Ogni materia risponde a modo suo | Pietra bagnata e legno consumato riflettono la finestra, calce e lana no | Ruvidità vera e una sonda di riflessi nella stanza |
| L9 | L'occhio si abitua | Entrando è scuro per un attimo, poi si vede; fuori resta chiaro ma non bianco | Esposizione che scivola in circa un secondo |
| L10 | Aria visibile solo nel raggio | Pulviscolo che brilla nel fascio e sparisce fuori | Pochi granelli accesi dentro il volume del sole |
| L11 | La luce passa nei tessuti e nella rete | Bordo della tenda acceso, disegno della rete sul pavimento | Ombra vera della rete; stoffa che lascia passare la luce |
| L12 | Con le ore cambia tutto insieme | Macchia, rimbalzo, colore e fuoco si scambiano il ruolo da mezzogiorno a sera | Stessi pesi dell'orologio per ogni strato |

## Fuoco

| N. | Proprietà | Che cosa si vede | Come |
|---|---|---|---|
| F1 | La fiamma nasce dalla legna | Lingue attaccate ai ceppi e nelle fessure, non una fiamma unica al centro | Volume con i punti di uscita presi dai ceppi |
| F2 | Ritmo della misura giusta | Un fuoco pulsa a 1,5/√D volte al secondo (D in metri): con 45 cm circa 2 volte. Più veloce sembra un guasto | Respiro a 2,2 Hz irregolare, più tremolio piccolo e rari cali |
| F3 | Sale accelerando e si stacca | Lenta alla base, veloce in alto; le punte si staccano e spariscono | Rumore che scorre sempre più in fretta con l'altezza |
| F4 | Trasparente | Dietro la fiamma si vede la pietra; più spessa è più chiara | Luce sommata lungo il raggio, copre poco |
| F5 | Colore dalla temperatura | Giallo chiaro nel cuore, arancio ai bordi, azzurro appena alla base, mai rosso acceso | Scala di colore del corpo caldo, fra 1100 e 1900 K circa |
| F6 | Brace viva | Le crepe dei ceppi si accendono e si spengono come se respirassero, cenere grigia sopra | Calore nelle crepe modellate, mosso dalla stessa corrente |
| F7 | La luce ha la forma del fuoco | Ombre morbide che ondeggiano, non che saltano; il centro della luce si sposta di pochi centimetri | Luce in tempo reale guidata dallo stesso valore della fiamma |
| F8 | Cade in fretta con la distanza | Pietra del focolare chiarissima, a tre metri solo un tono caldo | Caduta fisica; rimbalzo del fuoco calcolato e pesato con lo stesso valore |
| F9 | Scintille rare | Una ogni pochi secondi, salita storta nella cappa; a gruppi quando un ceppo cede | Particelle legate ai cali del fuoco |
| F10 | Fumo che va da qualche parte | Velo sottile che entra nella cappa, mai nella stanza | Velo dentro il focolare, aspirato in alto |
| F11 | Segni sul posto | Fuliggine che sale dal fuoco, cenere sul piano, pesci e paiolo scaldati da sotto | Maschere dipinte secondo la distanza dal fuoco |
| F12 | Suono insieme | Schiocco quando c'è scintilla | Stesso evento per suono e scintilla |

## Fonti

| Fonte | A cosa serve |
|---|---|
| ["Puffing flames", Caltech, 2013](https://shepherd.caltech.edu/EDL/publications/reprints/AM_JFM_PuffingFlames_August_2013.pdf) | Frequenza del respiro di una fiamma: f = 1,5/√D (legge di Cetegen e Ahmed, 1993) |
| [Luce realistica negli interni, 80 Level](https://80.lv/articles/studying-realistic-interior-lighting-in-ue4) | Poche luci, solo quelle che esistono; il rimbalzo fa la maggior parte del lavoro; riempimenti e contrasto con misura |

Gli altri valori (rapporti di luminosità, tempi, temperature) sono conoscenza di Claude, da tarare a occhio sulle tavole.
