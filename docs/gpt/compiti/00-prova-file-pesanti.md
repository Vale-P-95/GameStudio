# 0. Prova dei file pesanti

**Chi:** Claude prepara, Valerio avvia. **Perché viene prima di tutto:** collegare subito GameStudio potrebbe consumare in un colpo il traffico LFS del mese.

## Che cosa sappiamo (2/1/2027)

- Le versioni attuali pesano circa 20 GB in `main` e 21 GB nel ramo del gioco. Il limite è di 10 GB di traffico al mese ([regole](../../REGOLE.md), §1.15).
- La [documentazione di Codex](https://learn.chatgpt.com/docs/environments/cloud-environment) non dice se scarica i file LFS. Due utenti hanno scritto nel 2025 che li scarica prima dello script di avvio e che non si riesce a impedirlo ([discussione](https://community.openai.com/t/can-we-disable-git-lfs-for-codex-containers-to-avoid-unnecessary-github-costs/1295801)). Può essere cambiato.
- Con il piano personale di base la macchina di Codex ha [8 GB di disco](https://learn.chatgpt.com/docs/environments/cloud-environments): con i file veri GameStudio non ci starebbe.

## La prova

Un repository privato minuscolo con un solo file LFS da 1 MB e due rami: `main`, normale, e `senza-lfs`, che in più ha un file `.lfsconfig` con `fetchexclude = *`. Nel caso peggiore si consuma qualche megabyte.

Testo da incollare in Codex, una volta per ramo:

```
Non modificare nulla. Esegui questi comandi e riportami l'uscita completa:
git branch --show-current; git log --oneline -3; wc -c prova.bin; git lfs version; git lfs env | grep -i -E "fetch|smudge"; df -h .
```

`prova.bin` da circa 130 byte vuol dire puntatore, cioè non scaricato. Da 1.000.000 byte vuol dire scaricato.

| `main` | `senza-lfs` | Che cosa si fa |
| --- | --- | --- |
| puntatore | puntatore | Si collega GameStudio e si passa al compito 1 |
| scaricato | puntatore | Claude prepara un ramo di partenza con `.lfsconfig`; GameStudio si collega dopo |
| scaricato | scaricato | GameStudio **non** si collega al cloud: Codex lavora sul PC, in una copia a parte senza file pesanti |

Git LFS si comporta così, provato con la versione 3.8.1: chi clona direttamente il ramo con `.lfsconfig` riceve puntatori; chi clona `main` e poi cambia ramo ha già scaricato tutto.

## La copia a parte sul PC, se serve

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --branch claude/project-thread-so3ybj --single-branch https://github.com/Vale-P-95/GameStudio.git GameStudio-gpt
cd GameStudio-gpt
git lfs install --local --skip-smudge
git config lfs.fetchexclude "*"
```

Su Windows si usa Git Bash. Anche cambiando ramo o creando un worktree restano puntatori (provato su Linux). È una cartella diversa da quella del gioco, e non si usa mentre si misurano gli fps.
