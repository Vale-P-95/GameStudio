# E-270102-con-fsr-2-una-pianta: Con FSR 2 una pianta che sparisce in un fotogramma lascia macchie nell'aria

**Data:** 02/01/2027

**Sessione:** Correggere camera negli orti e piante

**Cosa è successo:** L'agrifoglio raccolto sembrava semitrasparente

**Causa:** La pianta veniva nascosta in un solo fotogramma e FSR 2 ne teneva in aria dei pezzi per diversi fotogrammi

**Impatto:** Difetto visto da Valerio sul PC

**Soluzione:** `GatherPoint.set_taken()` chiude la pianta nella mano in 0,12 s e poi la nasconde

**Regola nata:** Un oggetto vicino alla camera non si toglie di colpo: si rimpicciolisce o esce dalla vista

**Stato:** Chiuso; da riprovare sul PC
