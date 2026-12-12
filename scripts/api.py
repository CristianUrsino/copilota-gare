"""API e frontend del copilota gare, in locale (milestone 16).

Strato sottile sopra le funzioni degli script: niente logica nuova, la CLI resta com'è.

Avvio (dalla radice della repo, con OPENAI_API_KEY nel .env, l'indice e lo storico costruiti):
    uvicorn api:app --app-dir scripts
poi la pagina è su http://127.0.0.1:8000 (documentazione delle API su /docs).

Il costo della sessione è il totale dei turni fatti da quando l'API è partita, come nella CLI
(che lo azzera a ogni avvio); la memoria della conversazione invece è quella di dati/sessioni.db,
condivisa con scripts/chat.py.
"""
import re
import shutil
import sys
import threading
import unicodedata
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, ValidationError

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADICE))
sys.path.insert(0, str(RADICE / "scripts"))

import chat  # noqa: E402
import estrai_scheda  # noqa: E402
import indicizza_documenti  # noqa: E402
import notion_scadenze  # noqa: E402
import scheda_decisione  # noqa: E402
from agents import OpenAIResponsesModel, SQLiteSession  # noqa: E402
from openai import AsyncOpenAI, OpenAI  # noqa: E402

load_dotenv(RADICE / ".env")

PAGINA = RADICE / "web" / "index.html"
ESTENSIONI_AMMESSE = indicizza_documenti.ESTENSIONI_DOCUMENTI
MAX_BYTE_PER_FILE = 20 * 1024 * 1024
MAX_FILE = 10
MAX_LUNGHEZZA_NOME = 60
BLOCCO = 1024 * 1024  # lettura dei file caricati a blocchi da 1 MB

app = FastAPI(title="Copilota gare d'appalto")
costi_sessioni: dict[str, float] = {}  # sessione -> costo totale da quando l'API è partita


# --- Nomi sicuri -------------------------------------------------------------------------------

def _slug(testo: str) -> str:
    ascii_ = unicodedata.normalize("NFKD", testo).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_.lower()).strip("-")


def _ha_percorso(testo: str) -> bool:
    return "/" in testo or "\\" in testo or ".." in testo


def slug_gara(nome: str) -> str:
    """Il nome della cartella di una gara nuova: minuscole, cifre e trattini. ValueError se il
    nome contiene un percorso, è vuoto dopo la pulizia o è troppo lungo."""
    if _ha_percorso(nome):
        raise ValueError("Il nome della gara non può contenere percorsi (/, \\ o ..).")
    slug = _slug(nome)
    if not slug:
        raise ValueError("Il nome della gara deve contenere almeno una lettera o una cifra.")
    if len(slug) > MAX_LUNGHEZZA_NOME:
        raise ValueError(f"Il nome della gara è troppo lungo (massimo {MAX_LUNGHEZZA_NOME} caratteri).")
    return slug


def nome_file_sicuro(nome: str | None) -> str:
    """Il nome con cui salvare un file caricato: niente percorsi, solo estensioni ammesse."""
    if not nome or _ha_percorso(nome):
        raise ValueError(f"Nome di file non valido: {nome!r} (niente percorsi).")
    estensione = Path(nome).suffix.lower()
    if estensione not in ESTENSIONI_AMMESSE:
        raise ValueError(f"Formato non ammesso: {nome!r}. Ammessi: {', '.join(ESTENSIONI_AMMESSE)}.")
    radice = _slug(Path(nome).stem)
    if not radice:
        raise ValueError(f"Nome di file non valido: {nome!r}.")
    return f"{radice}{estensione}"


# --- Utilità -----------------------------------------------------------------------------------

def gara_esistente(gara: str) -> str:
    """La gara se è una cartella di dati/gare/; altrimenti 404 (il confronto con l'elenco
    esclude anche i percorsi)."""
    if gara not in chat.gare_disponibili():
        raise HTTPException(404, f"Gara {gara!r} inesistente.")
    return gara


def scheda_della_gara(gara: str) -> dict:
    try:
        return chat.leggi_scheda(gara_esistente(gara))
    except FileNotFoundError:
        raise HTTPException(404, f"La gara {gara!r} non ha ancora la scheda estratta.") from None


# --- Pagina e gare -----------------------------------------------------------------------------

@app.get("/", include_in_schema=False)
def pagina() -> FileResponse:
    return FileResponse(PAGINA)


@app.get("/gare")
def elenco_gare() -> list[dict]:
    """Le gare in dati/gare/, con l'oggetto dalla scheda (vuoto se la scheda manca)."""
    return [{"gara": gara, "oggetto": oggetto} for gara, oggetto in chat.gare_disponibili().items()]


@app.get("/gare/{gara}/scheda")
def scheda(gara: str) -> dict:
    return scheda_della_gara(gara)


@app.post("/gare/{gara}/decisione")
def decisione(gara: str) -> dict:
    """La scheda partecipare o no, ricalcolata e salvata in decisione.json (costo in costo_usd)."""
    scheda_della_gara(gara)
    try:
        return scheda_decisione.calcola(gara)
    except FileNotFoundError as errore:  # storico mancante
        raise HTTPException(503, str(errore)) from errore
    except ValueError as errore:
        raise HTTPException(502, str(errore)) from errore


# --- Chat --------------------------------------------------------------------------------------

class Messaggio(BaseModel):
    gara: str | None = None
    sessione: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")
    messaggio: str = Field(min_length=1, max_length=4000)


RISPOSTA_NOTION_DAL_WEB = ("Dalla pagina web le scadenze su Notion non sono disponibili: si creano dalla chat da "
                           "terminale con --gara (vedi README).")
_del_thread = threading.local()


def modello_del_thread() -> OpenAIResponsesModel:
    """Il modello della chat con un client OpenAI per thread. FastAPI esegue ogni richiesta in un thread e
    Runner.run_sync usa l'event loop di quel thread: con il client unico dell'SDK una richiesta può
    riusare una connessione legata al loop di un altro thread e restare bloccata."""
    if not hasattr(_del_thread, "client"):
        _del_thread.client = AsyncOpenAI()
    return OpenAIResponsesModel(chat.MODELLO, _del_thread.client)


def notion_configurato() -> bool:
    try:
        return notion_scadenze.configurazione() is not None
    except ValueError:  # token senza database
        return False


@app.post("/chat")
def conversa(richiesta: Messaggio) -> dict:
    """Un turno della chat, nella stessa sessione SQLite della CLI (dati/sessioni.db)."""
    if richiesta.gara is not None:
        scheda_della_gara(richiesta.gara)  # 404 se la gara o la scheda mancano
    # Le scadenze si creano solo dalla CLI: qui l'agente sa solo dire perché non può crearle.
    configurato = notion_configurato()
    agente, scheda_gara = chat.crea_agente(richiesta.gara, notion=None if configurato else False)
    if configurato:
        agente.instructions += f"\n\n{chat.istruzioni_senza_notion(RISPOSTA_NOTION_DAL_WEB)}"
    agente.model = modello_del_thread()
    sessione = SQLiteSession(richiesta.sessione, chat.FILE_SESSIONI)
    turno = chat.esegui_turno(agente, richiesta.gara, scheda_gara, richiesta.messaggio, sessione)
    costi_sessioni[richiesta.sessione] = costi_sessioni.get(richiesta.sessione, 0.0) + turno.costo
    return {
        "risposta": turno.risposta,
        "fonti": turno.fonti,
        "file_consultati": turno.file_consultati,
        "chiamate": turno.chiamate,
        "interrotta": turno.interrotto,
        "costo_turno_usd": turno.costo,
        "costo_sessione_usd": costi_sessioni[richiesta.sessione],
    }


# --- Caricamento di una gara nuova -------------------------------------------------------------

class FileTroppoGrande(Exception):
    pass


def _salva(file: UploadFile, destinazione: Path) -> None:
    """Copia il file caricato a blocchi, fermandosi oltre la dimensione massima."""
    scritti = 0
    with destinazione.open("wb") as uscita:
        while blocco := file.file.read(BLOCCO):
            scritti += len(blocco)
            if scritti > MAX_BYTE_PER_FILE:
                raise FileTroppoGrande(f"{file.filename}: supera i {MAX_BYTE_PER_FILE // (1024 * 1024)} MB ammessi.")
            uscita.write(blocco)


@app.post("/gare", status_code=201)
def carica_gara(nome: str = Form(...), file: list[UploadFile] = File(...)) -> dict:
    """Crea dati/gare/<nome>/ con i documenti caricati, indicizza solo questa gara ed estrae la scheda.
    Se un passo non riesce, la cartella e i chunk già aggiunti si tolgono."""
    try:
        gara = slug_gara(nome)
        if len(file) > MAX_FILE:
            raise ValueError(f"Troppi file: al massimo {MAX_FILE}.")
        nomi = [nome_file_sicuro(f.filename) for f in file]
    except ValueError as errore:
        raise HTTPException(400, str(errore)) from errore
    if len({Path(n).stem for n in nomi}) != len(nomi):
        raise HTTPException(400, "Due file hanno lo stesso nome (senza estensione): rinominane uno.")
    cartella = chat.CARTELLA_GARE / gara
    if cartella.exists():
        raise HTTPException(409, f"La gara {gara!r} esiste già: scegli un altro nome.")

    cartella.mkdir(parents=True)
    try:
        for f, nome_file in zip(file, nomi):
            _salva(f, cartella / nome_file)
    except FileTroppoGrande as errore:
        shutil.rmtree(cartella)
        raise HTTPException(413, str(errore)) from errore
    try:
        chunk = indicizza_documenti.indicizza_gara(cartella)
        scheda_estratta, costo = estrai_scheda.estrai_gara(cartella, OpenAI(max_retries=3, timeout=180))
    except Exception as errore:  # niente gare a metà (anche per errori dell'API OpenAI): si toglie tutto
        indicizza_documenti.togli_gara(gara)
        shutil.rmtree(cartella)
        if isinstance(errore, (ValueError, ValidationError, FileNotFoundError)):
            raise HTTPException(422, f"Gara non caricata: {errore}") from errore
        raise
    return {"gara": gara, "file": nomi, "chunk": chunk, "scheda": scheda_estratta.model_dump(mode="json"),
            "costo_estrazione_usd": costo}
