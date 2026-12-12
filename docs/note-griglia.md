# Note per la griglia di valutazione (milestone 8)

Domande candidate emerse dalle prove della chat alle milestone 5 e 7 (`scripts/chat.py`,
`gpt-4.1-mini`). Per ognuna: la risposta vera, verificata sui documenti, e il problema osservato.

| # | Domanda | Risposta vera | Problema osservato |
|---|---------|---------------|--------------------|
| 1 | Villoresi (`--gara pulizie-villoresi`): qual è la scadenza per le offerte? | 20/06/2024 ore 12:00 (disciplinare, tabella "Caratteristiche della procedura") | La ricerca non recupera la tabella del disciplinare (chunk `pulizie-villoresi-disciplinare-005`, fuori dai primi 10): la data è presa dalla scheda. |
| 2 | Villoresi: quali requisiti di fatturato chiede? | Nessun requisito di fatturato. Requisito economico-finanziario: polizza RC con massimale annuo di almeno € 500.000 (par. 1.6 b); poi iscrizione al registro delle imprese (idoneità) e 2 servizi analoghi nel triennio (capacità tecnica) | L'agente classifica l'iscrizione al registro come requisito economico-finanziario (è di idoneità professionale) e non cita la polizza RC. |
| 3 | Cos'è il soccorso istruttorio? | Art. 101 del Codice (anche disciplinare di Villoresi, par. 1.1.10) | L'agente aggiunge un dettaglio dubbio sull'"anonimato". |
| 4 | Quali sono i requisiti di ordine generale? | Artt. 94-98 del Codice | La ricerca restituisce l'art. 100 (requisiti di ordine speciale). |
| 5 | Villoresi: requisiti di fatturato (prima versione, ricerca senza filtro per gara) | Nessuno (vedi #2) | Il fatturato di Villoresi viene confuso con quello della Reggia di Caserta (€ 1.250.000). Risolto con il filtro per gara in `cerca_documenti`; da tenere come test di regressione. |
| 6 | Quante gare di pulizia (divisione CPV 90) ci sono in Lombardia nel 2023 e qual è il ribasso medio? (milestone 7) | 40 gare, 18 con ribasso noto, ribasso medio 13,61% (storico del campione) | Numeri giusti e numero di gare indicato, ma non dice che la media è indicativa (decisione 11). |
| 7 | `--gara pulizie-sportesalute-er`: com'è andata in gare simili? (milestone 7) | Ripiego servizi + Emilia-Romagna: 66 gare, 55 con ribasso, media 7,80%, 26 a ribasso 0 | Dichiara il ripiego, ma con molti ribassi a 0 non segnala che le medie mescolano procedure competitive e affidamenti diretti. |

## Problemi noti

Emersi dalla griglia dopo le correzioni (commit 3166bfd); risultati in `docs/griglia-risultati.md`.

- **caserta-certificazioni**: la ISO 9001 sta nel chunk `manutenzione-pulizia-reggia-caserta-disciplinare-050`, ma viene recuperato il 051 → risolto alla milestone 10: la ricerca restituisce anche il chunk precedente di ogni risultato.
- **villoresi-scadenza**: la tabella "Caratteristiche della procedura" nel chunk `pulizie-villoresi-disciplinare-005` non viene recuperata → milestone 10.
- **regressione-fatturato-senza-gara**: le fasce di iscrizione al registro vengono lette come requisiti di fatturato → da verificare con il critico (milestone 13).
- Ricerche ripetute identiche (fino a 6 volte nella stessa risposta) → da limitare con il critico/orchestrazione, milestone 13.
- Il controllo del retrieval in `valuta.py` conta solo i chunk restituiti da `cerca_documenti`: se l'agente legge lo stesso documento con `leggi_file` risulta un falso negativo (es. **sicilia-certificazioni**, che legge il disciplinare con `leggi_file` e risponde bene) → sistemato in `valuta.py` (milestone 10, passo 0): conta anche la lettura dello stesso documento con i tool sui file.
- L'agente aggiunge il nome della gara alla query di `cerca_documenti` anche con `--gara`, dove il filtro è già fisso, e questo peggiora il recupero → milestone 10/13.
- Scheda decisione, **pulizie-sportesalute-er**: gli obblighi di esecuzione del capitolato vengono segnati come requisiti obbligatori (anche con gpt-4.1). Non cambia il verdetto perché sono tutti "da verificare" → specialista normativo / critico, milestone 13.
- Scheda decisione, **forniture-erogatori-piemonte**: verdetto sbagliato nella maggioranza dei lanci in tutte le versioni provate alla milestone 13 ("con riserva" invece di "non partecipare"). Il modello prende i servizi di pulizia del profilo come "servizi analoghi" al noleggio di erogatori e li segna da verificare invece che mancanti; anche l'iscrizione al Registro "per attività pertinenti" risulta posseduta. Limite noto: "servizi analoghi" tra settori diversi è un caso di giudizio difficile; il controllo sul settore (CPV) proposto alla milestone 13 porterebbe al massimo a "con riserva".
- Scheda decisione, **verdetti e flag si compensano**: la scheda della milestone 12 arriva a 5/6 verdetti giusti con solo 25/37 flag obbligatorio giusti. Con i flag corretti (prova della milestone 13) i verdetti peggiorano, perché le regole del verdetto sono state tarate insieme ai flag sbagliati: per esempio Sport e Salute risulta "con riserva" proprio perché gli obblighi di esecuzione sono segnati obbligatori e da verificare. Correggere i flag richiede di rivedere anche le regole (es. requisiti di partecipazione non trovati nei documenti).
- **villoresi-non-nei-documenti**: la risposta giusta "non è stato trovato" non passa il controllo, perché non è tra le formule di "non trovato" della griglia (falso negativo del controllo sulla risposta, non della ricerca) → sistemato: `valuta.py` riconosce le formule di "non trovato" per famiglia. Baseline della milestone 10 ricalcolata sulle stesse risposte: risposta 9,0/16.

## Milestone 10: prove sulla ricerca

Ogni prova si misura con la griglia (3 ripetizioni) contro la baseline della milestone 10
(commit d0a9fc6: tool 15,3/17, retrieval 9,0/15, risposta 9,0/16). La risposta 9,0 è ricalcolata
sulle stesse risposte dopo la correzione del controllo di "non trovato" (commit aeaaa7b); il primo
calcolo dava 8,7 perché la risposta giusta di villoresi-non-nei-documenti non era riconosciuta in una
delle 3 ripetizioni.

**BM25 ibrido: scartato.** Schema della lezione M3 L04: `rank-bm25` (`BM25Okapi`) sui testi
della collection con gli stessi filtri, tokenizzazione italiana (parole vuote, numeri composti
interi e a pezzi, "art. 100" → `art100`), 10 candidati per ricerca fusi con RRF (60). Risultato:
tool 15,0, retrieval **6,7** (da 9,0), risposta **7,0** (da 8,7: misura fatta prima del commit
aeaaa7b, con il vecchio controllo di "non trovato").
- Peggiorate: villoresi-fatturato (retrieval e risposta da 3/3 a 0/3: con "requisiti fatturato"
  BM25 porta in alto i chunk 034-036, le regole per i raggruppamenti dove "requisiti" si ripete, al
  posto del 030), regressione-fatturato-senza-gara (retrieval da 3/3 a 0/3, stessa causa),
  soccorso-istruttorio (retrieval da 3/3 a 0/3: "soccorso istruttorio" compare in tutti i
  disciplinari, che superano l'art. 101 del Codice).
- Migliorata: ordine-generale (retrieval da 0/3 a 3/3: entra l'art. 95).
- Invariate le altre domande delle note: villoresi-scadenza, villoresi-criterio (prezzo fisso) e
  caserta-certificazioni restano 0/3.
- Causa: le query dell'agente sono poche parole generiche, frequenti nei disciplinari; BM25
  premia la frequenza di quelle parole più del contenuto. I riferimenti esatti (CIG, articoli)
  li trova già la ricerca semantica o l'agente con i tool sui file.
- Non tarato apposta: dare pesi diversi alle due liste, o usare BM25 solo per le query con
  riferimenti esatti, vorrebbe dire scegliere i parametri guardando le domande della griglia,
  cioè tarare sulla griglia (contro la decisione 10: si aggiunge e si misura, si tiene solo se
  migliora).
- Pista futura: l'unico guadagno (ordine-generale, l'art. 95 che entra nei risultati) dice che
  BM25 aiuta sui riferimenti normativi; da riprovare con domande nuove, non della griglia.

**Re-ranking Cohere: scartato.** Schema della lezione M3 L05: 20 candidati dalla ricerca semantica,
riordinati da Cohere `rerank-v3.5` (multilingue), restituiti i primi 5. Baseline ricalcolata
(commit aeaaa7b): tool 15,3, retrieval 9,0, risposta 9,0. Con il re-ranking, giro pulito
(nessuna ricerca ripiegata sull'ordine semantico, contate da `valuta.py`): tool 15,3, retrieval
**7,3**, risposta 9,0; costo della griglia da $0,147 a $0,199.
- Peggiorate: villoresi-fatturato (retrieval e risposta da 3/3 a 0/3: con "requisiti fatturato"
  Cohere mette davanti l'art. 100 del Codice e i chunk 031/034/037 al posto del 030, e la risposta
  perde la polizza RC), soccorso-istruttorio (retrieval da 3/3 a 0/3: i paragrafi dei disciplinari
  sul soccorso istruttorio superano l'art. 101 del Codice; la risposta resta giusta).
- Migliorate: caserta-importo (retrieval da 0/3 a 1/3, solo nella ripetizione che usa il tool);
  caserta-certificazioni (risposta da 0/3 a 3/3, ma non per la ricerca: il chunk 050 continua a non
  essere recuperato).
- Invariate le altre domande delle note: villoresi-scadenza, villoresi-criterio (prezzo fisso) e
  ordine-generale restano 0/3 sul retrieval.
- Causa comune con BM25: le query dell'agente sono di due o tre parole generiche ("requisiti
  fatturato", "soccorso istruttorio"); il reranker sceglie i passi più pertinenti a quelle parole,
  non alla domanda dell'utente, e i paragrafi generici dei disciplinari o del Codice battono il
  passo atteso. Il collo di bottiglia sembra la query, non l'ordinamento → da riprendere con la
  riscrittura della query o con il critico (milestone 13).

**Conclusione comune a BM25 e re-ranking.** Il limite della ricerca è la query dell'agente (poche
parole generiche, frequenti in tutti i disciplinari e nel Codice), non il modo di ordinare i
risultati: sia BM25 sia il re-ranking riordinano bene rispetto a quelle parole, e peggiorano proprio
le domande in cui la query è più generica. Pista per la milestone 13: riscrittura della query
(usare la domanda dell'utente, o espanderla) o un critico che controlli se i passi rispondono.

**Chunk precedente nei risultati: tenuto.** `chat.cerca` restituisce ogni risultato preceduto dal
chunk che lo precede nello stesso documento (stesso file della gara, o stesso articolo del Codice),
senza duplicati e nell'ordine del documento; il controllo del retrieval conta anche questi chunk.
Risultato: tool 15,0, retrieval **10,0** (da 9,0), risposta **11,0** (da 9,0); costo medio per
risposta $0,0029 come prima ($0,148 la griglia, contro $0,147).
Il guadagno sulle risposte (9,0 → 11,0) non dipende dal cambio della metrica di retrieval: il
controllo della risposta guarda solo i fatti nel testo della risposta, non i chunk restituiti.
- Migliorate: caserta-certificazioni (retrieval e risposta da 0/3 a 3/3: il chunk 050 con la ISO
  9001 arriva come precedente del 051), regressione-fatturato-senza-gara (risposta da 0/3 a 3/3).
- Oscillazione nota: caserta-importo sul tool (da 1/3 a 0/3: risponde dalla scheda senza tool).
- Invariate le altre domande delle note: villoresi-scadenza, villoresi-criterio (prezzo fisso) e
  ordine-generale restano 0/3.
- Schede decisione rilanciate sulle 3 gare di prova: verdetti ed esiti dei requisiti invariati.

## Milestone 13: specialisti e critico per la scheda decisione

Piano in `docs/specialisti.md`, controllo a mano e attesi in `docs/controllo-schede.md` e
`dati/controllo_schede.json`, conteggi con `scripts/valuta_schede.py`: 3 lanci × 6 gare per ogni
versione, medie dei 3 lanci. Soglie: verdetti 6/6, esiti ≥ 31/33, flag ≥ 33/37, fonti non
pertinenti ≤ 1, costo ≤ $0,12 e tempo ≤ 45 s per gara.

**Scartata.** Nessuna versione supera le soglie e tutte peggiorano la baseline su verdetti o esiti;
il codice è stato tolto e le schede (`decisione.json`) restano quelle della milestone 12.

| Versione | Verdetti | Esiti | Flag | Fonti non pertinenti | Costo per gara | Tempo per gara |
|---|---|---|---|---|---|---|
| Baseline (milestone 12, gpt-4.1) | 5,0/6 | 31,0/33 | 25,3/37 | 3,0 | $0,028 | 19,5 s |
| 1° prova: requisiti + normativo + economico (con commento) + critico largo | 5,0/6 | 30,3/33 | 35,7/37 | 2,7 | $0,092 | 23,3 s |
| A: requisiti + normativo, economico solo codice | 3,0/6 | 28,3/33 | 34,7/37 | 2,0 | $0,056 | 22,3 s |
| B: A + critico ristretto alle fonti, revisione decisa dal codice | 3,7/6 | 29,0/33 | 35,3/37 | 2,3 (+0,7 assenti) | $0,079 | 26,5 s |

Flag obbligatorio giusti per tipo atteso (baseline → A → B): requisito di partecipazione 22,7 →
22,7 → 23,0 su 23; obbligo di esecuzione 0,7 → 8,0 → 8,3 su 9; regola di gara 1,0 → 3,0 → 3,0
su 4; elemento premiante 1 su 1 in tutte.

- **Il normativo funziona sui flag** (da 25 a 35 su 37: gli obblighi di esecuzione di Sport e
  Salute e Sicilia e le regole di gara di Firenze non sono più obbligatori), **ma i verdetti
  peggiorano** per due voci tipizzate male in modo stabile:
  - Villoresi, "requisiti cumulativi in caso di partecipazione aggregata" → requisito di
    partecipazione (la baseline lo dava non obbligatorio): da verificare, quindi "con riserva"
    invece di "partecipare" in tutti i lanci di A e B;
  - Sport e Salute, "idoneità tecnico-professionale" → requisito di partecipazione e posseduto:
    con le altre voci correttamente obblighi di esecuzione non resta nulla da verificare e la
    regola "documentazione incompleta" non scatta, quindi "partecipare" (3 lanci su 3 in A).
    La baseline dava "con riserva" per il motivo sbagliato (sei obblighi segnati obbligatori).
- **Esiti**: in A la Reggia di Caserta perde SA 8000 e ISO 27001 mancanti (diventano da verificare)
  in 2 lanci su 3; in Sport e Salute "personale con rapporto subordinato" passa a posseduto.
- **Critico**: la prima versione (largo) spingeva la revisione a cambiare esiti giusti (Firenze,
  servizi analoghi da posseduto a da verificare); quello ristretto alle fonti non corregge le
  fonti non pertinenti note (Villoresi 034 e 107 restano in tutti i lanci) e in 2 casi le toglie.
- **Commento economico** generato dal modello: scartato dal controllo "solo numeri dal codice"
  in 16 lanci su 18 (cita nomi di certificazioni, soglie dei passi, dati del profilo); tolto.
- **Piemonte** sbagliato in tutti i lanci di A e B (vedi problemi noti).
- Tolte insieme al codice anche le due regole nuove del verdetto (controllo settore a rischio
  alto, "documentazione incompleta"): erano parte del piano e non sono state misurate da sole.
- Restano nel repo lo script di confronto e gli attesi, riutilizzabili per future prove sulla
  scheda.


## pymupdf4llm per i PDF delle gare: scartato

Prova: indice dei PDF delle gare letto con `pymupdf4llm` 2.1 (Markdown, tabelle come tabelle), stessa
pulizia e stesso chunking; Codice ed estrazione della scheda invariati (lettore di aikit). Misura con
le fonti verificate sul contenuto (i testi attesi sono stati controllati anche nel nuovo indice).

Sul disciplinare di Villoresi la tabella "Caratteristiche della procedura" esce come tabella, una
riga per campo (`|**Termine ultimo per la presentazione delle**|20/06/2024, ore 12:00|`), ma la
seconda riga di alcune etichette si perde ("offerte", "36/2023"); la lettura richiede circa 60 s
per documento (meno di 1 s con il lettore attuale). Indice: 907 chunk delle gare invece di 860.

| | Baseline | pymupdf4llm |
|---|---|---|
| Griglia (3 ripetizioni): tool | 15,0/17 | 15,0/17 |
| retrieval | 10,0/15 | **8,0/15** |
| risposta | 11,0/16 | **10,0/16** |
| costo della griglia | $0,148 | $0,206 |
| Schede (3 lanci × 6 gare): verdetti | 5,0/6 | **4,3/6** |
| esiti | 31,0/33 | **29,0/33** |
| flag | 25,3/37 | 24,3/37 |
| fonti non pertinenti | 3,0 | **5,7** |

- Peggiorate: villoresi-fatturato e regressione-fatturato-senza-gara (retrieval da 3/3 a 0/3, la
  risposta di villoresi-fatturato da 3/3 a 1/3): il requisito della polizza RC ora sta nel chunk
  029 insieme alle fasce di classificazione, e la query "requisiti fatturato" porta le regole per i
  raggruppamenti (032-035, 109-110); sicilia-certificazioni (da 3/3 a 2/3, con una ripetizione da
  $0,079 per le molte ricerche). Schede: Villoresi "con riserva" in 2 lanci su 3 (servizi analoghi
  da verificare), Piemonte con il fatturato da verificare in tutti i lanci.
- Migliorata solo caserta-importo (retrieval da 0/3 a 1/3, nella ripetizione che usa il tool).
- Invariate villoresi-scadenza, villoresi-criterio e ordine-generale (0/3): anche con la tabella
  intera il chunk della scadenza non arriva tra i risultati della query dell'agente.
- Codice e indice tornati come prima; pymupdf4llm disinstallato.

## Ricerca anche con la domanda dell'utente: scartata

Prova: in `cerca_documenti`, oltre alla query scritta dall'agente, la stessa ricerca con la domanda
dell'utente del turno (passata al tool dal contesto, non dalle istruzioni); i due embedding in una
sola richiesta, risultati alternati (1° dell'agente, 1° dell'utente, 2° dell'agente...) senza
doppioni, sempre 5 passi più i chunk precedenti. Nessuna chiamata in più al modello.

| Griglia (3 ripetizioni) | Baseline | Con la domanda dell'utente |
|---|---|---|
| tool | 15,0/17 | 16,0/17 |
| retrieval | 10,0/15 | **9,0/15** |
| risposta | 11,0/16 | **10,7/16** |
| costo della griglia | $0,148 | $0,144 |

- I quattro problemi noti: villoresi-fatturato regge (3/3); villoresi-scadenza, villoresi-criterio
  (prezzo fisso) e ordine-generale restano 0/3. Anche la domanda intera ("Qual è la scadenza per le
  offerte?", "Con quale criterio viene aggiudicata la gara?") porta gli articoli del Codice
  (artt. 92, 72, 33; 74, 108) o il paragrafo 083 sul criterio, non la tabella del chunk 005; per
  l'ordine generale arrivano ancora gli artt. 100, 103 e 113, non i 94-98.
- Peggiorata: regressione-fatturato-senza-gara (retrieval da 3/3 a 0/3, risposta da 3/3 a 2/3). La
  domanda dell'utente contiene il nome della gara ("Consorzio di bonifica Est Ticino Villoresi") e
  porta i chunk di presentazione (001, 008, 009); con l'alternanza la query dell'agente tiene circa
  tre posti e il chunk 030 con la polizza RC esce dai risultati.
- Migliorata solo caserta-importo sul tool (da 0/3 a 3/3), ma senza recuperare la tabella degli
  importi (retrieval 0/3).
- Schede non rilanciate (la griglia non migliora); codice tolto.
- Conclusione con le prove precedenti (BM25, re-ranking, pymupdf4llm): la tabella "Caratteristiche
  della procedura" di Villoresi e gli artt. 94-98 non si raggiungono cambiando l'ordinamento, il
  lettore dei PDF o la query; la scheda estratta resta la strada per scadenza e criterio.

## Skill della scheda: scartata

Prova (milestone 14), sullo schema della lezione M4 L07: `skills/scheda-decisione/SKILL.md` con
frontmatter `name` e `description` e la procedura per presentare la scheda "partecipare o no"
(chiamare `scheda_decisione`, riportare il verdetto senza ricalcolarlo, spiegare le regole scattate,
requisiti con le fonti, storico con l'avviso sulle medie, scadenza passata); nelle istruzioni solo
l'elenco delle skill, il corpo con il tool `leggi_skill`; procedura tolta dalle istruzioni fisse.
Due domande nuove nella griglia (con `--gara`): una che chiede se conviene partecipare (strada
attesa `leggi_skill` + `scheda_decisione`) e una sul fatturato minimo (`leggi_skill` vietato).

- **gpt-4.1-mini non apre mai la skill**: sulla domanda "Conviene partecipare a questa gara?" tool
  0/3 in due giri da 3 ripetizioni, anche con un rimando nella descrizione di `scheda_decisione`
  ("prima di usarlo leggi la skill"). Chiama direttamente `scheda_decisione` e riassume la scheda a
  modo suo (verdetto giusto nella sostanza, ma senza la procedura: niente verdetto alla lettera,
  scadenza passata e avviso sulle medie). La domanda di controllo sul fatturato passa 3/3 senza
  aprire la skill.
- **Le istruzioni fisse crescono invece di calare**: con `--gara` da 1209 a 1334 token (+125),
  perché l'elenco delle skill con la frase che lo introduce (181 token) pesa più della frase tolta;
  il corpo della skill (575 token) si sarebbe letto solo quando serve.
- **Obbligare la lettura in codice** (es. `scheda_decisione` che rifiuta finché la skill non è
  letta) toglierebbe il senso della skill: sarebbe un passaggio fisso, non una scelta del modello.
- Le skill converrebbero con molte procedure lunghe usate di rado, dove l'elenco costa meno dei
  corpi; con una sola procedura breve no.
- Le 17 domande vecchie: tool 16,0 e 15,3, retrieval 9,7 e 9,3, risposta 10,0 e 10,0 (baseline
  15,0, 10,0, 11,0). Il calo della risposta era un falso negativo del controllo su villoresi-fatturato
  ("non è esplicitamente indicato un requisito di fatturato"), corretto in `valuta.py` (sotto); il
  retrieval oscilla su sicilia-certificazioni (cerca_documenti o leggi_file).
- Codice, skill, domande nuove e campo `tool_vietati` tolti; procedura di nuovo nelle istruzioni fisse.

**valuta.py, formule di "non trovato"**: accettano un avverbio in "-mente" in mezzo ("non è
esplicitamente indicato", "non è espressamente previsto", "non viene chiaramente riportato", "non è
stato esplicitamente indicato"), con "viene/vengono" tra i verbi. Ricalcolate sulle risposte salvate:
la baseline non cambia (33 risposte giuste su 48 controllate, 11,0 per ripetizione); nei due giri
della prova della skill villoresi-fatturato passa da 0/3 a 3/3, nessun'altra risposta cambia.
