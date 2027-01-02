# 1. Prova del giro

**Scopo:** vedere se Codex parte dal ramo giusto, non scarica i file pesanti, riesce a provare il codice e apre una PR come chiesto. Il contenuto è volutamente piccolo.

| | |
| --- | --- |
| Ramo di partenza e di arrivo | `claude/project-thread-so3ybj` |
| File che può scrivere | `docs/gpt/ambiente-codex.md` (nuovo), `tests/unit/levels/test_wind_strength.gd` (nuovo) |
| Dipende da | prova 0 superata |
| Controlla e unisce | Claude |

## Testo da incollare

```
Leggi AGENTS.md e docs/gpt/README.md, poi svolgi il compito docs/gpt/compiti/01-prova-del-giro.md.
Parti dal ramo claude/project-thread-so3ybj e apri una pull request verso lo stesso ramo.
Prima di tutto esegui: bash docs/gpt/ambiente.sh --controlla
Se non risponde «BLOCCO ATTIVO» fermati e scrivimelo. Se sei su main passa tu al ramo giusto, come scritto in AGENTS.md.
```

## Che cosa fare

1. **Prima di tutto**, controlla senza scaricare niente:
   - `bash docs/gpt/ambiente.sh --controlla`: deve rispondere «BLOCCO ATTIVO», altrimenti ti fermi;
   - passa al ramo di partenza come scritto in `AGENTS.md`, poi `git branch --show-current` e `git log --oneline -1`;
   - `wc -c addons/terrain_3d/bin/libterrain.linux.debug.x86_64.so`: circa 130 byte è giusto; 4,5 MB vuol dire file scaricati, quindi ti fermi;
   - `du -sh .` e `df -h .`.
2. Godot 4.7.2 è già installato dallo script dell'ambiente: controlla con `godot --version`. Se manca scrivilo.
3. Scrivi `tests/unit/levels/test_wind_strength.gd`, tre prove su `WindField.strength_at` (`src/levels/atmosphere/wind_field.gd`): con `swing` a zero dà la media; non scende mai sotto zero; resta entro media × (1 ± `swing`). Non modificare `wind_field.gd`.
4. Eseguile con `tools/ci/progetto_leggero.sh`.
5. Scrivi `docs/gpt/ambiente-codex.md`, al massimo 30 righe: esiti del punto 1, versioni di Git LFS, Python e Godot, tempo delle prove, che cosa non ha funzionato. Niente nomi di account né percorsi personali.

## Fatto quando

- [ ] le tre prove passano nella copia leggera e su GitHub («Via libera» verde);
- [ ] la PR cambia solo i due file e segue il formato di `AGENTS.md`;
- [ ] Claude ha confrontato il traffico LFS prima e dopo con Valerio.
