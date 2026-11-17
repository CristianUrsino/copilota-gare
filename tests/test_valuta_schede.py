"""Test del conteggio di scripts/valuta_schede.py (nessuna chiamata a OpenAI)."""
import pytest

from valuta_schede import conta

ATTESI = {"verdetto": "partecipare con riserva", "voci": [
    {"esiti": ["posseduto"], "obbligatorio": True, "tipi": ["requisito di partecipazione"],
     "fonti_ok": ["g-d-001"], "fonti_no": ["g-d-009"]},
    {"esiti": [], "obbligatorio": False, "tipi": ["regola di gara", "obbligo di esecuzione"],
     "fonti_ok": ["g-d-002"], "fonti_no": []},
]}


def voce(esito: str, obbligatorio: bool, fonte: str | None, tipo: str | None = None) -> dict:
    return {"requisito": "r", "esito": esito, "obbligatorio": obbligatorio, "fonte_chunk": fonte, "tipo": tipo}


def test_conta_esiti_flag_e_fonti() -> None:
    decisione = {"gara": "g", "verdetto": "partecipare", "costo_usd": 0.01, "tempo_s": 2.0,
                 "requisiti": [voce("da verificare", True, "g-d-009"), voce("mancante", True, "g-d-777")]}
    c = conta(decisione, ATTESI)
    assert not c.verdetto_ok
    assert c.esiti == [0, 1]  # la seconda voce non ha esiti da contare
    assert c.flag == [1, 2]
    assert c.flag_per_tipo == {"requisito di partecipazione": [1, 1], "regola di gara": [0, 1]}
    assert c.tipo is None  # scheda della milestone 12: niente tipo
    assert (c.fonti_no, c.fonti_assenti, c.da_controllare) == (1, 0, ["1: g-d-777"])


def test_tipo_accettato_e_fonte_assente() -> None:
    decisione = {"gara": "g", "verdetto": "partecipare con riserva", "costo_usd": 0.0, "requisiti": [
        voce("posseduto", True, None, "requisito di partecipazione"),
        voce("da verificare", False, "g-d-002", "obbligo di esecuzione")]}
    c = conta(decisione, ATTESI)
    assert c.verdetto_ok and c.tipo == [2, 2] and c.fonti_assenti == 1


def test_numero_di_voci_diverso_e_un_errore() -> None:
    with pytest.raises(ValueError):
        conta({"gara": "g", "verdetto": "x", "costo_usd": 0, "requisiti": []}, ATTESI)
