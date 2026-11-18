# Copilota gare d'appalto

[![CI](https://github.com/CristianUrsino/copilota-gare/actions/workflows/ci.yml/badge.svg)](https://github.com/CristianUrsino/copilota-gare/actions/workflows/ci.yml)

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
python scripts/valuta_schede.py --lanci 3 --cartella <cartella>   # schede "partecipare o no" sulle 6 gare contro il controllo a mano (dati/controllo_schede.json): verdetti, esiti, flag, fonti, costo, tempo; --solo-conteggi riconta i lanci già salvati
pytest                                     # test automatici (nessuna chiamata all'LLM)
```

La chat salva la conversazione in `dati/sessioni.db`: riaprendola con lo stesso `--sessione` riprende da dove era rimasta. Riga vuota o `esci` per uscire.

### API e pagina web (in locale)

```
uvicorn api:app --app-dir scripts          # poi apri http://127.0.0.1:8000 (documentazione delle API su /docs)
```

Servono gli stessi prerequisiti della CLI (`.env` con `OPENAI_API_KEY`, indice Chroma, `dati/gare.db`). La pagina permette di scegliere una gara o caricarne una nuova, vedere la scheda estratta, calcolare la scheda "partecipare o no" e usare la chat con fonti e costi. Le API (`scripts/api.py`) sono uno strato sottile sopra gli script:

| Metodo e percorso | Cosa fa |
|---|---|
| `GET /gare` | elenco delle gare (cartella e oggetto dalla scheda) |
| `GET /gare/{gara}/scheda` | scheda estratta |
| `POST /gare/{gara}/decisione` | scheda "partecipare o no", ricalcolata e salvata in `decisione.json` (costo in `costo_usd`) |
| `POST /chat` | `{gara, sessione, messaggio}` → risposta, fonti, costo del turno e della sessione; la sessione è la stessa di `scripts/chat.py --sessione` |
| `POST /gare` | caricamento di una gara nuova (form con `nome` e uno o più `file`): crea `dati/gare/<nome>/`, indicizza solo quella gara ed estrae la scheda |

Caricamento: il nome diventa uno slug (minuscole, cifre e trattini; niente percorsi), sono ammessi solo PDF e DOCX fino a 20 MB l'uno (al massimo 10 file), una gara già esistente dà errore. Se l'indicizzazione o l'estrazione non riescono, la cartella e i chunk aggiunti vengono tolti. Il costo della sessione è il totale da quando l'API è partita, come nella CLI.

### Con Docker

Dalla radice della repo, con il file `.env` (serve solo `OPENAI_API_KEY`):

```
docker build -t copilota-gare .
docker run --rm --env-file .env -p 8000:8000 -v copilota-stato:/app/stato copilota-gare
```

Poi apri http://127.0.0.1:8000. Al primo avvio il container costruisce lo storico dal campione e l'indice dei documenti (qualche minuto, embedding OpenAI); indice, storico e sessioni della chat restano nel volume `copilota-stato`, quindi gli avvii successivi partono in pochi secondi senza ricostruire nulla. La chiave non entra nell'immagine: arriva solo all'avvio con `--env-file`. Il container gira con un utente non root. Le gare caricate dalla pagina restano nel container e si perdono quando viene eliminato (con `--rm`, alla chiusura).

### Integrazione continua

A ogni push e pull request GitHub Actions ([.github/workflows/ci.yml](.github/workflows/ci.yml)) installa le dipendenze, lancia `pytest` (test con servizi finti, nessuna chiave) e verifica che l'immagine Docker si costruisca. La griglia di valutazione con il modello vero ha un workflow separato, solo manuale ([.github/workflows/griglia.yml](.github/workflows/griglia.yml)): Actions → Griglia → Run workflow; usa il secret `OPENAI_API_KEY` del repository, costruisce storico e indice, esegue la griglia con 1 ripetizione e salva `docs/griglia-risultati.md` come artifact dell'esecuzione.

Con `--gara` l'agente può anche elencare, cercare e leggere (a pagine, in sola lettura) i file della cartella della gara, compresi gli allegati in `dati/gare/<gara>/allegati/`: gli allegati non vengono indicizzati, si leggono a richiesta.

### Scadenze su Notion (MCP, facoltativo)

Con `--gara` la chat può creare le scadenze della gara come pagine di un database Notion, tramite il server MCP ufficiale di Notion (`@notionhq/notion-mcp-server`, avviato con `npx`: serve Node.js).

1. Su Notion crea un'integrazione interna (notion.so/profile/integrations) e copia il token.
2. Crea un database con una colonna titolo, una colonna di tipo **data** e, se vuoi, una colonna **Tipo** (selezione o testo); dal menu `...` del database, *Connessioni*, aggiungi l'integrazione.
3. Nel `.env`: `NOTION_TOKEN=` (il token) e `NOTION_DATABASE_ID=` (l'ID nel link del database).

Uso: `python scripts/chat.py --sessione <nome> --gara <gara>`, poi per esempio "crea le scadenze su Notion". Il programma mostra l'elenco preso dalla scheda (nome, data, tipo; le date mancanti o non valide sono escluse, con il motivo) e crea le pagine solo dopo un `s` esplicito: la conferma è imposta dal codice (approvazione del tool), non dal modello. Il modello non riceve i tool del server MCP: il codice usa solo la lettura delle colonne del database e la creazione di pagine, niente modifiche o cancellazioni. Senza `NOTION_TOKEN` la funzione non si attiva e la chat funziona come prima. Le scadenze su Notion funzionano dalla CLI locale: non dall'API web né dal container Docker, che non ha Node.js.

La scheda "partecipare o no" confronta i requisiti della gara con il profilo dell'azienda (`dati/profilo_azienda.md`): il modello classifica ogni requisito come posseduto, mancante o da verificare, citando il passo del documento e le righe del profilo; storico, controlli (importo, regione, scadenza) e verdetto sono calcolati in codice con regole fisse. Con `--gara` la chat la legge con il tool `scheda_decisione`, senza ricalcolarla. Due semplificazioni dei controlli: una gara fuori dalle regioni operative è un rischio medio (non porta da sola alla riserva) e l'importo a base di gara si confronta con il fatturato medio annuo senza dividerlo per la durata del contratto.

## Dati

Storico gare dalla Banca Dati SCP del MIT ([dati.mit.gov.it](https://dati.mit.gov.it)), licenza CC-BY 4.0.
