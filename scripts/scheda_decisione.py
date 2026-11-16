"""Scheda "partecipare o no" di una gara: salva dati/gare/<gara>/decisione.json e la stampa in Markdown.

Uso (dalla radice della repo, con OPENAI_API_KEY nel .env, la scheda estratta con
scripts/estrai_scheda.py, l'indice di scripts/indicizza_documenti.py e lo storico dati/gare.db):
    python scripts/scheda_decisione.py --gara pulizie-villoresi

Logica e regole del verdetto in scripts/decisione.py.
"""
import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import ValidationError

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADICE))

import aikit.vectorstore as vectorstore  # noqa: E402
import chat  # noqa: E402  (scripts/chat.py: la stessa ricerca di cerca_documenti)
import decisione  # noqa: E402
from storico import FILE_DB  # noqa: E402

FILE_PROFILO = RADICE / "dati" / "profilo_azienda.md"


def main() -> None:
    parser = argparse.ArgumentParser(description="Scheda partecipare o no di una gara.")
    parser.add_argument("--gara", required=True, help="cartella in dati/gare/, es. pulizie-villoresi")
    parser.add_argument("--modello", default=decisione.MODELLO_REQUISITI)
    argomenti = parser.parse_args()

    load_dotenv(RADICE / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        sys.exit("OPENAI_API_KEY mancante: inseriscila nel file .env (vedi .env.example).")
    if not FILE_DB.exists():
        sys.exit(f"Storico non trovato: {FILE_DB}. Costruiscilo con scripts/costruisci_db.py.")
    scheda = chat.carica_scheda(argomenti.gara)  # esce con un messaggio se la scheda manca
    try:
        profilo = decisione.leggi_profilo(FILE_PROFILO)
    except (OSError, ValueError) as errore:
        sys.exit(f"Profilo azienda non leggibile: {errore}")

    def cerca_passi(requisito: str) -> tuple[list[dict], int]:
        passi, token = chat.cerca(requisito, argomenti.gara, k=decisione.PASSI_PER_REQUISITO, solo_gara=True)
        precedenti = [i for i in (decisione.id_precedente(p["id"]) for p in passi) if i]
        trovati = vectorstore.apri_collection(chat.COLLECTION).get(ids=precedenti) if precedenti else None
        testi = dict(zip(trovati["ids"], trovati["documents"])) if trovati else {}
        return decisione.con_chunk_precedente(passi, testi), token

    try:
        requisiti, costo_modello, token_embedding = decisione.valuta_requisiti(
            OpenAI(max_retries=3, timeout=180), argomenti.modello, scheda.get("requisiti", []), profilo, cerca_passi)
    except (ValidationError, ValueError) as errore:
        sys.exit(f"Valutazione dei requisiti non riuscita: {errore}")
    costo = costo_modello + chat.costo_embedding(token_embedding)
    risultato = decisione.decidi(argomenti.gara, scheda, requisiti, profilo, date.today(), argomenti.modello, costo)

    dati = risultato.come_dict()
    file_decisione = chat.CARTELLA_GARE / argomenti.gara / "decisione.json"
    file_decisione.write_text(json.dumps(dati, ensure_ascii=False, indent=2), encoding="utf-8")
    print(decisione.in_markdown(dati))
    print(f"\nSalvata in {file_decisione.relative_to(RADICE)}")


if __name__ == "__main__":
    main()
