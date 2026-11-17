"""Confronto delle schede "partecipare o no" con il controllo a mano (milestone 13).

Lancia scripts/scheda_decisione.py su ogni gara di dati/controllo_schede.json, più volte, salva
ogni decisione.json con il tempo impiegato e conta, sulla media dei lanci: verdetti, esiti, flag
obbligatorio (anche per tipo atteso), tipo (se la scheda lo dà), fonti non pertinenti, costo e tempo.

Uso (dalla radice della repo, con quanto serve a scripts/scheda_decisione.py):
    python scripts/valuta_schede.py --lanci 3 --cartella risultati/baseline
    python scripts/valuta_schede.py --cartella risultati/baseline --solo-conteggi   # senza rilanciare

La fonte citata da una voce è pertinente se il passo viene dal documento atteso e contiene uno dei
testi attesi (controllo sul contenuto, non sul numero del chunk). Il testo dei passi citati si salva
con ogni lancio (passi_citati); per i lanci salvati senza, --solo-conteggi lo legge dall'indice
attuale, quindi vale solo se l'indice non è cambiato da allora.
"""
import argparse
import json
import statistics
import subprocess
import sys
import time
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADICE))
sys.path.insert(0, str(RADICE / "scripts"))

from valuta import passo_atteso  # noqa: E402  (stesso controllo sul contenuto della griglia)
FILE_ATTESI = RADICE / "dati" / "controllo_schede.json"
CARTELLA_GARE = RADICE / "dati" / "gare"


@dataclass
class Conteggio:
    """Conteggi di un lancio su una gara."""

    verdetto_ok: bool
    esiti: list[int] = field(default_factory=lambda: [0, 0])  # [giusti, contati]
    flag: list[int] = field(default_factory=lambda: [0, 0])
    flag_per_tipo: dict[str, list[int]] = field(default_factory=dict)  # tipo atteso -> [giusti, totali]
    tipo: list[int] | None = None  # None se la scheda non dà il tipo
    fonti_no: int = 0
    fonti_assenti: int = 0
    errori: list[str] = field(default_factory=list)
    costo: float = 0.0
    tempo: float = 0.0


def conta(decisione: dict, attesi: dict) -> Conteggio:
    """Confronta una decisione.json con gli attesi di quella gara."""
    requisiti, voci = decisione["requisiti"], attesi["voci"]
    if len(requisiti) != len(voci):
        raise ValueError(f"{decisione['gara']}: {len(requisiti)} voci nella scheda, {len(voci)} negli attesi")
    c = Conteggio(verdetto_ok=decisione["verdetto"] == attesi["verdetto"],
                  costo=decisione["costo_usd"], tempo=decisione.get("tempo_s", 0.0))
    if not c.verdetto_ok:
        c.errori.append(f"verdetto: {decisione['verdetto']} (atteso {attesi['verdetto']})")
    for i, (r, v) in enumerate(zip(requisiti, voci)):
        if v["esiti"]:
            c.esiti[1] += 1
            if r["esito"] in v["esiti"]:
                c.esiti[0] += 1
            else:
                c.errori.append(f"{i} esito: {r['esito']} (attesi {v['esiti']}) — {r['requisito']}")
        giusto = r["obbligatorio"] == v["obbligatorio"]
        c.flag[0] += giusto
        c.flag[1] += 1
        per_tipo = c.flag_per_tipo.setdefault(v["tipi"][0], [0, 0])
        per_tipo[0] += giusto
        per_tipo[1] += 1
        if not giusto:
            c.errori.append(f"{i} obbligatorio: {r['obbligatorio']} — {r['requisito']}")
        if r.get("tipo") is not None:
            c.tipo = c.tipo or [0, 0]
            c.tipo[1] += 1
            if r["tipo"] in v["tipi"]:
                c.tipo[0] += 1
            else:
                c.errori.append(f"{i} tipo: {r['tipo']} (atteso {v['tipi'][0]}) — {r['requisito']}")
        fonte = r["fonte_chunk"]
        if fonte is None:
            c.fonti_assenti += 1
            continue
        passo = decisione.get("passi_citati", {}).get(fonte)
        if passo is None:
            raise ValueError(f"{decisione['gara']}: manca il testo del passo citato {fonte} (passi_citati)")
        if not any(passo_atteso(atteso, passo) for atteso in v["passi"]):
            c.fonti_no += 1
            c.errori.append(f"{i} fonte non pertinente: {fonte}")
    return c


def passi_citati(decisione: dict) -> dict[str, dict]:
    """Testo e metadati dei passi citati come fonte, letti dall'indice (id -> passo)."""
    import aikit.vectorstore as vectorstore
    import chat

    ids = sorted({r["fonte_chunk"] for r in decisione["requisiti"] if r["fonte_chunk"]})
    if not ids:
        return {}
    dati = vectorstore.apri_collection(chat.COLLECTION).get(ids=ids, include=["documents", "metadatas"])
    return {i: {"id": i, "testo": testo, **(metadati or {})}
            for i, testo, metadati in zip(dati["ids"], dati["documents"], dati["metadatas"])}


def lancia(gara: str) -> dict:
    """Una scheda decisione (scripts/scheda_decisione.py) con il tempo impiegato."""
    inizio = time.perf_counter()
    esito = subprocess.run([sys.executable, str(RADICE / "scripts" / "scheda_decisione.py"), "--gara", gara],
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, encoding="utf-8",
                           errors="replace", cwd=RADICE)  # la scheda si legge da decisione.json
    tempo = time.perf_counter() - inizio
    if esito.returncode != 0:
        raise RuntimeError(f"scheda_decisione.py --gara {gara} non riuscita:\n{esito.stderr[-2000:]}")
    decisione = json.loads((CARTELLA_GARE / gara / "decisione.json").read_text(encoding="utf-8"))
    decisione["tempo_s"] = round(tempo, 1)
    decisione["passi_citati"] = passi_citati(decisione)  # col testo di adesso: l'indice può cambiare dopo
    return decisione


def _media(valori: list[float]) -> float:
    return statistics.mean(valori) if valori else 0.0


def _rapporto(coppie: list[list[int]]) -> str:
    return f"{_media([g for g, _ in coppie]):.1f}/{coppie[0][1]}" if coppie else "—"


def riepilogo(conteggi: dict[str, list[Conteggio]]) -> str:
    """Tabella Markdown con le medie sui lanci, per gara e in totale."""
    righe = ["| Gara | Verdetti giusti | Esiti | Flag | Tipo | Fonti non pertinenti | Assenti | Costo | Tempo |",
             "|---|---|---|---|---|---|---|---|---|"]
    totali: dict[str, list] = defaultdict(list)
    for gara, lanci in conteggi.items():
        n = len(lanci)
        tipo = _rapporto([c.tipo for c in lanci]) if all(c.tipo for c in lanci) else "—"
        righe.append(f"| {gara} | {sum(c.verdetto_ok for c in lanci)}/{n} | {_rapporto([c.esiti for c in lanci])} | "
                     f"{_rapporto([c.flag for c in lanci])} | {tipo} | {_media([c.fonti_no for c in lanci]):.1f} | "
                     f"{_media([c.fonti_assenti for c in lanci]):.1f} | ${_media([c.costo for c in lanci]):.4f} | "
                     f"{_media([c.tempo for c in lanci]):.1f} s |")
        for indice, c in enumerate(lanci):
            totali[indice].append(c)
    per_lancio = list(totali.values())

    def somma(estrai) -> float:
        return _media([sum(estrai(c) for c in lancio) for lancio in per_lancio])

    n_gare = len(conteggi)
    tipo_tot = "—"
    if all(c.tipo for lancio in per_lancio for c in lancio):
        tipo_tot = f"{somma(lambda c: c.tipo[0]):.1f}/{sum(c.tipo[1] for c in per_lancio[0])}"
    righe.append(
        f"| **Totale (media dei {len(per_lancio)} lanci)** | {somma(lambda c: c.verdetto_ok):.1f}/{n_gare} | "
        f"{somma(lambda c: c.esiti[0]):.1f}/{sum(c.esiti[1] for c in per_lancio[0])} | "
        f"{somma(lambda c: c.flag[0]):.1f}/{sum(c.flag[1] for c in per_lancio[0])} | {tipo_tot} | "
        f"{somma(lambda c: c.fonti_no):.1f} | {somma(lambda c: c.fonti_assenti):.1f} | "
        f"${somma(lambda c: c.costo) / n_gare:.4f} per gara | {somma(lambda c: c.tempo) / n_gare:.1f} s per gara |")
    per_tipo: dict[str, list[float]] = defaultdict(lambda: [0.0, 0])
    for c in per_lancio[0]:
        for tipo, (_, tot) in c.flag_per_tipo.items():
            per_tipo[tipo][1] += tot
    for tipo in per_tipo:
        per_tipo[tipo][0] = somma(lambda c: c.flag_per_tipo.get(tipo, [0, 0])[0])
    righe += ["", "Flag obbligatorio giusti per tipo atteso: "
              + "; ".join(f"{t} {g:.1f}/{tot}" for t, (g, tot) in per_tipo.items())]
    return "\n".join(righe)


def main() -> None:
    parser = argparse.ArgumentParser(description="Confronta le schede decisione con il controllo a mano.")
    parser.add_argument("--cartella", required=True, type=Path, help="dove salvare (o leggere) le decisioni dei lanci")
    parser.add_argument("--lanci", type=int, default=3)
    parser.add_argument("--solo-conteggi", action="store_true", help="non lancia: conta le decisioni già salvate")
    argomenti = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # la console di Windows non è UTF-8

    attesi = json.loads(FILE_ATTESI.read_text(encoding="utf-8"))["gare"]
    argomenti.cartella.mkdir(parents=True, exist_ok=True)
    if not argomenti.solo_conteggi:
        for lancio in range(1, argomenti.lanci + 1):
            for gara in attesi:
                decisione = lancia(gara)
                file = argomenti.cartella / f"{gara}-{lancio}.json"
                file.write_text(json.dumps(decisione, ensure_ascii=False, indent=2), encoding="utf-8")
                print(f"lancio {lancio} {gara}: {decisione['verdetto']}, ${decisione['costo_usd']:.4f}, "
                      f"{decisione['tempo_s']} s", flush=True)
    conteggi: dict[str, list[Conteggio]] = {}
    for gara, attesi_gara in attesi.items():
        file_lanci = sorted(argomenti.cartella.glob(f"{gara}-*.json"))
        if not file_lanci:
            sys.exit(f"Nessuna decisione salvata per {gara} in {argomenti.cartella}.")
        decisioni = [json.loads(f.read_text(encoding="utf-8")) for f in file_lanci]
        for decisione in decisioni:
            if "passi_citati" not in decisione:  # lanci salvati prima del controllo sul contenuto
                decisione["passi_citati"] = passi_citati(decisione)
        conteggi[gara] = [conta(decisione, attesi_gara) for decisione in decisioni]
    print(riepilogo(conteggi))
    for gara, lanci in conteggi.items():
        for n, c in enumerate(lanci, start=1):
            for riga in c.errori:
                print(f"- {gara} #{n} {riga}")


if __name__ == "__main__":
    main()
