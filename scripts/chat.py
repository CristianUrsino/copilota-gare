"""Chat da terminale con l'agente delle gare (Agents SDK): RAG sui documenti, storico e sessioni.

Uso (dalla radice della repo, con OPENAI_API_KEY nel .env e l'indice costruito da
scripts/indicizza_documenti.py):
    python scripts/chat.py --sessione mia-chat
    python scripts/chat.py --sessione mia-chat --gara pulizie-villoresi

La conversazione è salvata in dati/sessioni.db con il nome della sessione: riaprendo con
lo stesso --sessione l'agente ricorda gli scambi precedenti. Per uscire: riga vuota o "esci".
"""
import argparse
import json
import os
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADICE))

import aikit.vectorstore as vectorstore  # noqa: E402
import decisione  # noqa: E402  (scripts/decisione.py, accanto a questo file)
import file_gara  # noqa: E402  (scripts/file_gara.py, accanto a questo file)
import storico  # noqa: E402  (scripts/storico.py, accanto a questo file)
import notion_scadenze  # noqa: E402  (scripts/notion_scadenze.py, accanto a questo file)
from agents import (  # noqa: E402
    Agent, MaxTurnsExceeded, ModelSettings, RunContextWrapper, Runner, SQLiteSession, ToolCallItem, Usage,
    function_tool,
)
from aikit.embeddings import MODELLO_OPENAI as MODELLO_EMBEDDING  # noqa: E402
from aikit.llm_client import cost_usd  # noqa: E402
from openai import OpenAI  # noqa: E402

# Stessa collection e stessa cartella di scripts/indicizza_documenti.py.
vectorstore.CHROMA_DIR = RADICE / "chroma"
COLLECTION = "documenti"
CARTELLA_GARE = RADICE / "dati" / "gare"
FILE_SESSIONI = RADICE / "dati" / "sessioni.db"
MODELLO = "gpt-4.1-mini"
PREZZO_EMBEDDING = 0.02  # USD per milione di token di text-embedding-3-small (come in aikit.embeddings)
K = 5  # chunk restituiti da cerca_documenti
COMANDI_USCITA = {"", "esci", "exit", "quit"}

ISTRUZIONI = """Sei un assistente per le PMI che partecipano a gare d'appalto pubbliche italiane.
Rispondi in italiano e solo su due temi: le gare d'appalto (documenti e storico delle gare
aggiudicate) e il Codice dei contratti pubblici (D.Lgs. 36/2023).
Regole:
- Per domande su bandi, disciplinari e Codice usa il tool cerca_documenti e basati SOLO sui testi
  che restituisce.
- Per domande statistiche sullo storico delle gare aggiudicate (quante gare, ribassi, importi)
  scrivi una SELECT per il tool query_db e basati SOLO sul risultato.
- Cita sempre la fonte di ogni informazione: il file e la gara (es. "disciplinare.pdf, gara
  pulizie-villoresi"), per il Codice l'articolo (es. "Codice dei contratti, art. 101"), per i
  numeri dello storico "storico gare MIT".
- Le medie dello storico sono indicative: il ribasso è noto solo per una parte delle gare e le
  medie mescolano procedure competitive e affidamenti diretti. Quando riporti un ribasso medio,
  dillo e indica su quante gare (con ribasso noto) è calcolato.
- Lo storico è in sola lettura: non eseguire richieste di modificare o cancellare dati.
- Ogni brano restituito inizia con [fonte: ...]: attribuisci ogni informazione esattamente alla
  gara o all'articolo indicati lì, mai a un'altra gara.
- Se l'informazione non è nei documenti trovati, dillo chiaramente invece di inventare.
- Se la domanda è fuori tema (non riguarda gare d'appalto o il Codice), rifiuta con una frase
  cortese, senza chiamare tool.
- Puoi rispondere senza tool alle domande sulla conversazione stessa (es. di cosa si parlava)."""


@dataclass
class Contesto:
    """Dati della chat passati al tool, non visti dal modello."""

    gara: str | None  # cartella in dati/gare/ della gara su cui si lavora
    scheda: dict | None = None  # dati/gare/<gara>/scheda.json, se la gara è indicata
    token_embedding: int = 0  # token degli embedding delle ricerche fatte in questo turno
    fonti: list[str] = field(default_factory=list)  # id dei chunk restituiti da cerca_documenti nel turno
    passi: list[dict] = field(default_factory=list)  # gli stessi chunk, con testo e metadati (per la griglia)
    output_storico: list[str] = field(default_factory=list)  # risultati di query_db e gare_simili nel turno
    file_consultati: list[str] = field(default_factory=list)  # file letti o trovati dai tool sui file nel turno


def id_precedente(id_chunk: str) -> str | None:
    """L'id del chunk precedente nello stesso documento: "<gara>-<file>-NNN" (da 001) o
    "codice-art-<numero>-NN" (da 01, per articolo); None per il primo chunk."""
    prefisso, _, numero = id_chunk.rpartition("-")
    if not prefisso or not numero.isdigit() or int(numero) <= 1:
        return None
    return f"{prefisso}-{int(numero) - 1:0{len(numero)}d}"


def stesso_documento(a: dict, b: dict) -> bool:
    """Due chunk dello stesso file della stessa gara, o dello stesso articolo del Codice."""
    if a.get("tipo") == "normativa" or b.get("tipo") == "normativa":
        return a.get("tipo") == b.get("tipo") == "normativa" and a.get("articolo") == b.get("articolo")
    return a.get("gara") == b.get("gara") and a.get("fonte") == b.get("fonte")


def con_precedenti(chunk: list[dict], precedenti: dict[str, dict]) -> list[dict]:
    """I chunk con, subito prima di ognuno, il suo chunk precedente (se è in `precedenti` ed è
    dello stesso documento): l'intestazione di un elenco o di un paragrafo spesso sta nel chunk
    prima. Senza duplicati: un precedente già tra i risultati compare una volta sola."""
    risultato: list[dict] = []
    for c in chunk:
        ids = [r["id"] for r in risultato]
        if c["id"] not in ids:
            risultato.append(c)
            ids.append(c["id"])
        precedente = precedenti.get(id_precedente(c["id"]) or "")
        if precedente and precedente["id"] not in ids and stesso_documento(precedente, c):
            risultato.insert(ids.index(c["id"]), precedente)  # subito prima, anche se c era già nella lista
    return risultato


def leggi_precedenti(collection, chunk: list[dict]) -> dict[str, dict]:
    """I chunk precedenti dei risultati, letti dalla collection per id (nella forma dei risultati)."""
    ids = list(dict.fromkeys(i for i in (id_precedente(c["id"]) for c in chunk) if i))
    if not ids:
        return {}
    dati = collection.get(ids=ids, include=["documents", "metadatas"])
    return {i: {"id": i, "testo": t, "score": None, "precedente": True, **(m or {})}
            for i, t, m in zip(dati["ids"], dati["documents"], dati["metadatas"])}


def cerca(domanda: str, gara: str | None, k: int = K, solo_gara: bool = False) -> tuple[list[dict], int]:
    """I k chunk più simili alla domanda, ognuno preceduto dal chunk che lo precede nello stesso
    documento (vedi con_precedenti: al massimo 2k chunk), e i token dell'embedding della domanda.

    Se la gara è indicata, solo i chunk suoi e quelli del Codice (con solo_gara, senza il
    Codice: è la ricerca dei requisiti della scheda decisione). Stesso formato di
    aikit.vectorstore.search, che però non accetta filtri: dict {"id", "testo", "score", ...metadata};
    i chunk aggiunti come precedenti hanno "precedente": True e "score" None.
    L'embedding si chiede direttamente all'API (stesso modello di aikit) per leggerne i token.
    """
    collection = vectorstore.apri_collection(COLLECTION)
    if gara is None:
        filtro = None
    else:
        filtro = {"gara": gara} if solo_gara else {"$or": [{"gara": gara}, {"tipo": "normativa"}]}
    embedding = OpenAI().embeddings.create(model=MODELLO_EMBEDDING, input=[domanda])
    risposta = collection.query(query_embeddings=[embedding.data[0].embedding], n_results=k, where=filtro)
    chunk = [
        {"id": id_, "testo": testo, "score": 1 - distanza, **(metadati or {})}
        for id_, testo, distanza, metadati in zip(
            risposta["ids"][0], risposta["documents"][0], risposta["distances"][0], risposta["metadatas"][0]
        )
    ]
    return con_precedenti(chunk, leggi_precedenti(collection, chunk)), embedding.usage.total_tokens


def costo_embedding(token: int) -> float:
    return token / 1_000_000 * PREZZO_EMBEDDING


def formatta_chunk(chunk: dict) -> str:
    """Un chunk con la sua fonte in testa: file e gara, o articolo per il Codice."""
    if chunk.get("tipo") == "normativa":
        fonte = f"{chunk['fonte']}, art. {chunk['articolo']}"
    else:
        fonte = f"{chunk['fonte']}, gara {chunk['gara']}"
    return f"[fonte: {fonte}]\n{chunk['testo']}"


def fonti_leggibili(contesto: Contesto) -> list[str]:
    """Le fonti del turno per l'utente, senza doppioni: "disciplinare.pdf – <gara>", "Codice, art. 92"."""
    fonti = [f"Codice, art. {p['articolo']}" if p.get("tipo") == "normativa" else f"{p['fonte']} – {p['gara']}"
             for p in contesto.passi]
    fonti += [f"{file} – {contesto.gara}" for file in contesto.file_consultati]
    return list(dict.fromkeys(fonti))


def gare_disponibili() -> dict[str, str]:
    """Cartella -> oggetto (dalla scheda, se c'è) di ogni gara in dati/gare/."""
    gare = {}
    for cartella in sorted(p for p in CARTELLA_GARE.iterdir() if p.is_dir()):
        file_scheda = cartella / "scheda.json"
        scheda = json.loads(file_scheda.read_text(encoding="utf-8")) if file_scheda.exists() else {}
        gare[cartella.name] = scheda.get("oggetto") or ""
    return gare


def ricerca_documenti(contesto: RunContextWrapper[Contesto], domanda: str, gara: str | None) -> str:
    """La ricerca dei due tool cerca_documenti: con --gara il filtro è fisso, altrimenti vale `gara`."""
    collection = vectorstore.apri_collection(COLLECTION)
    if collection.count() == 0:
        return "Errore: l'indice dei documenti è vuoto (va costruito con scripts/indicizza_documenti.py)."
    filtro_gara = contesto.context.gara or gara  # con --gara il filtro resta fisso
    if filtro_gara and filtro_gara not in gare_disponibili():
        return f"Errore: gara {filtro_gara!r} sconosciuta. Gare disponibili: {', '.join(gare_disponibili())}."
    chunk, token = cerca(domanda, filtro_gara)
    contesto.context.token_embedding += token
    contesto.context.fonti.extend(c["id"] for c in chunk)
    contesto.context.passi.extend(chunk)
    return "\n\n---\n\n".join(formatta_chunk(c) for c in chunk)


# Due versioni dello stesso tool per il modello: senza --gara può scegliere la gara (parametro
# opzionale); con --gara il filtro è fisso e il parametro non c'è, così non viene tentato di
# ripetere la gara nella query.
@function_tool
def cerca_documenti(contesto: RunContextWrapper[Contesto], domanda: str, gara: str | None = None) -> str:
    """Cerca nei documenti delle gare (disciplinari, capitolati) e nel Codice dei contratti
    pubblici (D.Lgs. 36/2023) i brani più pertinenti alla domanda, ognuno con la sua fonte.

    Args:
        domanda: le parole chiave del concetto cercato, in italiano (es. "soccorso istruttorio",
            "scadenza presentazione offerte"). Non aggiungere parole generiche come "Codice dei
            contratti", "gara" o il nome della gara: peggiorano la ricerca.
        gara: la cartella di una gara dell'elenco nelle istruzioni (es. "pulizie-villoresi") se la
            domanda riguarda quella gara: la ricerca si limita ai suoi documenti e al Codice.
            Lascialo vuoto per cercare in tutte le gare.
    """
    return ricerca_documenti(contesto, domanda, gara)


@function_tool(name_override="cerca_documenti")
def cerca_documenti_gara_fissa(contesto: RunContextWrapper[Contesto], domanda: str) -> str:
    """Cerca nei documenti della gara su cui stai lavorando e nel Codice dei contratti pubblici
    (D.Lgs. 36/2023) i brani più pertinenti alla domanda, ognuno con la sua fonte.

    Args:
        domanda: le parole chiave del concetto cercato, in italiano (es. "soccorso istruttorio",
            "scadenza presentazione offerte"). Non aggiungere parole generiche come "Codice dei
            contratti", "gara" o il nome della gara: peggiorano la ricerca.
    """
    return ricerca_documenti(contesto, domanda, None)


@function_tool(description_override=storico.SCHEMA_GARE)
def query_db(contesto: RunContextWrapper[Contesto], sql: str) -> str:
    """Esegue una SELECT sullo storico (la descrizione per l'LLM è storico.SCHEMA_GARE).

    Args:
        sql: una sola istruzione SELECT in dialetto SQLite sulla tabella gare.
    """
    risultato = storico.query_db(sql)
    contesto.context.output_storico.append(risultato)
    return risultato


def formatta_gare_simili(simili: storico.GareSimili) -> str:
    media = f"{simili.ribasso_medio:.2f}%" if simili.ribasso_medio is not None else "non calcolabile"
    testo = (f"Criterio: {simili.criterio}. Gare simili: {simili.gare}; con ribasso noto: "
             f"{simili.con_ribasso}; ribasso medio: {media}; a ribasso 0: {simili.ribasso_zero}. "
             f"Fonte: storico gare MIT.")
    if simili.ripiego:
        testo += (" ATTENZIONE: la scheda non ha il CPV, quindi il confronto usa tipo di appalto + regione "
                  "ed è meno preciso: dillo nella risposta.")
    return testo


@function_tool
def gare_simili(contesto: RunContextWrapper[Contesto]) -> str:
    """Statistiche dei ribassi nello storico delle gare simili alla gara su cui stai lavorando
    (stessa divisione CPV e regione; se manca il CPV, stesso tipo di appalto e regione):
    numero di gare, quante con ribasso noto, ribasso medio, quante a ribasso 0."""
    scheda = contesto.context.scheda or {}
    try:
        simili = storico.gare_simili(scheda.get("cpv_divisione"), scheda.get("regione"), scheda.get("tipo_appalto"))
    except (ValueError, FileNotFoundError) as errore:
        return f"Errore: {errore}"
    risultato = formatta_gare_simili(simili)
    contesto.context.output_storico.append(risultato)
    return risultato


# Tool sui file della cartella della gara (solo con --gara): la logica e il confine sono in
# scripts/file_gara.py; qui si sceglie la cartella e gli errori tornano al modello come testo.
def cartella_gara(contesto: RunContextWrapper[Contesto]) -> Path:
    return CARTELLA_GARE / contesto.context.gara


@function_tool
def elenca_file(contesto: RunContextWrapper[Contesto]) -> str:
    """Elenca i file della cartella della gara su cui stai lavorando, compresa la sottocartella
    allegati/ (allegati non indicizzati: bandi, moduli...), con la dimensione."""
    return file_gara.elenca_file(cartella_gara(contesto))


@function_tool
def cerca_nei_file(contesto: RunContextWrapper[Contesto], testo: str) -> str:
    """Cerca nei file della cartella della gara, compresi gli allegati non indicizzati, le righe
    che contengono TUTTE le parole indicate, in qualunque ordine e senza distinguere maiuscole
    (non serve indovinare la frase esatta); se nessuna riga le contiene tutte, restituisce le righe
    con più parole in comune (almeno 2), dichiarandolo. Per ogni occorrenza restituisce
    "<file>  riga <n>  offset <caratteri>: <righe vicine>": l'offset è quello da passare a
    leggi_file per leggere il testo intorno all'occorrenza (il numero di riga non è un offset).

    Args:
        testo: una o poche parole chiave, tutte presenti nella riga cercata (es. "lotto",
            "termine offerte").
    """
    try:
        risultato = file_gara.cerca_nei_file(cartella_gara(contesto), testo)
    except (ValueError, OSError) as errore:
        return f"Errore: {errore}"
    for riga in risultato.splitlines():
        trovata = file_gara.RIGA_RISULTATO.match(riga)
        if trovata:
            contesto.context.file_consultati.append(trovata["file"])
    return risultato


@function_tool
def leggi_file(contesto: RunContextWrapper[Contesto], percorso: str, offset: int = 0,
               limite: int = file_gara.LIMITE_PAGINA) -> str:
    """Legge una pagina di un file della cartella della gara (PDF, DOCX, HTML, Markdown, testo):
    `limite` caratteri a partire da `offset`. Se il testo continua, la risposta dice con quale
    offset leggere la pagina successiva.

    Args:
        percorso: il percorso del file esattamente come lo restituisce elenca_file (o
            cerca_nei_file); non inventarlo.
        offset: il carattere da cui iniziare a leggere (0 = inizio del file; per leggere intorno a
            un'occorrenza usa l'offset dato da cerca_nei_file).
        limite: quanti caratteri leggere, tra 2000 e 8000 (valori più piccoli diventano 2000).
    """
    try:
        risultato = file_gara.leggi_file(cartella_gara(contesto), percorso, offset, limite)
    except (ValueError, OSError) as errore:
        return f"Errore: {errore}"
    contesto.context.file_consultati.append(percorso)
    return risultato


@function_tool
def scheda_decisione(contesto: RunContextWrapper[Contesto]) -> str:
    """Restituisce la scheda "partecipare o no" della gara su cui stai lavorando, già calcolata:
    verdetto con le regole scattate, requisiti posseduti/mancanti/da verificare con le fonti,
    controlli su importo, regione e scadenza, storico delle gare simili. Riporta il verdetto così
    com'è: non ricalcolarlo e non cambiarlo."""
    file_decisione = CARTELLA_GARE / contesto.context.gara / "decisione.json"
    if not file_decisione.exists():
        return (f"Errore: la scheda partecipare o no della gara {contesto.context.gara} non è ancora stata "
                f"calcolata (si calcola con scripts/scheda_decisione.py --gara {contesto.context.gara}).")
    risultato = decisione.in_markdown(json.loads(file_decisione.read_text(encoding="utf-8")))
    contesto.context.file_consultati.append(file_decisione.name)
    return risultato


def leggi_scheda(gara: str) -> dict:
    """La scheda estratta di una gara; FileNotFoundError se manca."""
    file_scheda = CARTELLA_GARE / gara / "scheda.json"
    if not file_scheda.exists():
        raise FileNotFoundError(f"Scheda non trovata: {file_scheda}. Estraila con scripts/estrai_scheda.py.")
    return json.loads(file_scheda.read_text(encoding="utf-8"))


def carica_scheda(gara: str) -> dict:
    """Come leggi_scheda, ma per i comandi: se manca esce con il messaggio."""
    try:
        return leggi_scheda(gara)
    except FileNotFoundError as errore:
        sys.exit(str(errore))


def istruzioni(gara: str | None, scheda: dict | None) -> str:
    """Istruzioni dell'agente: con la gara indicata la sua scheda, altrimenti l'elenco delle gare."""
    if gara is None or scheda is None:
        elenco = "\n".join(f"- {cartella}: {oggetto}" for cartella, oggetto in gare_disponibili().items())
        return (f"{ISTRUZIONI}\n\nGare disponibili nei documenti (cartella: oggetto). Se la domanda riguarda "
                f"una di queste gare, passa la sua cartella nel parametro gara di cerca_documenti.\n{elenco}")
    return (f"{ISTRUZIONI}\n\nGara su cui stai lavorando (cartella {gara}). La scheda qui sotto è un riassunto "
            f"estratto automaticamente e serve solo per orientarti: per ogni fatto (date, importi, CIG, "
            f"criterio, requisiti...) cerca sempre nei documenti con cerca_documenti e cita il documento. "
            f"Solo se il dato non si trova nei documenti puoi usare la scheda, scrivendo esplicitamente "
            f"\"dalla scheda estratta\". Per confrontare la gara con lo storico usa il tool gare_simili.\n"
            f"Se chiedono se partecipare o se conviene, usa scheda_decisione e riporta il suo verdetto e le "
            f"regole scattate così come sono, senza ricalcolarlo né cambiarlo.\n"
            f"Usa prima cerca_documenti. I tool sui file della cartella della gara (elenca_file, "
            f"cerca_nei_file, leggi_file) usali quando la risposta non è nei documenti indicizzati o "
            f"quando la domanda riguarda un allegato (sottocartella allegati/, non indicizzata); cita il "
            f"file che usi con il percorso esattamente come lo restituisce elenca_file (o cerca_nei_file) "
            f"e la gara {gara}. Se una ricerca (cerca_documenti o "
            f"cerca_nei_file) restituisce già il dato, rispondi citandolo senza leggere oltre. "
            f"Non ripetere una ricerca già fatta. Dopo 2 ricerche senza risultato su un allegato, "
            f"leggilo con leggi_file.\n"
            f"{json.dumps(scheda, ensure_ascii=False, indent=2)}")


def crea_agente(gara: str | None, temperatura: float | None = None,
                notion: bool | None = None) -> tuple[Agent, dict | None]:
    """L'agente della chat e la scheda della gara (None senza gara).

    temperatura None lascia il default del modello (la chat); la griglia usa 0. Con notion True (solo la
    CLI, che chiede la conferma all'utente) e una gara, anche il tool delle scadenze su Notion; con False
    l'agente sa che Notion non è configurato; con None (la griglia) le istruzioni non ne parlano.
    """
    scheda = carica_scheda(gara) if gara else None
    if scheda:
        strumenti = [cerca_documenti_gara_fissa, query_db, gare_simili, elenca_file, cerca_nei_file, leggi_file,
                     scheda_decisione]
    else:
        strumenti = [cerca_documenti, query_db]
    testo = istruzioni(gara, scheda)
    if notion and scheda:
        strumenti.append(crea_scadenze_notion)
        testo += f"\n\n{ISTRUZIONI_NOTION}"
    elif notion is False:
        testo += f"\n\n{istruzioni_senza_notion(RISPOSTA_NOTION_NON_CONFIGURATO)}"
    agente = Agent(name="Copilota gare", instructions=testo, model=MODELLO,
                   tools=strumenti, model_settings=ModelSettings(temperature=temperatura))
    return agente, scheda


ISTRUZIONI_NOTION = """L'azienda usa anche un database Notion per le scadenze. Se l'utente chiede di creare (o mettere
in Notion) le scadenze della gara, chiama crea_scadenze_notion: il programma mostra all'utente l'elenco preso
dalla scheda (nome, data, tipo) e crea le pagine solo se l'utente conferma. Non usarlo se non è richiesto, e non
dire che le pagine sono state create se il tool non lo conferma: riporta il suo esito voce per voce."""


RISPOSTA_NOTION_NON_CONFIGURATO = ("Notion non è configurato: per creare le scadenze servono NOTION_TOKEN e "
                                   "NOTION_DATABASE_ID nel file .env (vedi README).")


def istruzioni_senza_notion(risposta: str) -> str:
    """Per l'agente che non può creare scadenze: la risposta fissa da dare a chi le chiede."""
    return f"""Se l'utente chiede di creare (o mettere in Notion) le scadenze della gara, non è una domanda
fuori tema: senza chiamare tool rispondi esattamente "{risposta}\""""


# Esito del tool per il modello e risposta all'utente quando la creazione non è confermata.
RISPOSTA_NOTION_RIFIUTATA = "Non ho creato nessuna pagina perché non hai confermato."


@function_tool(needs_approval=True)
async def crea_scadenze_notion(contesto: RunContextWrapper[Contesto]) -> str:
    """Crea nel database Notion dell'azienda una pagina per ogni scadenza della gara (nome, data, tipo),
    prese dalla scheda della gara. Prima della creazione il programma mostra l'elenco all'utente e chiede
    la conferma: se l'utente non conferma, non si crea niente. Restituisce l'esito voce per voce."""
    config = notion_scadenze.configurazione()
    if config is None:
        return "Errore: Notion non è configurato (manca NOTION_TOKEN nel .env)."
    try:
        return await notion_scadenze.crea_scadenze(contesto.context.gara, contesto.context.scheda or {}, config)
    except ValueError as errore:  # risposta di errore di Notion (token, database, colonne)
        return f"Errore da Notion, nessuna pagina creata dopo questo punto: {errore}"


def conferma_da_terminale(interruzione, contesto: Contesto) -> bool:
    """La conferma dell'utente prima di un tool che chiede l'approvazione: l'elenco delle scadenze
    (costruito dal codice, non dal modello) e un sì esplicito; tutto il resto è un no."""
    if interruzione.name == "crea_scadenze_notion":
        scadenze, saltate = notion_scadenze.scadenze_dalla_scheda(contesto.gara or "", contesto.scheda or {})
        print("\n   Scadenze da creare in Notion (nome | data | tipo):")
        print("   " + notion_scadenze.testo_proposta(scadenze, saltate).replace("\n", "\n   "))
        domanda = "   Creo queste pagine in Notion? [s = sì, altro = no] "
    else:
        print(f"\n   Il modello vuole chiamare {interruzione.name} con {interruzione.arguments}.")
        domanda = "   Procedo? [s = sì, altro = no] "
    return input(domanda).strip().lower() in {"s", "si", "sì"}


def costo_turno(uso: Usage, token_embedding: int) -> tuple[float, int]:
    """Costo in dollari e token totali di un turno: modello + embedding delle ricerche."""
    costo = cost_usd(MODELLO, uso.input_tokens, uso.output_tokens) + costo_embedding(token_embedding)
    return costo, uso.input_tokens + uso.output_tokens + token_embedding


def chiamate_tool(risultato) -> list:
    """Le chiamate ai tool (nome, arguments) fatte dall'agente in un turno."""
    return [item.raw_item for item in risultato.new_items if isinstance(item, ToolCallItem)]


RISPOSTA_INTERROTTA = ("non sono riuscito a trovare una risposta entro il limite di passaggi, "
                       "prova a riformulare la domanda.")


@dataclass
class Turno:
    """Un turno della chat: risposta, fonti restituite dai tool, costo (usato da CLI e API)."""

    risposta: str
    costo: float  # USD, modello + embedding
    token: int
    fonti: list[str]  # documenti, articoli e file consultati, leggibili e senza doppioni
    file_consultati: list[str]  # file letti o trovati dai tool sui file
    chiamate: list[str]  # "tool(argomenti)"
    uso: Usage | None  # None se il turno è stato interrotto senza dati sull'uso
    token_embedding: int = 0
    interrotto: bool = False


def esegui_turno(agente: Agent, gara: str | None, scheda: dict | None, domanda: str,
                 sessione: SQLiteSession, conferma: Callable[[Any, Contesto], bool] | None = None) -> Turno:
    """Una domanda all'agente nella sessione data; il limite di passaggi dà una risposta di cortesia.

    Se il run si ferma su un tool che chiede l'approvazione (crea_scadenze_notion), decide conferma
    (interruzione, contesto) -> sì/no; senza conferma (API, griglia) è sempre un no. Dopo un no la
    risposta è fissata dal codice (RISPOSTA_NOTION_RIFIUTATA), non dal modello.
    """
    contesto = Contesto(gara, scheda)
    rifiutato = False
    try:
        risultato = Runner.run_sync(agente, domanda, session=sessione, context=contesto)
        while risultato.interruptions:
            stato = risultato.to_state()
            for interruzione in risultato.interruptions:
                if conferma is not None and conferma(interruzione, contesto):
                    stato.approve(interruzione)
                else:
                    stato.reject(interruzione, rejection_message=RISPOSTA_NOTION_RIFIUTATA)
                    rifiutato = True
            risultato = Runner.run_sync(agente, stato, session=sessione)
    except MaxTurnsExceeded as errore:
        uso = errore.run_data.context_wrapper.usage if errore.run_data is not None else None
        costo, token = costo_turno(uso, contesto.token_embedding) if uso is not None else (0.0, 0)
        return Turno(RISPOSTA_INTERROTTA, costo, token, fonti_leggibili(contesto),
                     list(dict.fromkeys(contesto.file_consultati)), [], uso, contesto.token_embedding,
                     interrotto=True)
    uso = risultato.context_wrapper.usage
    costo, token = costo_turno(uso, contesto.token_embedding)
    chiamate = [f"{c.name}({c.arguments})" for c in chiamate_tool(risultato)]
    risposta = RISPOSTA_NOTION_RIFIUTATA if rifiutato else str(risultato.final_output)
    return Turno(risposta, costo, token, fonti_leggibili(contesto),
                 list(dict.fromkeys(contesto.file_consultati)), chiamate, uso, contesto.token_embedding)


def stampa_traccia(chiamate: list[str]) -> None:
    """Le chiamate ai tool fatte dall'agente in questo turno."""
    if not chiamate:
        print("   (nessun tool chiamato)")
    for chiamata in chiamate:
        print(f"   tool: {chiamata}")


def main() -> None:
    from dotenv import load_dotenv

    parser = argparse.ArgumentParser(description="Chat con l'agente delle gare d'appalto.")
    parser.add_argument("--sessione", default="default", help="nome della sessione (memoria della chat)")
    parser.add_argument("--gara", help="cartella in dati/gare/ della gara su cui lavorare")
    argomenti = parser.parse_args()

    load_dotenv(RADICE / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        sys.exit("OPENAI_API_KEY mancante: inseriscila nel file .env (vedi .env.example).")

    try:
        notion = notion_scadenze.configurazione() is not None  # senza NOTION_TOKEN l'MCP non si attiva
    except ValueError as errore:
        sys.exit(str(errore))
    agente, scheda = crea_agente(argomenti.gara, notion=notion)
    sessione = SQLiteSession(argomenti.sessione, FILE_SESSIONI)
    print(f"Sessione '{argomenti.sessione}'" + (f", gara {argomenti.gara}" if argomenti.gara else "")
          + (", scadenze su Notion attive" if notion and scheda else "") + ". Riga vuota o 'esci' per uscire.")

    # Totale della conversazione in corso: riparte da zero a ogni avvio, non si salva.
    costo_totale = 0.0
    token_totali = 0
    while True:
        try:
            domanda = input("\nTu: ").strip()
        except EOFError:
            break
        if domanda.lower() in COMANDI_USCITA:
            break
        turno = esegui_turno(agente, argomenti.gara, scheda, domanda, sessione, conferma=conferma_da_terminale)
        if turno.interrotto:
            print(f"\nAgente: {turno.risposta}")
            if turno.uso is not None:  # l'SDK allega l'uso dei token fino all'interruzione
                costo_totale += turno.costo
                token_totali += turno.token
                print(f"   [risposta interrotta: ${turno.costo:.6f}]")
                print(f"   [totale conversazione: {token_totali} token, ${costo_totale:.6f}]")
            continue
        uso = turno.uso
        costo_totale += turno.costo
        token_totali += turno.token
        stampa_traccia(turno.chiamate)
        print(f"\nAgente: {turno.risposta}")
        print(f"   [risposta: {uso.requests} chiamate, {uso.input_tokens} token in, {uso.output_tokens} out, "
              f"{turno.token_embedding} embedding, ${turno.costo:.6f}]")
        print(f"   [totale conversazione: {token_totali} token, ${costo_totale:.6f}]")
    print(f"\nCosto della conversazione (modello + embedding): {token_totali} token, ${costo_totale:.6f}")


if __name__ == "__main__":
    main()
