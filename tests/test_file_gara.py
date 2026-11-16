"""Test dei tool sui file della cartella gara (scripts/file_gara.py), su cartelle finte, senza OpenAI."""
import os
from pathlib import Path

import pytest

from file_gara import (
    LIMITE_MINIMO, RIGA_RISULTATO, cerca_nei_file, dentro_la_cartella, elenca_file, leggi_file,
)


@pytest.fixture
def cartella(tmp_path: Path) -> Path:
    """Una cartella gara finta con un documento e un allegato, più un segreto fuori dalla cartella."""
    gara = tmp_path / "gara-prova"
    (gara / "allegati").mkdir(parents=True)
    (gara / "disciplinare.txt").write_text("Disciplinare di gara\nIl termine è il 20/06/2024.\nFine.", encoding="utf-8")
    righe = [f"Riga {n} del bando." for n in range(1, 41)]
    righe[19] = "Termine per il ricevimento delle offerte:\u00a010/06/2024 12:00"  # spazio non separabile, come nei PDF
    (gara / "allegati" / "bando.md").write_text("\n".join(righe), encoding="utf-8")
    (tmp_path / "segreto.txt").write_text("password", encoding="utf-8")
    return gara


@pytest.mark.parametrize("percorso", ["../segreto.txt", "allegati/../../segreto.txt", "..\\segreto.txt"])
def test_percorsi_con_punti_rifiutati(cartella: Path, percorso: str) -> None:
    with pytest.raises(ValueError, match="fuori dalla cartella"):
        dentro_la_cartella(cartella, percorso)


@pytest.mark.parametrize("percorso", ["/etc/hostname", "C:/Windows/win.ini", "C:\\Windows\\win.ini", "\\\\server\\share\\x"])
def test_percorsi_assoluti_rifiutati(cartella: Path, percorso: str) -> None:
    with pytest.raises(ValueError, match="relativi"):
        dentro_la_cartella(cartella, percorso)


def test_leggi_file_rifiuta_fuori_cartella(cartella: Path) -> None:
    with pytest.raises(ValueError):
        leggi_file(cartella, "../segreto.txt")


def test_un_link_che_porta_fuori_non_si_legge(cartella: Path) -> None:
    try:
        os.symlink(cartella.parent / "segreto.txt", cartella / "link.txt")
    except OSError:
        pytest.skip("i link simbolici qui non si possono creare (Windows senza permessi)")
    assert "link.txt" not in elenca_file(cartella)
    with pytest.raises(ValueError, match="fuori dalla cartella"):
        leggi_file(cartella, "link.txt")
    assert cerca_nei_file(cartella, "password").startswith("Nessuna riga")


def test_elenca_file_anche_allegati(cartella: Path) -> None:
    righe = elenca_file(cartella).splitlines()
    assert [r.split(" (")[0] for r in righe] == ["allegati/bando.md", "disciplinare.txt"]
    assert all(r.endswith("KB)") for r in righe)


def test_leggi_file_a_pagine(cartella: Path) -> None:
    testo_intero = "".join(f"Paragrafo {n:04d}.\n" for n in range(500))  # 8.000 caratteri
    (cartella / "lungo.txt").write_text(testo_intero, encoding="utf-8")
    prima = leggi_file(cartella, "lungo.txt", offset=0, limite=3000)
    intestazione, pagina_e_seguito = prima.split("\n", 1)
    assert intestazione == f"[lungo.txt: caratteri 0-3000 di {len(testo_intero)}]"
    assert pagina_e_seguito == testo_intero[:3000] + "\n[continua: leggi_file con offset=3000]"
    ultima = leggi_file(cartella, "lungo.txt", offset=len(testo_intero) - 10)
    assert ultima.endswith(testo_intero[-10:] + "\n[fine del file]")


def test_leggi_file_limite_minimo(cartella: Path) -> None:
    (cartella / "lungo.txt").write_text("y" * 10_000, encoding="utf-8")
    intestazione, corpo, _ = leggi_file(cartella, "lungo.txt", limite=300).split("\n")
    assert intestazione == f"[lungo.txt: caratteri 0-{LIMITE_MINIMO} di 10000]"
    assert corpo == "y" * LIMITE_MINIMO


def test_leggi_file_mai_oltre_il_limite_massimo(cartella: Path) -> None:
    (cartella / "lungo.txt").write_text("x" * 20_000, encoding="utf-8")
    intestazione, corpo, seguito = leggi_file(cartella, "lungo.txt", limite=1_000_000).split("\n")
    assert corpo == "x" * 8_000
    assert seguito == "[continua: leggi_file con offset=8000]"


def test_leggi_file_offset_oltre_la_fine(cartella: Path) -> None:
    with pytest.raises(ValueError, match="oltre la fine"):
        leggi_file(cartella, "disciplinare.txt", offset=10_000)


def test_cerca_nei_file_trova_con_righe_vicine(cartella: Path) -> None:
    risultato = cerca_nei_file(cartella, "termine per il RICEVIMENTO delle offerte: 10/06")
    offset = sum(len(f"Riga {n} del bando.\n") for n in range(1, 20))  # le 19 righe prima
    assert risultato == (f"allegati/bando.md  riga 20  offset {offset}: Riga 19 del bando. / Termine per il "
                         "ricevimento delle offerte: 10/06/2024 12:00 / Riga 21 del bando.")


def test_l_offset_di_cerca_nei_file_porta_all_occorrenza(cartella: Path) -> None:
    # Un file lungo: l'occorrenza è molto oltre la prima pagina di leggi_file.
    righe = [f"Articolo {n}: testo generico del capitolato." for n in range(1, 400)]
    righe[350] = "Il canone mensile massimo è di euro 12.345,67."
    (cartella / "allegati" / "capitolato.txt").write_text("\n".join(righe), encoding="utf-8")
    (risultato,) = cerca_nei_file(cartella, "canone mensile").splitlines()
    trovata = RIGA_RISULTATO.match(risultato)
    assert trovata["file"] == "allegati/capitolato.txt" and trovata["riga"] == "351"
    pagina = leggi_file(cartella, trovata["file"], offset=int(trovata["offset"]))
    assert pagina.split("\n")[1] == "Il canone mensile massimo è di euro 12.345,67."


def test_cerca_nei_file_per_parole_in_qualunque_ordine(cartella: Path) -> None:
    testo = "Sezione 5.1.3 Durata stimata\nData di inizio: 01/09/2024\nDurata: 48 Mese\n"
    (cartella / "allegati" / "avviso.txt").write_text(testo, encoding="utf-8")
    (risultato,) = cerca_nei_file(cartella, "data INIZIO").splitlines()  # "Data di inizio" non è la frase cercata
    trovata = RIGA_RISULTATO.match(risultato)
    assert trovata["file"] == "allegati/avviso.txt" and trovata["riga"] == "2"
    assert int(trovata["offset"]) == testo.index("Data di inizio")
    assert leggi_file(cartella, trovata["file"], offset=int(trovata["offset"])).split("\n")[1] == "Data di inizio: 01/09/2024"
    assert cerca_nei_file(cartella, "inizio data") == risultato  # l'ordine delle parole non conta


def test_cerca_nei_file_ripiega_sulle_righe_con_piu_parole(cartella: Path) -> None:
    testo = "Oggetto del servizio di pulizia\nData di inizio: 01/09/2024\nDurata: 48 Mese\n"
    (cartella / "allegati" / "avviso.txt").write_text(testo, encoding="utf-8")
    nota, *righe = cerca_nei_file(cartella, "data inizio servizio").splitlines()  # "servizio" non è sulla riga
    assert nota == "Nessuna riga con tutte le parole «data inizio servizio»; righe con 2 parole su 3:"
    assert len(righe) == 1
    trovata = RIGA_RISULTATO.match(righe[0])
    assert trovata["file"] == "allegati/avviso.txt" and trovata["riga"] == "2"
    assert "Data di inizio: 01/09/2024" in righe[0]


def test_il_ripiego_ordina_per_numero_di_parole(cartella: Path) -> None:
    testo = "inizio servizio\naltro\ndata inizio servizio pulizia\n"
    (cartella / "allegati" / "avviso.txt").write_text(testo, encoding="utf-8")
    righe = cerca_nei_file(cartella, "data inizio servizio lotto").splitlines()
    assert righe[0] == "Nessuna riga con tutte le parole «data inizio servizio lotto»; righe con 3 parole su 4:"
    assert RIGA_RISULTATO.match(righe[1])["riga"] == "3"
    assert righe[2] == "Righe con 2 parole su 4:"
    assert RIGA_RISULTATO.match(righe[3])["riga"] == "1"
    assert len(righe) == 4


def test_nessun_ripiego_con_una_parola_sola_in_comune(cartella: Path) -> None:
    (cartella / "allegati" / "avviso.txt").write_text("Data di inizio: 01/09/2024\n", encoding="utf-8")
    assert cerca_nei_file(cartella, "data servizio lotto").startswith("Nessuna riga contiene tutte le parole")


def test_cerca_nei_file_limita_i_risultati(cartella: Path) -> None:
    righe = cerca_nei_file(cartella, "riga", max_risultati=5).splitlines()
    assert len(righe) == 6
    assert righe[-1] == "(mostrate 5 occorrenze su 39: restringi la ricerca)"


def test_cerca_nei_file_dice_quando_non_trova(cartella: Path) -> None:
    assert cerca_nei_file(cartella, "parola assente").startswith("Nessuna riga")
