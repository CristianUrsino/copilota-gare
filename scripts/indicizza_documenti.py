"""Costruisce la collection Chroma "documenti": PDF e DOCX delle gare (dati/gare/) e
Codice dei contratti (dati/normativa/), spezzato per articolo.

Uso (dalla radice della repo, con OPENAI_API_KEY nel .env):
    python scripts/indicizza_documenti.py

Riusa aikit senza modificarlo: loader, pulizia, chunking, embedding e vectorstore.
La collection viene ricreata da zero a ogni esecuzione. indicizza_gara() aggiunge invece una sola
gara alla collection esistente (usata dall'API per le gare caricate).
"""
import logging
import os
import re
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADICE))  # aikit/ è nella radice della repo

import aikit.vectorstore as vectorstore  # noqa: E402
from aikit.chunk import chunk_recursive  # noqa: E402
from aikit.clean import (  # noqa: E402
    clean, dehyphenate, normalize_unicode, normalize_whitespace,
    remove_page_numbers, remove_repeated_lines,
)
from aikit.embeddings import embed  # noqa: E402
from aikit.loaders.dispatch import load  # noqa: E402

# aikit legge CHROMA_DIR a ogni chiamata: la collection va nella radice della repo.
vectorstore.CHROMA_DIR = RADICE / "chroma"
# pypdf avvisa su font senza glifi utili (fontTools mancante): il testo estratto è comunque corretto.
logging.getLogger("pypdf").setLevel(logging.ERROR)

CARTELLA_GARE = RADICE / "dati" / "gare"
ESTENSIONI_DOCUMENTI = (".pdf", ".docx")  # documenti di gara indicizzati (aikit li legge entrambi)
FILE_CODICE = RADICE / "dati" / "normativa" / "codice-contratti-36-2023.pdf"
FONTE_CODICE = "Codice dei contratti (D.Lgs 36/2023)"
COLLECTION = "documenti"
DIMENSIONE_CHUNK = 1000
MIN_CORPO_CHUNK = 300  # spazio minimo per il testo quando l'intestazione è lunga
LOTTO_EMBEDDING = 100
PIPELINE_PDF = [
    normalize_unicode,
    dehyphenate,
    remove_repeated_lines(min_repeats=3),
    remove_page_numbers,
    normalize_whitespace,
]
# Nel Codice righe brevi di contenuto ("codice.", "presente articolo.") si ripetono per caso:
# soglia alta, così sparisce solo il piè di pagina ricorrente.
PIPELINE_CODICE = [
    normalize_unicode,
    dehyphenate,
    remove_repeated_lines(min_repeats=20),
    remove_page_numbers,
    normalize_whitespace,
]
# Titolo di articolo a inizio riga: "Articolo 12 - ...", "Art. 225-bis. - ...".
TITOLO_ARTICOLO = re.compile(
    r"^\s*Art(?:icolo|\.)\s*(\d+(?:-(?:bis|ter|quater|quinquies|sexies))?)\.?\s*(?:-|$)", re.MULTILINE
)
# Intestazione gerarchica: "Capo II - I requisiti di ordine generale", "PARTE III - DEI SOGGETTI".
# Il numero romano seguito dal trattino esclude i rinvii nel testo ("Parte IV del presente Libro").
INTESTAZIONE = re.compile(r"^\s*(LIBRO|PARTE|TITOLO|CAPO)\s+([IVXLC]+(?:-bis)?)\s*-\s*(.*\S)", re.IGNORECASE)
LIVELLI = ["LIBRO", "PARTE", "TITOLO", "CAPO"]
LIVELLI_NEL_PREFISSO = ["PARTE", "TITOLO", "CAPO"]  # il Libro è troppo generico per aiutare la ricerca
MAX_RIGHE_INTESTAZIONE = 3
INIZIO_CORPO = re.compile(r"^\s*Articolo 1 -")
INIZIO_ALLEGATI = re.compile(r"^\s*ALLEGATO\s+[IV]+\.", re.IGNORECASE)
RICERCHE_DI_PROVA = ["requisiti di ordine generale", "soccorso istruttorio"]


def testo_grezzo(pdf: Path) -> str:
    return "\n".join(documento.text for documento in load(str(pdf)))


def testo_pulito(pdf: Path) -> str:
    """Testo del PDF, pagine unite e ripulite (le righe ripetute si vedono solo sul documento intero)."""
    return clean(testo_grezzo(pdf), PIPELINE_PDF)


def documenti_gara(cartella: Path) -> list[Path]:
    """I PDF e DOCX nella radice di una cartella gara.

    La sottocartella dati/gare/<gara>/allegati/ NON si indicizza: contiene documenti che l'agente
    legge a richiesta con i tool sui file (scripts/file_gara.py), solo quando servono. Il nome è
    "allegati" per comodità: non sono necessariamente allegati in senso stretto (es. l'avviso
    pubblicato su TED di Villoresi).
    """
    return sorted(p for p in cartella.iterdir() if p.is_file() and p.suffix.lower() in ESTENSIONI_DOCUMENTI)


def documenti_da_indicizzare(cartella_gare: Path = CARTELLA_GARE) -> list[Path]:
    """I documenti di tutte le gare (vedi documenti_gara)."""
    return [doc for cartella in sorted(p for p in cartella_gare.iterdir() if p.is_dir()) for doc in documenti_gara(cartella)]


def chunk_gara(testo: str, gara: str, nome_file: str) -> tuple[list[str], list[str], list[dict]]:
    """Id, testi e metadata dei chunk del testo di un documento di gara."""
    pezzi = [p.strip() for p in chunk_recursive(testo, DIMENSIONE_CHUNK) if p.strip()]
    ids = [f"{gara}-{Path(nome_file).stem}-{n:03d}" for n in range(1, len(pezzi) + 1)]
    metadati = [{"fonte": nome_file, "gara": gara, "tipo": "gara"} for _ in pezzi]
    return ids, pezzi, metadati


def chunk_del_pdf(pdf: Path) -> tuple[list[str], list[str], list[dict]]:
    """Id, testi e metadata dei chunk di un documento (PDF o DOCX; la gara è la cartella che lo contiene)."""
    return chunk_gara(testo_pulito(pdf), pdf.parent.name, pdf.name)


def sezioni_codice(testo: str) -> tuple[str, str]:
    """Divide il Codice in corpo degli articoli e allegati, saltando l'indice iniziale.

    Il corpo parte dal primo "Articolo 1 -" senza puntini di indice e finisce al primo
    "ALLEGATO" successivo (gli allegati hanno una propria numerazione degli articoli).
    """
    righe = testo.split("\n")
    inizio = next(
        (i for i, riga in enumerate(righe) if INIZIO_CORPO.match(riga) and "...." not in riga), None
    )
    if inizio is None:
        raise ValueError(f"{FILE_CODICE.name}: inizio dell'articolo 1 non trovato.")
    while inizio > 0 and INTESTAZIONE.match(righe[inizio - 1]):  # "PARTE I", "Titolo I" prima dell'art. 1
        inizio -= 1
    fine = next(
        (i for i in range(inizio, len(righe)) if INIZIO_ALLEGATI.match(righe[i]) and "...." not in righe[i]),
        len(righe),
    )
    return "\n".join(righe[inizio:fine]), "\n".join(righe[fine:])


def articoli(corpo: str) -> list[tuple[str, str, str]]:
    """(numero, intestazione, testo) per ogni articolo del corpo del Codice.

    L'intestazione è "Parte … · Titolo … · Capo … · Art. N - titolo", con i livelli
    presenti in quel punto; le righe di intestazione non finiscono nel testo degli articoli.
    """
    gerarchia: dict[str, str] = {}
    risultato: list[tuple[str, str, list[str]]] = []
    righe = corpo.split("\n")
    i = 0
    while i < len(righe):
        riga = righe[i]
        intestazione = INTESTAZIONE.match(riga)
        titolo = TITOLO_ARTICOLO.match(riga)
        if intestazione:
            livello = intestazione.group(1).upper()
            nome = [intestazione.group(3)]
            # Il nome può continuare sulle righe successive, fino alla prossima intestazione o articolo.
            while (len(nome) < MAX_RIGHE_INTESTAZIONE and i + 1 < len(righe)
                   and not INTESTAZIONE.match(righe[i + 1]) and not TITOLO_ARTICOLO.match(righe[i + 1])):
                i += 1
                nome.append(righe[i].strip())
            for inferiore in LIVELLI[LIVELLI.index(livello):]:
                gerarchia.pop(inferiore, None)
            gerarchia[livello] = f"{livello.capitalize()} {intestazione.group(2)} - {' '.join(nome)}"
        elif titolo:
            nome_articolo = riga[titolo.end():].strip()
            prefisso = [gerarchia[l] for l in LIVELLI_NEL_PREFISSO if l in gerarchia]
            prefisso.append(f"Art. {titolo.group(1)} - {nome_articolo}" if nome_articolo else f"Art. {titolo.group(1)}")
            risultato.append((titolo.group(1), " · ".join(prefisso), []))
        elif risultato:
            risultato[-1][2].append(riga)
        i += 1
    return [(numero, intestazione, "\n".join(testo).strip()) for numero, intestazione, testo in risultato]


def pezzi_articolo(intestazione: str, testo: str) -> list[str]:
    """Pezzi di ~DIMENSIONE_CHUNK caratteri, ognuno preceduto dall'intestazione dell'articolo."""
    spazio = max(DIMENSIONE_CHUNK - len(intestazione) - 3, MIN_CORPO_CHUNK)
    pezzi = [p.strip() for p in chunk_recursive(testo, spazio) if p.strip()] or [""]
    return [f"{intestazione} · {pezzo}".rstrip(" ·") for pezzo in pezzi]


def chunk_del_codice() -> tuple[list[str], list[str], list[dict]]:
    """Chunk degli articoli del Codice, con il numero dell'articolo in metadata."""
    # Gli allegati sono esclusi di proposito: sono soprattutto tabelle e moduli che fanno
    # rumore nella ricerca. Per riattivarli, indicizzare `allegati` in una collection separata.
    corpo, _allegati = sezioni_codice(testo_grezzo(FILE_CODICE))
    ids, testi, metadati = [], [], []
    lista = articoli(clean(corpo, PIPELINE_CODICE))
    for numero, intestazione, testo in lista:
        for n, pezzo in enumerate(pezzi_articolo(intestazione, testo), start=1):
            ids.append(f"codice-art-{numero}-{n:02d}")
            testi.append(pezzo)
            metadati.append({"fonte": FONTE_CODICE, "tipo": "normativa", "articolo": numero})
    print(f"Codice: {len(lista)} articoli, {len(testi)} chunk (allegati esclusi)")
    return ids, testi, metadati


def embedding_a_lotti(testi: list[str]) -> list[list[float]]:
    vettori: list[list[float]] = []
    for inizio in range(0, len(testi), LOTTO_EMBEDDING):
        vettori.extend(embed(testi[inizio:inizio + LOTTO_EMBEDDING], backend="openai").tolist())
    return vettori


def indicizza_gara(cartella: Path) -> int:
    """Aggiunge i documenti di una sola gara alla collection esistente (sostituendo i chunk che la
    gara avesse già) e restituisce il numero di chunk. Serve OPENAI_API_KEY per gli embedding."""
    documenti = documenti_gara(cartella)
    if not documenti:
        raise FileNotFoundError(f"Nessun documento ({', '.join(ESTENSIONI_DOCUMENTI)}) in {cartella}")
    ids, testi, metadati = [], [], []
    for documento in documenti:
        i, t, m = chunk_del_pdf(documento)
        ids += i
        testi += t
        metadati += m
    if not testi:
        raise ValueError(f"Nessun testo estratto dai documenti di {cartella.name} (PDF scansionati?).")
    if len(set(ids)) != len(ids):
        raise ValueError(f"Id dei chunk duplicati in {cartella.name}: due documenti con lo stesso nome?")
    collection = vectorstore.apri_collection(COLLECTION)
    collection.delete(where={"gara": cartella.name})
    vectorstore.indicizza(collection, ids, testi, embedding_a_lotti(testi), metadati)
    return len(testi)


def togli_gara(gara: str) -> None:
    """Toglie dalla collection i chunk di una gara (es. caricamento non riuscito)."""
    vectorstore.apri_collection(COLLECTION).delete(where={"gara": gara})


def mostra_risultati(collection, domanda: str, k: int = 5) -> None:
    print(f"\n=== {domanda!r}")
    for risultato in vectorstore.search(collection, domanda, k):
        anteprima = " ".join(risultato["testo"].split())[:160]
        if risultato["tipo"] == "normativa":
            dove = f"art. {risultato['articolo'] or '(allegati)'} - {risultato['fonte']}"
        else:
            dove = f"{risultato['gara']}/{risultato['fonte']}"
        print(f"  {risultato['score']:.3f}  {dove}  ({risultato['id']})")
        print(f"         {anteprima}...")


def main() -> None:
    from dotenv import load_dotenv
    load_dotenv(RADICE / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        sys.exit("OPENAI_API_KEY mancante: inseriscila nel file .env (vedi .env.example).")

    pdf_trovati = documenti_da_indicizzare()
    if not pdf_trovati:
        sys.exit(f"Nessun documento trovato in {CARTELLA_GARE}/<gara>/.")

    ids, testi, metadati = [], [], []
    for pdf in pdf_trovati:
        i, t, m = chunk_del_pdf(pdf)
        print(f"{pdf.parent.name}/{pdf.name}: {len(t)} chunk")
        ids += i
        testi += t
        metadati += m
    chunk_gare = len(testi)
    print(f"Gare: {chunk_gare} chunk")

    if not FILE_CODICE.exists():
        sys.exit(f"Codice dei contratti non trovato: {FILE_CODICE}")
    i, t, m = chunk_del_codice()
    ids += i
    testi += t
    metadati += m
    if len(set(ids)) != len(ids):
        sys.exit("Id dei chunk duplicati: controlla la numerazione degli articoli.")

    print(f"\nEmbedding di {len(testi)} chunk ({chunk_gare} gare + {len(testi) - chunk_gare} Codice)...")
    vettori = embedding_a_lotti(testi)
    collection = vectorstore.crea_collection(COLLECTION)
    vectorstore.indicizza(collection, ids, testi, vettori, metadati)
    print(f"Collection '{COLLECTION}' in {vectorstore.CHROMA_DIR}: {collection.count()} chunk indicizzati.")

    for domanda in RICERCHE_DI_PROVA:
        mostra_risultati(collection, domanda)


if __name__ == "__main__":
    main()
