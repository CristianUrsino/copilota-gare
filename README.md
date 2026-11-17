# Copilota gare d'appalto

Un assistente AI che aiuta le PMI a leggere i bandi pubblici e a decidere se partecipare, basato sugli open data di ANAC e MIT.

Il piano del progetto è in [docs/PIANO.md](docs/PIANO.md).

## Setup

Richiede Python 3.12 (o >= 3.10).

Windows (PowerShell):

```
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS / Linux:

```
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`aikit/hybrid.py` e `aikit/rerank.py` (BM25 e re-ranking Cohere, dalla libreria del corso) non sono usati: richiedono `rank-bm25` e `cohere`, che non sono installati (ricerca ibrida e re-ranking scartati alla milestone 10, vedi `docs/note-griglia.md`).

## Uso

Dalla radice della repo:

```
python scripts/costruisci_db.py            # costruisce dati/gare.db dal campione incluso (offline)
python scripts/costruisci_db.py --scarica  # costruisce dati/gare.db dai dati completi del MIT (~500 MB)
python scripts/indicizza_documenti.py      # costruisce l'indice Chroma (gare + Codice); richiede OPENAI_API_KEY nel .env
python scripts/estrai_scheda.py            # estrae la scheda di ogni gara in dati/gare/<gara>/scheda.json; richiede OPENAI_API_KEY
python scripts/scheda_decisione.py --gara pulizie-villoresi   # scheda "partecipare o no" → dati/gare/<gara>/decisione.json; richiede scheda.json, indice, gare.db e OPENAI_API_KEY
python scripts/chat.py --sessione <nome>   # chat con l'agente (documenti, Codice, storico); richiede indice, gare.db e OPENAI_API_KEY
python scripts/chat.py --sessione <nome> --gara pulizie-villoresi   # ... su una gara (cartella in dati/gare/, serve la scheda.json)
python scripts/valuta.py --ripetizioni 3   # griglia di valutazione (dati/griglia.json) → docs/griglia-risultati.md; richiede OPENAI_API_KEY
pytest                                     # test automatici (nessuna chiamata all'LLM)
```

La chat salva la conversazione in `dati/sessioni.db`: riaprendola con lo stesso `--sessione` riprende da dove era rimasta. Riga vuota o `esci` per uscire.

Con `--gara` l'agente può anche elencare, cercare e leggere (a pagine, in sola lettura) i file della cartella della gara, compresi gli allegati in `dati/gare/<gara>/allegati/`: gli allegati non vengono indicizzati, si leggono a richiesta.

La scheda "partecipare o no" confronta i requisiti della gara con il profilo dell'azienda (`dati/profilo_azienda.md`): il modello classifica ogni requisito come posseduto, mancante o da verificare, citando il passo del documento e le righe del profilo; storico, controlli (importo, regione, scadenza) e verdetto sono calcolati in codice con regole fisse. Con `--gara` la chat la legge con il tool `scheda_decisione`, senza ricalcolarla. Due semplificazioni dei controlli: una gara fuori dalle regioni operative è un rischio medio (non porta da sola alla riserva) e l'importo a base di gara si confronta con il fatturato medio annuo senza dividerlo per la durata del contratto.

## Dati

Storico gare dalla Banca Dati SCP del MIT ([dati.mit.gov.it](https://dati.mit.gov.it)), licenza CC-BY 4.0.
