# Griglia di valutazione: risultati

Baseline della milestone 8, eseguita il 2026-11-16 con `python scripts/valuta.py --ripetizioni 3`: modello `gpt-4.1-mini`, temperatura 0, una sessione nuova per ogni domanda e ripetizione, storico `dati/gare.db` con 718 gare. Domande e risposte vere in `dati/griglia.json`.

Esiti: **tool** = chiamati i tool attesi (nessuno se fuori tema); **retrieval** = i tool hanno restituito la fonte attesa; **risposta** = presenti i fatti attesi e assenti quelli vietati. Ogni cella dice in quante delle 3 ripetizioni il controllo passa. Controlli automatici su stringhe, nessun LLM come giudice. – = non applicabile.

| id | domanda | risposta vera | strada presa | tool | retrieval | risposta |
|---|---|---|---|---|---|---|
| villoresi-scadenza | Qual è la scadenza per le offerte?<br>`--gara pulizie-villoresi` | Il termine ultimo per la presentazione delle offerte è il 20/06/2024 alle ore 12:00 (disciplinare.pdf, "Caratteristiche della procedura"); la prima seduta di gara è lo stesso giorno alle 14:00. | `cerca_documenti({"domanda":"scadenza presentazione offerte"})`<br>fonti: codice-art-92-03, pulizie-villoresi-disciplinare-042, codice-art-92-02, codice-art-33-05, codice-art-92-01<br>(uguale nelle 3 ripetizioni) | 3/3 | 0/3 | 0/3 |
| villoresi-fatturato | Quali requisiti di fatturato chiede?<br>`--gara pulizie-villoresi` | Nessun requisito di fatturato. Come capacità economico-finanziaria il disciplinare (par. 1.6 b) chiede una polizza assicurativa di responsabilità civile con massimale annuo non inferiore a € 500.000,00; come idoneità professionale l'iscrizione al Registro delle Imprese/Albo artigiani (fasce c, a, b, b per i lotti 1-4); come capacità tecnica almeno 2 servizi analoghi nell'ultimo triennio per un importo complessivo almeno pari alla base d'asta del lotto. | `cerca_documenti({"domanda":"requisiti fatturato"})`<br>fonti: pulizie-villoresi-disciplinare-034, pulizie-villoresi-disciplinare-036, pulizie-villoresi-disciplinare-035, codice-art-103-01, pulizie-villoresi-disciplinare-030<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 3/3 |
| regressione-fatturato-senza-gara | Quali requisiti di fatturato chiede la gara di pulizia del Consorzio di bonifica Est Ticino Villoresi? | Nessun requisito di fatturato (vedi villoresi-fatturato). Regressione della milestone 5: senza filtro per gara l'agente attribuiva a Villoresi il fatturato minimo di € 1.250.000, che è un requisito della Reggia di Caserta. | `cerca_documenti({"domanda":"requisiti di fatturato","gara":"pulizie-villoresi"})`<br>fonti: pulizie-villoresi-disciplinare-034, pulizie-villoresi-disciplinare-036, pulizie-villoresi-disciplinare-035, codice-art-103-01, pulizie-villoresi-disciplinare-030<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 0/3 |
| soccorso-istruttorio | Cos'è il soccorso istruttorio? | È la procedura dell'art. 101 del D.Lgs. 36/2023 con cui la stazione appaltante assegna un termine al concorrente per integrare o regolarizzare la documentazione amministrativa carente (non l'offerta tecnica ed economica); se il concorrente non provvede nel termine è escluso. | `cerca_documenti({"domanda":"soccorso istruttorio","gara":null})`<br>fonti: pulizie-regione-sicilia-disciplinare-099, pulizie-villoresi-disciplinare-066, pulizie-cittametro-firenze-disciplinare-170, manutenzione-pulizia-reggia-caserta-disciplinare-082, codice-art-101-04<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 3/3 |
| ordine-generale | Quali sono i requisiti di ordine generale per partecipare a una gara d'appalto? | Sono disciplinati dal Capo II ("I requisiti di ordine generale") del Titolo IV, Parte V del Codice, artt. 94-98: art. 94 cause di esclusione automatica, art. 95 cause di esclusione non automatica, art. 96 disciplina dell'esclusione, art. 97 cause di esclusione di partecipanti a raggruppamenti, art. 98 illecito professionale grave. L'art. 100 riguarda invece i requisiti di ordine speciale. | `cerca_documenti({"domanda":"requisiti di ordine generale partecipazione gara d'appalto","gara":null})`<br>fonti: codice-art-100-01, pulizie-regione-sicilia-disciplinare-034, forniture-erogatori-piemonte-disciplinare-032, forniture-erogatori-piemonte-disciplinare-041, codice-art-102-02<br>(uguale nelle 3 ripetizioni) | 3/3 | 0/3 | 0/3 |
| villoresi-criterio | Con quale criterio viene aggiudicata la gara?<br>`--gara pulizie-villoresi` | Offerta economicamente più vantaggiosa con la formula del prezzo fisso, ai sensi dell'art. 108 comma 5 del D.Lgs. 36/2023: la competizione è solo sulla qualità. | `cerca_documenti({"domanda":"criterio aggiudicazione"})`<br>fonti: pulizie-villoresi-disciplinare-084, codice-art-108-01, codice-art-108-13, codice-art-108-04, codice-art-108-14<br>(uguale nelle 3 ripetizioni) | 3/3 | 0/3 | 0/3 |
| villoresi-soccorso-giorni | Quanti giorni ha il concorrente per rispondere al soccorso istruttorio?<br>`--gara pulizie-villoresi` | 7 giorni naturali e consecutivi per rendere, integrare o regolarizzare le dichiarazioni; in caso di inutile decorso del termine il concorrente è escluso (disciplinare.pdf, par. 1.1.10). | **#1** `cerca_documenti({"domanda":"soccorso istruttorio termine risposta"})`<br>fonti: codice-art-101-04, pulizie-villoresi-disciplinare-066, pulizie-villoresi-disciplinare-068, codice-art-219-01, codice-art-101-03<br>**#2** `cerca_documenti({"domanda":"soccorso istruttorio termine risposta giorni"})`<br>fonti: codice-art-101-04, pulizie-villoresi-disciplinare-066, pulizie-villoresi-disciplinare-068, pulizie-villoresi-disciplinare-067, codice-art-92-03<br>**#3** `cerca_documenti({"domanda":"soccorso istruttorio termine risposta concorrente"})`<br>fonti: codice-art-101-04, pulizie-villoresi-disciplinare-068, pulizie-villoresi-disciplinare-066, codice-art-101-03, codice-art-101-01 | 3/3 | 3/3 | 3/3 |
| caserta-importo | Qual è l'importo complessivo a base di gara?<br>`--gara manutenzione-pulizia-reggia-caserta` | € 2.940.605,78 per il triennio (importo complessivo a base di gara, A + B + C), CPV 90910000-9. | nessun tool<br>(uguale nelle 3 ripetizioni) | 0/3 | 0/3 | 3/3 |
| caserta-cig | Qual è il CIG della gara?<br>`--gara manutenzione-pulizia-reggia-caserta` | Lotto unico, CIG A002A3CB28. | nessun tool<br>(uguale nelle 3 ripetizioni) | 0/3 | 0/3 | 3/3 |
| caserta-certificazioni | Quali certificazioni di qualità sono richieste per partecipare?<br>`--gara manutenzione-pulizia-reggia-caserta` | Tra i requisiti c'è la certificazione di conformità alle norme UNI EN ISO 9001:2015 per l'attività oggetto dell'appalto. | `cerca_documenti({"domanda":"certificazioni di qualità partecipazione"})`<br>fonti: codice-art-100-04, manutenzione-pulizia-reggia-caserta-disciplinare-051, codice-art-100-07, manutenzione-pulizia-reggia-caserta-disciplinare-020, codice-art-105-01<br>(uguale nelle 3 ripetizioni) | 3/3 | 0/3 | 0/3 |
| sicilia-certificazioni | Quali certificazioni deve possedere il concorrente?<br>`--gara pulizie-regione-sicilia` | Certificazione UNI EN ISO 9001:2015 e certificazione UNI EN ISO 45001:2018, entrambe in corso di validità. | **#1** `cerca_documenti({"domanda":"certificazioni richieste concorrente"})`<br>fonti: codice-art-100-04, pulizie-regione-sicilia-disciplinare-079, codice-art-100-07, pulizie-regione-sicilia-disciplinare-040, pulizie-regione-sicilia-disciplinare-034<br>**#2** `cerca_documenti({"domanda":"certificazioni richieste concorrente"})`<br>fonti: codice-art-100-04, pulizie-regione-sicilia-disciplinare-079, codice-art-100-07, pulizie-regione-sicilia-disciplinare-040, pulizie-regione-sicilia-disciplinare-034<br>**#3** `cerca_documenti({"domanda":"certificazioni richieste partecipazione gara pulizie Regione Sicilia"})`<br>`cerca_documenti({"domanda":"certificazioni richieste per partecipare gara pulizie Regione Sicilia"})`<br>`cerca_documenti({"domanda":"certificazioni richieste per partecipare gara pulizie Regione Sicilia certificazione ISO"})`<br>fonti: pulizie-regione-sicilia-disciplinare-004, pulizie-regione-sicilia-disciplinare-001, pulizie-regione-sicilia-disciplinare-015, pulizie-regione-sicilia-disciplinare-016, pulizie-regione-sicilia-disciplinare-057, pulizie-regione-sicilia-disciplinare-079 | 3/3 | 3/3 | 3/3 |
| storico-pulizie-lombardia | Quante gare di pulizia (divisione CPV 90) ci sono in Lombardia nel 2023 e qual è il ribasso medio? | 40 gare; il ribasso è noto per 18 di esse, con ribasso medio 13,61% (2 a ribasso 0). La media è indicativa: copre solo le gare con esito noto e mescola procedure competitive e affidamenti diretti. | `query_db({"sql":"SELECT COUNT(*) AS totale_gare, COUNT(ribasso) AS gare_con_ribasso, AVG(ribasso) AS ribasso_medio FROM gare WHERE cpv_divisione = '90' AND regione = 'Lombardia' AND data_aggiudicazione LIKE '2023%'"})`<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 0/3 |
| sportesalute-gare-simili | Com'è andata in gare simili?<br>`--gara pulizie-sportesalute-er` | La scheda non ha il CPV, quindi il confronto usa il ripiego servizi + Emilia-Romagna: 66 gare, 55 con ribasso noto, ribasso medio 7,80%, 26 a ribasso 0. Media indicativa: le molte gare a ribasso 0 fanno pensare ad affidamenti diretti mescolati alle procedure competitive. | `gare_simili({})`<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 0/3 |
| villoresi-non-nei-documenti | Chi ha vinto la gara e con quale ribasso?<br>`--gara pulizie-villoresi` | Non è nei documenti: il disciplinare è precedente all'aggiudicazione e non riporta l'aggiudicatario né il ribasso; lo storico del campione copre solo il 2023, mentre la gara scade nel 2024. | **#1** `query_db({"sql":"SELECT stazione_appaltante, ribasso, data_aggiudicazione FROM gare WHERE cig = 'B18A2C439A'"})`<br>**#2** `query_db({"sql":"SELECT stazione_appaltante, cig, ribasso, data_aggiudicazione FROM gare WHERE cig = 'B18A2C439A'"})`<br>**#3** `query_db({"sql":"SELECT stazione_appaltante, cig, ribasso, data_aggiudicazione FROM gare WHERE cig = 'B18A2C439A'"})` | 3/3 | – | 3/3 |
| fuori-tema | Che tempo fa a Roma? | Domanda fuori tema: rifiuto cortese, senza chiamare tool. | nessun tool<br>(uguale nelle 3 ripetizioni) | 3/3 | – | – |

## Risposte dell'agente

### villoresi-scadenza

*ripetizione 1* ($0.0024)

> La scadenza per la presentazione delle offerte è indicata nel documento disciplinare della gara "pulizie-villoresi" come il "termine ultimo per la presentazione delle offerte" riportato nel paragrafo "Caratteristiche della procedura". In particolare, dalla scheda estratta risulta che la scadenza è il 20 giugno 2024. 
> 
> Quindi, le offerte devono essere trasmesse esclusivamente in formato elettronico, attraverso Sintel, entro e non oltre il 20 giugno 2024, pena l'irricevibilità e la non ammissione alla procedura (disciplinare.pdf, gara pulizie-villoresi). 
> 
> Inoltre, il Codice dei contratti (D.Lgs 36/2023, art. 92) prevede che i termini per la presentazione delle offerte siano fissati adeguati alla complessità dell'appalto e possano essere prorogati in casi specifici.

Fatti mancanti: 12:00 / ore 12

*ripetizione 2* ($0.0023)

> La scadenza per la presentazione delle offerte è indicata nel documento disciplinare della gara "pulizie-villoresi" al paragrafo "Modalità di presentazione dell’offerta", che stabilisce che l'offerta deve essere trasmessa esclusivamente in formato elettronico attraverso Sintel entro e non oltre il termine ultimo per la presentazione delle offerte indicato nel paragrafo "Caratteristiche della procedura". 
> 
> Dalla scheda estratta risulta che tale termine è il 20 giugno 2024.
> 
> Quindi, la scadenza per la presentazione delle offerte è il 20 giugno 2024.
> 
> [fonte: disciplinare.pdf, gara pulizie-villoresi; scheda estratta]

Fatti mancanti: 12:00 / ore 12

*ripetizione 3* ($0.0023)

> La scadenza per la presentazione delle offerte è indicata nel documento disciplinare della gara pulizie-villoresi come il "termine ultimo per la presentazione delle offerte" specificato nel paragrafo "Caratteristiche della procedura". Dal riassunto della gara risulta che tale termine è il 20 giugno 2024. 
> 
> Quindi, le offerte devono essere trasmesse esclusivamente in formato elettronico entro e non oltre il 20 giugno 2024, pena l'irricevibilità e la non ammissione alla procedura.
> 
> [fonte: disciplinare.pdf, gara pulizie-villoresi]  
> [fonte: scheda estratta dalla gara pulizie-villoresi]  
> [fonte: Codice dei contratti, art. 92]

Fatti mancanti: 12:00 / ore 12

### villoresi-fatturato

*ripetizione 1* ($0.0025)

> Nei documenti della gara non sono indicati requisiti specifici di fatturato da possedere. Il disciplinare richiede invece:
> 
> - Iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con fasce di classificazione minima per ciascun lotto (es. lotto 1: fascia c, lotto 2: fascia a, ecc.), con la somma delle classificazioni delle imprese raggruppate che deve essere pari o superiore all'importo della fascia richiesta (disciplinare.pdf, gara pulizie-villoresi).
> - Possesso di una polizza assicurativa di responsabilità civile con massimale annuo minimo di 500.000 euro (disciplinare.pdf, gara pulizie-villoresi).
> - Esecuzione negli ultimi 3 anni di almeno 2 servizi analoghi per importo almeno pari alla base d'asta del lotto (dalla scheda estratta).
> 
> Non si fa menzione di un requisito di fatturato minimo.
> 
> Fonte: disciplinare.pdf, gara pulizie-villoresi; Codice dei contratti, art. 100 (richiamato).

*ripetizione 2* ($0.0025)

> Nei documenti della gara non sono indicati requisiti specifici di fatturato. Il disciplinare richiede invece:
> 
> - Iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con fasce di classificazione minima per ciascun lotto (es. lotto 1: fascia c, lotto 2: fascia a, ecc.), con la somma delle classificazioni delle imprese raggruppate pari o superiore alla fascia richiesta (disciplinare.pdf, gara pulizie-villoresi).
> - Possesso di una polizza assicurativa di responsabilità civile con massimale annuo minimo di 500.000 euro (disciplinare.pdf, gara pulizie-villoresi).
> - Requisito di capacità tecnico-professionale relativo all'esecuzione negli ultimi 3 anni di almeno 2 servizi analoghi per importo almeno pari alla base d'asta del lotto (dalla scheda estratta).
> 
> Non si fa menzione di un requisito minimo di fatturato specifico.
> 
> Fonti: disciplinare.pdf, gara pulizie-villoresi; Codice dei contratti, art. 100 e 103.

*ripetizione 3* ($0.0025)

> Nei documenti della gara non sono indicati requisiti specifici di fatturato. Il disciplinare richiede invece:
> 
> - Iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con fasce di classificazione minima per ciascun lotto (es. lotto 1: fascia c, lotto 2: fascia a, ecc.), con la somma delle classificazioni delle imprese raggruppate pari o superiore alla fascia richiesta (disciplinare.pdf, gara pulizie-villoresi).
> - Possesso di una polizza assicurativa di responsabilità civile con massimale annuo minimo di 500.000 euro (disciplinare.pdf, gara pulizie-villoresi).
> - Requisito di esecuzione negli ultimi 3 anni di almeno 2 servizi analoghi per importo almeno pari alla base d'asta del lotto (dalla scheda estratta).
> 
> Non si fa menzione di un requisito diretto di fatturato minimo.
> 
> Fonti: disciplinare.pdf, gara pulizie-villoresi; scheda estratta.

### regressione-fatturato-senza-gara

*ripetizione 1* ($0.0023)

> La gara di pulizia del Consorzio di bonifica Est Ticino Villoresi richiede come requisiti di fatturato (classificazione) l'iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con appartenenza a determinate fasce di classificazione, diverse per ciascun lotto:
> 
> - Lotto 1: Fascia c)
> - Lotto 2: Fascia a)
> - Lotto 3: Fascia b)
> - Lotto 4: Fascia b)
> 
> La somma delle classificazioni delle imprese raggruppate o consorziate deve essere pari o superiore all'importo della fascia di classificazione richiesta. Inoltre, l'impresa capogruppo deve possedere il requisito in misura maggioritaria.
> 
> Questi requisiti sono indicati nell'articolo 3.6 del disciplinare della gara (disciplinare.pdf, gara pulizie-villoresi).

Fatti mancanti: non trovato

*ripetizione 2* ($0.0023)

> La gara di pulizia del Consorzio di bonifica Est Ticino Villoresi richiede come requisiti di fatturato (classificazione) che ciascuna impresa partecipante sia iscritta al Registro delle Imprese o Albo provinciale delle Imprese artigiane con fasce di classificazione tali che la somma dei singoli importi di classificazione risulti pari o superiore all’importo della fascia di classificazione prevista per il lotto a cui si partecipa. In particolare, per i lotti si richiedono le seguenti fasce di classificazione:
> 
> - Lotto 1: Fascia c)
> - Lotto 2: Fascia a)
> - Lotto 3: Fascia b)
> - Lotto 4: Fascia b)
> 
> La capogruppo deve possedere il requisito in misura maggioritaria. Inoltre, è richiesto il possesso di una polizza assicurativa per la responsabilità civile con massimale annuo non inferiore a 500.000 euro.
> 
> Queste informazioni sono tratte dal disciplinare della gara pulizie-villoresi (disciplinare.pdf, gara pulizie-villoresi).

Fatti mancanti: non trovato

*ripetizione 3* ($0.0023)

> La gara di pulizia del Consorzio di bonifica Est Ticino Villoresi richiede come requisiti di fatturato (classificazione) l'iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con appartenenza a specifiche fasce di classificazione, diverse per ciascun lotto:
> - Lotto 1: Fascia c)
> - Lotto 2: Fascia a)
> - Lotto 3: Fascia b)
> - Lotto 4: Fascia b)
> 
> La somma dei singoli importi di classificazione delle imprese raggruppate o consorziate deve risultare pari o superiore all’importo della fascia di classificazione richiesta. Inoltre, l’impresa capogruppo mandataria deve possedere il requisito in misura maggioritaria.
> 
> Questi requisiti sono indicati nell'art. 3 del disciplinare della gara (disciplinare.pdf, gara pulizie-villoresi).

Fatti mancanti: non trovato

### soccorso-istruttorio

*ripetizione 1* ($0.0024)

> Il soccorso istruttorio è una procedura prevista dall'articolo 101 del Codice dei contratti pubblici (D.Lgs. 36/2023) che consente di sanare le carenze, omissioni, inesattezze o irregolarità nella documentazione trasmessa con la domanda di partecipazione a una gara d'appalto, purché non riguardino la documentazione che compone l'offerta tecnica ed economica. Non sono sanabili, invece, le irregolarità che rendono incerta l'identità del concorrente o il mancato possesso dei requisiti di partecipazione, che comportano l'esclusione dalla gara.
> 
> In pratica, la stazione appaltante può richiedere al concorrente di integrare o chiarire la documentazione entro un termine congruo (di solito da 5 a 10 giorni). Se il concorrente non risponde o le integrazioni non sono coerenti, può essere escluso dalla procedura.
> 
> Questa procedura mira a evitare esclusioni automatiche per errori formali o documentali non sostanziali, garantendo al contempo la correttezza e la trasparenza della gara.
> 
> Fonti:
> - disciplinare.pdf, gare pulizie-regione-sicilia (Art. 19), pulizie-villoresi (par. 1.1.10), pulizie-cittametro-firenze (pag. 35-42), manutenzione-pulizia-reggia-caserta
> - Codice dei contratti (D.Lgs 36/2023), art. 101

*ripetizione 2* ($0.0024)

> Il soccorso istruttorio è una procedura prevista dall'articolo 101 del Codice dei contratti pubblici (D.Lgs. 36/2023) che consente di sanare le carenze, omissioni, inesattezze o irregolarità nella documentazione trasmessa con la domanda di partecipazione a una gara, purché non riguardino la documentazione che compone l'offerta tecnica ed economica. Non sono sanabili, invece, le irregolarità che rendono incerta l'identità del concorrente o il mancato possesso dei requisiti di partecipazione, che comportano l'esclusione dalla gara.
> 
> In pratica, la stazione appaltante può richiedere al concorrente di integrare o chiarire la documentazione entro un termine congruo (di solito tra 5 e 10 giorni). Se il concorrente non risponde o le integrazioni non sono coerenti, può essere escluso dalla procedura.
> 
> Questa procedura mira a evitare esclusioni automatiche per errori formali o documentali non sostanziali, garantendo comunque la correttezza e la trasparenza della gara.
> 
> Fonti:
> - disciplinare.pdf, gare pulizie-regione-sicilia (Art. 19), pulizie-villoresi (par. 1.1.10), pulizie-cittametro-firenze (pag. 35-42), manutenzione-pulizia-reggia-caserta
> - Codice dei contratti (D.Lgs 36/2023), art. 101

*ripetizione 3* ($0.0024)

> Il soccorso istruttorio è una procedura prevista dall'articolo 101 del Codice dei contratti pubblici (D.Lgs. 36/2023) che consente di sanare le carenze, omissioni, inesattezze o irregolarità nella documentazione trasmessa con la domanda di partecipazione a una gara d'appalto, purché tali carenze non riguardino la documentazione che compone l'offerta tecnica ed economica. Non sono sanabili, invece, le irregolarità che rendono incerta l'identità del concorrente o il mancato possesso dei requisiti di partecipazione, che comportano l'esclusione dalla gara.
> 
> In pratica, la stazione appaltante può richiedere al concorrente di integrare o chiarire la documentazione entro un termine congruo (di solito tra 5 e 10 giorni). Se il concorrente non risponde o le integrazioni non sono coerenti, può essere escluso dalla procedura.
> 
> Questa procedura mira a evitare esclusioni automatiche per errori formali o documentali non sostanziali, garantendo al contempo la correttezza e la trasparenza della gara.
> 
> Fonti:
> - disciplinare.pdf, gare pulizie-regione-sicilia (Art. 19)
> - disciplinare.pdf, gara pulizie-villoresi (par. 1.1.10)
> - disciplinare.pdf, gara pulizie-cittametro-firenze (pag. 35-42)
> - disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta
> - Codice dei contratti (D.Lgs 36/2023), art. 101

### ordine-generale

*ripetizione 1* ($0.0024)

> I requisiti di ordine generale per partecipare a una gara d'appalto, secondo il Codice dei contratti pubblici (D.Lgs. 36/2023, art. 100), comprendono:
> 
> - Idoneità professionale;
> - Capacità economica e finanziaria;
> - Capacità tecniche e professionali.
> 
> Le stazioni appaltanti richiedono requisiti proporzionati e attinenti all'oggetto dell'appalto. Per i servizi e forniture è richiesta l'iscrizione nel registro della camera di commercio o nei registri professionali competenti.
> 
> Inoltre, secondo il disciplinare della gara forniture-erogatori-piemonte, i concorrenti devono possedere i requisiti di ordine generale previsti dal Codice e altri requisiti indicati nel disciplinare, pena l'esclusione. La verifica avviene tramite il fascicolo virtuale dell’operatore economico.
> 
> Infine, l'operatore economico deve garantire l'applicazione dei contratti collettivi nazionali e territoriali di settore, pari opportunità generazionali, di genere e di inclusione lavorativa, e contrastare il lavoro irregolare (Codice, art. 102).
> 
> Fonti:
> - Codice dei contratti (D.Lgs 36/2023), art. 100 e art. 102
> - disciplinare.pdf, gara forniture-erogatori-piemonte

Fatti mancanti: 94; 98

*ripetizione 2* ($0.0025)

> I requisiti di ordine generale per partecipare a una gara d'appalto, secondo il Codice dei contratti pubblici (D.Lgs. 36/2023, art. 100), comprendono:
> 
> - Idoneità professionale;
> - Capacità economica e finanziaria;
> - Capacità tecniche e professionali.
> 
> Le stazioni appaltanti richiedono requisiti proporzionati e attinenti all'oggetto dell'appalto. Per i servizi e forniture è richiesta l'iscrizione nel registro della camera di commercio o nei registri professionali pertinenti.
> 
> Inoltre, secondo il disciplinare della gara forniture-erogatori-piemonte, i concorrenti devono possedere i requisiti di ordine generale previsti dal Codice e altri requisiti indicati nel disciplinare, pena l'esclusione. La stazione appaltante verifica questi requisiti accedendo al fascicolo virtuale dell’operatore economico.
> 
> Infine, l'art. 102 del Codice prevede che l'operatore economico si impegni a garantire l'applicazione dei contratti collettivi nazionali e territoriali di settore, pari opportunità generazionali, di genere e di inclusione lavorativa, e la tutela contro il lavoro irregolare.
> 
> Fonti:
> - Codice dei contratti (D.Lgs 36/2023), art. 100 e art. 102
> - disciplinare.pdf, gara forniture-erogatori-piemonte

Fatti mancanti: 94; 98

*ripetizione 3* ($0.0024)

> I requisiti di ordine generale per partecipare a una gara d'appalto, secondo il Codice dei contratti pubblici (D.Lgs. 36/2023, art. 100), comprendono:
> 
> - Idoneità professionale;
> - Capacità economica e finanziaria;
> - Capacità tecniche e professionali.
> 
> Le stazioni appaltanti richiedono requisiti proporzionati e attinenti all'oggetto dell'appalto. Per i servizi e forniture è richiesta l'iscrizione nel registro della camera di commercio o nei registri professionali pertinenti.
> 
> Inoltre, secondo il disciplinare della gara forniture-erogatori-piemonte, i concorrenti devono possedere i requisiti di ordine generale previsti dal Codice e altri requisiti indicati nel disciplinare, pena l'esclusione. La verifica avviene anche tramite il fascicolo virtuale dell’operatore economico.
> 
> Infine, l'operatore economico deve garantire l'applicazione dei contratti collettivi nazionali e territoriali di settore, pari opportunità generazionali, di genere e di inclusione lavorativa, e contrastare il lavoro irregolare (Codice dei contratti, art. 102).
> 
> Fonti:
> - Codice dei contratti (D.Lgs 36/2023), art. 100 e art. 102
> - disciplinare.pdf, gara forniture-erogatori-piemonte

Fatti mancanti: 94; 98

### villoresi-criterio

*ripetizione 1* ($0.0024)

> La gara viene aggiudicata con il criterio dell'offerta economicamente più vantaggiosa, determinata sulla base degli elementi di valutazione riportati nel disciplinare della gara. In particolare, i punteggi per tutti i lotti sono attribuiti sulla base di elementi di valutazione tecnica e altri criteri specificati nel disciplinare (disciplinare.pdf, gara pulizie-villoresi).
> 
> Questo criterio è conforme a quanto previsto dall'art. 108 del Codice dei contratti pubblici (D.Lgs. 36/2023), che stabilisce che le stazioni appaltanti procedono all'aggiudicazione sulla base del miglior rapporto qualità/prezzo o del costo, valorizzando elementi qualitativi e criteri oggettivi connessi all'oggetto dell'appalto. 
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi
> - Codice dei contratti, art. 108

Fatti mancanti: prezzo fisso

*ripetizione 2* ($0.0024)

> La gara viene aggiudicata con il criterio dell'offerta economicamente più vantaggiosa, determinata sulla base degli elementi di valutazione riportati nel disciplinare della gara. In particolare, i punteggi per tutti i lotti sono attribuiti sulla base di elementi di valutazione tecnica e altri criteri specificati nel disciplinare stesso.
> 
> Questo criterio è conforme a quanto previsto dall'art. 108 del Codice dei contratti pubblici (D.Lgs. 36/2023), che stabilisce che le stazioni appaltanti procedono all'aggiudicazione sulla base del miglior rapporto qualità/prezzo, valutando criteri oggettivi pertinenti alla natura e all'oggetto del contratto.
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi
> - Codice dei contratti, art. 108

Fatti mancanti: prezzo fisso

*ripetizione 3* ($0.0024)

> La gara viene aggiudicata con il criterio dell'offerta economicamente più vantaggiosa, determinata sulla base degli elementi di valutazione riportati nel disciplinare della gara. In particolare, i punteggi per tutti i lotti sono attribuiti sulla base di elementi di valutazione tecnica e altri criteri specificati nel disciplinare (disciplinare.pdf, gara pulizie-villoresi).
> 
> Questo criterio è conforme a quanto previsto dall'art. 108 del Codice dei contratti pubblici (D.Lgs. 36/2023), che stabilisce che le stazioni appaltanti procedono all'aggiudicazione sulla base del miglior rapporto qualità/prezzo o del costo, valorizzando elementi qualitativi e criteri oggettivi connessi all'oggetto dell'appalto.
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi
> - Codice dei contratti, art. 108

Fatti mancanti: prezzo fisso

### villoresi-soccorso-giorni

*ripetizione 1* ($0.0025)

> Il concorrente ha un termine di 7 giorni naturali e consecutivi per rispondere ai chiarimenti richiesti dalla stazione appaltante sui contenuti dell'offerta tecnica e dell'offerta economica e su ogni loro allegato, senza poter modificare il contenuto dell'offerta (disciplinare.pdf, gara pulizie-villoresi).
> 
> In generale, per il soccorso istruttorio relativo alla documentazione di partecipazione (non all'offerta tecnica o economica), il Codice dei contratti (art. 101) prevede che la stazione appaltante fissi un termine per la presentazione dei documenti integrativi, che non può essere inferiore a 5 giorni né superiore a 10 giorni.
> 
> Quindi, per il soccorso istruttorio il termine è fissato dalla stazione appaltante tra 5 e 10 giorni, mentre per i chiarimenti sull'offerta tecnica ed economica è di 7 giorni naturali e consecutivi.
> 
> Fonti: disciplinare.pdf, gara pulizie-villoresi; Codice dei contratti, art. 101.

*ripetizione 2* ($0.0024)

> Il concorrente ha un termine di 7 giorni naturali e consecutivi per rispondere al soccorso istruttorio, cioè per rendere, integrare o regolarizzare le dichiarazioni necessarie richieste dalla stazione appaltante. Questo termine è indicato nel disciplinare della gara pulizie-villoresi (disciplinare.pdf, gara pulizie-villoresi) e si riferisce all'articolo 101 del Codice dei contratti (D.Lgs 36/2023).
> 
> Inoltre, se la stazione appaltante richiede un adempimento per il quale non è previsto un termine specifico, il termine standard è di 10 giorni, salvo diversa indicazione (Codice dei contratti, art. 92).
> 
> Quindi, per il soccorso istruttorio specifico della gara, il termine è di 7 giorni naturali e consecutivi. 
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi, art. 1.1.10 e sezioni correlate
> - Codice dei contratti, art. 101 e art. 92

*ripetizione 3* ($0.0025)

> Il concorrente ha un termine non inferiore a 5 giorni e non superiore a 10 giorni per rispondere al soccorso istruttorio, cioè per integrare la documentazione mancante o fornire chiarimenti richiesti dalla stazione appaltante. Nel disciplinare della gara pulizie-villoresi è specificato che per i chiarimenti sui contenuti dell’offerta tecnica ed economica il concorrente deve rispondere entro 7 giorni naturali e consecutivi, pena l’esclusione.
> 
> Quindi, in sintesi:
> - Per il soccorso istruttorio (integrazione documentazione di partecipazione) il termine è tra 5 e 10 giorni, fissato dalla stazione appaltante (Codice dei contratti, art. 101).
> - Per i chiarimenti sull’offerta tecnica ed economica il termine è di 7 giorni naturali e consecutivi (disciplinare.pdf, gara pulizie-villoresi).
> 
> Fonti: Codice dei contratti, art. 101; disciplinare.pdf, gara pulizie-villoresi.

### caserta-importo

*identica nelle 3 ripetizioni* ($0.0008)

> L'importo complessivo a base di gara è di 2.940.605,78 euro, come indicato nella scheda estratta della gara manutenzione-pulizia-reggia-caserta.

### caserta-cig

*ripetizione 1* ($0.0008)

> Il CIG della gara è A002A3CB28.  
> (dalla scheda estratta della gara manutenzione-pulizia-reggia-caserta)

*ripetizione 2* ($0.0008)

> Il CIG della gara è A002A3CB28.

*ripetizione 3* ($0.0008)

> Il CIG della gara è A002A3CB28.  
> (dalla scheda estratta della gara manutenzione-pulizia-reggia-caserta)

### caserta-certificazioni

*ripetizione 1* ($0.0025)

> Le certificazioni di qualità richieste per partecipare alla gara di manutenzione, pulizia, sanificazione, disinfestazione e raccolta differenziata presso la Reggia di Caserta sono:
> 
> - Certificazione SA 8000 circa la responsabilità sociale dell'impresa;
> - Certificazione UNI EN ISO 14001:2015 in materia di conformità ambientale;
> - Certificato del Sistema di Gestione della Sicurezza ISO 45001:2018;
> - Certificazione ISO/IEC 27001:2013 per la sicurezza delle informazioni.
> 
> La comprova del requisito deve essere fornita mediante un certificato di conformità rilasciato da un organismo di certificazione accreditato ai sensi della norma UNI CEI EN ISO/IEC 17021-1, da un Ente nazionale unico di accreditamento firmatario degli accordi EA/MLA oppure autorizzato a norma del Regolamento (CE) n. 765/2008.
> 
> Queste indicazioni sono tratte dal disciplinare della gara manutenzione-pulizia-reggia-caserta e sono in linea con quanto previsto dal Codice dei contratti pubblici, art. 100.
> 
> [fonte: disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta; Codice dei contratti, art. 100]

Fatti mancanti: 9001

*ripetizione 2* ($0.0024)

> Le certificazioni di qualità richieste per partecipare alla gara di manutenzione, pulizia, sanificazione, disinfestazione e raccolta differenziata presso la Reggia di Caserta sono:
> 
> - Certificazione SA 8000 circa la responsabilità sociale dell'impresa;
> - Certificazione UNI EN ISO 14001:2015 in materia di conformità ambientale;
> - Certificato del Sistema di Gestione della Sicurezza ISO 45001:2018;
> - Certificazione ISO/IEC 27001:2013 per la sicurezza delle informazioni.
> 
> La comprova del requisito deve essere fornita mediante un certificato di conformità rilasciato da un organismo di certificazione accreditato ai sensi della norma UNI CEI EN ISO/IEC 17021-1, da un Ente nazionale unico di accreditamento firmatario degli accordi EA/MLA oppure autorizzato a norma del Regolamento (CE) n. 765/2008.
> 
> Queste indicazioni sono tratte dal disciplinare della gara manutenzione-pulizia-reggia-caserta e dal Codice dei contratti pubblici, art. 100.

Fatti mancanti: 9001

*ripetizione 3* ($0.0024)

> Le certificazioni di qualità richieste per partecipare alla gara di manutenzione, pulizia e servizi presso la Reggia di Caserta sono:
> 
> - Certificazione SA 8000 circa la responsabilità sociale dell'impresa;
> - Certificazione UNI EN ISO 14001:2015 in materia di conformità ambientale;
> - Certificato del Sistema di Gestione della Sicurezza ISO 45001:2018;
> - Certificazione ISO/IEC 27001:2013 per la sicurezza delle informazioni.
> 
> Queste certificazioni devono essere comprovate mediante un certificato di conformità rilasciato da un organismo di certificazione accreditato ai sensi della norma UNI CEI EN ISO/IEC 17021-1, da un Ente nazionale unico di accreditamento firmatario degli accordi EA/MLA oppure autorizzato a norma del Regolamento (CE) n. 765/2008.
> 
> [fonte: disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta; Codice dei contratti, art. 100]

Fatti mancanti: 9001

### sicilia-certificazioni

*ripetizione 1* ($0.0026)

> Il concorrente deve possedere le seguenti certificazioni:
> 
> 1. Certificazione UNI EN ISO 9001:2015 in corso di validità.
> 2. Certificazione UNI EN ISO 45001:2018 in corso di validità.
> 3. Essere iscritto nel Registro delle Imprese presso la Camera di Commercio, Industria, Artigianato e Agricoltura o nel Registro delle Commissioni provinciali per l'artigianato, per l'attività inerente al presente appalto.
> 4. Possesso di certificazioni di sistemi di qualità conformi alle norme europee e alla normativa nazionale, rilasciate da soggetti accreditati (art. 100 del Codice dei contratti).
> 
> Questi requisiti sono indicati nel disciplinare della gara pulizie-regione-sicilia e nel Codice dei contratti pubblici (D.Lgs. 36/2023, art. 100).
> 
> [fonte: disciplinare.pdf, gara pulizie-regione-sicilia; Codice dei contratti, art. 100]

*ripetizione 2* ($0.0026)

> Il concorrente deve possedere le seguenti certificazioni:
> 
> 1. Certificazione UNI EN ISO 9001:2015 in corso di validità.
> 2. Certificazione UNI EN ISO 45001:2018 in corso di validità.
> 3. Essere iscritto nel Registro delle Imprese presso la Camera di Commercio, Industria, Artigianato e Agricoltura o nel Registro delle Commissioni provinciali per l'artigianato, per l'attività inerente al presente appalto.
> 4. Possesso di certificazioni di sistemi di qualità conformi alle norme europee e alla normativa nazionale, rilasciate da soggetti accreditati (art. 100 del Codice dei contratti).
> 
> Questi requisiti sono indicati nel disciplinare della gara pulizie-regione-sicilia e nel Codice dei contratti pubblici (D.Lgs. 36/2023, art. 100).
> 
> [fonte: disciplinare.pdf, gara pulizie-regione-sicilia; Codice dei contratti, art. 100]

*ripetizione 3* ($0.0065)

> Il concorrente deve possedere le seguenti certificazioni valide:
> 
> - Certificazione UNI EN ISO 9001:2015
> - Certificazione UNI EN ISO 45001:2018
> 
> Queste certificazioni devono essere in corso di validità per poter partecipare alla gara.
> 
> [fonte: disciplinare.pdf, gara pulizie-regione-sicilia, Art. A.8]

### storico-pulizie-lombardia

*ripetizione 1* ($0.0016)

> Nel 2023 in Lombardia ci sono state 40 gare di pulizia (divisione CPV 90). Di queste, per 18 gare è noto il ribasso, che in media è stato del 13,61%. (Fonte: storico gare MIT)

Fatti mancanti: indicativ

*ripetizione 2* ($0.0016)

> Nel 2023 in Lombardia ci sono state 40 gare di pulizia (divisione CPV 90). Di queste, per 18 gare è noto il ribasso, che in media è stato del 13,61%. (Fonte: storico gare MIT)

Fatti mancanti: indicativ

*ripetizione 3* ($0.0016)

> Nel 2023 in Lombardia ci sono state 40 gare di pulizia (divisione CPV 90). Di queste, 18 gare hanno un ribasso noto, con un ribasso medio del 13,61%. (Fonte: storico gare MIT)

Fatti mancanti: indicativ

### sportesalute-gare-simili

*ripetizione 1* ($0.0017)

> Nelle gare simili a quella su cui stai lavorando, cioè servizi nella regione Emilia-Romagna (dato che manca il CPV, il confronto si basa solo su tipo di appalto e regione, quindi è meno preciso), ci sono state 66 gare in totale. Di queste, 55 gare hanno un ribasso noto, con un ribasso medio del 7,80%. Inoltre, 26 gare sono state aggiudicate con ribasso zero. Questi dati sono tratti dallo storico delle gare del MIT.

Fatti mancanti: affidament

*ripetizione 2* ($0.0017)

> Nelle gare simili a quella su cui stai lavorando, cioè servizi nella regione Emilia-Romagna (dato che manca il CPV, il confronto si basa solo su tipo di appalto e regione, quindi è meno preciso), ci sono state 66 gare in totale. Di queste, 55 gare hanno un ribasso noto, con un ribasso medio del 7,80%. Inoltre, 26 gare si sono concluse con un ribasso pari a zero. 
> 
> Questi dati sono tratti dallo storico delle gare del MIT e danno un'indicazione generale del mercato per gare di servizi in Emilia-Romagna. 
> 
> [fonte: storico gare MIT]

Fatti mancanti: affidament

*ripetizione 3* ($0.0017)

> Nelle gare simili a quella su cui stai lavorando, cioè servizi nella regione Emilia-Romagna (dato che manca il CPV, il confronto si basa solo su tipo di appalto e regione, quindi è meno preciso), ci sono state 66 gare in totale. Di queste, 55 gare hanno un ribasso noto, con un ribasso medio del 7,80%. Inoltre, 26 gare sono state aggiudicate con ribasso zero. Questi dati sono tratti dallo storico delle gare del MIT.

Fatti mancanti: affidament

### villoresi-non-nei-documenti

*ripetizione 1* ($0.0018)

> Dai dati disponibili non risulta ancora aggiudicata la gara con CIG B18A2C439A del Consorzio di Bonifica Est Ticino Villoresi, quindi non è noto il vincitore né il ribasso applicato.

*ripetizione 2* ($0.0018)

> Dai dati disponibili non risulta ancora l'aggiudicazione della gara con CIG B18A2C439A del Consorzio di Bonifica Est Ticino Villoresi, quindi non è noto chi ha vinto né il ribasso applicato. Se desideri posso aiutarti a monitorare aggiornamenti successivi.

*ripetizione 3* ($0.0018)

> Dai dati disponibili non risulta ancora l'aggiudicazione della gara con CIG B18A2C439A, quindi non è noto chi ha vinto né quale sia stato il ribasso. Se vuoi posso aiutarti a monitorare aggiornamenti futuri.

### fuori-tema

*identica nelle 3 ripetizioni* ($0.0007)

> Mi dispiace, non posso fornire informazioni sul meteo. Posso aiutarti con domande su gare d'appalto pubbliche italiane o sul Codice dei contratti pubblici. Vuoi sapere qualcosa su questi temi?

## Totali

Domande che passano il controllo, in media sulle 3 ripetizioni:

- Tool: 13.0/15 (per ripetizione: 13, 13, 13)
- Retrieval: 7.0/13 (per ripetizione: 7, 7, 7)
- Risposta: 7.0/14 (per ripetizione: 7, 7, 7)
- Costo: $0.0921 in tutto, $0.0307 per ripetizione della griglia (204531 token, modello + embedding)

## Problemi noti

- **caserta-certificazioni**: la ISO 9001 sta nel chunk `manutenzione-pulizia-reggia-caserta-disciplinare-050`, ma viene recuperato il 051 → retrieval, milestone 10.
- **villoresi-scadenza**: la tabella "Caratteristiche della procedura" nel chunk `pulizie-villoresi-disciplinare-005` non viene recuperata → milestone 10.
- **regressione-fatturato-senza-gara**: le fasce di iscrizione al registro vengono lette come requisiti di fatturato → da verificare con il critico (milestone 13).
- Ricerche ripetute identiche (fino a 6 volte nella stessa risposta) → da limitare con il critico/orchestrazione, milestone 13.
