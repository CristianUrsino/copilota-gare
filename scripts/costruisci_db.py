"""Costruisce dati/gare.db (tabella "gare", una riga per CIG) dagli esiti MIT SCP del 2023.

Uso (dalla radice della repo):
    python scripts/costruisci_db.py                     # dal campione dati/campione_esiti.csv (offline)
    python scripts/costruisci_db.py --scarica           # dal CSV completo del MIT
    python scripts/costruisci_db.py --rigenera-campione # riscrive dati/campione_esiti.csv

Fonte: https://dati.mit.gov.it/scp/v_od_esiti.csv (MIT, licenza CC-BY 4.0).
"""
import argparse
import csv
import http.client
import re
import sqlite3
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from collections.abc import Iterable, Iterator
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
URL_ESITI = "https://dati.mit.gov.it/scp/v_od_esiti.csv"
FILE_GREZZO = RADICE / "dati" / "grezzi" / "v_od_esiti.csv"
FILE_CAMPIONE = RADICE / "dati" / "campione_esiti.csv"
FILE_DB = RADICE / "dati" / "gare.db"

ANNO = "2023"
TENTATIVI_DOWNLOAD = 30
BLOCCO_DOWNLOAD = 1024 * 1024
RIGHE_CAMPIONE = 500
MAX_PER_GRUPPO_CAMPIONE = 5
# Coppie (divisione CPV, regione) delle gare di prova: nel campione con più righe,
# così il confronto con lo storico funziona anche offline.
COPPIE_GARANTITE = [
    ("42", "Piemonte"), ("90", "Campania"), ("90", "Toscana"),
    ("90", "Sicilia"), ("90", "Emilia-Romagna"), ("90", "Lombardia"),
]
MAX_PER_COPPIA_GARANTITA = 40

# Solo le colonne grezze necessarie: quelle personali (rup, aggiudicatario, cf_aggiudicatario) restano fuori.
COLONNE_GREZZE = [
    "cig", "cpv", "tipo_appalto", "tipo_procedura", "criterio_aggiudicazione",
    "luogo_esecuzione_nuts", "luogo_esecuzione_istat", "provincia_stazione_appaltante",
    "imp_lotto", "imp_di_aggiudicazione", "ribasso_di_aggiudicazione",
    "data_aggiudicazione_definitiva", "data_pubblicazione_esito", "data_pubblicazione_scp",
    "denominazione_stazione_appaltante",
]

COLONNE_GARE = [
    "cig", "cpv", "cpv_divisione", "tipo_appalto", "tipo_procedura", "regione",
    "importo_base", "importo_aggiudicazione", "ribasso", "ribasso_fonte",
    "criterio_aggiudicazione", "data_aggiudicazione", "stazione_appaltante",
]

REGIONE_DA_NUTS2 = {
    "ITC1": "Piemonte", "ITC2": "Valle d'Aosta", "ITC3": "Liguria", "ITC4": "Lombardia",
    "ITF1": "Abruzzo", "ITF2": "Molise", "ITF3": "Campania", "ITF4": "Puglia",
    "ITF5": "Basilicata", "ITF6": "Calabria", "ITG1": "Sicilia", "ITG2": "Sardegna",
    "ITH1": "Trentino-Alto Adige", "ITH2": "Trentino-Alto Adige", "ITH3": "Veneto",
    "ITH4": "Friuli-Venezia Giulia", "ITH5": "Emilia-Romagna", "ITI1": "Toscana",
    "ITI2": "Umbria", "ITI3": "Marche", "ITI4": "Lazio",
}

# Codice ISTAT del comune a 9 cifre: le prime 3 sono il codice della regione.
REGIONE_DA_ISTAT = {
    "001": "Piemonte", "002": "Valle d'Aosta", "003": "Lombardia", "004": "Trentino-Alto Adige",
    "005": "Veneto", "006": "Friuli-Venezia Giulia", "007": "Liguria", "008": "Emilia-Romagna",
    "009": "Toscana", "010": "Umbria", "011": "Marche", "012": "Lazio", "013": "Abruzzo",
    "014": "Molise", "015": "Campania", "016": "Puglia", "017": "Basilicata", "018": "Calabria",
    "019": "Sicilia", "020": "Sardegna",
}

PROVINCE_PER_REGIONE = {
    "Piemonte": "AL AT BI CN NO TO VB VC",
    "Valle d'Aosta": "AO",
    "Lombardia": "BG BS CO CR LC LO MB MI MN PV SO VA",
    "Trentino-Alto Adige": "BZ TN",
    "Veneto": "BL PD RO TV VE VI VR",
    "Friuli-Venezia Giulia": "GO PN TS UD",
    "Liguria": "GE IM SP SV",
    "Emilia-Romagna": "BO FC FE MO PC PR RA RE RN",
    "Toscana": "AR FI GR LI LU MS PI PO PT SI",
    "Umbria": "PG TR",
    "Marche": "AN AP FM MC PU",
    "Lazio": "FR LT RI RM VT",
    "Abruzzo": "AQ CH PE TE",
    "Molise": "CB IS",
    "Campania": "AV BN CE NA SA",
    "Puglia": "BA BR BT FG LE TA",
    "Basilicata": "MT PZ",
    "Calabria": "CS CZ KR RC VV",
    "Sicilia": "AG CL CT EN ME PA RG SR TP",
    "Sardegna": "CA CI NU OR SS SU",
}
REGIONE_DA_PROVINCIA = {
    sigla: regione for regione, sigle in PROVINCE_PER_REGIONE.items() for sigla in sigle.split()
}

FORMATO_CPV = re.compile(r"^\d{8}-\d$")


# ---------------------------------------------------------------- download

def dimensione_remota(url: str) -> int:
    """Dimensione in byte dichiarata dal server (Content-Length)."""
    richiesta = urllib.request.Request(url, method="HEAD")
    with urllib.request.urlopen(richiesta, timeout=60) as risposta:
        valore = risposta.headers.get("Content-Length")
    if valore is None:
        raise RuntimeError(f"Il server non dichiara la dimensione di {url}: impossibile verificare il download.")
    return int(valore)


def scarica_con_ripresa(url: str, destinazione: Path) -> None:
    """Scarica url in destinazione, riprendendo con HTTP Range se la connessione cade.

    Il file finale compare solo a download completo e verificato; se esiste già con la
    dimensione giusta viene riusato.
    """
    totale = dimensione_remota(url)
    if destinazione.exists() and destinazione.stat().st_size == totale:
        print(f"Riuso {destinazione} ({totale} byte), già completo.")
        return
    destinazione.parent.mkdir(parents=True, exist_ok=True)
    parziale = destinazione.with_name(destinazione.name + ".part")

    for tentativo in range(1, TENTATIVI_DOWNLOAD + 1):
        inizio = parziale.stat().st_size if parziale.exists() else 0
        if inizio >= totale:
            break
        print(f"Download {url}: tentativo {tentativo}, da byte {inizio} su {totale}")
        richiesta = urllib.request.Request(url, headers={"Range": f"bytes={inizio}-"})
        try:
            with urllib.request.urlopen(richiesta, timeout=120) as risposta:
                if inizio > 0 and risposta.status != 206:
                    raise RuntimeError(f"Il server non supporta la ripresa (HTTP {risposta.status}).")
                with open(parziale, "ab") as file:
                    while blocco := risposta.read(BLOCCO_DOWNLOAD):
                        file.write(blocco)
        except (urllib.error.URLError, http.client.HTTPException, ConnectionError, TimeoutError) as errore:
            print(f"  connessione interrotta ({errore.__class__.__name__}: {errore}), riprendo")

    ricevuti = parziale.stat().st_size if parziale.exists() else 0
    if ricevuti != totale:
        raise RuntimeError(
            f"Download incompleto: {ricevuti} byte su {totale} dopo {TENTATIVI_DOWNLOAD} tentativi. "
            f"Rilancia il comando: riprende da dove si è fermato."
        )
    parziale.replace(destinazione)
    print(f"Download completo: {destinazione} ({totale} byte).")


# ---------------------------------------------------------------- lettura e selezione

def leggi_righe(percorso: Path) -> Iterator[dict[str, str]]:
    """Legge il CSV riga per riga, tenendo solo le COLONNE_GREZZE."""
    csv.field_size_limit(10**8)
    with open(percorso, encoding="utf-8", newline="") as file:
        lettore = csv.DictReader(file)
        mancanti = set(COLONNE_GREZZE) - set(lettore.fieldnames or [])
        if mancanti:
            raise ValueError(f"{percorso}: colonne mancanti {sorted(mancanti)}")
        for riga in lettore:
            yield {colonna: (riga[colonna] or "").strip() for colonna in COLONNE_GREZZE}


def data_riferimento(riga: dict[str, str]) -> str:
    """Data di aggiudicazione definitiva o, se manca, di pubblicazione dell'esito (AAAA-MM-GG)."""
    return (riga["data_aggiudicazione_definitiva"] or riga["data_pubblicazione_esito"])[:10]


def ultimo_esito_per_cig(righe: Iterable[dict[str, str]], anno: str) -> dict[str, dict[str, str]]:
    """Righe dell'anno indicato, una per CIG: l'esito con data_pubblicazione_scp più recente."""
    per_cig: dict[str, dict[str, str]] = {}
    for riga in righe:
        if not riga["cig"] or not data_riferimento(riga).startswith(anno):
            continue
        attuale = per_cig.get(riga["cig"])
        if attuale is None or riga["data_pubblicazione_scp"] > attuale["data_pubblicazione_scp"]:
            per_cig[riga["cig"]] = riga
    return per_cig


# ---------------------------------------------------------------- trasformazione

def numero(testo: str) -> float | None:
    try:
        return float(testo) if testo else None
    except ValueError:
        return None


def regione(riga: dict[str, str]) -> str | None:
    """Regione del luogo di esecuzione: NUTS, poi ISTAT del comune, poi provincia della stazione appaltante."""
    nuts = riga["luogo_esecuzione_nuts"].upper()
    if nuts[:4] in REGIONE_DA_NUTS2:
        return REGIONE_DA_NUTS2[nuts[:4]]
    istat = riga["luogo_esecuzione_istat"]
    if len(istat) == 9 and istat[:3] in REGIONE_DA_ISTAT:
        return REGIONE_DA_ISTAT[istat[:3]]
    return REGIONE_DA_PROVINCIA.get(riga["provincia_stazione_appaltante"].upper())


def ribasso(riga: dict[str, str]) -> tuple[float | None, str | None]:
    """Ribasso percentuale e sua fonte ("dichiarato" o "calcolato"); vuoto se fuori da 0-100."""
    dichiarato = numero(riga["ribasso_di_aggiudicazione"])
    if dichiarato is not None:
        return (dichiarato, "dichiarato") if 0 <= dichiarato <= 100 else (None, None)
    base, aggiudicato = numero(riga["imp_lotto"]), numero(riga["imp_di_aggiudicazione"])
    if base and base > 0 and aggiudicato is not None:
        calcolato = (base - aggiudicato) / base * 100
        if 0 <= calcolato <= 100:
            return round(calcolato, 4), "calcolato"
    return None, None


def trasforma(riga: dict[str, str]) -> dict[str, object]:
    """Riga grezza -> riga della tabella gare."""
    cpv = riga["cpv"]
    valore_ribasso, fonte = ribasso(riga)
    return {
        "cig": riga["cig"],
        "cpv": cpv or None,
        "cpv_divisione": cpv[:2] if FORMATO_CPV.match(cpv) else None,
        "tipo_appalto": riga["tipo_appalto"] or None,
        "tipo_procedura": riga["tipo_procedura"] or None,
        "regione": regione(riga),
        "importo_base": numero(riga["imp_lotto"]),
        "importo_aggiudicazione": numero(riga["imp_di_aggiudicazione"]),
        "ribasso": valore_ribasso,
        "ribasso_fonte": fonte,
        "criterio_aggiudicazione": riga["criterio_aggiudicazione"] or None,
        "data_aggiudicazione": data_riferimento(riga) or None,
        "stazione_appaltante": riga["denominazione_stazione_appaltante"] or None,
    }


# ---------------------------------------------------------------- output

def scrivi_db(gare: Iterable[dict[str, object]], percorso: Path) -> int:
    """Ricrea la tabella gare in percorso e restituisce il numero di righe inserite."""
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(percorso) as connessione:
        connessione.execute("DROP TABLE IF EXISTS gare")
        connessione.execute("""
            CREATE TABLE gare (
                cig TEXT PRIMARY KEY,
                cpv TEXT,
                cpv_divisione TEXT,
                tipo_appalto TEXT,
                tipo_procedura TEXT,
                regione TEXT,
                importo_base REAL,
                importo_aggiudicazione REAL,
                ribasso REAL,
                ribasso_fonte TEXT,
                criterio_aggiudicazione TEXT,
                data_aggiudicazione TEXT,
                stazione_appaltante TEXT
            )""")
        segnaposto = ", ".join(f":{colonna}" for colonna in COLONNE_GARE)
        connessione.executemany(f"INSERT INTO gare VALUES ({segnaposto})", gare)
        (righe,) = connessione.execute("SELECT COUNT(*) FROM gare").fetchone()
    connessione.close()
    return righe


def distribuite(gruppo: list[dict[str, str]], quante: int) -> list[dict[str, str]]:
    """Fino a `quante` righe prese a intervalli regolari: scelta deterministica che copre tutto il gruppo."""
    passo = max(len(gruppo) // quante, 1)
    return gruppo[::passo][:quante]


def scegli_campione(righe: dict[str, dict[str, str]]) -> list[dict[str, str]]:
    """Le COPPIE_GARANTITE con fino a MAX_PER_COPPIA_GARANTITA righe ciascuna, più la varietà:
    fino a MAX_PER_GRUPPO_CAMPIONE righe per ogni altra coppia (divisione CPV, regione), partendo
    dai gruppi più numerosi, fino a RIGHE_CAMPIONE righe. Le righe sono in ordine di CIG."""
    gruppi: dict[tuple, list[dict[str, str]]] = defaultdict(list)
    for cig in sorted(righe):
        gara = trasforma(righe[cig])
        if gara["cpv_divisione"] and gara["regione"]:
            gruppi[(gara["cpv_divisione"], gara["regione"])].append(righe[cig])
    garantite = [r for chiave in COPPIE_GARANTITE for r in distribuite(gruppi.get(chiave, []), MAX_PER_COPPIA_GARANTITA)]
    varieta: list[dict[str, str]] = []
    for chiave in sorted(gruppi, key=lambda k: (-len(gruppi[k]), k)):
        if chiave in COPPIE_GARANTITE:
            continue
        varieta.extend(distribuite(gruppi[chiave], MAX_PER_GRUPPO_CAMPIONE))
        if len(varieta) >= RIGHE_CAMPIONE:
            break
    return garantite + varieta[:RIGHE_CAMPIONE]


def scrivi_campione(righe: list[dict[str, str]], percorso: Path) -> None:
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with open(percorso, "w", encoding="utf-8", newline="") as file:
        scrittore = csv.DictWriter(file, fieldnames=COLONNE_GREZZE)
        scrittore.writeheader()
        scrittore.writerows(righe)


# ---------------------------------------------------------------- main

def main() -> None:
    parser = argparse.ArgumentParser(description="Costruisce dati/gare.db dagli esiti MIT SCP del 2023.")
    modalita = parser.add_mutually_exclusive_group()
    modalita.add_argument("--scarica", action="store_true", help="usa il CSV completo del MIT")
    modalita.add_argument("--rigenera-campione", action="store_true", help="riscrive dati/campione_esiti.csv")
    argomenti = parser.parse_args()

    if argomenti.scarica or argomenti.rigenera_campione:
        scarica_con_ripresa(URL_ESITI, FILE_GREZZO)
        sorgente = FILE_GREZZO
    else:
        if not FILE_CAMPIONE.exists():
            sys.exit(f"Campione non trovato: {FILE_CAMPIONE}. Generalo con --rigenera-campione.")
        sorgente = FILE_CAMPIONE

    print(f"Leggo {sorgente} e tengo il {ANNO}, una riga per CIG...")
    righe = ultimo_esito_per_cig(leggi_righe(sorgente), ANNO)
    print(f"CIG del {ANNO}: {len(righe)}")

    if argomenti.rigenera_campione:
        campione = scegli_campione(righe)
        scrivi_campione(campione, FILE_CAMPIONE)
        print(f"Campione scritto: {FILE_CAMPIONE} ({len(campione)} righe).")
        return

    inserite = scrivi_db((trasforma(riga) for riga in righe.values()), FILE_DB)
    print(f"Database scritto: {FILE_DB} ({inserite} gare).")


if __name__ == "__main__":
    main()
