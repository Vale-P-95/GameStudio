# Compito 01 — Prova del vento nel Cloud

## Partenza e ambiente

- Ramo `codex/prova-giro-01` da `claude/project-thread-so3ybj` al commit `d3c332c05`.
- Prima e dopo le prove, `bash docs/gpt/ambiente.sh --controlla` ha dato «BLOCCO ATTIVO» e zero file pesanti scaricati.
- Il puntatore della libreria Linux di Terrain3D misura 132 byte.
- All'avvio del ramo, `du -sh .` ha indicato 2,6 GiB e `df -h .` ha indicato 7,0 GiB liberi su 7,9 GiB.
- Git LFS 3.6.1, Python 3.12.14, Godot 4.7.2.stable.official.ed1daf0bf.

## Risultati locali

`tools/ci/progetto_leggero.sh` ha eseguito `tests/unit/levels/test_wind_strength.gd`.
GdUnit4 ha superato 3 prove su 3 in 176 ms, senza errori né prove saltate.
Il comando completo ha richiesto 64,409 s, inclusa la preparazione della copia.
Ogni prova campiona 640 istanti su dieci periodi.

Godot non ha potuto scrivere il registro utente, ma ha prodotto il rapporto XML nella copia leggera.
Per i controlli di stile la cache predefinita era in sola lettura. Ho usato una cartella temporanea solo per gli strumenti di stile.

Il traffico LFS dell'account va confrontato separatamente prima e dopo la prova.
