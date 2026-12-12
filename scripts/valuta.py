"""Esegue la griglia di valutazione (dati/griglia.json) sull'agente della chat e scrive i risultati.

Uso (dalla radice della repo, con OPENAI_API_KEY nel .env, indice Chroma e dati/gare.db del campione):
    python scripts/valuta.py                    # una esecuzione per domanda
    python scripts/valuta.py --ripetizioni 3    # ogni domanda 3 volte (la baseline)
    python scripts/valuta.py --ripetizioni 3 --domande dati/verifica.json --report docs/verifica-risultati.md

Ogni domanda gira con lo stesso agente di scripts/chat.py, a temperatura 0 e in una sessione nuova.
Tre esiti separati, con controlli automatici (nessun LLM come giudice):
    tool       l'agente ha chiamato i tool attesi (nessuno per le domande fuori tema; una lista
               nella griglia indica alternative: basta uno dei tool)
    retrieval  i tool hanno restituito la fonte attesa (chunk, dati dello storico o file letto)
    risposta   la risposta contiene i fatti attesi e nessuno dei fatti vietati
Con più ripetizioni il report riporta per ogni controllo quante volte passa (es. 2/3) e i totali
come media. Il report va in docs/griglia-risultati.md.
"""
import argparse
import json
import os
import re
import sqlite3
import sys
from contextlib import closing
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADICE / "scripts"))

import chat  # noqa: E402
import storico  # noqa: E402
from agents import RunContextWrapper, RunHooks, Runner, SQLiteSession, Tool  # noqa: E402
from agents.exceptions import AgentsException  # noqa: E402
from openai import APIError  # noqa: E402

FILE_GRIGLIA = RADICE / "dati" / "griglia.json"
FILE_RISULTATI = RADICE / "docs" / "griglia-risultati.md"
TEMPERATURA = 0.0
NON_TROVATO = "@non_trovato"  # nei fatti attesi: una qualsiasi delle frasi "non_trovato" della griglia
SIMBOLI = {True: "✅", False: "❌", None: "–"}
CONTROLLI = ["esito_tool", "esito_retrieval", "esito_risposta"]


@dataclass
class Risultato:
    domanda: dict
    chiamate: list[str] = field(default_factory=list)  # "nome(argomenti)" per ogni tool chiamato
    tool_chiamati: list[str] = field(default_factory=list)
    fonti: list[str] = field(default_factory=list)  # id dei chunk restituiti
    output_storico: list[str] = field(default_factory=list)
    file_consultati: list[str] = field(default_factory=list)  # file letti o trovati dai tool sui file
    risposta: str = ""
    costo: float = 0.0
    token: int = 0
    esito_tool: bool | None = None
    esito_retrieval: bool | None = None
    esito_risposta: bool | None = None
    fatti_mancanti: list[str] = field(default_factory=list)
    fatti_vietati_presenti: list[str] = field(default_factory=list)
    errore: str | None = None  # tipo e messaggio dell'errore, se l'esecuzione non è arrivata a una risposta


class RegistroTool(RunHooks):
    """Registra ogni chiamata ai tool mentre avviene: la traccia resta anche se il run va in errore."""

    def __init__(self) -> None:
        self.chiamate: list[tuple[str, str]] = []  # (nome, argomenti JSON), nell'ordine

    async def on_tool_start(self, context: RunContextWrapper, agent, tool: Tool) -> None:
        self.chiamate.append((tool.name, getattr(context, "tool_arguments", "") or ""))


def normalizza(testo: str) -> str:
    return testo.lower().replace("’", "'").replace(" ", " ")


# Le formule di "non trovato" per famiglia (oltre alle frasi "non_trovato" della griglia):
# "non è (stato) trovato/indicato/riportato/presente...", anche con un avverbio in mezzo ("non è
# esplicitamente indicato", "non viene chiaramente riportato"), "non risulta/compare/contiene...",
# "non ho trovato", "nessun dato/riferimento...". Si confrontano sul testo normalizzato.
FORMULE_NON_TROVATO = re.compile(
    r"\bnon (?:è|e'|sono|viene|vengono) (?:\w+mente )?(?:stat[oaie] )?(?:\w+mente )?"
    r"(?:trovat|indicat|riportat|present|specificat|menzionat|citat|previst|disponibil|richiest|reperibil|possibil)"
    r"|\bnon (?:risult|compar|contien|conteng|riport|indic|menzion|cit|prevede|preved|specific|richied)\w*"
    r"|\bnon (?:ho|abbiamo) (?:trovato|individuato|reperito)|\bnon trovo\b|\bnon dispongo\b"
    r"|\bnon c'è\b|\bnon ci sono\b"
    r"|\bnessun[ao]? (?:dato|informazion|riferiment|indicazion|requisit|menzion|traccia)"
)


def dice_non_trovato(testo: str, non_trovato: list[str]) -> bool:
    """True se la risposta (già normalizzata) dice che l'informazione non c'è: una formula delle
    famiglie in FORMULE_NON_TROVATO o una delle frasi della griglia."""
    return bool(FORMULE_NON_TROVATO.search(testo)) or any(normalizza(f) in testo for f in non_trovato)


def alternative(fatto: str | list[str], non_trovato: list[str]) -> list[str]:
    if fatto == NON_TROVATO:
        return non_trovato
    return [fatto] if isinstance(fatto, str) else fatto


def controlla_tool(attesi: list[str | list[str]], chiamati: list[str]) -> bool:
    """Ogni tool atteso chiamato (per una lista di alternative, almeno uno di essi);
    se non ne è atteso nessuno, nessun tool chiamato."""
    if not attesi:
        return not chiamati
    return all(any(t in chiamati for t in ([atteso] if isinstance(atteso, str) else atteso)) for atteso in attesi)


def passo_atteso(atteso: dict, passo: dict) -> bool:
    """Il passo viene dal documento atteso (metadati uguali: gara e file, o articolo del Codice) e
    contiene il testo atteso: il controllo non dipende dalla numerazione dei chunk."""
    stesso_documento = all(passo.get(chiave) == valore for chiave, valore in atteso["documento"].items())
    return stesso_documento and _compatto(atteso["testo"]) in _compatto(passo["testo"])


def _compatto(testo: str) -> str:
    """Testo normalizzato con gli spazi e gli a capo ridotti a uno: nei PDF le frasi vanno a capo."""
    return " ".join(normalizza(testo).split())


def documento_letto(atteso: dict, file_consultati: list[str], gara: str | None) -> bool:
    """Il documento atteso, della gara in corso, letto o cercato con i tool sui file (solo i file nella
    radice della cartella: gli allegati non sono indicizzati)."""
    documento = atteso["documento"]
    if gara is None or documento.get("gara") != gara:
        return False
    return any(Path(file).parent == Path(".") and Path(file).name == documento.get("fonte") for file in file_consultati)


def controlla_retrieval(fonte_attesa: dict, passi: list[dict], output_storico: list[str],
                        file_consultati: list[str], gara: str | None = None) -> bool | None:
    """Almeno un passo arrivato all'agente dal documento atteso che contiene il testo atteso, tutti i
    dati attesi nell'output dello storico, o almeno uno dei file attesi letto/trovato dai tool sui file;
    None se la domanda non ha una fonte attesa (fuori tema, risposta assente).

    Se la fonte attesa è un documento della gara, vale anche aver letto o cercato quel documento con
    leggi_file / cerca_nei_file (lo stesso testo, letto per altra via).
    """
    if fonte_attesa.get("file"):
        return any(file in file_consultati for file in fonte_attesa["file"])
    if fonte_attesa.get("passi"):
        if any(passo_atteso(atteso, passo) for atteso in fonte_attesa["passi"] for passo in passi):
            return True
        return any(documento_letto(atteso, file_consultati, gara) for atteso in fonte_attesa["passi"])
    if fonte_attesa.get("storico"):
        testo = normalizza("\n".join(output_storico))
        return all(normalizza(dato) in testo for dato in fonte_attesa["storico"])
    return None


def controlla_risposta(risposta: str, domanda: dict, non_trovato: list[str]) -> tuple[bool | None, list[str], list[str]]:
    """(esito, fatti mancanti, fatti vietati presenti); esito None se non ci sono fatti da controllare."""
    if not domanda["fatti_attesi"] and not domanda["fatti_vietati"]:
        return None, [], []
    testo = normalizza(risposta)
    def presente(fatto: str | list[str]) -> bool:
        if fatto == NON_TROVATO:
            return dice_non_trovato(testo, non_trovato)
        return any(normalizza(a) in testo for a in alternative(fatto, non_trovato))

    mancanti = [
        "non trovato" if fatto == NON_TROVATO else " / ".join(alternative(fatto, non_trovato))
        for fatto in domanda["fatti_attesi"] if not presente(fatto)
    ]
    vietati = [fatto for fatto in domanda["fatti_vietati"] if normalizza(fatto) in testo]
    return not mancanti and not vietati, mancanti, vietati


def esegui(domanda: dict, non_trovato: list[str]) -> Risultato:
    """Una domanda della griglia: agente nuovo, sessione nuova, poi i tre controlli."""
    risultato = Risultato(domanda)
    agente, scheda = chat.crea_agente(domanda["gara"], temperatura=TEMPERATURA)
    contesto = chat.Contesto(domanda["gara"], scheda)
    registro = RegistroTool()
    try:
        esecuzione = Runner.run_sync(agente, domanda["domanda"], context=contesto, hooks=registro,
                                     session=SQLiteSession(f"griglia-{domanda['id']}"))  # in memoria
    except (APIError, AgentsException) as errore:
        esecuzione = None
        risultato.errore = f"{type(errore).__name__}: {errore}"
        dettagli = getattr(errore, "run_data", None)  # l'SDK lo allega alle sue eccezioni, non a quelle di OpenAI
        if dettagli is not None:
            risultato.costo, risultato.token = chat.costo_turno(dettagli.context_wrapper.usage, contesto.token_embedding)
    risultato.chiamate = [f"{nome}({argomenti})" for nome, argomenti in registro.chiamate]
    risultato.tool_chiamati = [nome for nome, _ in registro.chiamate]
    risultato.fonti = list(dict.fromkeys(contesto.fonti))  # senza doppioni, in ordine
    risultato.output_storico = contesto.output_storico
    risultato.file_consultati = list(dict.fromkeys(contesto.file_consultati))
    if esecuzione is None:
        risultato.risposta = f"ERRORE durante l'esecuzione: {risultato.errore}"
        risultato.esito_tool = risultato.esito_retrieval = risultato.esito_risposta = False
        return risultato
    risultato.risposta = str(esecuzione.final_output)
    risultato.costo, risultato.token = chat.costo_turno(esecuzione.context_wrapper.usage, contesto.token_embedding)
    risultato.esito_tool = controlla_tool(domanda["tool_attesi"], risultato.tool_chiamati)
    risultato.esito_retrieval = controlla_retrieval(domanda["fonte_attesa"], contesto.passi, risultato.output_storico,
                                                   risultato.file_consultati, domanda.get("gara"))
    risultato.esito_risposta, risultato.fatti_mancanti, risultato.fatti_vietati_presenti = controlla_risposta(
        risultato.risposta, domanda, non_trovato)
    return risultato


def cella(testo: str) -> str:
    """Testo sicuro dentro una cella di tabella Markdown."""
    return " ".join(testo.split()).replace("|", "\\|")


def strada(risultato: Risultato) -> str:
    if not risultato.chiamate and not risultato.errore:
        return "nessun tool"
    parti = [f"`{cella(c)}`" for c in risultato.chiamate]
    if risultato.fonti:
        parti.append("fonti: " + ", ".join(risultato.fonti))
    if risultato.file_consultati:
        parti.append("file: " + ", ".join(risultato.file_consultati))
    if risultato.errore:
        parti.append(f"**errore**: {cella(risultato.errore)}")
    return "<br>".join(parti)


def strade(ripetizioni: list[Risultato]) -> str:
    """La strada presa, una sola volta se uguale in tutte le ripetizioni."""
    diverse = list(dict.fromkeys(strada(r) for r in ripetizioni))
    if len(diverse) == 1:
        return diverse[0] + (f"<br>(uguale nelle {len(ripetizioni)} ripetizioni)" if len(ripetizioni) > 1 else "")
    return "<br>".join(f"**#{n}** {strada(r)}" for n, r in enumerate(ripetizioni, start=1))


def conteggio(ripetizioni: list[Risultato], controllo: str) -> str:
    """Quante ripetizioni passano il controllo, es. "2/3"; "–" se non applicabile."""
    esiti = [getattr(r, controllo) for r in ripetizioni]
    if all(esito is None for esito in esiti):
        return SIMBOLI[None]
    return f"{sum(bool(esito) for esito in esiti)}/{len(esiti)}"


def totale(esecuzioni: list[list[Risultato]], controllo: str) -> str:
    """Domande che passano il controllo, in media sulle ripetizioni, es. "6.3/13 (6, 7, 6)"."""
    applicabili = [rip for rip in esecuzioni if any(getattr(r, controllo) is not None for r in rip)]
    n_ripetizioni = len(esecuzioni[0])
    per_ripetizione = [sum(bool(getattr(rip[i], controllo)) for rip in applicabili) for i in range(n_ripetizioni)]
    media = sum(per_ripetizione) / n_ripetizioni
    testo = f"{media:.1f}/{len(applicabili)}" if n_ripetizioni > 1 else f"{per_ripetizione[0]}/{len(applicabili)}"
    if n_ripetizioni > 1:
        testo += f" (per ripetizione: {', '.join(map(str, per_ripetizione))})"
    return testo


def righe_storico() -> int:
    with closing(storico.connetti()) as connessione:
        (righe,) = connessione.execute("SELECT COUNT(*) FROM gare").fetchone()
    return righe


def righe_risposte(ripetizioni: list[Risultato]) -> list[str]:
    """Le risposte dell'agente a una domanda, una sola volta se identiche in tutte le ripetizioni."""
    righe = []
    identiche = len({r.risposta for r in ripetizioni}) == 1
    da_mostrare = ripetizioni[:1] if identiche else ripetizioni
    for n, r in enumerate(da_mostrare, start=1):
        if identiche:
            nota = f"identica nelle {len(ripetizioni)} ripetizioni" if len(ripetizioni) > 1 else ""
        else:
            nota = f"ripetizione {n}"
        righe.append(f"*{nota}* (${r.costo:.4f})" if nota else f"(${r.costo:.4f})")
        righe.append("")
        righe.append("> " + "\n> ".join(r.risposta.strip().splitlines()))
        if r.fatti_mancanti:
            righe.append(f"\nFatti mancanti: {'; '.join(r.fatti_mancanti)}")
        if r.fatti_vietati_presenti:
            righe.append(f"\nFatti vietati presenti: {'; '.join(r.fatti_vietati_presenti)}")
        righe.append("")
    return righe


def relativo(percorso: Path) -> str:
    """Il percorso rispetto alla radice della repo, se è dentro; altrimenti com'è."""
    try:
        return percorso.resolve().relative_to(RADICE).as_posix()
    except ValueError:
        return percorso.as_posix()


def scrivi_report(esecuzioni: list[list[Risultato]], percorso: Path, file_domande: Path = FILE_GRIGLIA) -> None:
    n_ripetizioni = len(esecuzioni[0])
    domande = relativo(file_domande)
    if file_domande.resolve() == FILE_GRIGLIA:
        titolo, inizio, opzioni = "Griglia di valutazione: risultati", "Baseline della milestone 8, eseguita", ""
    else:
        titolo, inizio = f"Valutazione su `{domande}`: risultati", "Eseguita"
        opzioni = f" --domande {domande} --report {relativo(percorso)}"
    righe = [
        f"# {titolo}",
        "",
        f"{inizio} il {date.today().isoformat()} con "
        f"`python scripts/valuta.py --ripetizioni {n_ripetizioni}{opzioni}`: modello `{chat.MODELLO}`, temperatura "
        f"{TEMPERATURA:g}, una sessione nuova per ogni domanda e ripetizione, storico `dati/gare.db` con "
        f"{righe_storico()} gare. Domande e risposte vere in `{domande}`.",
        "",
        "Esiti: **tool** = chiamati i tool attesi (nessuno se fuori tema); **retrieval** = i tool hanno "
        "restituito la fonte attesa; **risposta** = presenti i fatti attesi e assenti quelli vietati. "
        f"Ogni cella dice in quante delle {n_ripetizioni} ripetizioni il controllo passa. Controlli automatici "
        "su stringhe, nessun LLM come giudice. – = non applicabile.",
        "",
        "| id | domanda | risposta vera | strada presa | tool | retrieval | risposta |",
        "|---|---|---|---|---|---|---|",
    ]
    for ripetizioni in esecuzioni:
        d = ripetizioni[0].domanda
        domanda = cella(d["domanda"]) + (f"<br>`--gara {d['gara']}`" if d["gara"] else "")
        if d.get("verifica"):
            domanda += f"<br>*{cella(d['verifica'])}*"
        esiti = " | ".join(conteggio(ripetizioni, c) for c in CONTROLLI)
        righe.append(f"| {d['id']} | {domanda} | {cella(d['risposta_vera'])} | {strade(ripetizioni)} | {esiti} |")
    righe += ["", "## Risposte dell'agente", ""]
    for ripetizioni in esecuzioni:
        righe += [f"### {ripetizioni[0].domanda['id']}", ""] + righe_risposte(ripetizioni)
    tutti = [r for ripetizioni in esecuzioni for r in ripetizioni]
    costo = sum(r.costo for r in tutti)
    token = sum(r.token for r in tutti)
    righe += [
        "## Totali",
        "",
        f"Domande che passano il controllo, in media sulle {n_ripetizioni} ripetizioni:",
        "",
        f"- Tool: {totale(esecuzioni, 'esito_tool')}",
        f"- Retrieval: {totale(esecuzioni, 'esito_retrieval')}",
        f"- Risposta: {totale(esecuzioni, 'esito_risposta')}",
        f"- Costo: ${costo:.4f} in tutto, ${costo / n_ripetizioni:.4f} per ripetizione della griglia "
        f"({token} token, modello + embedding)",
        "",
    ]
    percorso.write_text("\n".join(righe), encoding="utf-8")


def main() -> None:
    from dotenv import load_dotenv

    parser = argparse.ArgumentParser(description="Esegue la griglia di valutazione sull'agente della chat.")
    parser.add_argument("--ripetizioni", type=int, default=1, help="esecuzioni di ogni domanda (default 1)")
    parser.add_argument("--domande", type=Path, default=FILE_GRIGLIA,
                        help="file JSON delle domande, nel formato di dati/griglia.json (default: la griglia)")
    parser.add_argument("--report", type=Path, default=FILE_RISULTATI,
                        help="file Markdown dei risultati (default docs/griglia-risultati.md)")
    argomenti = parser.parse_args()
    if argomenti.ripetizioni < 1:
        sys.exit("--ripetizioni deve essere almeno 1.")

    load_dotenv(RADICE / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        sys.exit("OPENAI_API_KEY mancante: inseriscila nel file .env (vedi .env.example).")
    try:
        storico.connetti().close()
    except (FileNotFoundError, sqlite3.Error) as errore:
        sys.exit(str(errore))

    if not argomenti.domande.is_file():
        sys.exit(f"File delle domande non trovato: {argomenti.domande}")
    griglia = json.loads(argomenti.domande.read_text(encoding="utf-8"))
    esecuzioni = []
    for domanda in griglia["domande"]:
        ripetizioni = [esegui(domanda, griglia["non_trovato"]) for _ in range(argomenti.ripetizioni)]
        esecuzioni.append(ripetizioni)
        esiti = "  ".join(f"{c.removeprefix('esito_')} {conteggio(ripetizioni, c)}" for c in CONTROLLI)
        print(f"{domanda['id']:34s} {esiti}  ${sum(r.costo for r in ripetizioni):.4f}")
    scrivi_report(esecuzioni, argomenti.report, argomenti.domande)
    print("\n" + " · ".join(f"{c.removeprefix('esito_')} {totale(esecuzioni, c)}" for c in CONTROLLI))
    print(f"Costo ${sum(r.costo for rip in esecuzioni for r in rip):.4f} · report: {argomenti.report}")


if __name__ == "__main__":
    main()
