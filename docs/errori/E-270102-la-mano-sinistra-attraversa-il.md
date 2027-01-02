# E-270102-la-mano-sinistra-attraversa-il: La mano sinistra attraversa il fodero

**Data:** 02/01/2027

**Sessione:** Wren, due pose con la spada

**Cosa è successo:** Da fermo, estraendo e rinfoderando, palmo, pollice e dita della sinistra passavano da parte a parte nel fodero (visto da Valerio nel video)

**Causa:** La sinistra usava il pugno fatto per un manico tondo; il fodero è largo 8 cm e spesso 2. Le clip del 30/12 avevano già il difetto e le pose nuove lo hanno copiato. I controlli misuravano polsi e piedi, non il contatto

**Impatto:** Pelle dentro fino a 8,9 mm, cioè oltre metà spessore, in quasi tutti i fotogrammi con la mano sul fodero

**Soluzione:** Presa calcolata sulla pelle vera (`tools/blender/wren/gioco/fodero.py`), clip rifatte attorno a quella, e `sheath_hand.gd` che nel gioco tiene la mano ferma sul fodero e la fa passare al largo

**Regola nata:** Quando una mano tocca una cosa si misura il contatto in ogni fotogramma del gioco (`fodero.py misura`), e si guarda da vicino da quattro lati, non solo la figura intera

**Stato:** Chiuso
