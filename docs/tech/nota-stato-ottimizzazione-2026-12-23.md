# Stato dell'ottimizzazione, 23/12/2026

## Fatto
- Ricerca su letteratura e Godot 4.7: report in `reports/` (PR 496, 497, 498), con fonti in `research_notes/`.
- Audit dei livelli senza PC (PR 520, unita): script `tools/audit/audit_livelli.sh` e nota `docs/tech/audit-livelli-2026-12.md`.
- Mipmap su cinque texture 3D che non li avevano (PR 523, aperta): solo impostazioni di importazione. Da confrontare sul PC prima di unire.
- Warm-up delle pipeline già presente nel gioco; tipizzazione dei cicli già presente; vento già nel vertex shader.

## Misure
- Gola di Eight Vales (main b2250462, 1080p): frame 17,0 ms, GPU 16,6, CPU di render 4,7, 2822 draw call. La gola è limitata dalla GPU.
- Peso GPU, spegnendo: decorazione 5,2 ms, oggetti 2,9, ombre 2,8, metà dei pixel per lato 4,7.
- Memoria video di Stillmere (misura di prima della compressione): 6370 MB; texture 5860 MiB, di cui circa 3145 MiB in RGB8 non compresso.

## Aperto
- Quale parte della decorazione pesa di più (erba, canne, rocce, alberi): da misurare sul PC.
- Creature di Stillmere (Hodag, Kappa, Tarantasio) caricate all'avvio: piano diviso, anticipo in background senza cambiare nulla, scarico da lontano solo per creature mai in combattimento, con soglie misurate sul PC.
- Armi (768 MiB nella misura): scena di misura non ancora identificata.
- Ombre e metà dei pixel: lossy, da approvare.

## Prossimo passo
Misurare sul PC la parte della decorazione che pesa di più sulla gola, poi confrontare la PR 523 da vicino e da lontano.
