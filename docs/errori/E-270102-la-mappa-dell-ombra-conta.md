# E-270102-la-mappa-dell-ombra-conta: La mappa dell'ombra conta come riparo una roccia vista da dietro

**Data:** 02/01/2027

**Sessione:** Alleggerire ombre e luci al tramonto

**Cosa è successo:** Con il sole che non ridisegna ciò che è già al buio (`SunShade`), sul PC 12 punti su 72 avevano macchie di luce su una parete lontana: mancava l'ombra di qualche oggetto.

**Causa:** La mappa contava come riparo ogni triangolo della rupe, da tutti e due i lati. Gran parte della rupe è una pelle a una faccia sola e Godot, nella mappa delle ombre, non disegna le facce viste da dietro: lì il riparo non c'era.

**Impatto:** Ombre perse in alcune ore: fino a 4.870 punti su 316.654 alle 8, 1.276 al tramonto, nessuno a mezzogiorno.

**Soluzione:** `walls.gd` scrive quali triangoli fanno ombra da tutti e due i lati e `bake.py` scarta gli altri quando danno le spalle al sole. Aggiunti i ripari veri che mancavano, a partire dalla grotta della scaletta (3.000 triangoli), che tengono il guadagno.

**Regola nata:** Un conto fatto con i raggi fuori dal motore deve trattare le facce come il motore (una o due facce), e si prova su punti presi in tutto il porto e in più ore, non solo nelle viste note.

**Stato:** Chiuso
