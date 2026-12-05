"""Scadenze di una gara come pagine di un database Notion, tramite il server MCP ufficiale (milestone 15).

Server: @notionhq/notion-mcp-server, avviato con npx (serve Node.js) e il token dell'integrazione
in NOTION_TOKEN; il database è NOTION_DATABASE_ID. Senza token l'MCP non si attiva.

L'elenco delle scadenze lo costruisce il codice dalla scheda della gara; il modello non riceve i
tool del server: chiede la creazione con il tool crea_scadenze_notion della chat, che ha bisogno
dell'approvazione dell'utente (needs_approval). Dopo il sì il codice apre il server, legge le
colonne del database e crea una pagina per scadenza, se nel database non c'è già una pagina con lo
stesso titolo e la stessa data. Del server si tengono solo i tool che servono (tool_filter): leggere
le colonne del database, cercare le pagine esistenti e creare pagine; niente modifiche o cancellazioni.
"""
import json
import os
from dataclasses import dataclass
from datetime import date

PACCHETTO = "@notionhq/notion-mcp-server@2.6.1"
TOOL_AMMESSI = ["API-retrieve-a-database", "API-retrieve-a-data-source", "API-query-data-source", "API-post-page"]

# Campi data della scheda (scripts/estrai_scheda.py) che diventano scadenze, con il loro tipo.
CAMPI_SCADENZA = {"scadenza_offerte": "Scadenza offerte"}


@dataclass
class Configurazione:
    token: str
    database_id: str


def configurazione() -> Configurazione | None:
    """Token e database dal .env (già caricato); None se il token manca: l'MCP non si attiva."""
    token = (os.getenv("NOTION_TOKEN") or "").strip()
    database_id = (os.getenv("NOTION_DATABASE_ID") or "").strip()
    if not token:
        return None
    if not database_id:
        raise ValueError("NOTION_TOKEN c'è ma manca NOTION_DATABASE_ID nel .env.")
    return Configurazione(token, database_id)


@dataclass
class Scadenza:
    nome: str
    data: date
    tipo: str


def scadenze_dalla_scheda(gara: str, scheda: dict) -> tuple[list[Scadenza], list[str]]:
    """Le scadenze da creare e le voci saltate con il motivo (data mancante o non valida)."""
    scadenze, saltate = [], []
    for campo, tipo in CAMPI_SCADENZA.items():
        valore = scheda.get(campo)
        if not valore:
            saltate.append(f"{tipo}: data mancante nella scheda della gara")
            continue
        try:
            giorno = date.fromisoformat(str(valore))
        except ValueError:
            saltate.append(f"{tipo}: data non valida nella scheda ({valore!r})")
            continue
        scadenze.append(Scadenza(nome=f"{tipo} – {gara}", data=giorno, tipo=tipo))
    return scadenze, saltate


def testo_proposta(scadenze: list[Scadenza], saltate: list[str], oggi: date | None = None) -> str:
    """L'elenco da confermare, come lo vede l'utente prima del sì."""
    oggi = oggi or date.today()
    righe = [f"- {s.nome} | {s.data:%d/%m/%Y} | {s.tipo}" + (" (data già passata)" if s.data < oggi else "")
             for s in scadenze] or ["(nessuna scadenza da creare)"]
    righe += [f"- non creata: {motivo}" for motivo in saltate]
    return "\n".join(righe)


def colonne_titolo_data(colonne: dict[str, str]) -> tuple[str, str]:
    """I nomi della colonna titolo e della prima colonna di tipo data (obbligatorie)."""
    titolo = next((nome for nome, tipo in colonne.items() if tipo == "title"), None)
    colonna_data = next((nome for nome, tipo in colonne.items() if tipo == "date"), None)
    if titolo is None or colonna_data is None:
        raise ValueError("il database Notion deve avere una colonna titolo e una colonna di tipo data")
    return titolo, colonna_data


def proprieta(scadenza: Scadenza, colonne: dict[str, str]) -> dict:
    """Le proprietà della pagina per le colonne del database (nome -> tipo): titolo e data
    obbligatori; la colonna "Tipo", se c'è, come select o testo."""
    titolo, colonna_data = colonne_titolo_data(colonne)
    valori = {titolo: {"title": [{"text": {"content": scadenza.nome}}]},
              colonna_data: {"date": {"start": scadenza.data.isoformat()}}}
    colonna_tipo = next((nome for nome in colonne if nome.lower() == "tipo"), None)
    if colonna_tipo and colonne[colonna_tipo] == "select":
        valori[colonna_tipo] = {"select": {"name": scadenza.tipo}}
    elif colonna_tipo and colonne[colonna_tipo] == "rich_text":
        valori[colonna_tipo] = {"rich_text": [{"text": {"content": scadenza.tipo}}]}
    return valori


def server_notion(config: Configurazione):
    """Il server MCP di Notion in locale (stdio), con i soli tool ammessi."""
    from agents.mcp import MCPServerStdio, create_static_tool_filter

    return MCPServerStdio(
        name="notion",
        params={"command": "npx", "args": ["-y", PACCHETTO], "env": {**os.environ, "NOTION_TOKEN": config.token}},
        tool_filter=create_static_tool_filter(allowed_tool_names=TOOL_AMMESSI),
        cache_tools_list=True,
        client_session_timeout_seconds=120,
    )


async def _chiama(server, tool: str, argomenti: dict) -> dict:
    """Una chiamata a un tool del server; il risultato JSON, o ValueError con il messaggio di Notion."""
    if tool not in TOOL_AMMESSI:
        raise ValueError(f"tool {tool} non ammesso")
    risultato = await server.call_tool(tool, argomenti)
    testo = "".join(getattr(parte, "text", "") for parte in risultato.content)
    if risultato.is_error:
        raise ValueError(f"{tool}: {testo[:300]}")
    dati = json.loads(testo or "{}")
    if dati.get("object") == "error":
        raise ValueError(f"{tool}: {dati.get('message', testo[:300])}")
    return dati


async def sorgente_database(server, database_id: str) -> tuple[str, dict[str, str]]:
    """L'id della prima data source del database (API Notion 2025-09-03) e le sue colonne, nome -> tipo."""
    database = await _chiama(server, "API-retrieve-a-database", {"database_id": database_id})
    sorgenti = database.get("data_sources") or []
    if not sorgenti:
        raise ValueError("il database Notion non ha data source")
    sorgente = await _chiama(server, "API-retrieve-a-data-source", {"data_source_id": sorgenti[0]["id"]})
    return sorgenti[0]["id"], {nome: valore["type"] for nome, valore in sorgente["properties"].items()}


async def pagina_esistente(server, sorgente_id: str, colonne: dict[str, str], scadenza: Scadenza) -> dict | None:
    """La pagina del database con lo stesso titolo e la stessa data della scadenza, se c'è (sola lettura)."""
    titolo, colonna_data = colonne_titolo_data(colonne)
    filtro = {"and": [{"property": titolo, "title": {"equals": scadenza.nome}},
                      {"property": colonna_data, "date": {"equals": scadenza.data.isoformat()}}]}
    risposta = await _chiama(server, "API-query-data-source",
                             {"data_source_id": sorgente_id, "filter": filtro, "page_size": 1})
    return next(iter(risposta.get("results") or []), None)


async def crea_pagine(server, database_id: str, scadenze: list[Scadenza]) -> list[str]:
    """Una pagina per scadenza nel database, saltando quelle già presenti; una riga di esito per
    scadenza (link, già presente o errore)."""
    sorgente_id, colonne = await sorgente_database(server, database_id)
    esiti = []
    for scadenza in scadenze:
        try:
            esistente = await pagina_esistente(server, sorgente_id, colonne, scadenza)
            if esistente is not None:
                esiti.append(f"già presente in Notion: {scadenza.nome} ({scadenza.data:%d/%m/%Y}) "
                             f"{esistente.get('url', '')}".rstrip())
                continue
            pagina = await _chiama(server, "API-post-page", {"parent": {"database_id": database_id},
                                                             "properties": proprieta(scadenza, colonne)})
            esiti.append(f"creata: {scadenza.nome} ({scadenza.data:%d/%m/%Y}) {pagina.get('url', '')}".rstrip())
        except ValueError as errore:
            esiti.append(f"non creata: {scadenza.nome}: {errore}")
    return esiti


async def crea_scadenze(gara: str, scheda: dict, config: Configurazione) -> str:
    """Crea in Notion le scadenze della scheda (dopo l'approvazione) e restituisce l'esito, voce per voce."""
    scadenze, saltate = scadenze_dalla_scheda(gara, scheda)
    righe = [f"non creata: {motivo}" for motivo in saltate]
    if scadenze:
        async with server_notion(config) as server:
            righe = await crea_pagine(server, config.database_id, scadenze) + righe
    return "\n".join(righe) or "Nessuna scadenza da creare."
