<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# terra-vera: il flusso delle texture su una terra vera

**Ipotesi:** su Cedar Deep con Wren e le armi il flusso dei livelli dimezza la memoria delle texture senza cambiare l'immagine.
**Stato:** confermata nel cloud a 960x540 (2692 → 1451 MB); primo piano a 8K e cammino ancora da fare. Risultati e passi: [docs/stato/streaming-texture.md](../../../docs/stato/streaming-texture.md).

![confronto](confronto.jpg)

- `run.sh list|shots|walk cedar_deep <cartella> [viste] [MB]`: copia il codice in una cartella ignorata da git e lo esegue nel progetto vero.
- `compare.py <cartella> cedar_deep`: differenze fra le immagini e memoria.
- `beyond_4k.sh make|on|off`: masso di Cedar Deep a 8K con il dettaglio di `oltre-4k/`. `make` eseguito, `on` e `off` mai provati.
