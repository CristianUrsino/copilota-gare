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

(`requirements.txt` per ora è vuoto: cresce con le milestone.)

## Uso

Dalla radice della repo:

```
python scripts/costruisci_db.py            # costruisce dati/gare.db dal campione incluso (offline)
python scripts/costruisci_db.py --scarica  # costruisce dati/gare.db dai dati completi del MIT (~500 MB)
python scripts/indicizza_documenti.py      # costruisce l'indice Chroma (gare + Codice); richiede OPENAI_API_KEY nel .env
python scripts/estrai_scheda.py            # estrae la scheda di ogni gara in dati/gare/<gara>/scheda.json; richiede OPENAI_API_KEY
```

## Dati

Storico gare dalla Banca Dati SCP del MIT ([dati.mit.gov.it](https://dati.mit.gov.it)), licenza CC-BY 4.0.
