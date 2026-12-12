"""Test di scripts/api.py con TestClient: OpenAI, Chroma e agente finti, gare in una cartella temporanea."""
import json
import threading
import time
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

import pytest
from agents import Usage
from fastapi.testclient import TestClient

import api
import chat
import estrai_scheda
import indicizza_documenti
import scheda_decisione

SCHEDA = {"oggetto": "Pulizia uffici", "cig": "A1", "requisiti": ["ISO 9001"], "documenti_richiesti": []}


@pytest.fixture
def gare(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """dati/gare finta: "con-scheda" ha scheda.json, "senza-scheda" no."""
    cartella = tmp_path / "gare"
    (cartella / "con-scheda").mkdir(parents=True)
    (cartella / "con-scheda" / "scheda.json").write_text(json.dumps(SCHEDA), encoding="utf-8")
    (cartella / "senza-scheda").mkdir()
    monkeypatch.setattr(chat, "CARTELLA_GARE", cartella)
    monkeypatch.setattr(chat, "FILE_SESSIONI", tmp_path / "sessioni.db")
    monkeypatch.setenv("OPENAI_API_KEY", "test")  # OpenAI() si costruisce ma non chiama nulla
    monkeypatch.setattr(api, "costi_sessioni", {})
    return cartella


@pytest.fixture
def client(gare: Path) -> TestClient:
    return TestClient(api.app)


# --- Pagina, elenco, scheda ---

def test_pagina(client: TestClient) -> None:
    risposta = client.get("/")
    assert risposta.status_code == 200 and "Copilota gare" in risposta.text


def test_elenco_gare(client: TestClient) -> None:
    assert client.get("/gare").json() == [{"gara": "con-scheda", "oggetto": "Pulizia uffici"},
                                          {"gara": "senza-scheda", "oggetto": ""}]


def test_scheda(client: TestClient) -> None:
    assert client.get("/gare/con-scheda/scheda").json() == SCHEDA


@pytest.mark.parametrize("url", ["/gare/inesistente/scheda", "/gare/senza-scheda/scheda", "/gare/..%2Fgare/scheda"])
def test_scheda_404(client: TestClient, url: str) -> None:
    assert client.get(url).status_code == 404


# --- Decisione ---

def test_decisione(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    chiamate = []
    monkeypatch.setattr(scheda_decisione, "calcola",
                        lambda gara: chiamate.append(gara) or {"gara": gara, "verdetto": "partecipare", "costo_usd": 0.02})
    risposta = client.post("/gare/con-scheda/decisione")
    assert risposta.status_code == 200 and risposta.json()["costo_usd"] == 0.02 and chiamate == ["con-scheda"]


def test_decisione_gara_inesistente(client: TestClient) -> None:
    assert client.post("/gare/inesistente/decisione").status_code == 404


def test_decisione_errore_del_modello(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    def errore(gara: str) -> dict:
        raise ValueError("Valutazione dei requisiti non riuscita")
    monkeypatch.setattr(scheda_decisione, "calcola", errore)
    risposta = client.post("/gare/con-scheda/decisione")
    assert risposta.status_code == 502 and "non riuscita" in risposta.json()["detail"]


# --- Chat ---

class RunnerFinto:
    """Al posto di agents.Runner: un turno con una ricerca nei documenti, senza chiamare OpenAI."""

    istruzioni = ""  # quelle dell'ultimo agente

    @staticmethod
    def run_sync(agente, domanda, session, context):
        RunnerFinto.istruzioni = agente.instructions
        disciplinare = {"fonte": "disciplinare.pdf", "gara": "con-scheda", "tipo": "gara"}
        codice = {"fonte": "Codice dei contratti (D.Lgs 36/2023)", "tipo": "normativa", "articolo": "92"}
        context.passi += [{"id": "con-scheda-disciplinare-001", **disciplinare},
                          {"id": "con-scheda-disciplinare-002", **disciplinare}, {"id": "codice-art-92-01", **codice}]
        context.file_consultati += ["disciplinare.pdf", "allegati/bando.pdf"]
        context.token_embedding += 1000
        uso = Usage(requests=2, input_tokens=1_000_000, output_tokens=0)
        return SimpleNamespace(final_output=f"risposta a: {domanda}", new_items=[], interruptions=[],
                               context_wrapper=SimpleNamespace(usage=uso))


def test_chat_con_fonti_e_costi(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(chat, "Runner", RunnerFinto)
    corpo = {"gara": "con-scheda", "sessione": "prova", "messaggio": "Qual è il CIG?"}
    primo = client.post("/chat", json=corpo).json()
    assert primo["risposta"] == "risposta a: Qual è il CIG?"
    assert primo["fonti"] == ["disciplinare.pdf – con-scheda", "Codice, art. 92",
                              "allegati/bando.pdf – con-scheda"]  # leggibili e senza doppioni
    costo_turno = 0.40 + 1000 / 1_000_000 * chat.PREZZO_EMBEDDING  # 1M token in di gpt-4.1-mini + embedding
    assert primo["costo_turno_usd"] == pytest.approx(costo_turno)
    secondo = client.post("/chat", json=corpo).json()
    assert secondo["costo_sessione_usd"] == pytest.approx(2 * costo_turno)


def test_chat_senza_gara(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(chat, "Runner", RunnerFinto)
    risposta = client.post("/chat", json={"sessione": "s", "messaggio": "Cos'è il soccorso istruttorio?"})
    assert risposta.status_code == 200


@pytest.mark.parametrize("gara", ["con-scheda", None])
def test_chat_senza_token_dice_che_notion_non_e_configurato(client: TestClient, monkeypatch: pytest.MonkeyPatch,
                                                            gara: str | None) -> None:
    monkeypatch.setattr(chat, "Runner", RunnerFinto)
    monkeypatch.delenv("NOTION_TOKEN", raising=False)
    client.post("/chat", json={"gara": gara, "sessione": "s", "messaggio": "Crea le scadenze su Notion"})
    assert chat.RISPOSTA_NOTION_NON_CONFIGURATO in RunnerFinto.istruzioni


@pytest.mark.parametrize("gara", ["con-scheda", None])
def test_chat_con_token_dice_che_le_scadenze_si_creano_da_terminale(
        client: TestClient, monkeypatch: pytest.MonkeyPatch, gara: str | None) -> None:
    monkeypatch.setattr(chat, "Runner", RunnerFinto)
    monkeypatch.setenv("NOTION_TOKEN", "ntn_x")
    monkeypatch.setenv("NOTION_DATABASE_ID", "db")
    client.post("/chat", json={"gara": gara, "sessione": "s", "messaggio": "Crea le scadenze su Notion"})
    assert ("Dalla pagina web le scadenze su Notion non sono disponibili: si creano dalla chat da terminale "
            "con --gara (vedi README).") in RunnerFinto.istruzioni
    assert chat.RISPOSTA_NOTION_NON_CONFIGURATO not in RunnerFinto.istruzioni


@pytest.mark.parametrize("corpo, codice", [
    ({"gara": "inesistente", "sessione": "s", "messaggio": "ciao"}, 404),
    ({"gara": "senza-scheda", "sessione": "s", "messaggio": "ciao"}, 404),
    ({"sessione": "../s", "messaggio": "ciao"}, 422),
    ({"sessione": "s", "messaggio": ""}, 422),
])
def test_chat_richieste_rifiutate(client: TestClient, corpo: dict, codice: int) -> None:
    assert client.post("/chat", json=corpo).status_code == codice


class OpenAILento(BaseHTTPRequestHandler):
    """Un finto server OpenAI in locale: risponde "ok" dopo mezzo secondo e tiene aperta la connessione."""

    protocol_version = "HTTP/1.1"

    def do_POST(self) -> None:
        self.rfile.read(int(self.headers["Content-Length"]))
        time.sleep(0.5)
        corpo = json.dumps({
            "id": "resp_1", "object": "response", "created_at": 0, "model": chat.MODELLO, "status": "completed",
            "parallel_tool_calls": True, "tool_choice": "auto", "tools": [],
            "output": [{"id": "msg_1", "type": "message", "role": "assistant", "status": "completed",
                        "content": [{"type": "output_text", "text": "ok", "annotations": []}]}],
            "usage": {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2,
                      "input_tokens_details": {"cached_tokens": 0}, "output_tokens_details": {"reasoning_tokens": 0}},
        }).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *_) -> None:
        pass


@pytest.fixture
def openai_lento(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), OpenAILento)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("OPENAI_BASE_URL", f"http://127.0.0.1:{server.server_port}/v1")
    monkeypatch.setenv("OPENAI_AGENTS_DISABLE_TRACING", "1")
    yield
    server.shutdown()


def test_chat_contemporanee(client: TestClient, openai_lento: None) -> None:
    """Con l'SDK vero: le richieste girano in thread (ed event loop) diversi e non devono dividersi le connessioni."""
    risposte = {}

    def invia(sessione: str) -> None:
        risposte[sessione] = client.post("/chat", json={"sessione": sessione, "messaggio": "ciao"}).json()["risposta"]

    def insieme(*sessioni: str) -> None:
        fili = [threading.Thread(target=invia, args=(s,), daemon=True) for s in sessioni]
        for filo in fili:
            filo.start()
        scadenza = time.monotonic() + 15
        for filo in fili:
            filo.join(max(0, scadenza - time.monotonic()))

    insieme("prima")  # lascia una connessione aperta, che le due successive potrebbero riusare
    insieme("a", "b")
    assert risposte == {"prima": "ok", "a": "ok", "b": "ok"}


# --- Caricamento di una gara ---

@pytest.fixture
def finti(monkeypatch: pytest.MonkeyPatch) -> dict:
    """Indicizzazione ed estrazione finte; registrano le chiamate."""
    registro: dict = {"indicizzate": [], "tolte": []}

    def indicizza(cartella: Path) -> int:
        registro["indicizzate"].append(cartella)
        return 7

    def estrai(cartella: Path, client) -> tuple:
        (cartella / "scheda.json").write_text(json.dumps(SCHEDA), encoding="utf-8")
        return SimpleNamespace(model_dump=lambda mode: SCHEDA), 0.01

    monkeypatch.setattr(indicizza_documenti, "indicizza_gara", indicizza)
    monkeypatch.setattr(indicizza_documenti, "togli_gara", registro["tolte"].append)
    monkeypatch.setattr(estrai_scheda, "estrai_gara", estrai)
    return registro


def carica(client: TestClient, nome: str, *file: tuple[str, bytes]):
    return client.post("/gare", data={"nome": nome},
                       files=[("file", (nome_file, contenuto, "application/octet-stream")) for nome_file, contenuto in file])


def test_carica_gara(client: TestClient, gare: Path, finti: dict) -> None:
    risposta = carica(client, "Pulizie Comune di Àlbano", ("Disciplinare Gara.PDF", b"%PDF-1"), ("capitolato.docx", b"PK"))
    assert risposta.status_code == 201
    dati = risposta.json()
    assert dati["gara"] == "pulizie-comune-di-albano"
    assert dati["file"] == ["disciplinare-gara.pdf", "capitolato.docx"] and dati["chunk"] == 7
    cartella = gare / "pulizie-comune-di-albano"
    assert sorted(p.name for p in cartella.iterdir()) == ["capitolato.docx", "disciplinare-gara.pdf", "scheda.json"]
    assert finti["indicizzate"] == [cartella]
    assert client.get("/gare/pulizie-comune-di-albano/scheda").status_code == 200


@pytest.mark.parametrize("nome, file, codice", [
    ("gara-nuova", ("virus.exe", b"MZ"), 400),               # estensione non ammessa
    ("gara-nuova", ("note.txt", b"testo"), 400),
    ("../evil", ("bando.pdf", b"%PDF"), 400),                 # nome con percorso
    ("a/b", ("bando.pdf", b"%PDF"), 400),
    ("gara-nuova", ("..\\..\\bando.pdf", b"%PDF"), 400),      # file con percorso
    ("!!!", ("bando.pdf", b"%PDF"), 400),                     # nome vuoto dopo la pulizia
    ("con-scheda", ("bando.pdf", b"%PDF"), 409),              # gara già esistente
])
def test_caricamenti_rifiutati(client: TestClient, gare: Path, finti: dict, nome: str, file: tuple, codice: int) -> None:
    prima = sorted(p.name for p in gare.iterdir())
    risposta = carica(client, nome, file)
    assert risposta.status_code == codice, risposta.text
    assert sorted(p.name for p in gare.iterdir()) == prima  # nessuna cartella creata
    assert not (gare.parent / "evil").exists()
    assert finti["indicizzate"] == []


def test_file_troppo_grande(client: TestClient, gare: Path, finti: dict, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(api, "MAX_BYTE_PER_FILE", 10)
    monkeypatch.setattr(api, "BLOCCO", 4)
    risposta = carica(client, "gara-grande", ("bando.pdf", b"x" * 11))
    assert risposta.status_code == 413
    assert not (gare / "gara-grande").exists() and finti["indicizzate"] == []


def test_indicizzazione_fallita_non_lascia_la_gara(client: TestClient, gare: Path, finti: dict,
                                                    monkeypatch: pytest.MonkeyPatch) -> None:
    def fallisce(cartella: Path) -> int:
        raise ValueError("Nessun testo estratto (PDF scansionati?)")
    monkeypatch.setattr(indicizza_documenti, "indicizza_gara", fallisce)
    risposta = carica(client, "gara-scansionata", ("bando.pdf", b"%PDF"))
    assert risposta.status_code == 422 and "Nessun testo" in risposta.json()["detail"]
    assert not (gare / "gara-scansionata").exists() and finti["tolte"] == ["gara-scansionata"]


@pytest.mark.parametrize("nome, slug", [("Pulizie Villoresi 2024", "pulizie-villoresi-2024"),
                                        ("  città_metro  ", "citta-metro")])
def test_slug_gara(nome: str, slug: str) -> None:
    assert api.slug_gara(nome) == slug


@pytest.mark.parametrize("nome", ["../x", "x/y", "x\\y", "", "---", "a" * 61])
def test_slug_gara_rifiutati(nome: str) -> None:
    with pytest.raises(ValueError):
        api.slug_gara(nome)
