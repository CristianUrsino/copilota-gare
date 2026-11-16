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

- **caserta-certificazioni**: la ISO 9001 sta nel chunk `manutenzione-pulizia-reggia-caserta-disciplinare-050`, ma viene recuperato il 051 → retrieval, milestone 10.
- **villoresi-scadenza**: la tabella "Caratteristiche della procedura" nel chunk `pulizie-villoresi-disciplinare-005` non viene recuperata → milestone 10.
- **regressione-fatturato-senza-gara**: le fasce di iscrizione al registro vengono lette come requisiti di fatturato → da verificare con il critico (milestone 13).
- Ricerche ripetute identiche (fino a 6 volte nella stessa risposta) → da limitare con il critico/orchestrazione, milestone 13.
- Il controllo del retrieval in `valuta.py` conta solo i chunk restituiti da `cerca_documenti`: se l'agente legge lo stesso documento con `leggi_file` risulta un falso negativo (es. **sicilia-certificazioni**, che legge il disciplinare con `leggi_file` e risponde bene) → sistemato in `valuta.py` (milestone 10, passo 0): conta anche la lettura dello stesso documento con i tool sui file.
- L'agente aggiunge il nome della gara alla query di `cerca_documenti` anche con `--gara`, dove il filtro è già fisso, e questo peggiora il recupero → milestone 10/13.
- Scheda decisione, **pulizie-sportesalute-er**: gli obblighi di esecuzione del capitolato vengono segnati come requisiti obbligatori (anche con gpt-4.1). Non cambia il verdetto perché sono tutti "da verificare" → specialista normativo / critico, milestone 13.
