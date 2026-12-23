# Come si misurano le prestazioni (valgono per tutte le sessioni)

1. GTX 1660 Super, immagine vera 1920x1080 (si controlla con `get_viewport().get_texture().get_image().get_size()`), Forward+, impostazioni di gioco predefinite con bagliore acceso, senza sincronia verticale, **con Wren in scena** (senza Wren la memoria video resta più bassa e i numeri ingannano); limite 16,7 ms di GPU, nessun fotogramma sopra 33 ms.
2. Viste: partenza di Wren e la vista fissa peggiore di ogni terra (Stillmere: approdo e Hodag), a mezzogiorno; in movimento `tools/godot/popin_walk` (`bench`, camminata 4,5 e corsa 6 m/s), memoria video del gioco sotto 5 GB.
