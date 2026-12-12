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


SICILIA = {"passi": [{"documento": {"gara": "pulizie-regione-sicilia", "fonte": "disciplinare.pdf"}, "testo": "45001"}]}


def passo(testo: str, gara: str = "pulizie-regione-sicilia", fonte: str = "disciplinare.pdf") -> dict:
    return {"id": f"{gara}-x-001", "testo": testo, "gara": gara, "fonte": fonte, "tipo": "gara"}


def test_retrieval_passo_con_il_testo_atteso() -> None:
    assert valuta.controlla_retrieval(SICILIA, [passo("c) ISO 9001; d) UNI EN ISO 45001:2018")], [], [],
                                      "pulizie-regione-sicilia") is True


def test_retrieval_conta_il_contenuto_non_il_numero_del_chunk() -> None:
    # stesso documento ma senza il testo atteso (es. un altro paragrafo del disciplinare): non trovato
    assert valuta.controlla_retrieval(SICILIA, [passo("Art. 9 Clausola sociale")], [], [], "pulizie-regione-sicilia") is False


@pytest.mark.parametrize("altro", [passo("ISO 45001", gara="pulizie-villoresi"),
                                   passo("ISO 45001", fonte="capitolato.pdf")])
def test_retrieval_il_testo_in_un_altro_documento_non_vale(altro: dict) -> None:
    assert valuta.controlla_retrieval(SICILIA, [altro], [], [], "pulizie-regione-sicilia") is False


def test_retrieval_codice_per_articolo() -> None:
    atteso = {"passi": [{"documento": {"tipo": "normativa", "articolo": "101"}, "testo": "Art. 101 - Soccorso istruttorio"}]}
    codice = {"id": "codice-art-101-03", "tipo": "normativa", "articolo": "101",
              "testo": "Capo III – Art. 101 - Soccorso istruttorio – 3. La stazione appaltante..."}
    assert valuta.controlla_retrieval(atteso, [codice], [], []) is True
    assert valuta.controlla_retrieval(atteso, [codice | {"articolo": "100"}], [], []) is False


def test_retrieval_riconosce_la_lettura_dello_stesso_documento() -> None:
    # Il caso di sicilia-certificazioni: il passo con la ISO 45001 non restituito, ma il disciplinare letto con leggi_file.
    assert valuta.controlla_retrieval(SICILIA, [passo("Art. 1 Premessa")], [], ["disciplinare.pdf"],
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
    # con un avverbio in mezzo
    "Nei documenti della gara non è esplicitamente indicato un requisito di fatturato.",
    "Un fatturato minimo non è espressamente previsto dal disciplinare.",
    "Il ribasso non viene chiaramente riportato nei documenti.",
    "L'aggiudicatario non è stato esplicitamente indicato.",
])
def test_formule_di_non_trovato(risposta: str) -> None:
    esito, mancanti, _ = valuta.controlla_risposta(risposta, DOMANDA_NON_TROVATO, non_trovato=[])
    assert esito is True and mancanti == []


@pytest.mark.parametrize("risposta", [
    "La gara è stata aggiudicata a Pulizie Rapide S.r.l. con un ribasso del 12,5%.",
    "La scadenza per le offerte è il 20/06/2024 alle ore 12:00 (disciplinare.pdf).",
    "Il servizio non solo comprende la pulizia, ma anche la sanificazione.",
    # avverbio in "-mente" e dato presente: non è un "non trovato"
    "Il requisito non solo è chiaramente indicato, ma fissa il fatturato minimo a € 1.250.000.",
    "Il massimale è espressamente previsto in € 500.000 (disciplinare.pdf).",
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


def test_report_su_un_altro_file_di_domande(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(valuta, "righe_storico", lambda: 718)
    domanda = {"id": "prova", "domanda": "Quanto?", "gara": None, "tool_attesi": [], "fonte_attesa": {},
               "fatti_attesi": [], "fatti_vietati": [], "risposta_vera": "Niente."}
    report = tmp_path / "verifica-risultati.md"
    valuta.scrivi_report([[valuta.Risultato(domanda)]], report, valuta.RADICE / "dati" / "verifica.json")
    testo = report.read_text(encoding="utf-8")
    assert testo.startswith("# Valutazione su `dati/verifica.json`: risultati")
    assert "--domande dati/verifica.json --report" in testo
    assert "Domande e risposte vere in `dati/verifica.json`." in testo
    assert "griglia.json" not in testo
