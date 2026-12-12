# Copilota gare d'appalto — Piano del progetto

Progetto finale del corso AI Engineering (Boolean). Questo documento raccoglie idea, vincoli, decisioni, priorità, milestone, criticità e le regole di qualità del codice. È la fonte di riferimento del progetto.

Lo stato di avanzamento (Da fare / In corso / Fatto) si segue nel foglio "Progetto finale – Copilota gare d'appalto": https://claude.ai/artifact/73iR7QYK41B74i8PXWKzBZ

---

## 1. L'idea

Un assistente AI che fa da "ufficio gare" per una piccola o media impresa che partecipa a gare d'appalto pubbliche.

Le pubbliche amministrazioni comprano lavori, servizi e forniture tramite gare (regole: Codice dei contratti pubblici, D.Lgs. 36/2023). Ogni gara pubblica bando, disciplinare e capitolato: documenti lunghi, burocratici, con requisiti sparsi e scadenze rigide. Una PMI deve capire in fretta se ha i requisiti e se conviene partecipare, ma raramente ha un ufficio dedicato e non analizza mai lo storico delle gare simili, che pure è pubblico.

L'assistente:

1. **Estrae una scheda strutturata** dal bando e dal disciplinare (PDF): CIG, stazione appaltante, CPV, regione, importo, scadenze, criterio di aggiudicazione, requisiti, documenti richiesti.
2. **Risponde a domande** sul bando e sul Codice dei contratti, citando la fonte.
3. **Confronta la gara con lo storico**: ribasso medio e importi delle gare simili (stessa divisione CPV e regione). Il numero medio di offerenti è un'aggiunta opzionale.
4. **Produce una scheda "partecipare o no?"**: requisiti posseduti e mancanti, rischi, competitività, confrontando gara, storico e profilo dell'azienda.
5. **(Opzionale) Organizza il lavoro**: crea su Trello o Notion le attività con le scadenze della gara.

Frase per il CV: "Un assistente AI che aiuta le PMI a leggere i bandi pubblici e a decidere se partecipare, basato sugli open data di ANAC e MIT."

---

## 2. Vincoli e modalità di consegna

- **Repo personale** su GitHub, dal proprio account, privata. I docenti del corso si aggiungono come collaboratori (Settings → Collaborators) a nucleo concluso.
- **Il file `.env` con la chiave non va mai nella repo**: nel `.gitignore` prima del primo commit.
- **Tempo a disposizione**: circa 6 giorni da 8 ore (~48 ore). Non è legato alle ore in aula.
- **Consegna, non presentazione**: si consegna solo la repo su GitHub. Nessuna presentazione dal vivo e nessun PDF o slide. Il README finale fa anche da presentazione scritta del progetto, oltre a contenere le istruzioni di setup.
- **Portata**: è un progetto per il corso. Deve funzionare bene su una quantità di dati limitata, non su tutto lo storico nazionale.
- **Stack del corso** (da rispettare, versioni fissate): Python >= 3.10, `openai`, `openai-agents==0.22.3`, `chromadb`, `pydantic`, `rank-bm25`, `cohere`, `pypdf`, `python-docx`, `beautifulsoup4`, `markdown-it-py`, `mcp`, `pytest`, `python-dotenv`. Base di partenza: la libreria del corso `aikit` (loader, chunk, embeddings, vectorstore, client LLM).

---

## 3. Regola delle priorità

Obiettivo: un ottimo progetto, non un elenco di tutti gli argomenti del corso. Ogni tecnologia è classificata così:

1. Essenziale per il funzionamento, indipendentemente dallo sforzo -> **si fa**
2. Non essenziale, sforzo basso o medio, aggiunge funzionalità davvero utili -> **si fa**
3. Non essenziale, sforzo basso, utile solo in contesti specifici -> **si fa**
4. Non essenziale, funzionalità di nicchia o quasi inutili -> escluso
5. Inutile per il funzionamento -> escluso
6. Concetto teorico non implementabile -> escluso

Nelle milestone le priorità 1, 2 e 3 diventano **Necessario**, **Secondario** e **Opzionale**. Ordine di lavoro: prima tutto il Necessario (il nucleo), poi il Secondario se resta tempo, infine l'Opzionale.

---

## 4. Tecnologie

| Tecnologia | Lezione | Ruolo nel progetto | Priorità |
|---|---|---|---|
| Caricamento PDF, DOCX, HTML (loader `aikit`) | M2 L4 | lettura di bandi e allegati | 1 |
| Pulizia del testo e chunking | M2 L5, L10 | preparazione dei documenti | 1 |
| Structured output, Pydantic | M1 L7, M2 L13-14 | scheda gara estratta e validata | 1 |
| Embeddings e Chroma | M2 L7, L9 | indice di bandi e Codice | 1 |
| RAG con citazioni | M3 L1-2 | risposte con la fonte | 1 |
| Tool `query_db` su SQLite | M3 L8-9 | domande sullo storico | 1 |
| Agents SDK con tool | M3 L10 | l'assistente sceglie la fonte | 1 |
| Sessioni | M3 L11 | la chat ricorda la gara | 1 |
| Memoria su file: profilo azienda | M4 L13 | requisiti dell'azienda | 1 |
| Griglia di valutazione e debugging RAG | M3 L6, L12 | verificare che le risposte siano giuste | 1 |
| API FastAPI e frontend (provvisorio) | M5 L1-3 | interfaccia per usare e mostrare l'app | 1 |
| Ricerca ibrida BM25 | M3 L4 | riferimenti esatti (CIG, articoli) | 2 |
| Re-ranking Cohere | M3 L5 | passaggi migliori | 2 |
| Token e costi | M2 L2-3 | costo per gara analizzata | 2 |
| Agente su cartella (elenca, cerca, leggi) | M4 L4 | esplora tutti gli allegati | 2 |
| Specialisti in parallelo e critico | M4 L11-12 | scheda più accurata | 2 |
| Async (`asyncio.gather`) | M1 L8, M4 L11 | specialisti in parallelo | 2 |
| Test automatici (`pytest`) | M4 L2 | affidabilità | 2 |
| Docker, CI, deploy, security (provvisori) | M5 L4-8 | app avviabile, verificata, pubblica | 2 |
| Skill (`SKILL.md`) | M4 L7 | procedura della scheda | 3 |
| MCP con Trello o Notion | M4 L8 | scadenze come attività | 3 |
| `pymupdf4llm` (riserva) | M1 Sessione 2 | solo se le tabelle si leggono male | 3 |

**Esclusi** (priorità 4-6): tool che esegue codice (le statistiche le fa già `query_db` in SQL), handoff tra agenti (non c'è niente da smistare), Ollama ed embeddings locali (servono solo per la privacy, i bandi sono pubblici), hook del coding agent e `AGENTS.md` come funzionalità (sono metodo di sviluppo, non prodotto), concetti di harness, panoramica GenAI, AI project management (da verificare quando si studia il Modulo 5).

Il Modulo 5 non è ancora stato studiato: le voci relative sono provvisorie e si ricontrollano quando arriva.

---

## 5. Dati

| Fonte | Contenuto | Come si prende | Dove finisce |
|---|---|---|---|
| ANAC open data (OCDS) e MIT banca dati SCP (bandi, esiti) | storico gare: oggetto, settore, CPV, regione, importi, ribasso | script di download e filtro | SQLite `gare.db` (`query_db`) |
| Portali delle stazioni appaltanti | 5-8 gare di prova (bando, disciplinare, capitolato) | a mano, una cartella per gara: `dati/gare/<CIG o nome>/` | cartelle + Chroma |
| Bandi dell'utente | gara da analizzare | upload dall'app | cartella della gara + Chroma |
| Codice dei contratti (D.Lgs. 36/2023) | testo normativo | a mano, una volta | Chroma |
| Profilo azienda | azienda finta: fatturato, certificazioni, settori | scritto a mano | file letto dall'assistente |

Licenza dei dati MIT: CC-BY 4.0, da citare nel README.

---

## 6. Decisioni prese

1. **Dati limitati per il corso.** Una fetta piccola: 1-2 categorie, 1-2 anni, qualche migliaio di righe. Nella repo va un campione di poche centinaia di righe; il database completo resta nel `.gitignore`.
2. **Architettura pronta per crescere.** Il downloader è separato dall'app e deduplica sul CIG. In futuro si potrà passare a "download completo una volta + aggiornamento ogni 24 ore" senza toccare il resto, che legge solo il database. (Le fonti si aggiornano circa una volta al mese, quindi un job giornaliero spesso non troverà novità: è normale.)
3. **Chiave di aggancio gara <-> storico: CPV + regione.** La tabella dello storico ha `cpv`, `cpv_divisione` (prime 2 cifre) e `regione`. L'estrazione ricava CPV e regione dal bando. Il confronto usa la divisione (2 cifre) per trovare abbastanza gare simili. Se il CPV non si legge, si ripiega su lavori/servizi/forniture + regione.
4. **Competitività basata su ribasso medio e importi.** Il numero di partecipanti non è nel CSV unico: sta nei dataset di trasparenza pubblicati da ogni ente. Resta un'aggiunta opzionale.
5. **Estrazione a due livelli.** Campi affidabili in modo rigido (CIG, stazione appaltante, CPV, regione, importo base, scadenza, criterio); requisiti come lista best-effort.
6. **Codice dei contratti spezzato per articolo**, con il numero dell'articolo nei metadati, perché le citazioni siano precise.
7. **SQL del modello in sola lettura**: connessione read-only, solo `SELECT`, numero di righe limitato.
8. **Dati personali.** Dal dataset strutturato dello storico si escludono le colonne con nomi e codici fiscali di aggiudicatari e RUP: è un dato aggregato e massivo. I documenti pubblici delle gare (bandi, disciplinari, capitolati) si tengono invece come pubblicati, anche se citano il RUP per nome: sono atti pubblici ufficiali e il RUP vi compare in veste istituzionale.
9. **Test minimi già alle milestone 4 e 7**, non solo alla 9.
10. **BM25 e re-ranking si aggiungono uno alla volta**, misurando sulla griglia, e si tengono solo se migliorano.
11. **Le medie dello storico sono indicative**: gli esiti coprono solo una parte delle gare, e va detto nelle risposte e nel README.

---

## 7. Milestone

| # | Milestone | Priorità | Difficoltà | Fatto quando | Stato finale |
|---|---|---|---|---|---|
| 0 | Setup della repo | Necessario | Facile | La repo esiste su GitHub (privata) e il README dice cosa farà il progetto. | **Fatta.** Repo su GitHub con README. |
| 1 | Dati dello storico gare | Necessario | Media | Un comando ricostruisce `gare.db`; una SELECT a mano filtrata per `cpv_divisione` e `regione` dà risultati sensati. | **Fatta.** `costruisci_db.py` costruisce `gare.db` dal campione (718 gare del 2023) o dal CSV completo del MIT. |
| 2 | Gare di prova e profilo azienda | Necessario | Facile | Le cartelle delle gare esistono e il profilo azienda è scritto. | **Fatta.** 6 gare di prova (una fuori settore) e profilo dell'azienda finta. |
| 3 | Indicizzazione dei documenti | Necessario | Media | Una ricerca sulla collection restituisce chunk pertinenti, con il nome del file. | **Fatta.** Indice Chroma di gare e Codice (un chunk per articolo), con file e chunk nei metadati. |
| 4 | Estrazione della scheda gara | Necessario | Media | Su tutte le gare di prova la scheda è valida, i campi affidabili sono giusti e il CPV estratto trova gare simili nello storico. | **Fatta.** Scheda validata con Pydantic su tutte le gare; CPV e regione agganciano lo storico, con ripiego se il CPV manca. |
| 5 | Agente base con RAG e sessioni | Necessario | Media | Una domanda sul bando cita il chunk giusto; chiusa e riaperta la chat, l'agente ricorda la gara. | **Fatta.** Agente con `cerca_documenti`, citazioni e sessioni SQLite. |
| 6 | Tracciamento dei costi | Secondario | Facile | Ogni risposta mostra quanto è costata. | **Fatta.** Costo per risposta e per sessione (modello + embedding). |
| 7 | Tool `query_db` sullo storico | Necessario | Media | Una domanda sullo storico dà lo stesso numero di una SELECT scritta a mano. | **Fatta.** `query_db` in sola lettura e `gare_simili`. |
| 8 | Griglia di valutazione | Necessario | Facile | 10-15 domande con risposta vera, strada presa ed esito. | **Fatta.** 17 domande, 3 ripetizioni a temperatura 0, controlli automatici senza LLM giudice. |
| 9 | Test automatici | Secondario | Facile | `pytest` passa con un comando. | **Fatta.** `pytest` con servizi finti, eseguito dalla CI. |
| 10 | Ricerca migliore: BM25 e re-ranking | Secondario | Media | La griglia migliora rispetto alla milestone 8. | **Fatta.** BM25 e re-ranking scartati perché peggioravano il retrieval (6,7 e 7,3 su 15, da 9,0); tenuto il chunk precedente (retrieval 10,0, risposte 11,0). |
| 11 | Agente su cartella | Secondario | Facile | Una domanda su un allegato non indicizzato trova la risposta leggendo il file. | **Fatta.** Tool di sola lettura sulla cartella della gara; le due domande sugli allegati passano 3/3. |
| 12 | Scheda partecipare o no | Necessario | Media | Su 3 gare di prova la scheda è coerente con un controllo fatto a mano. | **Fatta.** Verdetto in codice; 3/3 sulle gare del controllo a mano, 5/6 sulle 6 gare. |
| 13 | Più agenti: specialisti e critico | Secondario | Difficile | La scheda è migliore della milestone 12 sulle stesse gare, a un costo misurato. | **Scartata.** Nessuna versione batteva la baseline: verdetti da 5,0/6 a 3,0-5,0/6, costo per gara da $0,028 a $0,056-0,092. |
| 14 | Skill della scheda | Opzionale | Facile | L'agente apre la skill solo quando serve (si vede nella traccia). | **Scartata.** `gpt-4.1-mini` non apriva mai la skill (0/3) e le istruzioni fisse crescevano di 125 token. |
| 15 | MCP con Trello o Notion | Opzionale | Media | Dopo il sì dell'utente, sulla bacheca compaiono le schede con le date giuste. | **Fatta** con Notion: conferma imposta dal codice, risposta fissa dopo il no, niente doppioni; pagina creata su un database reale. Il giro dalla chat con il modello va riprovato quando c'è credito OpenAI. |
| 16 | API e frontend (M5, provvisorio) | Necessario | Media | Tutto il flusso si usa dal browser, in locale. | **Fatta.** API FastAPI e pagina web in locale, con caricamento di gare nuove. |
| 17 | Docker e CI (M5, provvisorio) | Secondario | Media | L'app parte con un comando Docker e la CI è verde. | **Fatta.** Immagine Docker con volume per lo stato; CI con `pytest` e build dell'immagine. |
| 18 | Deploy e security (M5, provvisorio) — **rinviata** | Secondario | Difficile | L'app risponde da un indirizzo pubblico senza esporre le chiavi. Rinviata: vedi sotto. | **Rinviata.** La chiave OpenAI è quella del corso: un'app pubblica la esporrebbe (vedi sotto). |
| 19 | README finale (setup + presentazione scritta) | Necessario | Facile | Un estraneo capisce, installa e avvia il progetto leggendo solo il README; i docenti sono aggiunti come collaboratori. | **In chiusura.** README finale scritto; restano la revisione e i docenti come collaboratori. |

La priorità dice cosa si può tagliare se il tempo stringe, non l'ordine: le milestone si fanno in ordine di numero, saltando le Secondarie e Opzionali se serve.

**Milestone 18 rinviata (sviluppo futuro).** La chiave OpenAI è quella del corso: un'app pubblica permetterebbe a chiunque di spenderla, e la security serve soprattutto quando l'app è online. Il progetto si consegna in locale (anche con Docker, milestone 17); deploy e security restano come sviluppo futuro.

---

## 8. Criticità e come le gestiamo

| Criticità | Gravità | Gestione |
|---|---|---|
| Numero di offerenti non disponibile nel CSV unico | Alta | competitività su ribasso e importi (decisione 4) |
| Aggancio tra gara caricata e storico | Alta | CPV + regione, con ripiego (decisione 3) |
| Ordine di sviluppo e Modulo 5 da studiare | Media | ~48 ore bastano per il Necessario e gran parte del Secondario; il Modulo 5 (16-18) resta in coda e provvisorio |
| Chunking del Codice | Media | spezzato per articolo (decisione 6) |
| Estrazione dei requisiti ambiziosa | Media | schema a due livelli (decisione 5) |
| SQL generato dal modello | Media | sola lettura, solo SELECT (decisione 7) |
| Dati personali nel campione | Media | colonne ridotte, niente CF (decisione 8) |
| Test scritti tardi | Media | test minimi alle milestone 4 e 7 (decisione 9) |
| BM25 e re-ranking dati per scontati | Bassa | aggiunti uno alla volta e misurati (decisione 10) |
| Storico incompleto | Bassa | medie dichiarate come indicative (decisione 11) |

---

## 9. Qualità del codice e istruzioni per il coding agent

Il codice deve essere scritto bene e seguire le best practices: è un criterio di qualità del progetto, non un extra.

### I 4 fondamenti (regole di lavoro sul codice)

1. **Prima di scrivere codice.** Non fare supposizioni silenziose: dichiarare esplicitamente ogni assunzione. Se la richiesta è ambigua, chiedere chiarimenti prima di procedere invece di scegliere un'interpretazione arbitraria. Se ci sono più interpretazioni ragionevoli, presentarle tutte. Segnalare trade-off rilevanti o alternative più semplici.
2. **Semplicità prima di tutto.** Implementare il minimo necessario per la richiesta, senza feature speculative, astrazioni premature, configurabilità o infrastruttura non richieste. Preferire la soluzione più semplice quando esiste.
3. **Modifiche chirurgiche.** Modificare solo ciò che serve per la richiesta, senza refactoring, cleanup, cambi di formattazione o commenti o "miglioramenti" non richiesti. Non eliminare codice esistente ritenuto inutile senza prima segnalarlo. Ogni modifica deve essere riconducibile direttamente alla richiesta.
4. **Esecuzione orientata all'obiettivo.** Chiarire il risultato atteso prima di modificare, definire criteri di successo verificabili quando possibile, verificare concretamente dopo la modifica che il problema sia risolto. Per i bug riproducibili, riprodurre il problema prima della correzione e confermare che il test passi dopo.

### Best practices specifiche del progetto

- Rispettare lo stack e le versioni fissate del corso; non aggiungere dipendenze non richieste.
- Riusare `aikit` (loader, chunk, embeddings, vectorstore, client LLM) invece di riscrivere ciò che esiste già.
- Type hints sulle funzioni pubbliche; nomi chiari; funzioni piccole con una sola responsabilità.
- Configurazione e segreti solo dal `.env` (via `python-dotenv`). Mai chiavi nel codice o nei commit.
- Downloader dei dati separato dall'app; l'app legge solo il database.
- SQL generato dal modello in sola lettura (solo `SELECT`).
- Test con `pytest`. Per un bug: prima un test che lo riproduce, poi la correzione.
- Gestione esplicita degli errori (niente `except: pass`), con messaggi utili.
- Commit piccoli e messaggi chiari.
- Nel `.gitignore`: `.env`, `gare.db`, cache, e qualsiasi dato personale.
