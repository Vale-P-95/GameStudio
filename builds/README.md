# builds/

Destinazione delle build esportate dall'engine (Windows, Linux, macOS, Steam Deck).

**Questa cartella è ignorata da git** (tranne questo README): le build sono file pesanti e rigenerabili.

**Convenzioni**
- Una sottocartella per piattaforma e versione: `builds/windows/v0.1.0/`, `builds/linux/v0.1.0/`.
- Versionamento semantico (`MAJOR.MINOR.PATCH`), allineato ai tag git `vX.Y.Z`.
- Per caricare su Steam, puntare gli script SteamPipe (`steam/builds/`) a queste cartelle.
- Archiviare le build importanti fuori dal repo (disco esterno, cloud, branch Steam).
