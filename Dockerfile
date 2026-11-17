# API e pagina web del copilota gare (milestone 17).
#   docker build -t copilota-gare .
#   docker run --rm --env-file .env -p 8000:8000 -v copilota-stato:/app/stato copilota-gare
# La chiave OpenAI arriva solo all'avvio (--env-file): nell'immagine non ci sono segreti.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Prima le dipendenze: lo strato si ricostruisce solo se cambia requirements.txt.
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Indice (chroma/), storico (dati/gare.db) e sessioni (dati/sessioni.db) hanno percorsi fissi nel
# codice: puntano con link simbolici a /app/stato, che è il volume, così non si ricostruiscono a
# ogni avvio. Utente non root: scrive solo sul volume e nelle cartelle delle gare (decisione.json,
# gare caricate dalla pagina).
RUN useradd --create-home --uid 1000 copilota \
    && mkdir -p /app/stato/chroma \
    && ln -s /app/stato/chroma /app/chroma \
    && ln -s /app/stato/gare.db /app/dati/gare.db \
    && ln -s /app/stato/sessioni.db /app/dati/sessioni.db \
    && sed -i 's/\r$//' docker/avvio.sh \
    && chmod +x docker/avvio.sh \
    && chown -R copilota:copilota /app/stato /app/dati/gare

USER copilota
VOLUME /app/stato
EXPOSE 8000
CMD ["docker/avvio.sh"]
