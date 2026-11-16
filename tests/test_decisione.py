"""Test di scripts/decisione.py: verdetto, storico, controlli (nessuna chiamata a OpenAI)."""
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest

from costruisci_db import COLONNE_GARE, scrivi_db
from decisione import (
    CON_RISERVA, MODELLO_REQUISITI, NON_PARTECIPARE, PARTECIPARE, Controllo, Profilo, Requisito,
    ValutazioneRequisito, ValutazioniRequisiti, valuta_requisiti,
    avviso_scadenza, con_chunk_precedente, controllo_importo, controllo_regione, decidi, gruppo_procedura,
    id_precedente, in_markdown, leggi_profilo, statistiche_storico, unisci_valutazioni, verdetto,
)

PROFILO = Profilo(regioni=["Emilia-Romagna", "Lombardia"], fatturato_medio=2_330_000,
                  contratto_massimo=1_200_000, testo="")
OGGI = date(2026, 11, 16)


def requisito(esito: str, obbligatorio: bool = True, nome: str = "ISO 9001") -> Requisito:
    return Requisito(nome, obbligatorio, esito, "dal profilo", "motivo", "disciplinare.pdf", "gara-disciplinare-001")


# --- Verdetto ---

def test_un_obbligatorio_mancante_porta_a_non_partecipare() -> None:
    esito, regole = verdetto([requisito("posseduto"), requisito("mancante", nome="SA 8000"),
                              requisito("da verificare")], [])
    assert esito == NON_PARTECIPARE
    assert regole == ["requisito obbligatorio mancante: SA 8000"]


def test_un_mancante_non_obbligatorio_non_esclude() -> None:
    esito, regole = verdetto([requisito("mancante", obbligatorio=False, nome="elemento premiante")], [])
    assert esito == PARTECIPARE


def test_un_da_verificare_porta_alla_riserva() -> None:
    esito, regole = verdetto([requisito("posseduto"), requisito("da verificare", nome="polizza RC")], [])
    assert esito == CON_RISERVA
    assert regole == ["requisito obbligatorio da verificare: polizza RC"]


def test_un_da_verificare_non_obbligatorio_non_conta() -> None:
    esito, regole = verdetto([requisito("posseduto"),
                              requisito("da verificare", obbligatorio=False, nome="requisiti in forma aggregata")], [])
    assert esito == PARTECIPARE
    assert regole == ["nessun requisito obbligatorio mancante o da verificare, nessun rischio alto"]


def test_un_rischio_alto_porta_alla_riserva() -> None:
    esito, regole = verdetto([requisito("posseduto")], [Controllo("importo", "rischio alto", "troppo grande")])
    assert esito == CON_RISERVA
    assert regole == ["rischio alto (importo): troppo grande"]


def test_tutto_posseduto_e_rischi_medi_porta_a_partecipare() -> None:
    esito, _ = verdetto([requisito("posseduto"), requisito("posseduto", nome="servizi analoghi")],
                        [Controllo("regione", "rischio medio", "fuori regione")])
    assert esito == PARTECIPARE


# --- Requisiti: controlli in codice sull'output del modello ---

PASSI = [[{"id": "g-001", "fonte": "disciplinare.pdf", "testo": "ISO 9001"}],
         [{"id": "g-002", "fonte": "disciplinare.pdf", "testo": "polizza"}]]


TESTO_PROFILO = "## Certificazioni\n- Possedute: ISO 9001:2015 (qualità)\n\n- Dipendenti: 85\n"  # righe 1, 2, 4


def valutazione(indice: int, esito: str = "posseduto", fonte: str | None = "g-001",
                righe: list[int] | None = None) -> ValutazioneRequisito:
    return ValutazioneRequisito(indice=indice, cosa_chiede="ISO 9001", righe_profilo=[2] if righe is None else righe,
                                confronto="c", obbligatorio=True, esito=esito, fonte_chunk=fonte)


def test_il_testo_del_requisito_viene_dalla_scheda() -> None:
    risultato = unisci_valutazioni(["ISO 9001", "Polizza RC"], PASSI,
                                   [valutazione(1, "da verificare", "g-002", []), valutazione(0)], TESTO_PROFILO)
    assert [(r.requisito, r.esito, r.evidenza_profilo, r.fonte_file, r.fonte_chunk, r.nota) for r in risultato] == [
        ("ISO 9001", "posseduto", "- Possedute: ISO 9001:2015 (qualità)", "disciplinare.pdf", "g-001", None),
        ("Polizza RC", "da verificare", "il profilo non ne parla", "disciplinare.pdf", "g-002", None),
    ]


@pytest.mark.parametrize("indici", [[0], [0, 1, 2], [0, 0]])
def test_requisiti_mancanti_o_inventati_sono_un_errore(indici: list[int]) -> None:
    with pytest.raises(ValueError, match="requisiti"):
        unisci_valutazioni(["ISO 9001", "Polizza RC"], PASSI, [valutazione(i) for i in indici], TESTO_PROFILO)


def test_la_fonte_puo_essere_un_passo_di_un_altro_requisito() -> None:
    risultato = unisci_valutazioni(["ISO 9001", "Polizza RC"], PASSI, [valutazione(0, fonte="g-002"),
                                                                     valutazione(1, fonte="g-001")], TESTO_PROFILO)
    assert [(r.esito, r.fonte_chunk) for r in risultato] == [("posseduto", "g-002"), ("posseduto", "g-001")]


def test_senza_fonte_tra_i_passi_l_esito_diventa_da_verificare() -> None:
    (risultato,) = unisci_valutazioni(["ISO 9001"], PASSI[:1], [valutazione(0, "mancante", "g-999")], TESTO_PROFILO)
    assert risultato.esito == "da verificare" and risultato.fonte_chunk is None
    assert "senza un passo" in risultato.nota


@pytest.mark.parametrize("righe", [[], [3], [99]])  # nessuna riga, riga vuota, riga inesistente
def test_senza_righe_del_profilo_l_esito_diventa_da_verificare(righe: list[int]) -> None:
    (risultato,) = unisci_valutazioni(["ISO 9001"], PASSI[:1], [valutazione(0, righe=righe)], TESTO_PROFILO)
    assert risultato.esito == "da verificare" and "senza righe del profilo" in risultato.nota
    assert risultato.evidenza_profilo == "il profilo non ne parla"
    assert risultato.fonte_chunk == "g-001"  # la fonte nei documenti resta


def test_evidenza_trascritta_dalle_righe_valide() -> None:
    (risultato,) = unisci_valutazioni(["ISO 9001"], PASSI[:1], [valutazione(0, "mancante", righe=[4, 99, 2, 4])],
                                      TESTO_PROFILO)
    assert risultato.esito == "mancante" and risultato.nota is None
    assert risultato.evidenza_profilo == "- Dipendenti: 85 | - Possedute: ISO 9001:2015 (qualità)"


@pytest.mark.parametrize("id_chunk, precedente", [
    ("gara-disciplinare-051", "gara-disciplinare-050"),
    ("pulizie-villoresi-disciplinare-010", "pulizie-villoresi-disciplinare-009"),
    ("gara-disciplinare-001", None),
    ("senza-numero", None),
])
def test_id_precedente(id_chunk: str, precedente: str | None) -> None:
    assert id_precedente(id_chunk) == precedente


def test_con_chunk_precedente() -> None:
    passi = [{"id": "g-d-051", "testo": "SA 8000"}, {"id": "g-d-001", "testo": "inizio"}]
    risultato = con_chunk_precedente(passi, {"g-d-050": "b) possesso delle seguenti certificazioni:"})
    assert risultato == [{"id": "g-d-051", "testo": "b) possesso delle seguenti certificazioni:\nSA 8000"},
                         {"id": "g-d-001", "testo": "inizio"}]


def test_il_costo_usa_il_prezzo_del_modello_scelto() -> None:
    class ClientFinto:
        class responses:  # noqa: N801  (stessa forma di client.responses.parse)
            @staticmethod
            def parse(**argomenti):
                assert argomenti["model"] == "gpt-4.1" and argomenti["temperature"] == 0
                return SimpleNamespace(output_parsed=ValutazioniRequisiti(requisiti=[valutazione(0)]),
                                       usage=SimpleNamespace(input_tokens=1_000_000, output_tokens=100_000))

    profilo = Profilo(regioni=[], fatturato_medio=1, contratto_massimo=1, testo=TESTO_PROFILO)
    requisiti, costo, token = valuta_requisiti(ClientFinto(), MODELLO_REQUISITI, ["ISO 9001"], profilo,
                                               lambda requisito: (PASSI[0], 7))
    assert MODELLO_REQUISITI == "gpt-4.1"
    assert costo == pytest.approx(2.00 + 0.80)  # 1M token in input a $2/M, 100k in output a $8/M
    assert token == 7 and requisiti[0].esito == "posseduto"


# --- Storico ---

def gara(n: int, **campi) -> dict:
    return {colonna: None for colonna in COLONNE_GARE} | {"cig": f"CIG{n:07d}"} | campi


@pytest.fixture
def db(tmp_path: Path) -> Path:
    """Pulizie in Lombardia (3 aperte, 2 affidamenti diretti, 1 senza procedura) e servizi in Emilia-Romagna."""
    righe = [
        gara(1, cpv_divisione="90", regione="Lombardia", tipo_procedura="Procedura aperta", ribasso=10.0, importo_base=100.0),
        gara(2, cpv_divisione="90", regione="Lombardia", tipo_procedura="Procedura ristretta", ribasso=20.0, importo_base=200.0),
        gara(3, cpv_divisione="90", regione="Lombardia", tipo_procedura="Procedura negoziata senza previa pubblicazione",
             ribasso=None, importo_base=600.0),
        gara(4, cpv_divisione="90", regione="Lombardia", tipo_procedura="Affidamento diretto", ribasso=1.0, importo_base=10.0),
        gara(5, cpv_divisione="90", regione="Lombardia", tipo_procedura="*Affidamento diretto ex art.5 della legge n.381/91",
             ribasso=5.0, importo_base=30.0),
        gara(6, cpv_divisione="90", regione="Lombardia", tipo_procedura=None, ribasso=0.0, importo_base=50.0),
        gara(7, cpv_divisione="45", regione="Lombardia", tipo_procedura="Procedura aperta", ribasso=30.0),
    ]
    righe += [gara(100 + n, cpv_divisione="79", tipo_appalto="Servizi", regione="Emilia-Romagna", ribasso=float(n))
              for n in range(12)]
    percorso = tmp_path / "gare.db"
    scrivi_db(righe, percorso)
    return percorso


@pytest.mark.parametrize("tipo, gruppo", [
    ("Procedura aperta", "competitive"),
    ("Procedura negoziata senza previa indizione di gara", "competitive"),
    ("Affidamento riservato", "competitive"),
    ("Affidamento diretto", "affidamenti diretti"),
    ("Affidamento diretto in adesione ad accordo quadro/convenzione", "affidamenti diretti"),
    (None, "procedura non indicata"),
])
def test_gruppo_procedura(tipo: str | None, gruppo: str) -> None:
    assert gruppo_procedura(tipo) == gruppo


def test_storico_separato_per_procedura(db: Path) -> None:
    dati = statistiche_storico({"cpv_divisione": "90", "regione": "Lombardia", "tipo_appalto": "servizi"}, db)
    assert (dati.criterio, dati.ripiego, dati.gare) == ("divisione CPV 90 + Lombardia", False, 6)
    competitive, diretti, non_indicata = dati.gruppi
    assert (competitive.gare, competitive.con_ribasso, competitive.ribasso_medio, competitive.ribasso_mediano,
            competitive.importo_medio) == (3, 2, 15.0, 15.0, 300.0)
    assert (diretti.gare, diretti.con_ribasso, diretti.ribasso_medio, diretti.importo_medio) == (2, 2, 3.0, 20.0)
    assert (non_indicata.gare, non_indicata.ribasso_medio, non_indicata.ribasso_mediano) == (1, 0.0, 0.0)
    assert dati.avviso == "medie indicative: gli esiti coprono solo una parte delle gare"


def test_mediana_diversa_dalla_media(db: Path) -> None:
    dati = statistiche_storico({"cpv_divisione": None, "regione": "Emilia-Romagna", "tipo_appalto": "servizi"}, db)
    (non_indicata,) = [g for g in dati.gruppi if g.gare]
    assert non_indicata.ribasso_medio == 5.5 and non_indicata.ribasso_mediano == 5.5  # 0..11
    assert dati.ripiego and dati.criterio.startswith("tipo appalto servizi + Emilia-Romagna")


def test_avviso_con_poche_gare(db: Path) -> None:
    lombardia = statistiche_storico({"cpv_divisione": "90", "regione": "Lombardia"}, db)
    assert all(g.poche_gare for g in lombardia.gruppi)
    emilia = statistiche_storico({"cpv_divisione": None, "regione": "Emilia-Romagna", "tipo_appalto": "servizi"}, db)
    assert [g.poche_gare for g in emilia.gruppi] == [True, True, False]  # 12 gare con ribasso senza procedura


def test_mediana_con_valori_sbilanciati(tmp_path: Path) -> None:
    righe = [gara(n, cpv_divisione="90", regione="Veneto", tipo_procedura="Procedura aperta", ribasso=r)
             for n, r in enumerate([0.0, 0.0, 1.0, 50.0])]
    scrivi_db(righe, tmp_path / "gare.db")
    (competitive, *_) = statistiche_storico({"cpv_divisione": "90", "regione": "Veneto"}, tmp_path / "gare.db").gruppi
    assert competitive.ribasso_medio == 12.75 and competitive.ribasso_mediano == 0.5


# --- Controlli ---

@pytest.mark.parametrize("importo, livello", [
    (248_426.82, "nessun rischio"), (1_200_000, "nessun rischio"), (1_500_000, "rischio medio"),
    (2_940_605.78, "rischio alto"), (None, "non valutabile"),
])
def test_controllo_importo(importo: float | None, livello: str) -> None:
    assert controllo_importo(importo, PROFILO).livello == livello


@pytest.mark.parametrize("regione, livello", [
    ("Lombardia", "nessun rischio"), ("Campania", "rischio medio"), (None, "non valutabile"),
])
def test_controllo_regione(regione: str | None, livello: str) -> None:
    assert controllo_regione(regione, PROFILO).livello == livello


def test_avviso_scadenza() -> None:
    assert avviso_scadenza("2023-10-02", OGGI) == "scadenza per le offerte passata (02/10/2023)"
    assert avviso_scadenza("2027-01-31", OGGI) is None
    assert avviso_scadenza(None, OGGI) is None


def test_la_scadenza_passata_non_cambia_il_verdetto(db: Path) -> None:
    scheda = {"cpv_divisione": "90", "regione": "Lombardia", "importo_base": 100_000.0}
    passata = decidi("g", scheda | {"scadenza_offerte": "2023-10-02"}, [requisito("posseduto")], PROFILO, OGGI,
                     "m", 0.0, db)
    futura = decidi("g", scheda | {"scadenza_offerte": "2027-01-31"}, [requisito("posseduto")], PROFILO, OGGI,
                    "m", 0.0, db)
    assert passata.verdetto == futura.verdetto == PARTECIPARE
    assert passata.motivazione == futura.motivazione
    assert passata.avvisi == ["scadenza per le offerte passata (02/10/2023)"] and futura.avvisi == []


def test_scheda_senza_regione_non_blocca(db: Path) -> None:
    risultato = decidi("g", {"importo_base": 100_000.0}, [requisito("posseduto")], PROFILO, OGGI, "m", 0.0, db)
    assert risultato.storico is None and "Regione mancante" in risultato.errore_storico
    assert "Storico delle gare simili" in in_markdown(risultato.come_dict())


def test_leggi_profilo_vero() -> None:
    profilo = leggi_profilo(Path(__file__).resolve().parent.parent / "dati" / "profilo_azienda.md")
    assert profilo.regioni == ["Emilia-Romagna", "Lombardia"]
    assert (profilo.fatturato_medio, profilo.contratto_massimo) == (2_330_000, 1_200_000)


def test_profilo_incompleto(tmp_path: Path) -> None:
    (tmp_path / "p.md").write_text("- Regioni operative: Lazio\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Media triennio"):
        leggi_profilo(tmp_path / "p.md")
