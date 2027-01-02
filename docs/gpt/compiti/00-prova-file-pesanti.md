# 0. Prova dei file pesanti

**Chi:** Claude prepara, Valerio avvia. **Perché viene prima di tutto:** collegare subito GameStudio potrebbe consumare in un colpo il traffico LFS del mese.

## Che cosa sappiamo (2/1/2027)

- Le versioni attuali pesano circa 20 GB in `main` e 21 GB nel ramo del gioco. Il limite è di 10 GB di traffico al mese ([regole](../../REGOLE.md), §1.15).
- La [documentazione di Codex](https://learn.chatgpt.com/docs/environments/cloud-environment) non dice se scarica i file LFS. Due utenti hanno scritto nel 2025 che li scarica prima dello script di avvio e che non si riesce a impedirlo ([discussione](https://community.openai.com/t/can-we-disable-git-lfs-for-codex-containers-to-avoid-unnecessary-github-costs/1295801)). Nella nostra prova il clone automatico non li ha scaricati.
- Con il piano personale di base la macchina di Codex ha [8 GB di disco](https://learn.chatgpt.com/docs/environments/cloud-environments): con i file veri GameStudio non ci starebbe.

## Che cosa è successo (2/1/2027)

Su un repository privato minuscolo, con un solo file LFS da 1 MB:

| Giro | Esito |
| --- | --- |
| 1, senza istruzioni | Il clone automatico lascia il puntatore (132 byte). Poi l'agente che configura l'ambiente attiva LFS da solo e scarica il file |
| 2, con l'avviso in cima ad `AGENTS.md` e lo script | File non scaricato. Il blocco però valeva solo nella configurazione isolata che l'agente si era creato, non nelle attività normali |
| 3, con il blocco scritto nel clone e nella macchina | **Riuscito.** In un'attività nuova, su ambiente pubblicato: «BLOCCO ATTIVO», 132 byte, Godot 4.7.2 |
| GameStudio | **Collegato.** «BLOCCO ATTIVO», nessun file pesante scaricato, configurazione in 16 minuti. Senza `sudo` il blocco vale nel clone e per l'utente, non per tutto il sistema: basta |

Perciò [ambiente.sh](../ambiente.sh) scrive il blocco nel clone e, se può, in tutta la macchina, con un indirizzo LFS finto: anche un `git lfs pull` per nome fallisce senza scaricare. Provato su Linux con la 3.8.1, anche dopo `git lfs install --force`; l'invio di un ramo di solo codice funziona. Vale solo dove si lancia lo script: CI e sessioni di Claude non cambiano.

## Il controllo

```
Non modificare nulla. Esegui questi comandi e riportami l'uscita completa:
bash docs/gpt/ambiente.sh --controlla; wc -c prova.bin; godot --version
```

Va bene con «BLOCCO ATTIVO» e `prova.bin` da 132 byte. Si ripete in un'attività nuova ogni volta che si crea o si cambia un ambiente. Se il file pesa 1.000.000 byte GameStudio **non** si collega al cloud e si usa la copia sul PC.

## La copia a parte sul PC, se serve

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --branch claude/project-thread-so3ybj --single-branch https://github.com/Vale-P-95/GameStudio.git GameStudio-gpt
cd GameStudio-gpt
git lfs install --local --skip-smudge
git config lfs.fetchexclude "*"
```

Su Windows si usa Git Bash. Anche cambiando ramo o creando un worktree restano puntatori (provato su Linux). È una cartella diversa da quella del gioco, e non si usa mentre si misurano gli fps.
