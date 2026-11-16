"""Interrogazioni sullo storico delle gare (dati/gare.db), sempre in sola lettura.

Usato dalla chat (scripts/chat.py) e pensato per la scheda "partecipare o no" (milestone 12):
    query_db(sql)                                       SQL scritto dall'LLM: solo una SELECT, max 50 righe
    gare_simili(cpv_divisione, regione, tipo_appalto)   statistiche dei ribassi delle gare simili

Le medie dello storico sono indicative (decisione 11): gli esiti coprono solo una parte delle
gare e mescolano procedure competitive e affidamenti diretti. La politica di calcolo
definitiva (es. escludere gli affidamenti diretti o i ribassi a 0) si decide alla milestone 12.
"""
import re
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
FILE_DB = RADICE / "dati" / "gare.db"
LIMITE_RIGHE = 50

# Descrizione della tabella per l'LLM (istruzioni del tool query_db). Valori come nello storico.
SCHEMA_GARE = """Esegue UNA query SQL di sola lettura (solo SELECT, dialetto SQLite) sullo storico delle
gare aggiudicate (Banca Dati SCP del MIT) e restituisce al massimo 50 righe.
Tabella gare, una riga per gara:
- cig TEXT: codice CIG (chiave)
- cpv TEXT: codice CPV, es. '90919200-4'
- cpv_divisione TEXT: prime 2 cifre del CPV, es. '90' (pulizia e servizi ambientali), '45' (lavori
  di costruzione), '33' (apparecchiature mediche), '42' (macchinari)
- tipo_appalto TEXT: 'Servizi', 'Forniture' o 'Lavori' (iniziale maiuscola: confronta con
  LOWER(tipo_appalto) = 'servizi')
- tipo_procedura TEXT: es. 'Procedura aperta', 'Procedura ristretta', 'Affidamento diretto',
  'Procedura negoziata senza previa pubblicazione'; NULL per circa due terzi delle gare
- regione TEXT: una tra 'Abruzzo', 'Basilicata', 'Calabria', 'Campania', 'Emilia-Romagna',
  'Friuli-Venezia Giulia', 'Lazio', 'Liguria', 'Lombardia', 'Marche', 'Molise', 'Piemonte',
  'Puglia', 'Sardegna', 'Sicilia', 'Toscana', 'Trentino-Alto Adige', 'Umbria',
  "Valle d'Aosta", 'Veneto'
- importo_base REAL: importo a base di gara in euro
- importo_aggiudicazione REAL: importo di aggiudicazione in euro (spesso NULL)
- ribasso REAL: ribasso di aggiudicazione in percentuale 0-100; NULL se l'esito non è noto
- ribasso_fonte TEXT: 'dichiarato' (pubblicato dall'ente), 'calcolato' (dagli importi) o NULL
- criterio_aggiudicazione TEXT: 'Prezzo più basso' o 'Offerta economicamente più vantaggiosa...'
  con varianti (usa LIKE); spesso NULL
- data_aggiudicazione TEXT: 'AAAA-MM-GG' (filtra l'anno con data_aggiudicazione LIKE '2023%')
- stazione_appaltante TEXT: ente che ha bandito la gara
Regole:
- Per un settore filtra su cpv_divisione; usa tipo_appalto solo come ripiego quando il CPV manca.
- Per contare le gare usa COUNT(*) senza filtrare su ribasso, e riporta anche COUNT(ribasso)
  (quante gare hanno il ribasso). Il ribasso medio è AVG(ribasso), che ignora già i NULL."""

INIZIO_SELECT = re.compile(r"^\s*select\b", re.IGNORECASE)


class QueryNonAmmessa(ValueError):
    """La query non è una singola SELECT."""


def connetti(db: Path = FILE_DB) -> sqlite3.Connection:
    """Connessione in sola lettura: con mode=ro SQLite rifiuta qualsiasi scrittura."""
    if not db.exists():
        raise FileNotFoundError(f"Storico non trovato: {db}. Costruiscilo con scripts/costruisci_db.py.")
    return sqlite3.connect(f"{db.as_uri()}?mode=ro", uri=True)


def valida_select(sql: str) -> str:
    """La query senza il ";" finale, se è una sola SELECT; altrimenti QueryNonAmmessa.

    Prudente: rifiuta anche un ";" dentro una stringa. La sola lettura è comunque garantita
    dalla connessione mode=ro.
    """
    query = sql.strip().removesuffix(";").strip()
    if ";" in query:
        raise QueryNonAmmessa("è ammessa una sola istruzione (niente ';' in mezzo alla query).")
    if not INIZIO_SELECT.match(query):
        raise QueryNonAmmessa("sono ammesse solo query SELECT (niente INSERT, UPDATE, DELETE, DROP, ATTACH, PRAGMA...).")
    return query


def query_db(sql: str, db: Path = FILE_DB, limite: int = LIMITE_RIGHE) -> str:
    """Esegue una SELECT sullo storico e restituisce le righe come testo (colonne separate da |).

    Gli errori (query non ammessa, SQL sbagliato, db mancante) tornano come testo che inizia
    con "Errore:", così l'agente può leggerli e correggere la query.
    """
    try:
        query = valida_select(sql)
        with closing(connetti(db)) as connessione:
            cursore = connessione.execute(query)
            colonne = [descrizione[0] for descrizione in cursore.description]
            righe = cursore.fetchmany(limite + 1)  # una in più per sapere se il risultato è troncato
    except (QueryNonAmmessa, sqlite3.Error, FileNotFoundError) as errore:
        return f"Errore: {errore}"
    testo = "\n".join([" | ".join(colonne)] + [" | ".join(str(v) for v in riga) for riga in righe[:limite]])
    if len(righe) > limite:
        testo += f"\n(risultato troncato: mostrate solo le prime {limite} righe; usa filtri o aggregazioni)"
    return testo


@dataclass
class GareSimili:
    """Statistiche dei ribassi delle gare simili nello storico."""

    criterio: str  # descrizione del criterio usato, es. "divisione CPV 90 + Lombardia"
    ripiego: bool  # True se la divisione CPV mancava e si è usato tipo appalto + regione
    gare: int
    con_ribasso: int
    ribasso_medio: float | None  # percentuale, sulle sole gare con ribasso
    ribasso_zero: int


def filtro_simili(cpv_divisione: str | None, regione: str,
                  tipo_appalto: str | None) -> tuple[str, tuple[str, ...], str, bool]:
    """Filtro SQL delle gare simili (decisione 3): (WHERE, parametri, criterio, ripiego).

    Stessa divisione CPV e regione; se la divisione CPV manca, ripiega su tipo appalto + regione
    (senza distinzione di maiuscole).
    """
    if not regione:
        raise ValueError("Regione mancante: senza regione non si cercano gare simili.")
    if cpv_divisione:
        filtro, parametri = "cpv_divisione = ? AND regione = ?", (cpv_divisione, regione)
        criterio, ripiego = f"divisione CPV {cpv_divisione} + {regione}", False
    elif tipo_appalto:
        filtro, parametri = "LOWER(tipo_appalto) = LOWER(?) AND regione = ?", (tipo_appalto, regione)
        criterio, ripiego = f"tipo appalto {tipo_appalto.lower()} + {regione} (ripiego: CPV mancante)", True
    else:
        raise ValueError("Mancano sia la divisione CPV sia il tipo di appalto: impossibile cercare gare simili.")
    return filtro, parametri, criterio, ripiego


def gare_simili(cpv_divisione: str | None, regione: str, tipo_appalto: str | None,
                db: Path = FILE_DB) -> GareSimili:
    """Gare dello storico con stessa divisione CPV e regione, con ripiego (vedi filtro_simili)."""
    filtro, parametri, criterio, ripiego = filtro_simili(cpv_divisione, regione, tipo_appalto)
    with closing(connetti(db)) as connessione:
        gare, con_ribasso, media, zero = connessione.execute(
            f"SELECT COUNT(*), COUNT(ribasso), AVG(ribasso), COALESCE(SUM(ribasso = 0), 0) FROM gare WHERE {filtro}",
            parametri,
        ).fetchone()
    return GareSimili(criterio, ripiego, gare, con_ribasso, media, zero)
