# E-270102-i-passaggi-morbidi-fermavano-il: I passaggi morbidi fermavano il gioco dopo avere acceso FSR 2

**Data:** 02/01/2027

**Sessione:** Passaggi fra modelli vicini e lontani

**Cosa è successo:** Sul PC, con FSR 2 al 67%, il gioco si fermava circa 130 ms in pineta (x 62,2 z -54,4) e verso la veleria (x 25,3 z -38,9); la primissima volta fino a 6,5 secondi

**Causa:** `LevelBlend` prepara le vernici che sfumano nei primi 30 fotogrammi. Il banco di prova accende FSR 2 dopo, e con FSR 2 (o con un altro MSAA) ogni vernice chiede alla scheda un programma diverso. Il motore rifà da solo quelli delle cose in scena, non quelli delle vernici che in quel momento nessuno indossa: si creavano al primo cambio, mentre si camminava. Nei pini si aggiungeva lo shader degli aghi, che cambia con FSR 2. Nel gioco succede a chi cambia la grafica dal menu, o quando la regola da sola il gioco

**Impatto:** Un fermo al primo cambio di ogni tipo di vernice. Riprodotto in una scena di prova nel cloud: circa 500 ms e due programmi creati al momento per ogni primo cambio

**Soluzione:** `LevelBlend` ripete la preparazione quando cambia il modo di fare l'immagine (`picture_of`: MSAA, TAA o FSR 2), dopo che le piante hanno cambiato aghi. Stessa scena di prova: da 508 a 21 ms, nessun programma creato durante il cambio. Nel porto sul PC (2/1/2027, QHD, FSR 2 al 67%): da 130-147 ms a nessun fermo, peggiore di 60 passaggi 32 ms. Il lavoro si sposta al momento in cui FSR 2 si accende: lì il primo arrivo in pineta, da fermi, dura circa 0,45 s in più

**Regola nata:** Chi prepara vernici che non sono in scena le riprepara quando cambiano MSAA, TAA o FSR 2. Si controlla con i contatori `PIPELINE_COMPILATIONS_DRAW` e `_SURFACE`, che durante il cammino devono restare fermi

**Stato:** risolto, confermato sul PC
