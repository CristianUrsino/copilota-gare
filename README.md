# Copilota gare d'appalto

[![CI](https://github.com/CristianUrsino/copilota-gare/actions/workflows/ci.yml/badge.svg)](https://github.com/CristianUrsino/copilota-gare/actions/workflows/ci.yml)

Un assistente AI che aiuta una piccola impresa a leggere i bandi di gara pubblici e a decidere se partecipare: risponde alle domande citando i documenti, confronta i requisiti con il profilo dell'azienda, guarda com'è andata in gare simili e mette le scadenze su Notion.

Progetto finale del corso AI Engineering (Boolean). Il piano di lavoro usato durante lo sviluppo (vincoli, priorità, decisioni e milestone con lo stato finale) è in [docs/PIANO.md](docs/PIANO.md).

> **In breve**
> - Legge i bandi di gara, risponde citando file e passo, compila la scheda "partecipare o no" (verdetto calcolato in codice), confronta con lo storico MIT e mette le scadenze su Notion.
> - Avvio: `pip install -r requirements.txt`, `OPENAI_API_KEY` nel `.env`, `python scripts/costruisci_db.py` e `python scripts/indicizza_documenti.py`, poi `python scripts/chat.py --sessione demo --gara pulizie-villoresi` oppure `uvicorn api:app --app-dir scripts` ([Setup](#setup)).
> - Griglia, 17 domande × 3 ripetizioni: tool 15,0/17, fonte 10,0/15, risposta 11,0/16.
> - Set di verifica, 8 domande nuove lanciate una volta: tool 8,0/8, fonte 5,0/8, risposta 7,0/8 secondo il controllo automatico (6/8 a una rilettura delle risposte).
> - 219 test `pytest` senza rete, eseguiti dalla CI a ogni push.

**Indice:** [Il problema](#il-problema-e-cosa-fa-il-copilota) · [Demo](#demo) · [Architettura](#architettura) · [Tecnologie](#tecnologie-del-corso) · [Qualità e valutazione](#qualità-e-valutazione) · [Sicurezza](#sicurezza) · [Sviluppi futuri](#sviluppi-futuri) · [Setup](#setup) · [Test, CI e costi](#test-ci-e-costi) · [Dati e licenze](#dati-e-licenze) · [Struttura del repo](#struttura-del-repo)

## Il problema e cosa fa il copilota

Gli enti pubblici (comuni, regioni, aziende sanitarie...) comprano servizi e forniture con **gare d'appalto**. Ogni gara pubblica un **bando** e un **disciplinare**, spesso con un **capitolato** e altri allegati: decine o centinaia di pagine che dicono cosa si compra, quanto vale l'appalto (**importo a base di gara**), entro quando presentare l'offerta e quali **requisiti** deve avere l'impresa (fatturato minimo, certificazioni, servizi simili già svolti). Le regole generali stanno nel **Codice dei contratti pubblici** (D.Lgs. 36/2023).

Per una PMI senza un ufficio gare, capire se una gara fa per lei costa ore di lettura per ogni bando. Il copilota fa questo lavoro preliminare:

- **risponde alle domande sul bando** citando il file e il passo da cui prende la risposta, e sul Codice citando l'articolo;
- **estrae la scheda della gara**: CIG, ente, CPV (il codice che classifica l'oggetto dell'appalto), regione, importo, scadenza, criterio di aggiudicazione, requisiti;
- **interroga lo storico** di oltre 700 gare aggiudicate (open data del MIT) per dire com'è andata in gare simili: quante, con quale ribasso;
- **compila la scheda "partecipare o no"**: ogni requisito confrontato con il profilo dell'azienda (posseduto, mancante, da verificare) e un verdetto calcolato con regole fisse;
- **crea le scadenze su Notion**, dopo la conferma dell'utente.

L'azienda cliente è finta ([dati/profilo_azienda.md](dati/profilo_azienda.md)): un'impresa di pulizie emiliana. Le sei gare di prova sono gare pubbliche reali.

## Demo

### Domande dalla CLI, con le citazioni

```
python scripts/chat.py --sessione demo --gara pulizie-villoresi
```

Gli estratti che seguono sono copiati da [docs/griglia-risultati.md](docs/griglia-risultati.md), che registra per ogni domanda i tool chiamati, la risposta e il costo.

*Quanti giorni ha il concorrente per rispondere al soccorso istruttorio?* Tool: `cerca_documenti({"domanda":"soccorso istruttorio termine risposta"})`, costo $0.0034.

> Il concorrente ha un termine di 7 giorni naturali e consecutivi per rispondere al soccorso istruttorio, cioè per rendere, integrare o regolarizzare le dichiarazioni necessarie richieste dalla stazione appaltante. In caso di mancata risposta entro questo termine, il concorrente viene escluso dalla procedura di gara. [...]
>
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi, sez. 1.1.10 Soccorso istruttorio
> - Codice dei contratti (D.Lgs 36/2023), art. 101

*Secondo il bando di gara che si trova tra gli allegati, qual è il termine per il ricevimento delle offerte?* Il bando è un allegato non indicizzato: l'agente lo trova con `cerca_nei_file({"testo":"termine ricevimento offerte"})`, costo $0.0026.

> Secondo il bando di gara contenuto nel file allegati/notice_20-1.pdf della gara pulizie-villoresi, il termine per il ricevimento delle offerte è il 10/06/2024 alle ore 12:00 (ora locale). [fonte: allegati/notice_20-1.pdf, gara pulizie-villoresi]

Con `--gara` l'agente sa su quale gara lavora. Chiusa e riaperta la chat con lo stesso `--sessione`, riprende la conversazione. Le domande sullo storico diventano una query SQL in sola lettura con il tool `query_db`.

### La scheda "partecipare o no"

I tre esiti possibili sulle gare di prova: verdetto e motivazione copiati dai `decisione.json` salvati in `dati/gare/<gara>/`.

```
pulizie-villoresi                    → partecipare
  nessun requisito obbligatorio mancante o da verificare, nessun rischio alto

pulizie-cittametro-firenze           → partecipare con riserva
  rischio alto (importo): supera il fatturato medio annuo (importo € 165.000.000; fatturato medio annuo € 2.330.000; contratto più grande gestito € 1.200.000)

manutenzione-pulizia-reggia-caserta  → non partecipare
  requisito obbligatorio mancante: Certificazione SA 8000 responsabilità sociale
  requisito obbligatorio mancante: Certificazione ISO 45001:2018 sicurezza sul lavoro
  requisito obbligatorio mancante: Certificazione ISO/IEC 27001:2013 sicurezza delle informazioni
```

Ogni requisito porta la fonte nel documento e la riga del profilo usata come prova (alcuni campi di un requisito di Villoresi):

```json
{
  "requisito": "Polizza assicurativa responsabilità civile con massimale annuo minimo €500000",
  "obbligatorio": true,
  "esito": "posseduto",
  "evidenza_profilo": "- Polizza assicurativa RCT/RCO in corso di validità, massimale € 5.000.000 per sinistro e per anno",
  "fonte_file": "disciplinare.pdf"
}
```

La scheda contiene anche i controlli in codice (importo rispetto al fatturato, regione), l'avviso se la scadenza è passata e lo storico delle gare simili, diviso tra procedure competitive e affidamenti diretti.

### Dal browser

```
uvicorn api:app --app-dir scripts
```

Su http://127.0.0.1:8000 si sceglie una gara o se ne carica una nuova (PDF o DOCX), si vede la scheda estratta, si calcola la scheda "partecipare o no" e si usa la chat con fonti e costi. Le API sono uno strato sottile sopra gli stessi script della CLI (documentazione su `/docs`):

| Metodo e percorso | Cosa fa |
|---|---|
| `GET /gare` | elenco delle gare |
| `GET /gare/{gara}/scheda` | scheda estratta |
| `POST /gare/{gara}/decisione` | scheda "partecipare o no", ricalcolata e salvata |
| `POST /chat` | `{gara, sessione, messaggio}` → risposta, fonti, costo; stessa sessione della CLI |
| `POST /gare` | caricamento di una gara nuova: cartella, indicizzazione ed estrazione della scheda |

### Scadenze su Notion

Dalla CLI, con `NOTION_TOKEN` nel `.env`, il programma mostra l'elenco preso dalla scheda e chiede la conferma. Output di un'esecuzione vera su Villoresi, dove la pagina era già nel database:

```
   Scadenze da creare in Notion (nome | data | tipo):
   - Scadenza offerte – pulizie-villoresi | 20/06/2024 | Scadenza offerte (data già passata)
   Creo queste pagine in Notion? [s = sì, altro = no] s
già presente in Notion: Scadenza offerte – pulizie-villoresi (20/06/2024) https://app.notion.com/p/...
```

Se la pagina non c'è, il tool la crea e l'esito è `creata:` con il link. Con una risposta diversa da `s` il copilota risponde "Non ho creato nessuna pagina perché non hai confermato."

## Architettura

```mermaid
flowchart LR
    subgraph Dati
        DOC["Documenti delle gare<br/>PDF, DOCX"]
        COD["Codice dei contratti<br/>D.Lgs. 36/2023"]
        MIT["Esiti MIT SCP<br/>CSV open data"]
        PRO["Profilo azienda<br/>Markdown"]
    end
    DOC -->|"lettura, pulizia, chunk"| CHR[("Indice Chroma<br/>embedding OpenAI")]
    COD -->|"un chunk per articolo"| CHR
    MIT -->|costruisci_db.py| SQL[("Storico SQLite<br/>gare.db")]
    DOC -->|"structured output"| SCH["Scheda gara<br/>scheda.json"]
    SCH --> DEC
    PRO --> DEC
    CHR --> DEC
    SQL --> DEC
    DEC["Scheda decisione<br/>requisiti: modello<br/>verdetto: codice"]
    subgraph AG["Agente (Agents SDK)"]
        T1[cerca_documenti]
        T2[query_db / gare_simili]
        T3[file della gara]
        T4[scheda_decisione]
        T5[crea_scadenze_notion]
    end
    CHR --> T1
    SQL --> T2
    DOC --> T3
    DEC --> T4
    SCH -->|"nelle istruzioni"| AG
    AG --> CLI["CLI<br/>chat.py"]
    AG --> API["API FastAPI<br/>+ pagina web"]
    T5 -->|"dopo il sì"| MCP["Server MCP Notion"] --> NOT[("Database Notion")]
```

**Il verdetto lo calcola il codice, non il modello.** Il modello fa la parte in cui è bravo: leggere i requisiti nel disciplinare e confrontarli con il profilo, citando il passo e la riga del profilo. Le regole del verdetto sono fisse e scritte in codice: un requisito obbligatorio mancante porta a "non partecipare"; uno da verificare, o un importo oltre il fatturato annuo, porta a "con riserva". Così lo stesso input dà sempre lo stesso verdetto, e ogni verdetto si spiega con la regola che è scattata. Anche i controlli su importo e regione e le statistiche dello storico sono calcolati in codice.

**Dati puntuali dalla scheda strutturata, RAG per le domande aperte.** Scadenza, importo, CIG e criterio stanno spesso in tabelle che la ricerca semantica recupera male. Per questo vengono estratti una volta, con uno schema Pydantic validato, nella scheda della gara, che l'agente trova già nelle istruzioni. La ricerca nei documenti (RAG) resta per le domande aperte: requisiti, procedure, articoli del Codice. Il Codice è diviso per articolo, così la citazione è precisa.

**Ogni risultato con il chunk precedente.** Un requisito spesso comincia alla fine di un chunk e continua nel successivo: per esempio la ISO 9001 della Reggia di Caserta sta nel chunk prima di quello che la ricerca trova. La ricerca restituisce ogni passo insieme al chunk che lo precede nello stesso documento: è la modifica che ha migliorato di più la griglia (retrieval da 9,0 a 10,0, risposte da 9,0 a 11,0).

Altre scelte:
- lo storico si confronta per **divisione CPV + regione**, con ripiego su tipo di appalto + regione quando il CPV manca;
- l'agente può **leggere gli allegati non indicizzati** con tool di sola lettura sulla cartella della gara;
- il downloader dello storico è **separato dall'app**, che legge solo il database.

## Tecnologie del corso

| Tecnologia | Dove si usa |
|---|---|
| Loader PDF/DOCX, pulizia, chunking (`aikit`) | [scripts/indicizza_documenti.py](scripts/indicizza_documenti.py), [scripts/file_gara.py](scripts/file_gara.py) |
| Embeddings OpenAI e Chroma | indice di gare e Codice; `cerca_documenti` in [scripts/chat.py](scripts/chat.py) |
| Structured output con Pydantic | scheda gara ([scripts/estrai_scheda.py](scripts/estrai_scheda.py)), requisiti ([scripts/decisione.py](scripts/decisione.py)) |
| RAG con citazioni | [scripts/chat.py](scripts/chat.py) |
| Tool SQL su SQLite in sola lettura | [scripts/storico.py](scripts/storico.py) |
| Agents SDK: tool, sessioni, approvazione dei tool | [scripts/chat.py](scripts/chat.py) |
| Memoria su file (profilo azienda) | [dati/profilo_azienda.md](dati/profilo_azienda.md), letto da [scripts/decisione.py](scripts/decisione.py) |
| Agente su cartella (elenca, cerca, leggi) | [scripts/file_gara.py](scripts/file_gara.py) |
| Token e costi | costo per risposta e per sessione in [scripts/chat.py](scripts/chat.py) |
| Griglia di valutazione | [scripts/valuta.py](scripts/valuta.py), [scripts/valuta_schede.py](scripts/valuta_schede.py) |
| Test con `pytest` | [tests/](tests/) |
| FastAPI e frontend | [scripts/api.py](scripts/api.py), [web/index.html](web/index.html) |
| Docker e CI | [Dockerfile](Dockerfile), [.github/workflows/](.github/workflows/) |
| MCP (server ufficiale di Notion) | [scripts/notion_scadenze.py](scripts/notion_scadenze.py) |

Modelli: `gpt-4.1-mini` per la chat e l'estrazione della scheda, `gpt-4.1` per i requisiti della scheda decisione, `text-embedding-3-small` per l'indice.

## Qualità e valutazione

**Metodo.** Ogni modifica si misura prima di essere tenuta:
- **la griglia** ([dati/griglia.json](dati/griglia.json)): 17 domande con la risposta vera verificata sui documenti, su bandi, Codice, storico, allegati e una domanda fuori tema. Ogni domanda si controlla su tre livelli: tool giusti, fonte giusta tra i risultati, fatti giusti nella risposta. I controlli sono automatici, senza un LLM come giudice. Ogni giro si fa 3 volte, a temperatura 0;
- **il controllo delle schede**: le schede "partecipare o no" delle 6 gare confrontate con un controllo fatto a mano ([dati/controllo_schede.json](dati/controllo_schede.json)).

**Numeri attuali** (medie sulle 3 ripetizioni):

| Griglia | |
|---|---|
| tool giusti | 15,0 / 17 |
| fonte giusta tra i risultati | 10,0 / 15 |
| risposta giusta | 11,0 / 16 |

I totali sono diversi perché non tutti i controlli valgono per ogni domanda. Per la domanda fuori tema non c'è né una fonte né una risposta da controllare. Per la domanda su un dato assente dai documenti non c'è una fonte attesa.

**Set di verifica.** 8 domande nuove sugli stessi documenti (2 sul Codice, 5 su quattro gare, 1 sullo storico), committate prima del lancio e lanciate una sola volta, senza modifiche dopo: tool 8,0/8, fonte giusta 5,0/8, risposta giusta 7,0/8 secondo il controllo automatico, 6/8 a una rilettura delle risposte ([docs/verifica-risultati.md](docs/verifica-risultati.md)). Il controllo automatico conta come giusta piemonte-garanzia-provvisoria, che a una rilettura non lo è. I numeri sono in linea con quelli della griglia: le scelte fatte durante lo sviluppo reggono su domande nuove.

| Schede sulle 6 gare | |
|---|---|
| verdetti giusti | 5 / 6 |
| esiti dei requisiti giusti | 31 / 33 |

Il caso fuori settore (noleggio di erogatori d'acqua in Piemonte, per un'impresa di pulizie) chiede di giudicare se due attività diverse siano "servizi analoghi": la scheda lo segnala "con riserva" invece di "non partecipare".

**Scelte guidate dalla misura.** Ogni tecnica è stata aggiunta da sola e misurata sulla griglia (e sulle schede, quando le riguardava). Si è tenuta solo se migliorava i risultati. I numeri sono medie su 3 ripetizioni, confrontate con la versione in uso in quel momento:

| Tecnica | Misura sui nostri documenti | Decisione |
|---|---|---|
| Chunk precedente nei risultati | retrieval da 9,0 a 10,0 e risposte da 9,0 a 11,0: il passo che inizia nel chunk prima arriva insieme al risultato | **adottato** |
| Ricerca ibrida BM25 | retrieval da 9,0 a 6,7: con le query brevi dell'agente premia le parole frequenti in tutti i disciplinari | non adottata |
| Re-ranking Cohere | retrieval da 9,0 a 7,3 e costo della griglia da $0,147 a $0,199: riordina rispetto alla query dell'agente, che è troppo generica | non adottato |
| Lettura dei PDF con `pymupdf4llm` | retrieval da 10,0 a 8,0 e verdetti da 5,0 a 4,3: tabelle intere ma chunk diversi, e circa 60 s di lettura per documento | non adottata |
| Ricerca anche con la domanda dell'utente | retrieval da 10,0 a 9,0: il nome della gara nella domanda porta i passi di presentazione | non adottata |
| Specialisti in parallelo + critico per la scheda | flag "obbligatorio" giusti da 25,3 a 35,3 su 37, ma verdetti giusti da 5,0 a 3,7 su 6 e costo per gara da $0,028 a $0,079 | non adottati |
| Skill (`SKILL.md`) per la scheda | il modello non la apriva (0 su 3) e le istruzioni fisse crescevano di 125 token | non adottata |

Dettagli e numeri: [docs/griglia-risultati.md](docs/griglia-risultati.md) (ultimo giro della griglia, risposta per risposta), [docs/controllo-schede.md](docs/controllo-schede.md) (controllo a mano), [docs/note-griglia.md](docs/note-griglia.md) (ogni esperimento con i numeri prima e dopo), [docs/specialisti.md](docs/specialisti.md).

## Sicurezza

- **SQL in sola lettura.** La query scritta dal modello deve essere una sola `SELECT`, gira su una connessione SQLite aperta in sola lettura (`mode=ro`) e restituisce al massimo 50 righe ([scripts/storico.py](scripts/storico.py)).
- **Percorsi confinati.** I tool sui file accettano solo percorsi relativi alla cartella della gara: niente percorsi assoluti, e il percorso, risolti `..` e link simbolici, deve restare dentro la cartella ([scripts/file_gara.py](scripts/file_gara.py)). La CI su Linux ha trovato un caso che su Windows non si vedeva: `..\segreto.txt` su Linux era un nome di file e non una risalita. Ora `\` è sempre un separatore.
- **Upload controllato.** Il nome della gara diventa uno slug (minuscole, cifre, trattini), sono ammessi solo PDF e DOCX, al massimo 10 file da 20 MB, una gara esistente non si sovrascrive. Se l'indicizzazione o l'estrazione falliscono, cartella e chunk vengono tolti.
- **Nessun segreto nell'immagine.** `.env`, database e indice sono esclusi dall'immagine Docker ([.dockerignore](.dockerignore)). La chiave arriva solo all'avvio con `--env-file` e il container gira con un utente non root.
- **Notion: conferma imposta dal codice.** Il tool che crea le pagine richiede l'approvazione: il programma mostra l'elenco costruito dal codice (non dal modello) e procede solo con un `s` esplicito. Il modello non vede i tool del server MCP. Il codice ne usa solo quattro: lettura del database, lettura delle colonne, ricerca delle pagine esistenti, creazione di pagine. Niente modifiche o cancellazioni.

## Sviluppi futuri

- **Pubblicazione online e messa in sicurezza** (milestone 18): servirebbero login, limiti di richieste e di spesa per utente, HTTPS e segreti gestiti dal servizio cloud.
- **Storico completo con aggiornamento ogni 24 ore.** `costruisci_db.py --scarica` scarica già il CSV completo del MIT (oggi ne tiene solo il 2023). Il downloader è separato dall'app e lo storico ha una riga per CIG, quindi basta un job pianificato.
- **Numero di offerenti per gara.** Non è nel CSV del MIT: si trova nei dati di trasparenza pubblicati da ogni ente, e renderebbe più precisa la stima della concorrenza.
- **Più date per gara.** Sopralluogo e termine per i chiarimenti, da aggiungere alla scheda: le scadenze su Notion si estendono con una riga in `CAMPI_SCADENZA`.
- **Ricerca migliore su tabelle e normativa.** Lettura delle tabelle dei disciplinari come tabelle e ricerca per riferimento esatto agli articoli del Codice, da misurare su domande nuove.

## Setup

Serve Python 3.12. Le scadenze su Notion richiedono anche Node.js.

**1. Ambiente**

Windows (PowerShell):

```
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Se `Activate.ps1` viene bloccato: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

macOS / Linux:

```
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**2. Chiavi**: copia [.env.example](.env.example) in `.env` e compila:

| Variabile | |
|---|---|
| `OPENAI_API_KEY` | obbligatoria (modello ed embedding) |
| `NOTION_TOKEN`, `NOTION_DATABASE_ID` | facoltative: senza token le scadenze su Notion non si attivano (se le chiedi, l'agente dice cosa manca) e il resto funziona uguale |

**3. Storico e indice** (dalla radice della repo):

```
python scripts/costruisci_db.py            # dati/gare.db dal campione incluso, offline
python scripts/indicizza_documenti.py      # indice Chroma di gare e Codice (embedding OpenAI)
```

Le schede delle 6 gare di prova (`scheda.json`, `decisione.json`) sono già nel repository. Per rigenerarle:

```
python scripts/estrai_scheda.py                                 # scheda di ogni gara
python scripts/scheda_decisione.py --gara pulizie-villoresi     # scheda "partecipare o no" di una gara
```

**4. Uso**

```
python scripts/chat.py --sessione <nome>                              # chat su documenti, Codice e storico
python scripts/chat.py --sessione <nome> --gara pulizie-villoresi     # chat su una gara
uvicorn api:app --app-dir scripts                                     # API e pagina web su http://127.0.0.1:8000
```

Le gare disponibili sono le cartelle di [dati/gare/](dati/gare/). La chat salva la conversazione in `dati/sessioni.db`: con lo stesso `--sessione` riprende da dove era rimasta. Riga vuota o `esci` per uscire.

**Scadenze su Notion** (facoltativo):
1. crea un'integrazione interna su notion.so/profile/integrations e copia il token;
2. crea un database con una colonna titolo, una colonna di tipo data e, se vuoi, una colonna `Tipo` (selezione o testo);
3. dal menu `...` del database, *Connessioni*, aggiungi l'integrazione;
4. metti nel `.env` il token e l'ID del database (la stringa di 32 caratteri nel link, prima di `?v=`).

Funziona dalla CLI con `--gara`: non dalla pagina web né dal container, che non ha Node.js.

**Con Docker** (serve solo il `.env` con `OPENAI_API_KEY`):

```
docker build -t copilota-gare .
docker run --rm --env-file .env -p 8000:8000 -v copilota-stato:/app/stato copilota-gare
```

Poi apri http://127.0.0.1:8000. Al primo avvio il container costruisce storico e indice (qualche minuto). Il volume `copilota-stato` li conserva, insieme alle sessioni della chat, quindi gli avvii successivi partono in pochi secondi. Le gare caricate dalla pagina restano nel container e si perdono quando viene eliminato.

## Test, CI e costi

```
pytest
```

I test non chiamano servizi esterni: modello, embedding, Notion e server MCP sono sostituiti da versioni finte. A ogni push la CI ([.github/workflows/ci.yml](.github/workflows/ci.yml)) installa le dipendenze, lancia `pytest` e costruisce l'immagine Docker. La griglia con il modello vero ha un workflow manuale a parte ([.github/workflows/griglia.yml](.github/workflows/griglia.yml)), che usa il secret `OPENAI_API_KEY` del repository.

Costi tipici, misurati sui report:

| | Costo |
|---|---|
| una domanda in chat | circa $0,003 |
| una scheda "partecipare o no" (`gpt-4.1`) | in media $0,028 |
| un giro della griglia (17 domande) | circa $0,05; con 3 ripetizioni $0,148 |

## Dati e licenze

- **Storico delle gare**: esiti di gara 2023 dalla Banca Dati SCP del Ministero delle Infrastrutture e dei Trasporti ([dati.mit.gov.it](https://dati.mit.gov.it)), licenza [CC-BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.it). Nel repository c'è un campione ([dati/campione_esiti.csv](dati/campione_esiti.csv)) da cui si costruisce `gare.db`. Sono escluse le colonne con nomi e codici fiscali di aggiudicatari e responsabili del procedimento.
- **Codice dei contratti pubblici**: D.Lgs. 36/2023 ([dati/normativa/](dati/normativa/)), atto normativo pubblico.
- **Gare di prova**: bandi, disciplinari e capitolati pubblicati dalle stazioni appaltanti, tenuti come pubblicati ([dati/gare/](dati/gare/)).
- **Profilo azienda**: azienda inventata, nessun dato reale.

## Struttura del repo

```
aikit/             libreria del corso: loader, chunking, embedding, vectorstore, client LLM
dati/
  gare/<gara>/     documenti, scheda.json e decisione.json di ogni gara di prova
  normativa/       Codice dei contratti
  campione_esiti.csv, profilo_azienda.md, griglia.json, controllo_schede.json
docs/              piano del progetto, risultati della griglia, controllo delle schede, esperimenti
scripts/
  costruisci_db.py, indicizza_documenti.py, estrai_scheda.py   dati, indice, scheda gara
  chat.py, storico.py, file_gara.py                            agente e tool
  decisione.py, scheda_decisione.py                            scheda "partecipare o no"
  notion_scadenze.py                                           scadenze su Notion (MCP)
  api.py                                                       API FastAPI
  valuta.py, valuta_schede.py                                  valutazione
web/               pagina web
tests/             test pytest
docker/, Dockerfile, .github/workflows/
```
