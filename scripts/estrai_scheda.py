"""Estrae la scheda strutturata di una gara (SchedaGara) dai suoi PDF e DOCX, con structured output OpenAI.

Uso (dalla radice della repo, con OPENAI_API_KEY nel .env):
    python scripts/estrai_scheda.py                         # tutte le gare in dati/gare/
    python scripts/estrai_scheda.py dati/gare/<gara> ...    # solo le cartelle indicate
    python scripts/estrai_scheda.py --modello gpt-4.1       # modello diverso

Per ogni gara salva dati/gare/<gara>/scheda.json e cerca nello storico (dati/gare.db)
le gare con la stessa divisione CPV e regione (o, senza CPV, stesso tipo di appalto e regione).
"""
import argparse
import json
import os
import re
import sys
from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, PrivateAttr, ValidationError, computed_field, field_validator, model_validator

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADICE))
sys.path.insert(0, str(RADICE / "scripts"))

from aikit.llm_client import cost_usd  # noqa: E402
from indicizza_documenti import documenti_gara, testo_pulito  # noqa: E402  (stessi documenti e pulizia dell'indice)
from storico import FILE_DB, GareSimili, gare_simili  # noqa: E402

CARTELLA_GARE = RADICE / "dati" / "gare"
MODELLO_DEFAULT = "gpt-4.1-mini"

# Stessi nomi delle regioni della tabella gare dello storico (scripts/costruisci_db.py).
Regione = Literal[
    "Abruzzo", "Basilicata", "Calabria", "Campania", "Emilia-Romagna", "Friuli-Venezia Giulia",
    "Lazio", "Liguria", "Lombardia", "Marche", "Molise", "Piemonte", "Puglia", "Sardegna",
    "Sicilia", "Toscana", "Trentino-Alto Adige", "Umbria", "Valle d'Aosta", "Veneto",
]

ISTRUZIONI = """Sei un esperto di gare d'appalto pubbliche italiane (D.Lgs. 36/2023).
Ricevi il testo dei documenti di UNA gara (disciplinare e/o capitolato) e compili la scheda.
Regole:
- Usa solo informazioni presenti nel testo. Se un campo non c'è o non è certo, lascialo null:
  non inventare e non dedurre valori non scritti.
- cig: il codice CIG (10 caratteri alfanumerici). Se la gara ha più lotti con CIG diversi, riporta
  quello del primo lotto.
- cpv: il codice CPV principale nel formato 12345678-9.
- regione: la regione italiana del luogo di esecuzione, con il suo nome (es. "Toscana").
- importo_base: importo complessivo a base di gara in euro, IVA esclusa (somma dei lotti se ci
  sono più lotti), come numero.
- scadenza_offerte: data di scadenza per la presentazione delle offerte.
- durata: durata del contratto come scritta (es. "36 mesi").
- requisiti: i requisiti di partecipazione (idoneità professionale, capacità economico-finanziaria,
  capacità tecnico-professionale, certificazioni), uno per elemento, brevi e con i valori numerici.
- documenti_richiesti: i documenti da presentare con l'offerta, uno per elemento, brevi."""


ANNI_PLAUSIBILI = (2000, 2100)  # date della scheda fuori da questi anni: lasciate vuote, con avviso


class SchedaGara(BaseModel):
    """Scheda di una gara: campi affidabili (validati se presenti) e liste best-effort."""

    cig: str | None = Field(description="Codice CIG, 10 caratteri alfanumerici")
    oggetto: str | None = Field(description="Oggetto dell'appalto")
    stazione_appaltante: str | None = Field(description="Ente che bandisce la gara")
    tipo_appalto: Literal["lavori", "servizi", "forniture"] | None
    cpv: str | None = Field(description="CPV principale, formato 12345678-9")
    regione: Regione | None = Field(description="Regione italiana del luogo di esecuzione")
    importo_base: float | None = Field(description="Importo a base di gara in euro, IVA esclusa")
    criterio_aggiudicazione: Literal["prezzo più basso", "offerta economicamente più vantaggiosa"] | None
    scadenza_offerte: date | None = Field(description="Scadenza per la presentazione delle offerte")
    durata: str | None = Field(description="Durata del contratto, es. '36 mesi'")
    requisiti: list[str] = Field(description="Requisiti di partecipazione (best-effort)")
    documenti_richiesti: list[str] = Field(description="Documenti da presentare (best-effort)")

    @field_validator("cig")
    @classmethod
    def valida_cig(cls, valore: str | None) -> str | None:
        if valore is None:
            return None
        valore = valore.strip().upper()
        if not re.fullmatch(r"[0-9A-Z]{10}", valore):
            raise ValueError(f"CIG non valido: {valore!r}")
        return valore

    @field_validator("cpv")
    @classmethod
    def valida_cpv(cls, valore: str | None) -> str | None:
        if valore is None:
            return None
        valore = valore.strip().replace(" ", "")
        if not re.fullmatch(r"\d{8}(-\d)?", valore):
            raise ValueError(f"CPV non valido: {valore!r}")
        return valore

    @field_validator("importo_base")
    @classmethod
    def valida_importo(cls, valore: float | None) -> float | None:
        if valore is not None and valore <= 0:
            raise ValueError(f"importo_base non positivo: {valore}")
        return valore

    _avvisi: list[str] = PrivateAttr(default_factory=list)

    @model_validator(mode="after")
    def date_plausibili(self) -> "SchedaGara":
        """Una data fuori da ANNI_PLAUSIBILI (es. un anno letto male dal modello) diventa vuota, con un
        avviso: non blocca l'estrazione come farebbe un errore di validazione."""
        for nome, valore in self:
            if isinstance(valore, date) and not ANNI_PLAUSIBILI[0] <= valore.year <= ANNI_PLAUSIBILI[1]:
                setattr(self, nome, None)
                self._avvisi.append(f"{nome}: data {valore.isoformat()} fuori dall'intervallo plausibile "
                                    f"({ANNI_PLAUSIBILI[0]}-{ANNI_PLAUSIBILI[1]}), lasciata vuota")
        return self

    @computed_field
    @property
    def cpv_divisione(self) -> str | None:
        """Prime 2 cifre del CPV: la chiave di aggancio con lo storico (decisione 3)."""
        return self.cpv[:2] if self.cpv else None

    @computed_field
    @property
    def avvisi(self) -> list[str]:
        """Correzioni fatte in codice (salvate in scheda.json; non è un campo che il modello compila)."""
        return list(self._avvisi)


def testo_gara(cartella: Path) -> str:
    """Testo pulito di tutti i documenti della gara (PDF e DOCX), ognuno preceduto dal nome del file."""
    documenti = documenti_gara(cartella)
    if not documenti:
        raise FileNotFoundError(f"Nessun documento (PDF o DOCX) in {cartella}")
    return "\n\n".join(f"===== {p.name} =====\n{testo_pulito(p)}" for p in documenti)


def estrai(client, modello: str, testo: str) -> tuple[SchedaGara, float]:
    """Scheda estratta dal testo e costo della chiamata in dollari."""
    risposta = client.responses.parse(
        model=modello,
        instructions=ISTRUZIONI,
        input=[{"role": "user", "content": testo}],
        text_format=SchedaGara,
        temperature=0,
    )
    if risposta.output_parsed is None:
        raise ValueError("Il modello non ha restituito una scheda.")
    uso = risposta.usage
    return risposta.output_parsed, cost_usd(modello, uso.input_tokens, uso.output_tokens)


def estrai_gara(cartella: Path, client, modello: str = MODELLO_DEFAULT) -> tuple[SchedaGara, float]:
    """Estrae la scheda di una gara, la salva in <cartella>/scheda.json e restituisce scheda e costo."""
    scheda, costo = estrai(client, modello, testo_gara(cartella))
    (cartella / "scheda.json").write_text(
        json.dumps(scheda.model_dump(mode="json"), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return scheda, costo


def simili_della_scheda(scheda: SchedaGara) -> GareSimili | None:
    """Gare simili nello storico (con ripiego su tipo appalto se manca il CPV); None se non interrogabile."""
    try:
        return gare_simili(scheda.cpv_divisione, scheda.regione, scheda.tipo_appalto)
    except ValueError:  # manca la regione, o mancano sia CPV sia tipo appalto
        return None


def stampa(cartella: Path, scheda: SchedaGara, costo: float, simili: GareSimili | None) -> None:
    print(f"\n=== {cartella.name}  (costo ${costo:.4f})")
    for campo in ["cig", "oggetto", "stazione_appaltante", "tipo_appalto", "cpv", "cpv_divisione",
                  "regione", "importo_base", "criterio_aggiudicazione", "scadenza_offerte", "durata"]:
        valore = getattr(scheda, campo)
        testo = str(valore) if valore is not None else "—"
        print(f"  {campo:24s} {testo[:110]}")
    print(f"  {'requisiti':24s} {len(scheda.requisiti)} | documenti_richiesti {len(scheda.documenti_richiesti)}")
    for avviso in scheda.avvisi:
        print(f"  avviso: {avviso}")
    if simili is None:
        print("  storico: non interrogabile (manca la regione, o mancano sia CPV sia tipo appalto)")
    else:
        media = f"{simili.ribasso_medio:.2f}%" if simili.ribasso_medio is not None else "—"
        print(f"  storico ({FILE_DB.name}, {simili.criterio}): {simili.gare} gare simili, "
              f"{simili.con_ribasso} con ribasso, ribasso medio {media}, {simili.ribasso_zero} a ribasso 0")


def main() -> None:
    from dotenv import load_dotenv
    from openai import OpenAI

    parser = argparse.ArgumentParser(description="Estrae la scheda strutturata delle gare.")
    parser.add_argument("cartelle", nargs="*", type=Path, help="cartelle gara (default: tutte)")
    parser.add_argument("--modello", default=MODELLO_DEFAULT)
    argomenti = parser.parse_args()

    load_dotenv(RADICE / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        sys.exit("OPENAI_API_KEY mancante: inseriscila nel file .env (vedi .env.example).")
    if not FILE_DB.exists():
        sys.exit(f"Storico non trovato: {FILE_DB}. Costruiscilo con scripts/costruisci_db.py.")

    cartelle = argomenti.cartelle or sorted(p for p in CARTELLA_GARE.iterdir() if p.is_dir())
    client = OpenAI(max_retries=3, timeout=180)
    costo_totale = 0.0
    for cartella in cartelle:
        try:
            scheda, costo = estrai_gara(cartella, client, argomenti.modello)
        except (ValidationError, ValueError, FileNotFoundError) as errore:
            print(f"\n=== {cartella.name}: ERRORE {errore}")
            continue
        costo_totale += costo
        stampa(cartella, scheda, costo, simili_della_scheda(scheda))
    print(f"\nModello {argomenti.modello}, costo totale ${costo_totale:.4f}")


if __name__ == "__main__":
    main()
