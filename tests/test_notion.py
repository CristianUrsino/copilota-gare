"""Test delle scadenze su Notion (scripts/notion_scadenze.py e tool della chat), senza rete: modello
finto (ScriptedModel dell'SDK), creazione e server MCP finti."""
import asyncio
import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest
from agents import Agent, SQLiteSession
from agents.testing import ScriptedModel, assistant_message, function_call

import chat
import notion_scadenze
from notion_scadenze import Configurazione, Scadenza, proprieta, scadenze_dalla_scheda

GARA = "pulizie-villoresi"
SCHEDA = {"oggetto": "Pulizia sedi", "scadenza_offerte": "2024-06-20"}


# --- Elenco dalla scheda ---

def test_scadenze_dalla_scheda() -> None:
    scadenze, saltate = scadenze_dalla_scheda(GARA, SCHEDA)
    assert scadenze == [Scadenza("Scadenza offerte – pulizie-villoresi", date(2024, 6, 20), "Scadenza offerte")]
    assert saltate == []


@pytest.mark.parametrize("valore, motivo", [(None, "data mancante"), ("", "data mancante"),
                                            ("2024-13-40", "data non valida"), ("20/06/2024", "data non valida")])
def test_date_vuote_o_non_valide_saltate(valore, motivo: str) -> None:
    scadenze, saltate = scadenze_dalla_scheda(GARA, {"scadenza_offerte": valore})
    assert scadenze == [] and len(saltate) == 1 and motivo in saltate[0]


def test_testo_proposta() -> None:
    scadenze, _ = scadenze_dalla_scheda(GARA, SCHEDA)
    testo = notion_scadenze.testo_proposta(scadenze, ["Scadenza sopralluogo: data mancante nella scheda della gara"], oggi=date(2026, 1, 1))
    assert "Scadenza offerte – pulizie-villoresi | 20/06/2024 | Scadenza offerte (data già passata)" in testo
    assert "non creata: Scadenza sopralluogo: data mancante" in testo


# --- Proprietà della pagina ---

SCADENZA = Scadenza("Scadenza offerte – g", date(2027, 1, 30), "Scadenza offerte")


def test_proprieta_con_tipo_select() -> None:
    colonne = {"Nome": "title", "Data": "date", "Tipo": "select", "Note": "rich_text"}
    assert proprieta(SCADENZA, colonne) == {
        "Nome": {"title": [{"text": {"content": "Scadenza offerte – g"}}]},
        "Data": {"date": {"start": "2027-01-30"}},
        "Tipo": {"select": {"name": "Scadenza offerte"}},
    }


def test_proprieta_con_tipo_testo_o_senza_tipo() -> None:
    assert proprieta(SCADENZA, {"Titolo": "title", "Quando": "date", "tipo": "rich_text"})["tipo"] == {
        "rich_text": [{"text": {"content": "Scadenza offerte"}}]}
    assert set(proprieta(SCADENZA, {"Titolo": "title", "Quando": "date"})) == {"Titolo", "Quando"}


def test_database_senza_colonna_data() -> None:
    with pytest.raises(ValueError, match="data"):
        proprieta(SCADENZA, {"Nome": "title", "Tipo": "select"})


# --- Configurazione: senza token l'MCP non si attiva ---

def test_senza_token_mcp_disattivato(monkeypatch) -> None:
    monkeypatch.delenv("NOTION_TOKEN", raising=False)
    monkeypatch.setenv("NOTION_DATABASE_ID", "db")
    assert notion_scadenze.configurazione() is None


def test_token_senza_database_e_un_errore(monkeypatch) -> None:
    monkeypatch.setenv("NOTION_TOKEN", "ntn_x")
    monkeypatch.delenv("NOTION_DATABASE_ID", raising=False)
    with pytest.raises(ValueError, match="NOTION_DATABASE_ID"):
        notion_scadenze.configurazione()


def test_tool_notion_solo_se_richiesto_e_con_gara() -> None:
    nomi = lambda agente: [t.name for t in agente.tools]  # noqa: E731
    assert "crea_scadenze_notion" not in nomi(chat.crea_agente(GARA)[0])  # griglia e API
    assert "crea_scadenze_notion" in nomi(chat.crea_agente(GARA, notion=True)[0])
    assert "crea_scadenze_notion" not in nomi(chat.crea_agente(None, notion=True)[0])
    assert "Notion" not in chat.crea_agente(GARA)[0].instructions


@pytest.mark.parametrize("gara", [GARA, None])
def test_senza_token_l_agente_dice_che_notion_non_e_configurato(gara: str | None) -> None:
    agente, _ = chat.crea_agente(gara, notion=False)
    assert "crea_scadenze_notion" not in [t.name for t in agente.tools]
    assert chat.RISPOSTA_NOTION_NON_CONFIGURATO in agente.instructions
    for parola in ("non è configurato", "NOTION_TOKEN", "NOTION_DATABASE_ID", ".env", "README"):
        assert parola in chat.RISPOSTA_NOTION_NON_CONFIGURATO


# --- Flusso: senza conferma nessuna creazione ---

@pytest.fixture
def creazioni(monkeypatch) -> list:
    """Configurazione presente e creazione finta che registra le chiamate (nessun server MCP)."""
    registro: list = []

    async def crea_finta(gara, scheda, config):
        registro.append((gara, scheda, config.database_id))
        return "creata: Scadenza offerte – pulizie-villoresi (20/06/2024)"
    monkeypatch.setattr(notion_scadenze, "configurazione", lambda: Configurazione("ntn_x", "db-123"))
    monkeypatch.setattr(notion_scadenze, "crea_scadenze", crea_finta)
    return registro


def turno(tmp_path: Path, conferma, risposta_finale: str = "Fatto."):
    """Un turno con un modello finto che chiede crea_scadenze_notion e poi risponde."""
    modello = ScriptedModel([[function_call("crea_scadenze_notion", {}, call_id="c1")],
                             [assistant_message(risposta_finale)]])
    agente = Agent(name="Prova", instructions="", tools=[chat.crea_scadenze_notion], model=modello)
    risultato = chat.esegui_turno(agente, GARA, SCHEDA, "Crea le scadenze su Notion",
                                  SQLiteSession("prova", tmp_path / "s.db"), conferma=conferma)
    output = next(i["output"] for i in modello.last_call.input
                  if isinstance(i, dict) and i.get("type") == "function_call_output")
    return risultato, output


def test_con_il_no_non_si_crea_niente(tmp_path: Path, creazioni: list) -> None:
    viste = []
    _, output = turno(tmp_path, lambda interruzione, contesto: viste.append(interruzione.name) or False)
    assert viste == ["crea_scadenze_notion"]  # il run si è fermato a chiedere
    assert creazioni == [] and output == chat.RISPOSTA_NOTION_RIFIUTATA


def test_dopo_il_no_risposta_chiara_senza_riproporre(tmp_path: Path, creazioni: list) -> None:
    risultato, _ = turno(tmp_path, lambda interruzione, contesto: False,
                         risposta_finale="Vuoi che crei comunque le scadenze su Notion?")
    assert risultato.risposta == "Non ho creato nessuna pagina perché non hai confermato."


def test_senza_funzione_di_conferma_e_un_no(tmp_path: Path, creazioni: list) -> None:
    _, output = turno(tmp_path, None)  # API e griglia
    assert creazioni == [] and output == chat.RISPOSTA_NOTION_RIFIUTATA


def test_con_il_si_si_crea(tmp_path: Path, creazioni: list) -> None:
    risultato, output = turno(tmp_path, lambda interruzione, contesto: True)
    assert creazioni == [(GARA, SCHEDA, "db-123")]
    assert output.startswith("creata:") and risultato.risposta == "Fatto."


def test_la_conferma_da_terminale_mostra_l_elenco_e_vuole_un_si(monkeypatch, capsys) -> None:
    interruzione = SimpleNamespace(name="crea_scadenze_notion", arguments="{}")
    contesto = chat.Contesto(GARA, SCHEDA)
    for risposta, esito in [("s", True), ("sì", True), ("no", False), ("", False), ("forse", False)]:
        monkeypatch.setattr("builtins.input", lambda prompt="": risposta)
        assert chat.conferma_da_terminale(interruzione, contesto) is esito
    assert "Scadenza offerte – pulizie-villoresi | 20/06/2024" in capsys.readouterr().out


# --- Creazione con un server MCP finto ---

class ServerFinto:
    """Al posto del server MCP: risponde ai tool di Notion e registra le chiamate."""

    def __init__(self, errore_pagina: bool = False, gia_presente: bool = False) -> None:
        self.chiamate: list = []
        self.errore_pagina = errore_pagina
        self.gia_presente = gia_presente

    async def call_tool(self, nome, argomenti):
        self.chiamate.append((nome, argomenti))
        risposte = {
            "API-retrieve-a-database": {"object": "database", "data_sources": [{"id": "ds-1"}]},
            "API-retrieve-a-data-source": {"properties": {"Nome": {"type": "title"}, "Data": {"type": "date"},
                                                          "Tipo": {"type": "select"}}},
            "API-query-data-source": {"object": "list", "results": (
                [{"object": "page", "url": "https://www.notion.so/esistente"}] if self.gia_presente else [])},
            "API-post-page": ({"object": "error", "message": "validation_error"} if self.errore_pagina
                              else {"object": "page", "url": "https://www.notion.so/pagina-1"}),
        }
        return SimpleNamespace(is_error=False, content=[SimpleNamespace(text=json.dumps(risposte[nome]))])


def test_crea_pagine_nel_database_indicato() -> None:
    server = ServerFinto()
    esiti = asyncio.run(notion_scadenze.crea_pagine(server, "db-123", [SCADENZA]))
    assert [nome for nome, _ in server.chiamate] == ["API-retrieve-a-database", "API-retrieve-a-data-source",
                                                     "API-query-data-source", "API-post-page"]
    assert all(nome in notion_scadenze.TOOL_AMMESSI for nome, _ in server.chiamate)
    ricerca = server.chiamate[2][1]
    assert ricerca["data_source_id"] == "ds-1"
    assert ricerca["filter"] == {"and": [{"property": "Nome", "title": {"equals": "Scadenza offerte – g"}},
                                         {"property": "Data", "date": {"equals": "2027-01-30"}}]}
    pagina = server.chiamate[-1][1]
    assert pagina["parent"] == {"database_id": "db-123"}
    assert pagina["properties"]["Data"] == {"date": {"start": "2027-01-30"}}
    assert esiti == ["creata: Scadenza offerte – g (30/01/2027) https://www.notion.so/pagina-1"]


def test_errore_di_notion_riportato_senza_inventare() -> None:
    esiti = asyncio.run(notion_scadenze.crea_pagine(ServerFinto(errore_pagina=True), "db-123", [SCADENZA]))
    assert esiti == ["non creata: Scadenza offerte – g: API-post-page: validation_error"]


def test_pagina_gia_presente_non_ricreata() -> None:
    server = ServerFinto(gia_presente=True)
    esiti = asyncio.run(notion_scadenze.crea_pagine(server, "db-123", [SCADENZA]))
    assert "API-post-page" not in [nome for nome, _ in server.chiamate]
    assert esiti == ["già presente in Notion: Scadenza offerte – g (30/01/2027) https://www.notion.so/esistente"]


def test_tool_ammessi_senza_cancellazioni() -> None:
    assert notion_scadenze.TOOL_AMMESSI == ["API-retrieve-a-database", "API-retrieve-a-data-source",
                                            "API-query-data-source", "API-post-page"]
    assert not any(parola in t for t in notion_scadenze.TOOL_AMMESSI for parola in ("delete", "patch", "update", "move"))
