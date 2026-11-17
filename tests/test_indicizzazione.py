"""Test della divisione del Codice per articolo e dei chunk delle gare (nessuna chiamata a OpenAI)."""
from pathlib import Path

from indicizza_documenti import (
    DIMENSIONE_CHUNK, articoli, chunk_gara, documenti_da_indicizzare, pezzi_articolo, sezioni_codice,
)

# Codice finto: indice con puntini (da saltare), corpo con Parte/Titolo/Capo e articoli, allegati in fondo.
CODICE_FINTO = """INDICE
Articolo 1 - Principio del risultato ........ 3
Articolo 2 - Principio della fiducia ........ 4
PARTE I - DEI PRINCIPI
TITOLO I - I principi generali
Capo I - Le norme di base
Articolo 1 - Principio del risultato
1. Le stazioni appaltanti perseguono il risultato.
Art. 2-bis. - Definizioni aggiuntive
1. Ai fini del codice si intende per gara la procedura.
Capo II - I requisiti di ordine generale
Articolo 3 - Cause di esclusione
1. È escluso l'operatore condannato.
ALLEGATO I.1 - Definizioni
Articolo 1 - Definizioni dell'allegato
1. Testo dell'allegato."""


def test_sezioni_codice_salta_indice_ed_esclude_allegati() -> None:
    corpo, allegati = sezioni_codice(CODICE_FINTO)
    assert corpo.startswith("PARTE I - DEI PRINCIPI")  # le intestazioni prima dell'art. 1 restano nel corpo
    assert "...." not in corpo
    assert "ALLEGATO" not in corpo
    assert allegati.startswith("ALLEGATO I.1")


def test_articoli_numeri_testi_e_intestazioni() -> None:
    corpo, _ = sezioni_codice(CODICE_FINTO)
    risultato = articoli(corpo)
    assert [numero for numero, _, _ in risultato] == ["1", "2-bis", "3"]
    intestazioni = {numero: intestazione for numero, intestazione, _ in risultato}
    assert intestazioni["1"] == ("Parte I - DEI PRINCIPI · Titolo I - I principi generali · "
                                 "Capo I - Le norme di base · Art. 1 - Principio del risultato")
    assert intestazioni["2-bis"].endswith("Capo I - Le norme di base · Art. 2-bis - Definizioni aggiuntive")
    # Il nuovo Capo sostituisce il precedente, Parte e Titolo restano.
    assert intestazioni["3"] == ("Parte I - DEI PRINCIPI · Titolo I - I principi generali · "
                                 "Capo II - I requisiti di ordine generale · Art. 3 - Cause di esclusione")
    testi = {numero: testo for numero, _, testo in risultato}
    assert testi["1"] == "1. Le stazioni appaltanti perseguono il risultato."
    assert "Capo II" not in testi["2-bis"]  # le righe di intestazione non finiscono nel testo


def test_pezzi_articolo_ripetono_l_intestazione() -> None:
    intestazione = "Capo II - I requisiti di ordine generale · Art. 3 - Cause di esclusione"
    testo = " ".join(f"Frase numero {n} del comma sulle cause di esclusione." for n in range(150))
    pezzi = pezzi_articolo(intestazione, testo)
    assert len(pezzi) > 1
    assert all(pezzo.startswith(intestazione + " · ") for pezzo in pezzi)
    assert all(len(pezzo) <= DIMENSIONE_CHUNK for pezzo in pezzi)


def test_pezzi_articolo_senza_testo() -> None:
    assert pezzi_articolo("Art. 5 - Abrogato", "") == ["Art. 5 - Abrogato"]


def test_gli_allegati_non_si_indicizzano(tmp_path: Path) -> None:
    (tmp_path / "gara-a" / "allegati").mkdir(parents=True)
    (tmp_path / "gara-a" / "disciplinare.pdf").touch()
    (tmp_path / "gara-a" / "allegati" / "bando.pdf").touch()
    (tmp_path / "gara-a" / "capitolato.docx").touch()
    (tmp_path / "gara-a" / "note.txt").touch()
    assert [p.relative_to(tmp_path).as_posix() for p in documenti_da_indicizzare(tmp_path)] == [
        "gara-a/capitolato.docx", "gara-a/disciplinare.pdf"]


def test_chunk_gara_id_e_metadata() -> None:
    testo = "\n\n".join(f"Paragrafo {n}. " + "Il concorrente presenta l'offerta. " * 20 for n in range(10))
    ids, testi, metadati = chunk_gara(testo, "pulizie-prova", "disciplinare.pdf")
    assert len(ids) == len(testi) == len(metadati) > 1
    assert ids[:2] == ["pulizie-prova-disciplinare-001", "pulizie-prova-disciplinare-002"]
    assert len(set(ids)) == len(ids)
    assert all(m == {"fonte": "disciplinare.pdf", "gara": "pulizie-prova", "tipo": "gara"} for m in metadati)
    assert all(t and t == t.strip() and len(t) <= DIMENSIONE_CHUNK for t in testi)
