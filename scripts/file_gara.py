"""Lettura a richiesta dei file di una cartella gara (dati/gare/<gara>/, anche allegati/), in sola lettura.

Lo schema è quello dell'agente su cartella del corso (Modulo 4, Lezione 4): elencare, cercare,
leggere, con un confine imposto dal codice. Ogni percorso che arriva dal modello passa da
dentro_la_cartella(), che rifiuta i percorsi assoluti e quelli che, risolti (.. e link
simbolici), escono dalla cartella della gara.

Rispetto alla lezione: i file si leggono con i loader di aikit (PDF, DOCX, HTML, Markdown, testo),
leggi_file restituisce una pagina alla volta e dice sempre se il testo continua, e cerca_nei_file
dice quando taglia i risultati.
"""
import logging
import sys
from functools import lru_cache
from pathlib import Path, PurePosixPath, PureWindowsPath

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # aikit/ è nella radice della repo

from aikit.loaders.dispatch import load  # noqa: E402

# pypdf avvisa su font senza glifi utili: il testo estratto è comunque corretto.
logging.getLogger("pypdf").setLevel(logging.ERROR)

LIMITE_PAGINA = 4_000  # caratteri restituiti da leggi_file se il modello non indica il limite
LIMITE_MASSIMO = 8_000  # caratteri massimi per una chiamata di leggi_file
MAX_RISULTATI = 20  # occorrenze massime restituite da cerca_nei_file
RIGHE_VICINE = 1  # righe di contesto prima e dopo ogni occorrenza


def dentro_la_cartella(radice: Path, percorso: str) -> Path:
    """Il percorso assoluto di un file della cartella; ValueError se è assoluto o esce dalla cartella."""
    if PurePosixPath(percorso).is_absolute() or PureWindowsPath(percorso).is_absolute() or PureWindowsPath(percorso).drive:
        raise ValueError(f"{percorso}: sono ammessi solo percorsi relativi alla cartella della gara.")
    radice = radice.resolve()
    completo = (radice / percorso).resolve()  # risolve .. e i link simbolici
    if not completo.is_relative_to(radice):
        raise ValueError(f"{percorso} è fuori dalla cartella della gara.")
    return completo


def file_della_cartella(radice: Path) -> list[Path]:
    """I file della cartella e delle sottocartelle, esclusi i link che portano fuori."""
    radice = radice.resolve()
    return [f for f in sorted(radice.rglob("*")) if f.is_file() and f.resolve().is_relative_to(radice)]


def normalizza(testo: str) -> str:
    """Spazi non separabili come spazi e trattini morbidi tolti (frequenti nei PDF)."""
    return testo.replace(" ", " ").replace("­", "")


@lru_cache(maxsize=32)
def _testo(percorso: str, modificato: float) -> str:
    return normalizza("\n".join(documento.text for documento in load(percorso)))


def testo_file(file: Path) -> str:
    """Il testo di un file con i loader di aikit (in cache finché il file non cambia)."""
    return _testo(str(file), file.stat().st_mtime)


def elenca_file(radice: Path) -> str:
    """I file della cartella, uno per riga: percorso relativo e dimensione."""
    righe = [f"{f.relative_to(radice.resolve()).as_posix()} ({f.stat().st_size / 1024:.0f} KB)"
             for f in file_della_cartella(radice)]
    return "\n".join(righe) if righe else "La cartella della gara è vuota."


def cerca_nei_file(radice: Path, testo: str, max_risultati: int = MAX_RISULTATI) -> str:
    """Le righe dei file che contengono il testo (senza distinguere maiuscole), con le righe vicine."""
    cercato = normalizza(testo).strip().lower()
    if not cercato:
        raise ValueError("Il testo da cercare è vuoto.")
    risultati: list[str] = []
    totale = 0
    for file in file_della_cartella(radice):
        try:
            righe = testo_file(file).splitlines()
        except ValueError:  # formato non letto dai loader di aikit (es. .json)
            continue
        nome = file.relative_to(radice.resolve()).as_posix()
        for i, riga in enumerate(righe):
            if cercato in riga.lower():
                totale += 1
                if len(risultati) < max_risultati:
                    vicine = righe[max(0, i - RIGHE_VICINE):i + RIGHE_VICINE + 1]
                    risultati.append(f"{nome}:{i + 1}: " + " / ".join(r.strip() for r in vicine if r.strip()))
    if not risultati:
        return f"Nessuna riga contiene «{testo}»."
    if totale > len(risultati):
        risultati.append(f"(mostrate {len(risultati)} occorrenze su {totale}: restringi la ricerca)")
    return "\n".join(risultati)


def leggi_file(radice: Path, percorso: str, offset: int = 0, limite: int = LIMITE_PAGINA) -> str:
    """Una pagina del testo di un file: al massimo `limite` caratteri da `offset`, mai tutto il file."""
    file = dentro_la_cartella(radice, percorso)
    if not file.is_file():
        raise ValueError(f"{percorso}: file non trovato (vedi elenca_file).")
    limite = max(1, min(limite, LIMITE_MASSIMO))
    testo = testo_file(file)
    offset = max(0, offset)
    if offset >= len(testo) and testo:
        raise ValueError(f"offset {offset} oltre la fine del file ({len(testo)} caratteri).")
    pagina = testo[offset:offset + limite]
    fine = offset + len(pagina)
    intestazione = f"[{percorso}: caratteri {offset}-{fine} di {len(testo)}]"
    seguito = f"\n[continua: leggi_file con offset={fine}]" if fine < len(testo) else "\n[fine del file]"
    return f"{intestazione}\n{pagina}{seguito}"
