#!/bin/sh
# Avvio del container: storico e indice si costruiscono solo se mancano (stanno sul volume
# /app/stato), poi parte l'API su tutte le interfacce.
set -e
cd /app

# docker --env-file tiene gli spazi dopo "=" (python-dotenv invece li toglie): via quelli ai bordi.
if [ -n "$OPENAI_API_KEY" ]; then
    OPENAI_API_KEY=$(printf '%s' "$OPENAI_API_KEY" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
    export OPENAI_API_KEY
fi

mkdir -p /app/stato/chroma

if [ ! -f dati/gare.db ]; then
    echo "Storico assente: lo costruisco dal campione (dati/campione_esiti.csv)."
    python scripts/costruisci_db.py
else
    echo "Storico presente: dati/gare.db."
fi

if python -c "import sys; sys.path[:0] = ['.', 'scripts']; import indicizza_documenti as i, aikit.vectorstore as v; sys.exit(0 if v.apri_collection(i.COLLECTION).count() else 1)"; then
    echo "Indice presente: non lo ricostruisco."
else
    if [ -z "$OPENAI_API_KEY" ]; then
        echo "Indice assente e OPENAI_API_KEY mancante: avvia con --env-file .env." >&2
        exit 1
    fi
    echo "Indice assente: indicizzo gare e Codice (qualche minuto, embedding OpenAI)."
    python scripts/indicizza_documenti.py
fi

exec uvicorn api:app --app-dir scripts --host 0.0.0.0 --port 8000
