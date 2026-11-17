"""Test del chunk precedente nei risultati di chat.cerca, con OpenAI e Chroma finti (nessuna chiamata di rete)."""
from types import SimpleNamespace

import pytest

import chat
import valuta

DISCIPLINARE = {"gara": "caserta", "fonte": "disciplinare.pdf", "tipo": "gara"}
CAPITOLATO = {"gara": "caserta", "fonte": "capitolato.pdf", "tipo": "gara"}


def art(numero: str) -> dict:
    return {"tipo": "normativa", "fonte": "Codice dei contratti", "articolo": numero}


# Tutti i chunk della collection finta: id -> metadati.
COLLECTION = {
    "caserta-disciplinare-049": DISCIPLINARE,
    "caserta-disciplinare-050": DISCIPLINARE,
    "caserta-disciplinare-051": DISCIPLINARE,
    "caserta-disciplinare-001": DISCIPLINARE,
    "caserta-capitolato-034": CAPITOLATO,
    "codice-art-100-01": art("100"),
    "codice-art-100-02": art("100"),
}


def chunk(id_: str) -> dict:
    return {"id": id_, "testo": f"testo {id_}", "score": 0.5, **COLLECTION[id_]}


def precedente(id_: str, metadati: dict | None = None) -> dict:
    return {"id": id_, "testo": f"testo {id_}", "score": None, "precedente": True,
            **(COLLECTION[id_] if metadati is None else metadati)}


@pytest.mark.parametrize("id_chunk, atteso", [
    ("caserta-disciplinare-051", "caserta-disciplinare-050"),
    ("pulizie-villoresi-disciplinare-010", "pulizie-villoresi-disciplinare-009"),
    ("codice-art-100-02", "codice-art-100-01"),
    ("codice-art-225-bis-03", "codice-art-225-bis-02"),
    ("caserta-disciplinare-001", None),
    ("codice-art-100-01", None),  # primo chunk dell'articolo: niente precedente da un altro articolo
    ("senza-numero", None),
])
def test_id_precedente(id_chunk: str, atteso: str | None) -> None:
    assert chat.id_precedente(id_chunk) == atteso


def test_precedente_aggiunto_subito_prima() -> None:
    risultati = chat.con_precedenti([chunk("caserta-disciplinare-051"), chunk("codice-art-100-02")],
                                    {"caserta-disciplinare-050": precedente("caserta-disciplinare-050"),
                                     "codice-art-100-01": precedente("codice-art-100-01")})
    assert [c["id"] for c in risultati] == ["caserta-disciplinare-050", "caserta-disciplinare-051",
                                           "codice-art-100-01", "codice-art-100-02"]


def test_niente_duplicati_se_il_precedente_e_gia_tra_i_risultati() -> None:
    # 050 è sia un risultato sia il precedente di 051; 049 è il precedente di 050.
    risultati = chat.con_precedenti(
        [chunk("caserta-disciplinare-051"), chunk("caserta-disciplinare-050")],
        {"caserta-disciplinare-050": precedente("caserta-disciplinare-050"),
         "caserta-disciplinare-049": precedente("caserta-disciplinare-049")})
    ids = [c["id"] for c in risultati]
    assert ids == ["caserta-disciplinare-049", "caserta-disciplinare-050", "caserta-disciplinare-051"]  # ordine del documento
    assert len(ids) == len(set(ids))


def test_niente_precedente_da_un_altro_documento() -> None:
    # Metadati incoerenti con l'id (altro file, altro articolo): il precedente non si aggiunge.
    risultati = chat.con_precedenti(
        [chunk("caserta-disciplinare-051"), chunk("codice-art-100-02")],
        {"caserta-disciplinare-050": precedente("caserta-disciplinare-050", CAPITOLATO),
         "codice-art-100-01": precedente("codice-art-100-01", art("99"))})
    assert [c["id"] for c in risultati] == ["caserta-disciplinare-051", "codice-art-100-02"]


@pytest.mark.parametrize("a, b, atteso", [
    (DISCIPLINARE, DISCIPLINARE, True),
    (DISCIPLINARE, CAPITOLATO, False),
    (DISCIPLINARE, {**DISCIPLINARE, "gara": "villoresi"}, False),
    (art("100"), art("100"), True),
    (art("100"), art("101"), False),
    (art("100"), DISCIPLINARE, False),
])
def test_stesso_documento(a: dict, b: dict, atteso: bool) -> None:
    assert chat.stesso_documento(a, b) is atteso


class CollectionFinta:
    def count(self) -> int:
        return len(COLLECTION)

    def query(self, query_embeddings, n_results, where):
        ids = ["caserta-disciplinare-051", "caserta-capitolato-034"][:n_results]
        return {"ids": [ids], "documents": [[f"testo {i}" for i in ids]], "distances": [[0.2] * len(ids)],
                "metadatas": [[COLLECTION[i] for i in ids]]}

    def get(self, ids, include):
        trovati = [i for i in ids if i in COLLECTION]  # come Chroma: gli id inesistenti si saltano
        return {"ids": trovati, "documents": [f"testo {i}" for i in trovati],
                "metadatas": [COLLECTION[i] for i in trovati]}


@pytest.fixture
def collection_finta(monkeypatch) -> None:
    monkeypatch.setattr(chat, "OpenAI", lambda *a, **k: SimpleNamespace(embeddings=SimpleNamespace(
        create=lambda **_: SimpleNamespace(data=[SimpleNamespace(embedding=[0.0])],
                                           usage=SimpleNamespace(total_tokens=4)))))
    monkeypatch.setattr(chat.vectorstore, "apri_collection", lambda nome: CollectionFinta())
    monkeypatch.setattr(chat, "gare_disponibili", lambda: {"caserta": ""})


def test_cerca_restituisce_i_precedenti(collection_finta) -> None:
    risultati, token = chat.cerca("certificazioni", "caserta", k=2)
    # 033 del capitolato non esiste nella collection: niente precedente per quel risultato.
    assert [c["id"] for c in risultati] == ["caserta-disciplinare-050", "caserta-disciplinare-051",
                                           "caserta-capitolato-034"]
    assert risultati[0]["precedente"] and risultati[0]["fonte"] == "disciplinare.pdf" and token == 4


def test_il_retrieval_conta_anche_i_precedenti(collection_finta) -> None:
    # Il caso di caserta-certificazioni: la fonte attesa (050) arriva all'agente come precedente di 051.
    contesto = SimpleNamespace(context=chat.Contesto("caserta"))
    testo = chat.ricerca_documenti(contesto, "certificazioni", None)
    assert "testo caserta-disciplinare-050" in testo
    atteso = {"passi": [{"documento": {"gara": "caserta", "fonte": "disciplinare.pdf"},
                         "testo": "testo caserta-disciplinare-050"}]}
    assert valuta.controlla_retrieval(atteso, contesto.context.passi, [], [], "caserta") is True
