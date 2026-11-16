"""Scheda "partecipare o no" di una gara (milestone 12): storico, requisiti, controlli, verdetto.

Solo il passo dei requisiti usa il modello (structured output, temperatura 0); storico, controlli
e verdetto sono codice con regole fisse, così il verdetto è riproducibile e spiegabile. Il comando
è scripts/scheda_decisione.py; la chat legge il risultato salvato (decisione.json) senza ricalcolarlo.

La ricerca dei passi dei documenti arriva come funzione (cerca_passi) invece di importare
scripts/chat.py, che a sua volta importa questo modulo per il tool scheda_decisione.
"""
import re
import statistics
from collections.abc import Callable
from contextlib import closing
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

import storico

POCHE_GARE = 10  # sotto questo numero di gare con ribasso noto, le medie di un gruppo sono poco affidabili
AVVISO_STORICO = "medie indicative: gli esiti coprono solo una parte delle gare"
GRUPPI_PROCEDURA = ("competitive", "affidamenti diretti", "procedura non indicata")
PASSI_PER_REQUISITO = 3  # chunk del disciplinare recuperati per ogni requisito
# gpt-4.1-mini sbagliava ancora obbligatorietà ed evidenze sulle gare di prova (docs/controllo-schede.md);
# gpt-4.1 costa circa 5 volte tanto, ma è una sola chiamata per gara (pochi centesimi).
MODELLO_REQUISITI = "gpt-4.1"

Esito = Literal["posseduto", "mancante", "da verificare"]
Livello = Literal["nessun rischio", "rischio medio", "rischio alto", "non valutabile"]

NON_PARTECIPARE = "non partecipare"
CON_RISERVA = "partecipare con riserva"
PARTECIPARE = "partecipare"


# --- Storico (solo codice) ---------------------------------------------------------------------

def gruppo_procedura(tipo_procedura: str | None) -> str:
    """Gruppo di una procedura dello storico (raggruppamento in docs/controllo-schede.md)."""
    if tipo_procedura is None:
        return "procedura non indicata"
    if "affidamento diretto" in tipo_procedura.lower():
        return "affidamenti diretti"
    return "competitive"  # aperte, ristrette, negoziate, sistema dinamico, affidamento riservato...


@dataclass
class GruppoStorico:
    gruppo: str
    gare: int
    con_ribasso: int
    ribasso_medio: float | None  # percentuale, sulle sole gare con ribasso
    ribasso_mediano: float | None
    importo_medio: float | None  # importo a base di gara medio, in euro
    poche_gare: bool  # meno di POCHE_GARE gare con ribasso noto


@dataclass
class Storico:
    criterio: str  # chiave usata, es. "divisione CPV 90 + Lombardia"
    ripiego: bool  # True se, senza CPV, si è usato tipo appalto + regione
    gare: int
    gruppi: list[GruppoStorico]
    avviso: str = AVVISO_STORICO


def _media(valori: list[float]) -> float | None:
    return statistics.mean(valori) if valori else None


def statistiche_storico(scheda: dict, db: Path = storico.FILE_DB) -> Storico:
    """Gare simili alla gara (stessa chiave di storico.gare_simili), separate per tipo di procedura."""
    filtro, parametri, criterio, ripiego = storico.filtro_simili(
        scheda.get("cpv_divisione"), scheda.get("regione"), scheda.get("tipo_appalto"))
    with closing(storico.connetti(db)) as connessione:
        righe = connessione.execute(
            f"SELECT tipo_procedura, ribasso, importo_base FROM gare WHERE {filtro}", parametri).fetchall()
    gruppi = []
    for nome in GRUPPI_PROCEDURA:
        del_gruppo = [r for r in righe if gruppo_procedura(r[0]) == nome]
        ribassi = [r[1] for r in del_gruppo if r[1] is not None]
        importi = [r[2] for r in del_gruppo if r[2] is not None]
        gruppi.append(GruppoStorico(
            gruppo=nome, gare=len(del_gruppo), con_ribasso=len(ribassi), ribasso_medio=_media(ribassi),
            ribasso_mediano=statistics.median(ribassi) if ribassi else None, importo_medio=_media(importi),
            poche_gare=len(ribassi) < POCHE_GARE,
        ))
    return Storico(criterio=criterio, ripiego=ripiego, gare=len(righe), gruppi=gruppi)


# --- Profilo e controlli (solo codice) ---------------------------------------------------------

@dataclass
class Profilo:
    regioni: list[str]
    fatturato_medio: float  # media annua dell'ultimo triennio, in euro
    contratto_massimo: float  # importo del contratto singolo più grande gestito, in euro
    testo: str  # il profilo intero, per il modello


def _importo(testo: str, etichetta: str) -> float:
    trovato = re.search(rf"{etichetta}:\s*~?\s*€\s*([\d.]+)", testo)
    if not trovato:
        raise ValueError(f"Profilo azienda: manca la riga «{etichetta}: € ...».")
    return float(trovato[1].replace(".", ""))


def leggi_profilo(percorso: Path) -> Profilo:
    """I dati del profilo azienda (dati/profilo_azienda.md) usati dai controlli in codice."""
    testo = percorso.read_text(encoding="utf-8")
    regioni = re.search(r"Regioni operative:\s*(.+)", testo)
    if not regioni:
        raise ValueError("Profilo azienda: manca la riga «Regioni operative: ...».")
    return Profilo(
        regioni=[r.strip() for r in regioni[1].split(",") if r.strip()],
        fatturato_medio=_importo(testo, "Media triennio"),
        contratto_massimo=_importo(testo, "Importo massimo di un singolo contratto gestito"),
        testo=testo,
    )


@dataclass
class Controllo:
    nome: str
    livello: Livello
    dettaglio: str


def euro(valore: float) -> str:
    return f"€ {valore:,.0f}".replace(",", ".")


def controllo_importo(importo: float | None, profilo: Profilo) -> Controllo:
    """Importo base oltre il fatturato medio annuo → alto; oltre il contratto più grande → medio."""
    if importo is None:
        return Controllo("importo", "non valutabile", "importo a base di gara non estratto")
    confronto = (f"importo {euro(importo)}; fatturato medio annuo {euro(profilo.fatturato_medio)}; "
                 f"contratto più grande gestito {euro(profilo.contratto_massimo)}")
    if importo > profilo.fatturato_medio:
        return Controllo("importo", "rischio alto", f"supera il fatturato medio annuo ({confronto})")
    if importo > profilo.contratto_massimo:
        return Controllo("importo", "rischio medio", f"supera il contratto più grande gestito ({confronto})")
    return Controllo("importo", "nessun rischio", confronto)


def controllo_regione(regione: str | None, profilo: Profilo) -> Controllo:
    """Fuori dalle regioni operative è un rischio (medio), non un'esclusione."""
    if regione is None:
        return Controllo("regione", "non valutabile", "regione della gara non estratta")
    if regione in profilo.regioni:
        return Controllo("regione", "nessun rischio", f"{regione}, tra le regioni operative")
    return Controllo("regione", "rischio medio",
                     f"{regione}, fuori dalle regioni operative ({', '.join(profilo.regioni)})")


def avviso_scadenza(scadenza: str | None, oggi: date) -> str | None:
    """Scadenza passata: solo segnalata, non entra nel verdetto."""
    if scadenza and date.fromisoformat(scadenza) < oggi:
        return f"scadenza per le offerte passata ({date.fromisoformat(scadenza):%d/%m/%Y})"
    return None


# --- Requisiti (modello) -----------------------------------------------------------------------

ISTRUZIONI_REQUISITI = """Sei un esperto di gare d'appalto pubbliche italiane (D.Lgs. 36/2023).
Ricevi il profilo di un'azienda e, per ogni requisito della scheda di una gara (con un indice), i
passi dei documenti di gara recuperati per quel requisito, ognuno con il suo id.
Per OGNI requisito, con lo stesso indice, valuta:
- obbligatorio: true se è un requisito di partecipazione che chi partecipa da solo deve avere
  (idoneità professionale, capacità economico-finanziaria, capacità tecnico-professionale,
  certificazioni richieste per partecipare), anche se il passo non ripete "a pena di esclusione";
  false se è un obbligo di esecuzione del contratto, un documento dell'offerta, una regola valida
  solo per raggruppamenti o consorzi, o un elemento premiante.
- esito, confrontando il requisito con il SOLO profilo dell'azienda (i passi dei documenti dicono
  cosa chiede la gara, non cosa ha l'azienda):
  - "posseduto" solo se il profilo lo dimostra esplicitamente, con valori che raggiungono la soglia
    richiesta e riferiti agli anni o alle caratteristiche richieste;
    (se la gara chiede anni precisi, es. 2020-2022, il profilo deve coprirli tutti);
  - "mancante" se il profilo dice che l'azienda non ce l'ha o ha valori inferiori alla soglia.
    Per le certificazioni il profilo elenca tutte quelle possedute: una certificazione non
    elencata tra le possedute, o solo "in corso di acquisizione", è mancante (cita la riga delle
    certificazioni possedute);
  - "da verificare" se il profilo non dice abbastanza. Il silenzio del profilo NON è mancante:
    non dedurre dati non scritti (es. una classificazione, una polizza, gli anni di fatturato che
    il profilo non indica).
Compila i campi nell'ordine: prima cosa_chiede (dai passi), poi righe_profilo e confronto, solo
dopo obbligatorio ed esito.
- righe_profilo: i numeri delle righe del profilo (sono numerate) su cui ti basi; per "posseduto" e
  "mancante" almeno una; vuota se il profilo non ne parla.
- fonte_chunk: l'id del passo che contiene il requisito, scelto tra i passi forniti; null se
  nessun passo lo contiene.
Non aggiungere requisiti: valuta solo quelli indicati."""


class ValutazioneRequisito(BaseModel):
    indice: int = Field(description="Indice del requisito come nell'input")
    cosa_chiede: str = Field(description="La condizione esatta richiesta dai passi: soglie, anni, classificazioni")
    righe_profilo: list[int] = Field(description="Numeri delle righe del profilo usate come evidenza")
    confronto: str = Field(description="Breve confronto tra cosa chiede la gara e cosa dicono quelle righe")
    obbligatorio: bool
    esito: Esito
    fonte_chunk: str | None = Field(description="Id di uno dei passi del requisito, o null")


class ValutazioniRequisiti(BaseModel):
    requisiti: list[ValutazioneRequisito]


@dataclass
class Requisito:
    requisito: str  # testo dalla scheda, non dal modello
    obbligatorio: bool
    esito: Esito
    evidenza_profilo: str  # le righe del profilo indicate dal modello, trascritte dal codice
    motivo: str  # il confronto fatto dal modello
    fonte_file: str | None
    fonte_chunk: str | None
    nota: str | None = None  # correzioni fatte in codice


def id_precedente(id_chunk: str) -> str | None:
    """L'id del chunk precedente nello stesso documento ("<gara>-<file>-NNN", numerati da 001)."""
    prefisso, _, numero = id_chunk.rpartition("-")
    if not prefisso or not numero.isdigit() or int(numero) <= 1:
        return None
    return f"{prefisso}-{int(numero) - 1:0{len(numero)}d}"


def con_chunk_precedente(passi: list[dict], testi_per_id: dict[str, str]) -> list[dict]:
    """Ogni passo con davanti il testo del chunk precedente, se c'è: l'intestazione di un elenco
    (es. "possesso delle seguenti certificazioni") spesso sta nel chunk prima. L'id resta quello
    del passo recuperato."""
    risultato = []
    for passo in passi:
        precedente = testi_per_id.get(id_precedente(passo["id"]) or "")
        risultato.append(passo | {"testo": f"{precedente}\n{passo['testo']}"} if precedente else passo)
    return risultato


def righe_numerate(testo_profilo: str) -> dict[int, str]:
    """Le righe non vuote del profilo, numerate da 1 come nel messaggio al modello."""
    return {n: riga.strip() for n, riga in enumerate(testo_profilo.splitlines(), start=1) if riga.strip()}


def _messaggio_requisiti(requisiti: list[str], passi: list[list[dict]], profilo: Profilo) -> str:
    profilo_numerato = "\n".join(f"{n}: {riga}" for n, riga in righe_numerate(profilo.testo).items())
    blocchi = [f"PROFILO DELL'AZIENDA (righe numerate)\n{profilo_numerato}"]
    for indice, (requisito, trovati) in enumerate(zip(requisiti, passi)):
        testi = "\n\n".join(f"[id: {p['id']}]\n{p['testo']}" for p in trovati)
        blocchi.append(f"REQUISITO {indice}: {requisito}\nPassi recuperati:\n{testi}")
    return "\n\n=====\n\n".join(blocchi)


def unisci_valutazioni(requisiti: list[str], passi: list[list[dict]], valutazioni: list[ValutazioneRequisito],
                       testo_profilo: str) -> list[Requisito]:
    """Le valutazioni del modello sui requisiti della scheda, controllate in codice.

    Il testo del requisito viene dalla scheda (il modello non può inventarne); un indice mancante,
    ripetuto o fuori elenco è un errore. L'evidenza è trascritta dalle righe del profilo indicate
    dal modello (i numeri inesistenti si scartano). Un esito "posseduto" o "mancante" diventa
    "da verificare" se non è confermato: senza un passo dei documenti tra quelli recuperati (per
    qualunque requisito: sono tutti chunk veri della gara), o senza righe del profilo.
    """
    indici = sorted(v.indice for v in valutazioni)
    if indici != list(range(len(requisiti))):
        raise ValueError(f"Il modello ha valutato i requisiti {indici}, attesi 0-{len(requisiti) - 1}.")
    righe = righe_numerate(testo_profilo)
    per_id = {p["id"]: p for trovati in passi for p in trovati}
    risultato = []
    for valutazione in sorted(valutazioni, key=lambda v: v.indice):
        fonte = per_id.get(valutazione.fonte_chunk) if valutazione.fonte_chunk else None
        evidenza = [righe[n] for n in dict.fromkeys(valutazione.righe_profilo) if n in righe]
        esito, nota = valutazione.esito, None
        if esito != "da verificare" and fonte is None:
            esito, nota = "da verificare", f"esito del modello «{valutazione.esito}» senza un passo dei documenti che lo confermi"
        elif esito != "da verificare" and not evidenza:
            esito, nota = "da verificare", f"esito del modello «{valutazione.esito}» senza righe del profilo"
        risultato.append(Requisito(
            requisito=requisiti[valutazione.indice], obbligatorio=valutazione.obbligatorio, esito=esito,
            evidenza_profilo=" | ".join(evidenza) or "il profilo non ne parla", motivo=valutazione.confronto,
            fonte_file=fonte.get("fonte") if fonte else None, fonte_chunk=fonte["id"] if fonte else None, nota=nota,
        ))
    return risultato


def valuta_requisiti(client, modello: str, requisiti: list[str], profilo: Profilo,
                     cerca_passi: Callable[[str], tuple[list[dict], int]]) -> tuple[list[Requisito], float, int]:
    """Requisiti classificati, costo della chiamata al modello (USD) e token degli embedding."""
    from aikit.llm_client import cost_usd

    if not requisiti:
        return [], 0.0, 0
    passi, token_embedding = [], 0
    for requisito in requisiti:
        trovati, token = cerca_passi(requisito)
        passi.append(trovati)
        token_embedding += token
    risposta = client.responses.parse(
        model=modello,
        instructions=ISTRUZIONI_REQUISITI,
        input=[{"role": "user", "content": _messaggio_requisiti(requisiti, passi, profilo)}],
        text_format=ValutazioniRequisiti,
        temperature=0,
    )
    if risposta.output_parsed is None:
        raise ValueError("Il modello non ha restituito la valutazione dei requisiti.")
    uso = risposta.usage
    costo = cost_usd(modello, uso.input_tokens, uso.output_tokens)
    valutati = unisci_valutazioni(requisiti, passi, risposta.output_parsed.requisiti, profilo.testo)
    return valutati, costo, token_embedding


# --- Verdetto (regole fisse) -------------------------------------------------------------------

def verdetto(requisiti: list[Requisito], controlli: list[Controllo]) -> tuple[str, list[str]]:
    """Verdetto e regole scattate. Contano solo i requisiti obbligatori: quelli non obbligatori
    (regole per raggruppamenti, elementi premianti...) restano nella scheda ma non decidono. La
    scadenza passata non c'entra: è solo un avviso."""
    obbligatori = [r for r in requisiti if r.obbligatorio]
    mancanti = [r.requisito for r in obbligatori if r.esito == "mancante"]
    if mancanti:
        return NON_PARTECIPARE, [f"requisito obbligatorio mancante: {r}" for r in mancanti]
    regole = [f"requisito obbligatorio da verificare: {r.requisito}" for r in obbligatori if r.esito == "da verificare"]
    regole += [f"rischio alto ({c.nome}): {c.dettaglio}" for c in controlli if c.livello == "rischio alto"]
    if regole:
        return CON_RISERVA, regole
    return PARTECIPARE, ["nessun requisito obbligatorio mancante o da verificare, nessun rischio alto"]


@dataclass
class Decisione:
    gara: str
    verdetto: str
    motivazione: list[str]
    requisiti: list[Requisito]
    controlli: list[Controllo]
    avvisi: list[str]
    storico: Storico | None
    errore_storico: str | None
    modello: str
    costo_usd: float

    def come_dict(self) -> dict:
        return asdict(self)


def decidi(gara: str, scheda: dict, requisiti: list[Requisito], profilo: Profilo, oggi: date,
           modello: str, costo: float, db: Path = storico.FILE_DB) -> Decisione:
    """Mette insieme storico, controlli e verdetto (tutto in codice) sui requisiti già valutati."""
    controlli = [controllo_importo(scheda.get("importo_base"), profilo),
                 controllo_regione(scheda.get("regione"), profilo)]
    avvisi = [a for a in [avviso_scadenza(scheda.get("scadenza_offerte"), oggi)] if a]
    try:
        dati_storico, errore_storico = statistiche_storico(scheda, db), None
    except (ValueError, FileNotFoundError) as errore:
        dati_storico, errore_storico = None, str(errore)
    esito, motivazione = verdetto(requisiti, controlli)
    return Decisione(gara, esito, motivazione, requisiti, controlli, avvisi, dati_storico, errore_storico,
                     modello, costo)


# --- Stampa ------------------------------------------------------------------------------------

def _percentuale(valore: float | None) -> str:
    return f"{valore:.2f}%".replace(".", ",") if valore is not None else "—"


def in_markdown(decisione: dict) -> str:
    """La scheda leggibile, dal dict salvato in decisione.json (usata anche dal tool della chat)."""
    righe = [f"# Partecipare o no: {decisione['gara']}", "",
             f"**Verdetto: {decisione['verdetto']}**", "", "Regole scattate:"]
    righe += [f"- {m}" for m in decisione["motivazione"]]
    righe += ["", "## Requisiti", "",
              "| Requisito | Obbligatorio | Esito | Evidenza dal profilo | Motivo | Fonte |",
              "|---|---|---|---|---|---|"]
    for r in decisione["requisiti"]:
        fonte = f"{r['fonte_file']}, {r['fonte_chunk']}" if r["fonte_chunk"] else "nessun passo trovato"
        esito = r["esito"] + (f" ({r['nota']})" if r["nota"] else "")
        righe.append(f"| {r['requisito']} | {'sì' if r['obbligatorio'] else 'no'} | {esito} | "
                     f"{r['evidenza_profilo']} | {r['motivo']} | {fonte} |")
    righe += ["", "## Controlli", ""]
    righe += [f"- {c['nome']}: {c['livello']} ({c['dettaglio']})" for c in decisione["controlli"]]
    righe += [f"- avviso: {a} (non entra nel verdetto)" for a in decisione["avvisi"]]
    righe += ["", "## Storico delle gare simili", ""]
    dati = decisione["storico"]
    if dati is None:
        righe.append(f"Non disponibile: {decisione['errore_storico']}")
    else:
        ripiego = ", confronto meno preciso" if dati["ripiego"] else ""
        righe += [f"Chiave: {dati['criterio']}{ripiego}. Gare simili: {dati['gare']}. "
                  f"Attenzione: {dati['avviso']}.", "",
                  "| Procedura | Gare | Con ribasso | Ribasso medio | Ribasso mediano | Importo medio |",
                  "|---|---|---|---|---|---|"]
        for g in dati["gruppi"]:
            importo = euro(g["importo_medio"]) if g["importo_medio"] is not None else "—"
            poche = " (poche gare con esito)" if g["poche_gare"] else ""
            righe.append(f"| {g['gruppo']}{poche} | {g['gare']} | {g['con_ribasso']} | "
                         f"{_percentuale(g['ribasso_medio'])} | {_percentuale(g['ribasso_mediano'])} | {importo} |")
    righe += ["", f"Modello {decisione['modello']}, costo ${decisione['costo_usd']:.4f}"]
    return "\n".join(righe)
