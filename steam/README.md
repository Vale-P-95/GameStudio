# steam/

Tutto ciò che serve per la pubblicazione su Steam (Steamworks).

| Cartella | Contenuto |
|---|---|
| `store-page/` | Capsule art, banner, testi della pagina store (descrizioni, tag, localizzazioni) |
| `achievements/` | Lista achievement (`.csv`) e icone (sbloccata/bloccata) |
| `builds/` | Script SteamPipe: `app_build_<appid>.vdf`, `depot_build_<depotid>.vdf` |
| `legal/` | EULA, privacy policy, crediti, licenze di terze parti |

**Dimensioni capsule più comuni** (da verificare sempre su
[partner.steamgames.com/doc/store/assets](https://partner.steamgames.com/doc/store/assets), cambiano nel tempo):
- Header capsule: 920x430 — Small capsule: 462x174 — Main capsule: 1232x706
- Vertical capsule: 748x896 — Library capsule: 600x900 — Library hero: 3840x1240
- Screenshot: almeno 5, consigliato 1920x1080 (16:9).

**Convenzioni**
- Naming: `capsule_<tipo>_<lingua>.png` (es. `capsule_header_it.png`); testi `store_<lingua>.md`.
- Nessuna credenziale Steam nei file `.vdf` o negli script: usare variabili d'ambiente.
- L'output di SteamPipe (`output/`, `content/`) è ignorato da git.
- Ricordare la dichiarazione dei contenuti AI nel Content Survey (vedi `assets/ai-generated/AI_ASSET_LOG.md`).
