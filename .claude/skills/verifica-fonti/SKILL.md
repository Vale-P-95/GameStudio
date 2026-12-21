---
name: verifica-fonti
description: >
  Verifica sul web le fonti di miti, folklore, libri, film e dati di mercato prima di usarle in trama,
  creature o idee, e corregge i documenti dove la memoria sbaglia. Usala ogni volta che un documento
  cita un racconto, un'opera, una data o un numero come base. Non per scegliere idee da altri giochi
  (`analisi-giochi-riferimento`).
---

# Verifica delle fonti

La memoria di un modello sbaglia con sicurezza su dettagli di miti e libri (è già successo: giara di
Pandora, prede di Anansi, rito di adozione ne L'ombra del vento). Un dettaglio sbagliato nella lore
diventa un errore canonico. Questa skill dice come controllarlo.

## Procedura

1. **Elenca le affermazioni verificabili** del documento: personaggi, oggetti, ordine degli eventi,
   date, autori, numeri. Una riga per affermazione.
2. **Cerca almeno una fonte per riga**, preferendo in ordine: testo o edizione dell'opera, enciclopedia
   (Wikipedia, Britannica, worldhistory.org), studio accademico, sito di un museo. Evita blog e wiki di fan
   come unica fonte. Con `WebFetch` leggi la pagina, non fidarti dello snippet.
3. **Assegna un esito** a ogni riga: `confermato`, `corretto` (la memoria sbagliava: scrivi il fatto giusto),
   `variante` (esistono più versioni: indica quale usiamo), `non verificato` (nessuna fonte trovata).
4. **Correggi il documento** dove l'esito è `corretto` o `variante`. Non cancellare i `non verificato`: lasciali
   dichiarati, con la frase "da non usare come fatto".
5. **Aggiungi in fondo al documento** la tabella "Verifica delle fonti (data)" con il template sotto.
6. **Distingui fonte e adattamento**: ciò che inventiamo noi non va in tabella, va segnato come
   "nostra invenzione ispirata a ...".
7. **Segnala le conseguenze** alle sessioni che hanno già usato il dato (messaggio con il file e la riga).

## Template tabella

| Affermazione | Esito | Fonte (titolo e indirizzo) | Nota o correzione |
| --- | --- | --- | --- |

## Checklist

- [ ] Ogni affermazione usata come base ha una riga.
- [ ] Nessun esito `confermato` poggia solo su una fonte di fan o su uno snippet.
- [ ] Le varianti dicono quale scegliamo e perché.
- [ ] I `non verificato` sono marcati nel testo.
- [ ] Dati di mercato: data di lettura e limite (aggregatore, non Steam) indicati.
- [ ] Il documento corretto è stato riletto dopo le modifiche.

## Script

`.claude/skills/verifica-fonti/check-tabella.sh <file.md>` controlla che il file abbia la sezione
"Verifica delle fonti" e che nessuna riga abbia l'esito vuoto. Stampa osservazioni, non verdetti.
