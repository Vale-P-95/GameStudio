# E-270102-il-banco-di-misura-accende: Il banco di misura accende FSR 2 a porto aperto e riempie il registro di uniform_set nullo

**Data:** 02/01/2027

**Sessione:** Cercare altri sprechi di memoria e fps

**Cosa è successo:** Nelle camminate sul PC il registro ripeteva centinaia o migliaia di volte `Parameter "uniform_set" is null`, e si temeva che pesasse sugli fps

**Causa:** Il banco apriva il porto con il filtro normale e accendeva FSR 2 dopo. A quel cambio il motore (Godot 4.7.2) rifà la memoria delle scintille dei camini, ma continua a usare il riferimento vecchio

**Impatto:** Registro illeggibile e una falsa pista sul crollo in QHD. Il gioco normale parte già con FSR 2 e non ha l'errore; può comparire solo se si cambia il filtro dal menu a partita aperta

**Soluzione:** Le prove che misurano con FSR 2 lo accendono prima di aprire il porto (`_upscaler` in `tools/godot/harbour_cost.gd`). Prima 1.251 righe d'errore in cloud sulla mappa intera; dopo zero, in quattro percorsi fra quelli che le davano

**Regola nata:** Un banco di misura apre il livello con le impostazioni del gioco, non le cambia dopo

**Stato:** Corretto nel banco; da confermare nel registro della prossima camminata sul PC
