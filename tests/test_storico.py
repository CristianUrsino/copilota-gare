"""Test di scripts/storico.py su un piccolo db temporaneo (nessuna chiamata all'LLM)."""
import sqlite3
from pathlib import Path

import pytest

from costruisci_db import COLONNE_GARE, scrivi_db
from storico import connetti, gare_simili, query_db


def gara(n: int, **campi) -> dict:
    """Riga della tabella gare con tutte le colonne a None, salvo quelle indicate."""
    return {colonna: None for colonna in COLONNE_GARE} | {"cig": f"CIG{n:07d}"} | campi


@pytest.fixture
def db(tmp_path: Path) -> Path:
    """60 gare di pulizia in Lombardia (ribasso 10%) + 3 di servizi in Emilia-Romagna senza CPV utile."""
    percorso = tmp_path / "gare.db"
    righe = [gara(n, cpv_divisione="90", regione="Lombardia", tipo_appalto="Servizi", ribasso=10.0)
             for n in range(60)]
    righe += [
        gara(100, cpv_divisione="79", regione="Emilia-Romagna", tipo_appalto="Servizi", ribasso=20.0),
        gara(101, cpv_divisione="90", regione="Emilia-Romagna", tipo_appalto="Servizi", ribasso=0.0),
        gara(102, cpv_divisione="45", regione="Emilia-Romagna", tipo_appalto="Servizi", ribasso=None),
        gara(103, cpv_divisione="45", regione="Emilia-Romagna", tipo_appalto="Lavori", ribasso=5.0),
    ]
    scrivi_db(righe, percorso)
    return percorso


def test_select_accettata(db: Path) -> None:
    risultato = query_db("SELECT COUNT(*) AS n FROM gare WHERE regione = 'Lombardia';", db)
    assert risultato == "n\n60"


@pytest.mark.parametrize("sql", [
    "INSERT INTO gare (cig) VALUES ('X')",
    "DROP TABLE gare",
    "PRAGMA table_info(gare)",
    "ATTACH DATABASE 'altro.db' AS altro",
    "SELECT 1; DROP TABLE gare",
    "SELECT 1; SELECT 2",
])
def test_query_non_select_rifiutate(db: Path, sql: str) -> None:
    assert query_db(sql, db).startswith("Errore:")
    assert query_db("SELECT COUNT(*) FROM gare", db) == "COUNT(*)\n64"  # la tabella è intatta


def test_connessione_non_puo_scrivere(db: Path) -> None:
    connessione = connetti(db)
    try:
        with pytest.raises(sqlite3.OperationalError, match="readonly"):
            connessione.execute("DELETE FROM gare")
    finally:
        connessione.close()


def test_limite_righe(db: Path) -> None:
    righe = query_db("SELECT cig FROM gare", db, limite=50).split("\n")
    assert righe[0] == "cig"
    assert len(righe) == 1 + 50 + 1  # intestazione, 50 righe, avviso
    assert "troncato" in righe[-1]


def test_gare_simili_per_cpv_e_regione(db: Path) -> None:
    simili = gare_simili("90", "Lombardia", "servizi", db)
    assert not simili.ripiego
    assert (simili.gare, simili.con_ribasso, simili.ribasso_medio, simili.ribasso_zero) == (60, 60, 10.0, 0)


def test_gare_simili_ripiego_senza_cpv(db: Path) -> None:
    simili = gare_simili(None, "Emilia-Romagna", "servizi", db)  # minuscolo come nella scheda
    assert simili.ripiego
    assert "ripiego" in simili.criterio
    assert (simili.gare, simili.con_ribasso, simili.ribasso_medio, simili.ribasso_zero) == (3, 2, 10.0, 1)
