"""Test di scripts/valuta.py sul percorso d'errore, con un Runner finto (nessuna chiamata a OpenAI)."""
import asyncio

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
