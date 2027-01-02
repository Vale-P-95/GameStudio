# E-270102-nel-porto-i-modelli-cambiavano: Nel porto i modelli cambiavano in un solo fotogramma

**Data:** 02/01/2027

**Sessione:** Passaggi fra modelli vicini e lontani

**Cosa è successo:** Camminando nel porto edifici, rocce, pini, alghe e ciuffi passavano dal modello vicino a quello lontano di colpo

**Causa:** La dissolvenza (`LevelBlend`) esisteva solo nelle altre terre: la scena del porto non l'ha mai avuta. Inoltre i due livelli di un pezzo misuravano la distanza da centri diversi, e le piante usavano `FADE_SELF`, che toglie le ombre (E-170)

**Impatto:** Oltre 30.000 cambi, i più grandi larghi più di 60 gradi sullo schermo

**Soluzione:** `NarrowsPorto._soften_levels` mette `LevelBlend` nel porto; i ciuffi bassi sfumano nel loro shader (`passaggio.gdshaderinc`), perché seguirli uno a uno costava fino a 30 ms; i livelli di un pezzo hanno lo stesso riquadro

**Regola nata:** Regole 10-12 di `docs/tech/pop-in.md`. Un riquadro comune si dà a ogni macchia per conto suo: dato a tutte le alghe insieme le faceva cambiare tutte nello stesso istante

**Stato:** risolto
