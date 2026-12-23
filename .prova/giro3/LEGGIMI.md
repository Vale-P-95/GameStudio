# Giro 3 - 23/12/2026, commit provato a8eb56fb

GTX 1660 SUPER. Nessun SCRIPT ERROR o SHADER ERROR in import, misure, scatti e film.

- `json/<creatura>_cost.json`: modo `cost` alle 12, json completi.
  "picture" è (3200, 1800) con la finestra a (1920, 1080).
- `tavole/<creatura>_ore12.jpg`: fata_tonda, fata_uomo e hodag alle 12.
- `film/fight_*.mp4`: `fight cinema seconds=12`.
- `film/pan_*.mp4`: `pan seconds=5`.
- I film sono a 1920x1080 (con override.cfg temporaneo, poi tolto) e 30 fps.
  - Ho tagliato i primi 3,25 s con l'interfaccia, misurati sul riquadro di pergamena.
  - Sono in libx264 crf 23, con tetto a 7 Mbit/s per stare sotto i 90 MB: con crf 23 puro erano 233 MB.
