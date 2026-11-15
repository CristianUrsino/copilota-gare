# Istruzioni per il coding agent

Il riferimento del progetto (idea, vincoli, decisioni, milestone) è [docs/PIANO.md](docs/PIANO.md).

Il codice deve essere scritto bene e seguire le best practices: è un criterio di qualità del progetto, non un extra.

## I 4 fondamenti

1. **Prima di scrivere codice.** Non fare supposizioni silenziose: dichiara esplicitamente ogni assunzione. Se la richiesta è ambigua, chiedi chiarimenti prima di procedere invece di scegliere un'interpretazione arbitraria. Se ci sono più interpretazioni ragionevoli, presentale tutte. Segnala trade-off rilevanti o alternative più semplici.
2. **Semplicità prima di tutto.** Implementa il minimo necessario per la richiesta, senza feature speculative, astrazioni premature, configurabilità o infrastruttura non richieste. Preferisci la soluzione più semplice quando esiste.
3. **Modifiche chirurgiche.** Modifica solo ciò che serve per la richiesta, senza refactoring, cleanup, cambi di formattazione o commenti o "miglioramenti" non richiesti. Non eliminare codice esistente che ritieni inutile senza prima segnalarlo. Ogni modifica deve essere riconducibile direttamente alla richiesta.
4. **Esecuzione orientata all'obiettivo.** Chiarisci il risultato atteso prima di modificare, definisci criteri di successo verificabili quando possibile, verifica concretamente dopo la modifica che il problema sia risolto. Per i bug riproducibili, riproduci il problema prima della correzione e conferma che il test passi dopo.

## Best practices del progetto

- Rispetta lo stack e le versioni fissate del corso; non aggiungere dipendenze non richieste.
- Riusa `aikit` (loader, chunk, embeddings, vectorstore, client LLM) invece di riscrivere ciò che esiste già.
- Type hints sulle funzioni pubbliche; nomi chiari; funzioni piccole con una sola responsabilità.
- Configurazione e segreti solo dal `.env` (via `python-dotenv`). Mai chiavi nel codice o nei commit.
- Downloader dei dati separato dall'app; l'app legge solo il database.
- SQL generato dal modello in sola lettura (solo `SELECT`).
- Test con `pytest`. Per un bug: prima un test che lo riproduce, poi la correzione.
- Gestione esplicita degli errori (niente `except: pass`), con messaggi utili.
- Commit piccoli e messaggi chiari.
- Nel `.gitignore`: `.env`, `gare.db`, cache, e qualsiasi dato personale.
- Aggiorna il README man mano: a ogni milestone che aggiunge un comando o un passo eseguibile, aggiorna la sezione d'uso/setup del README nello stesso commit. I dettagli di presentazione (panoramica, scelte, risultati) si rifiniscono alla milestone finale.
