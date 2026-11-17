"""Test del conteggio di scripts/valuta_schede.py (nessuna chiamata a OpenAI)."""
import pytest

from valuta_schede import conta

DOC = {"gara": "g", "fonte": "disciplinare.pdf"}
ATTESI = {"verdetto": "partecipare con riserva", "voci": [
    {"esiti": ["posseduto"], "obbligatorio": True, "tipi": ["requisito di partecipazione"],
     "passi": [{"documento": DOC, "testo": "ISO 9001"}]},
    {"esiti": [], "obbligatorio": False, "tipi": ["regola di gara", "obbligo di esecuzione"],
     "passi": [{"documento": DOC, "testo": "garanzia provvisoria"}]},
]}
PASSI = {
    "g-d-001": {"id": "g-d-001", "testo": "c) certificazione UNI EN\nISO 9001:2015", **DOC},
    "g-d-009": {"id": "g-d-009", "testo": "requisiti per i raggruppamenti temporanei", **DOC},
    "g-c-001": {"id": "g-c-001", "testo": "ISO 9001 per i materiali", "gara": "g", "fonte": "capitolato.pdf"},
}


def voce(esito: str, obbligatorio: bool, fonte: str | None, tipo: str | None = None) -> dict:
    return {"requisito": "r", "esito": esito, "obbligatorio": obbligatorio, "fonte_chunk": fonte, "tipo": tipo}


def test_conta_esiti_flag_e_fonti() -> None:
    decisione = {"gara": "g", "verdetto": "partecipare", "costo_usd": 0.01, "tempo_s": 2.0, "passi_citati": PASSI,
                 "requisiti": [voce("da verificare", True, "g-d-009"), voce("mancante", True, None)]}
    c = conta(decisione, ATTESI)
    assert not c.verdetto_ok
    assert c.esiti == [0, 1]  # la seconda voce non ha esiti da contare
    assert c.flag == [1, 2]
    assert c.flag_per_tipo == {"requisito di partecipazione": [1, 1], "regola di gara": [0, 1]}
    assert c.tipo is None  # scheda della milestone 12: niente tipo
    assert (c.fonti_no, c.fonti_assenti) == (1, 1)  # 009 non contiene "ISO 9001"


@pytest.mark.parametrize("fonte, pertinente", [
    ("g-d-001", True),    # contiene il testo, anche se va a capo
    ("g-d-009", False),   # stesso documento, testo assente
    ("g-c-001", False),   # testo presente ma in un altro documento
])
def test_fonte_pertinente_sul_contenuto(fonte: str, pertinente: bool) -> None:
    decisione = {"gara": "g", "verdetto": "partecipare con riserva", "costo_usd": 0.0, "passi_citati": PASSI,
                 "requisiti": [voce("posseduto", True, fonte), voce("da verificare", False, None)]}
    assert conta(decisione, ATTESI).fonti_no == (0 if pertinente else 1)


def test_tipo_accettato_e_fonte_assente() -> None:
    decisione = {"gara": "g", "verdetto": "partecipare con riserva", "costo_usd": 0.0, "passi_citati": PASSI,
                 "requisiti": [voce("posseduto", True, None, "requisito di partecipazione"),
                               voce("da verificare", False, None, "obbligo di esecuzione")]}
    c = conta(decisione, ATTESI)
    assert c.verdetto_ok and c.tipo == [2, 2] and c.fonti_assenti == 2


def test_testo_del_passo_citato_mancante_e_un_errore() -> None:
    decisione = {"gara": "g", "verdetto": "x", "costo_usd": 0, "passi_citati": {},
                 "requisiti": [voce("posseduto", True, "g-d-001"), voce("da verificare", False, None)]}
    with pytest.raises(ValueError, match="passi_citati"):
        conta(decisione, ATTESI)


def test_numero_di_voci_diverso_e_un_errore() -> None:
    with pytest.raises(ValueError):
        conta({"gara": "g", "verdetto": "x", "costo_usd": 0, "requisiti": []}, ATTESI)
