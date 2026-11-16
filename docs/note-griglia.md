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
- **villoresi-non-nei-documenti**: la risposta giusta "non è stato trovato" non passa il controllo, perché non è tra le formule di "non trovato" della griglia (falso negativo del controllo sulla risposta, non della ricerca) → sistemato: `valuta.py` riconosce le formule di "non trovato" per famiglia. Baseline della milestone 10 ricalcolata sulle stesse risposte: risposta 9,0/16.

## Milestone 10: prove sulla ricerca

Ogni prova si misura con la griglia (3 ripetizioni) contro la baseline della milestone 10
(commit d0a9fc6: tool 15,3/17, retrieval 9,0/15, risposta 8,7/16).

**BM25 ibrido: scartato.** Schema della lezione M3 L04: `rank-bm25` (`BM25Okapi`) sui testi
della collection con gli stessi filtri, tokenizzazione italiana (parole vuote, numeri composti
interi e a pezzi, "art. 100" → `art100`), 10 candidati per ricerca fusi con RRF (60). Risultato:
tool 15,0, retrieval **6,7** (da 9,0), risposta **7,0** (da 8,7).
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
- Migliorate: caserta-certificazioni (retrieval e risposta da 0/3 a 3/3: il chunk 050 con la ISO
  9001 arriva come precedente del 051), regressione-fatturato-senza-gara (risposta da 0/3 a 3/3).
- Oscillazione nota: caserta-importo sul tool (da 1/3 a 0/3: risponde dalla scheda senza tool).
- Invariate le altre domande delle note: villoresi-scadenza, villoresi-criterio (prezzo fisso) e
  ordine-generale restano 0/3.
- Schede decisione rilanciate sulle 3 gare di prova: verdetti ed esiti dei requisiti invariati.
