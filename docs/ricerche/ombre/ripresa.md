# Dove riprendere (25/12/2026, lavoro in pausa)

**Prato più fermo in cammino.** Prova di 3 fotogrammi a passi di 6 cm, vista "arrivo" alle 7 (cloud), metà bassa della vista:
oggi 20,65; prato a ciuffi della PR 741 23,57 (+14%); con i valori nuovi 21,78 (+5%), a parità di masse di luce e ombra.
Contano di più: `ms_depth` a 0 e `ms_far`, poi le spighe (`ms_ears`). Meno `ms_splay` non aiuta. I valori sono già nel codice
di questo ramo. **Da fare:** guardare le viste alle 7 e alle 17:48 e rifare `meadow_walk_check`.

**Micro-ombre a terra.** `src/rendering/micro_shadows*.gd` e il modo `solid_only` di `ContactShadows`: scritte, spente, **mai
avviate**. Contano solo suolo e oggetti che riempiono il pixel; il colore è viola e si applica dopo i tre toni. **Da fare:**
aprirle con `shade_shots` (modo `micro`) su viste vicine (`fontana`, `frutto_vicino`, `prop_millstone_remains`), test, ordine
di accensione con le altre tecniche. Si scartano se la differenza non si vede a colpo d'occhio.

**Scelta di Valerio (25/12):** prato a ciuffi e chiome piene, da accendere solo dopo la misura in QHD (`shade_compare`).
