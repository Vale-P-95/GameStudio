# E-270102-il-conto-dei-triangoli-d: Il conto dei triangoli d'ombra raddoppia con il velo d'acqua

**Data:** 02/01/2027

**Sessione:** Alleggerire l'ombra del sole alla porta

**Cosa è successo:** Il censimento delle ombre dava 8,7 milioni di triangoli nell'ombra del sole alla porta al tramonto. Ne disegna 6,2.

**Causa:** Il contatore di Godot (`VIEWPORT_RENDER_INFO_TYPE_SHADOW`) somma i triangoli di ogni vernice di un oggetto prima di guardare se quella vernice fa ombra. Le pietre vicine al mare portano sopra il velo d'acqua (`material_overlay`), che non fa ombra: contavano due volte. Le chiamate invece sono giuste.

**Impatto:** I posti vicini all'acqua sembravano pesare il doppio: la secca della nave 1,17 milioni invece di 0,58. I risparmi misurati in triangoli prima del 2/1/2027 sono gonfiati; gli fps misurati sul PC no.

**Soluzione:** `harbour_shadow_census` con l'argomento `senza_velo` toglie il velo prima di contare le ombre.

**Regola nata:** Prima di scegliere che cosa alleggerire in un'ombra, contare senza le vernici sovrapposte; il giudizio resta agli fps.

**Stato:** Chiuso
