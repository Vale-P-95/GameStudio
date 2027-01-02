# E-270102-memoria-del-gioco-che-cresce: Memoria del gioco che cresce di 128 MB esatti

**Data:** 02/01/2027

**Sessione:** Correggere memoria e scatto delle finte stanze

**Cosa è successo:** Tornando alla locanda il contatore della memoria (`RENDERING_INFO_VIDEO_MEM_USED`) saliva di 128,0 MB esatti rispetto alla prima visita. Texture e buffer dei modelli erano identici.

**Causa:** Un buffer di passaggio di Godot 4.7.2 (`_acquire_transfer_worker` in `rendering_device.cpp`). Ogni texture passa da un «trasportatore» che tiene un buffer grande quanto il carico più grosso mai portato, arrotondato alla potenza di due, e non lo restituisce più. Per le texture compresse il conto è quattro volte più alto del necessario: una 4096 × 4096 in BC7 pesa 22 MB e prende 128 MB. I trasportatori nascono quando due fili caricano nello stesso momento, al massimo uno per ogni filo del processore; anche uno già fermo cresce alla prima texture grande che porta. Riprodotto con il Vulkan software: 1, 2, 3 e 4 fili insieme danno 130, 258, 386 e 514 MB. Che sul PC il passo sia proprio questo è dedotto dalla cifra identica.

**Impatto:** Nessuna perdita senza fine: si ferma a 128 MB per filo del processore. Confermato sul PC con `nvidia-smi`: i 128 MB non stanno sulla scheda (4443 MB alla locanda in ogni giro) e compaiono una volta sola nel contatore. Che stiano nella memoria del computer lo dice il codice (`VMA_MEMORY_USAGE_AUTO_PREFER_HOST`, senza `DEVICE_LOCAL`) ma NON è confermato: la RAM del processo non sale.

**Soluzione:** Nessuna modifica al gioco. Abbassare `rendering/rendering_device/staging_buffer/max_size_mb` non serve: provato a 32 e 64, il passo resta di 126-128 MB, perché è un altro buffer. Leggere le texture una alla volta non basta: crescono lo stesso i trasportatori già nati.

**Regola nata:** Un aumento che non è né texture né modelli si confronta con `nvidia-smi` prima di chiamarlo memoria video.

**Stato:** Aperto
