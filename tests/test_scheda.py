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


def test_data_fuori_intervallo_diventa_vuota_con_avviso() -> None:
    s = scheda(scadenza_offerte="3001-01-30")  # anno sbagliato estratto dal modello (milestone 16)
    assert s.scadenza_offerte is None
    assert s.avvisi == ["scadenza_offerte: data 3001-01-30 fuori dall'intervallo plausibile (2000-2100), lasciata vuota"]
    assert s.model_dump(mode="json")["avvisi"] == s.avvisi  # l'avviso finisce in scheda.json


@pytest.mark.parametrize("data", ["2024-06-20", "2000-01-01", "2100-12-31"])
def test_data_plausibile_resta(data: str) -> None:
    s = scheda(scadenza_offerte=data)
    assert s.scadenza_offerte.isoformat() == data and s.avvisi == []


def test_avvisi_non_sono_un_campo_da_compilare_per_il_modello() -> None:
    assert "avvisi" not in SchedaGara.model_json_schema()["properties"]
