# Note per la griglia di valutazione (milestone 8)

Domande candidate emerse dalle prove della chat alla milestone 5 (`scripts/chat.py`,
`gpt-4.1-mini`). Per ognuna: la risposta vera, verificata sui documenti, e il problema osservato.

| # | Domanda | Risposta vera | Problema osservato |
|---|---------|---------------|--------------------|
| 1 | Villoresi (`--gara pulizie-villoresi`): qual è la scadenza per le offerte? | 20/06/2024 ore 12:00 (disciplinare, tabella "Caratteristiche della procedura") | La ricerca non recupera la tabella del disciplinare (chunk `pulizie-villoresi-disciplinare-005`, fuori dai primi 10): la data è presa dalla scheda. |
| 2 | Villoresi: quali requisiti di fatturato chiede? | Nessuno. Chiede 2 servizi analoghi nel triennio e l'iscrizione al registro delle imprese | L'agente classifica l'iscrizione al registro come requisito economico-finanziario (è di idoneità professionale). |
| 3 | Cos'è il soccorso istruttorio? | Art. 101 del Codice (anche disciplinare di Villoresi, par. 1.1.10) | L'agente aggiunge un dettaglio dubbio sull'"anonimato". |
| 4 | Quali sono i requisiti di ordine generale? | Artt. 94-98 del Codice | La ricerca restituisce l'art. 100 (requisiti di ordine speciale). |
| 5 | Villoresi: requisiti di fatturato (prima versione, ricerca senza filtro per gara) | Nessuno (vedi #2) | Il fatturato di Villoresi viene confuso con quello della Reggia di Caserta (€ 1.250.000). Risolto con il filtro per gara in `cerca_documenti`; da tenere come test di regressione. |
