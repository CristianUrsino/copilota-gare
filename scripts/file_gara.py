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
import re
import sys
from functools import lru_cache
from itertools import groupby
from operator import itemgetter
from pathlib import Path, PurePosixPath, PureWindowsPath

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # aikit/ è nella radice della repo

from aikit.loaders.dispatch import load  # noqa: E402

# pypdf avvisa su font senza glifi utili: il testo estratto è comunque corretto.
logging.getLogger("pypdf").setLevel(logging.ERROR)

LIMITE_PAGINA = 4_000  # caratteri restituiti da leggi_file se il modello non indica il limite
LIMITE_MINIMO = 2_000  # limiti più piccoli si alzano a questo: pagine minuscole fanno girare a vuoto
LIMITE_MASSIMO = 8_000  # caratteri massimi per una chiamata di leggi_file
MAX_RISULTATI = 20  # occorrenze massime restituite da cerca_nei_file
RIGHE_VICINE = 1  # righe di contesto prima e dopo ogni occorrenza
MINIMO_PAROLE_RIPIEGO = 2  # senza righe con tutte le parole, cerca_nei_file mostra quelle con almeno tante
# Una riga di risultato di cerca_nei_file: "<file>  riga <n>  offset <caratteri>: <testo>".
RIGA_RISULTATO = re.compile(r"^(?P<file>.+?)  riga (?P<riga>\d+)  offset (?P<offset>\d+): ")


def dentro_la_cartella(radice: Path, percorso: str) -> Path:
    """Il percorso assoluto di un file della cartella; ValueError se è assoluto o esce dalla cartella."""
    if PurePosixPath(percorso).is_absolute() or PureWindowsPath(percorso).is_absolute() or PureWindowsPath(percorso).drive:
        raise ValueError(f"{percorso}: sono ammessi solo percorsi relativi alla cartella della gara.")
    radice = radice.resolve()
    # "\" separa le cartelle anche su Linux (es. nel container): "..\x" non deve diventare un nome di file.
    completo = (radice / percorso.replace("\\", "/")).resolve()  # risolve .. e i link simbolici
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
    """Le righe dei file che contengono TUTTE le parole del testo, in qualunque ordine e senza
    distinguere maiuscole, con le righe vicine. Se nessuna riga le contiene tutte, ripiega sulle
    righe con più parole in comune (almeno MINIMO_PAROLE_RIPIEGO), ordinate per numero di parole,
    e lo dichiara.

    Ogni occorrenza ha il numero di riga e l'offset in caratteri dell'inizio della riga: è l'offset
    da passare a leggi_file, che parte dallo stesso testo.
    """
    parole = list(dict.fromkeys(normalizza(testo).lower().split()))  # senza parole ripetute
    if not parole:
        raise ValueError("Il testo da cercare è vuoto.")
    minimo = min(MINIMO_PAROLE_RIPIEGO, len(parole))
    occorrenze: list[tuple[int, str]] = []  # (parole trovate, riga di risultato), in ordine di file e riga
    for file in file_della_cartella(radice):
        try:
            righe = testo_file(file).splitlines(keepends=True)  # con i separatori: le lunghezze danno gli offset
        except ValueError:  # formato non letto dai loader di aikit (es. .json)
            continue
        nome = file.relative_to(radice.resolve()).as_posix()
        offset = 0
        for i, riga in enumerate(righe):
            trovate = sum(parola in riga.lower() for parola in parole)
            if trovate >= minimo:
                vicine = righe[max(0, i - RIGHE_VICINE):i + RIGHE_VICINE + 1]
                testo_vicino = " / ".join(r.strip() for r in vicine if r.strip())
                occorrenze.append((trovate, f"{nome}  riga {i + 1}  offset {offset}: {testo_vicino}"))
            offset += len(riga)
    complete = [r for trovate, r in occorrenze if trovate == len(parole)]
    if complete:
        return _con_taglio(complete, max_risultati)
    if not occorrenze:
        return f"Nessuna riga contiene tutte le parole «{testo}»."
    # Ripiego: le righe con più parole in comune, prima quelle con più parole (sort stabile).
    occorrenze.sort(key=lambda occorrenza: -occorrenza[0])
    uscita: list[str] = []
    for trovate, gruppo in groupby(occorrenze[:max_risultati], key=itemgetter(0)):
        prefisso = f"Nessuna riga con tutte le parole «{testo}»; righe" if not uscita else "Righe"
        uscita.append(f"{prefisso} con {trovate} parole su {len(parole)}:")
        uscita.extend(r for _, r in gruppo)
    if len(occorrenze) > max_risultati:
        uscita.append(f"(mostrate {max_risultati} occorrenze su {len(occorrenze)}: restringi la ricerca)")
    return "\n".join(uscita)


def _con_taglio(risultati: list[str], max_risultati: int) -> str:
    """Le prime max_risultati righe, con la nota se ne sono state tagliate altre."""
    if len(risultati) <= max_risultati:
        return "\n".join(risultati)
    nota = f"(mostrate {max_risultati} occorrenze su {len(risultati)}: restringi la ricerca)"
    return "\n".join(risultati[:max_risultati] + [nota])


def leggi_file(radice: Path, percorso: str, offset: int = 0, limite: int = LIMITE_PAGINA) -> str:
    """Una pagina del testo di un file: `limite` caratteri da `offset` (limite tra LIMITE_MINIMO e
    LIMITE_MASSIMO), mai tutto il file."""
    file = dentro_la_cartella(radice, percorso)
    if not file.is_file():
        raise ValueError(f"{percorso}: file non trovato (vedi elenca_file).")
    limite = max(LIMITE_MINIMO, min(limite, LIMITE_MASSIMO))
    testo = testo_file(file)
    offset = max(0, offset)
    if offset >= len(testo) and testo:
        raise ValueError(f"offset {offset} oltre la fine del file ({len(testo)} caratteri).")
    pagina = testo[offset:offset + limite]
    fine = offset + len(pagina)
    intestazione = f"[{percorso}: caratteri {offset}-{fine} di {len(testo)}]"
    seguito = f"\n[continua: leggi_file con offset={fine}]" if fine < len(testo) else "\n[fine del file]"
    return f"{intestazione}\n{pagina}{seguito}"
