"""Test delle parti deterministiche di SchedaGara (nessuna chiamata all'LLM)."""
import pytest
from pydantic import ValidationError

from estrai_scheda import SchedaGara


def scheda(**campi) -> SchedaGara:
    """SchedaGara con tutti i campi opzionali a None, salvo quelli indicati."""
    base = {
        "cig": None, "oggetto": None, "stazione_appaltante": None, "tipo_appalto": None,
        "cpv": None, "regione": None, "importo_base": None, "criterio_aggiudicazione": None,
        "scadenza_offerte": None, "durata": None, "requisiti": [], "documenti_richiesti": [],
    }
    return SchedaGara(**(base | campi))


@pytest.mark.parametrize("cpv, divisione", [("90919200-4", "90"), ("45000000", "45"), ("33 141000-0", "33")])
def test_cpv_divisione_sono_le_prime_due_cifre(cpv: str, divisione: str) -> None:
    assert scheda(cpv=cpv).cpv_divisione == divisione


@pytest.mark.parametrize("cpv", ["9091920-4", "90919200-45", "ABCD1234-5", "90919200/4", ""])
def test_cpv_malformato_rifiutato(cpv: str) -> None:
    with pytest.raises(ValidationError, match="cpv"):
        scheda(cpv=cpv)


@pytest.mark.parametrize("regione", ["Lombardi", "lombardia", "Trentino", "Milano"])
def test_regione_fuori_elenco_rifiutata(regione: str) -> None:
    with pytest.raises(ValidationError, match="regione"):
        scheda(regione=regione)


def test_campi_opzionali_a_none() -> None:
    vuota = scheda()
    assert vuota.cig is None
    assert vuota.cpv is None
    assert vuota.regione is None
    assert vuota.cpv_divisione is None
    assert vuota.requisiti == []
