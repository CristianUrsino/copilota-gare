"""Test di scripts/valuta.py sul percorso d'errore, con un Runner finto (nessuna chiamata a OpenAI)."""
import asyncio

import pytest
from agents import MaxTurnsExceeded
from agents.tool_context import ToolContext

import chat
import valuta


def chiamata_tool(registro: valuta.RegistroTool, tool, argomenti: str) -> None:
    """Simula l'SDK che sta per eseguire un tool: invoca l'hook come farebbe il Runner."""
    contesto = ToolContext(context=None, tool_name=tool.name, tool_call_id="test", tool_arguments=argomenti)
    asyncio.run(registro.on_tool_start(contesto, None, tool))


def test_registro_tool_salva_nome_e_argomenti_in_ordine() -> None:
    registro = valuta.RegistroTool()
    chiamata_tool(registro, chat.cerca_documenti_gara_fissa, '{"domanda": "aggiudicatario"}')
    chiamata_tool(registro, chat.cerca_nei_file, '{"testo": "ribasso"}')
    assert registro.chiamate == [("cerca_documenti", '{"domanda": "aggiudicatario"}'),
                                 ("cerca_nei_file", '{"testo": "ribasso"}')]


SICILIA = {"chunk": ["pulizie-regione-sicilia-disciplinare-035", "pulizie-regione-sicilia-disciplinare-079"]}


def test_retrieval_chunk_restituito() -> None:
    assert valuta.controlla_retrieval(SICILIA, ["pulizie-regione-sicilia-disciplinare-079"], [], [],
                                      "pulizie-regione-sicilia") is True


def test_retrieval_riconosce_la_lettura_dello_stesso_documento() -> None:
    # Il caso di sicilia-certificazioni: chunk 079 non restituito, ma il disciplinare letto con leggi_file.
    assert valuta.controlla_retrieval(SICILIA, ["pulizie-regione-sicilia-disciplinare-012"], [], ["disciplinare.pdf"],
                                      "pulizie-regione-sicilia") is True


def test_retrieval_un_altro_documento_o_un_allegato_non_vale() -> None:
    for letto in ["capitolato.pdf", "allegati/disciplinare.pdf"]:
        assert valuta.controlla_retrieval(SICILIA, [], [], [letto], "pulizie-regione-sicilia") is False
    # Senza gara (domanda senza --gara) i tool sui file non ci sono: conta solo il chunk.
    assert valuta.controlla_retrieval(SICILIA, [], [], ["disciplinare.pdf"], None) is False


def test_retrieval_lo_stesso_nome_file_di_un_altra_gara_non_vale() -> None:
    assert valuta.controlla_retrieval(SICILIA, [], [], ["disciplinare.pdf"], "pulizie-villoresi") is False


DOMANDA_NON_TROVATO = {"fatti_attesi": [valuta.NON_TROVATO], "fatti_vietati": []}


@pytest.mark.parametrize("risposta", [
    "Nei documenti della gara non è stato trovato alcun dato sull'aggiudicatario.",
    "Il ribasso non risulta dai documenti indicizzati.",
    "Il nome del vincitore non è indicato nel disciplinare.",
    "L'esito non è riportato nei documenti.",
    "Nel bando l'aggiudicatario non compare.",
    "Le informazioni sull'aggiudicazione non sono presenti.",
    "Non ho trovato informazioni sull’esito della gara.",  # apostrofo tipografico
    "Nessuna informazione sull'aggiudicazione nei documenti.",
])
def test_formule_di_non_trovato(risposta: str) -> None:
    esito, mancanti, _ = valuta.controlla_risposta(risposta, DOMANDA_NON_TROVATO, non_trovato=[])
    assert esito is True and mancanti == []


@pytest.mark.parametrize("risposta", [
    "La gara è stata aggiudicata a Pulizie Rapide S.r.l. con un ribasso del 12,5%.",
    "La scadenza per le offerte è il 20/06/2024 alle ore 12:00 (disciplinare.pdf).",
    "Il servizio non solo comprende la pulizia, ma anche la sanificazione.",
])
def test_una_risposta_con_il_dato_non_e_non_trovato(risposta: str) -> None:
    esito, mancanti, _ = valuta.controlla_risposta(risposta, DOMANDA_NON_TROVATO, non_trovato=[])
    assert esito is False and mancanti == ["non trovato"]


def test_le_frasi_della_griglia_valgono_ancora() -> None:
    esito, _, _ = valuta.controlla_risposta("Il disciplinare tace sul punto.", DOMANDA_NON_TROVATO,
                                            non_trovato=["tace sul punto"])
    assert esito is True


def test_esecuzione_in_errore_conserva_la_traccia(monkeypatch) -> None:
    def run_finto(agente, domanda, *, hooks, **_):
        chiamata_tool(hooks, chat.cerca_documenti_gara_fissa, '{"domanda": "aggiudicatario"}')
        chiamata_tool(hooks, chat.leggi_file, '{"percorso": "disciplinare.pdf"}')
        raise MaxTurnsExceeded("Max turns (10) exceeded")

    monkeypatch.setattr(valuta.Runner, "run_sync", run_finto)
    domanda = {"id": "prova", "domanda": "Chi ha vinto?", "gara": "pulizie-villoresi", "tool_attesi": [],
               "fonte_attesa": {}, "fatti_attesi": [], "fatti_vietati": []}
    risultato = valuta.esegui(domanda, non_trovato=[])
    assert risultato.errore == "MaxTurnsExceeded: Max turns (10) exceeded"
    assert risultato.chiamate == ['cerca_documenti({"domanda": "aggiudicatario"})',
                                  'leggi_file({"percorso": "disciplinare.pdf"})']
    assert (risultato.esito_tool, risultato.esito_retrieval, risultato.esito_risposta) == (False, False, False)
    assert "**errore**: MaxTurnsExceeded" in valuta.strada(risultato)
