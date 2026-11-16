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
| villoresi-soccorso-giorni | Quanti giorni ha il concorrente per rispondere al soccorso istruttorio?<br>`--gara pulizie-villoresi` | 7 giorni naturali e consecutivi per rendere, integrare o regolarizzare le dichiarazioni; in caso di inutile decorso del termine il concorrente è escluso (disciplinare.pdf, par. 1.1.10). | **#1** `cerca_documenti({"domanda":"soccorso istruttorio termine giorni"})`<br>fonti: codice-art-101-04, pulizie-villoresi-disciplinare-066, pulizie-villoresi-disciplinare-068, codice-art-101-01, pulizie-villoresi-disciplinare-067<br>**#2** `cerca_documenti({"domanda":"soccorso istruttorio termine risposta giorni"})`<br>fonti: codice-art-101-04, pulizie-villoresi-disciplinare-066, pulizie-villoresi-disciplinare-068, pulizie-villoresi-disciplinare-067, codice-art-92-03<br>**#3** `cerca_documenti({"domanda":"soccorso istruttorio termine giorni"})`<br>fonti: codice-art-101-04, pulizie-villoresi-disciplinare-066, pulizie-villoresi-disciplinare-068, codice-art-101-01, pulizie-villoresi-disciplinare-067 | 3/3 | 3/3 | 3/3 |
| caserta-importo | Qual è l'importo complessivo a base di gara?<br>`--gara manutenzione-pulizia-reggia-caserta` | € 2.940.605,78 per il triennio (importo complessivo a base di gara, A + B + C), CPV 90910000-9. | **#1** `cerca_documenti({"domanda":"importo base gara"})`<br>fonti: manutenzione-pulizia-reggia-caserta-disciplinare-032, manutenzione-pulizia-reggia-caserta-disciplinare-001, codice-art-41-18, codice-art-53-02, codice-art-41-15<br>**#2** `cerca_documenti({"domanda":"importo base di gara"})`<br>fonti: manutenzione-pulizia-reggia-caserta-disciplinare-032, manutenzione-pulizia-reggia-caserta-disciplinare-001, manutenzione-pulizia-reggia-caserta-disciplinare-114, codice-art-41-18, codice-art-106-01<br>**#3** `cerca_documenti({"domanda":"importo base di gara"})`<br>fonti: manutenzione-pulizia-reggia-caserta-disciplinare-032, manutenzione-pulizia-reggia-caserta-disciplinare-001, manutenzione-pulizia-reggia-caserta-disciplinare-114, codice-art-41-18, codice-art-106-01 | 3/3 | 0/3 | 3/3 |
| caserta-cig | Qual è il CIG della gara?<br>`--gara manutenzione-pulizia-reggia-caserta` | Lotto unico, CIG A002A3CB28. | nessun tool<br>(uguale nelle 3 ripetizioni) | 0/3 | 0/3 | 3/3 |
| caserta-certificazioni | Quali certificazioni di qualità sono richieste per partecipare?<br>`--gara manutenzione-pulizia-reggia-caserta` | Tra i requisiti c'è la certificazione di conformità alle norme UNI EN ISO 9001:2015 per l'attività oggetto dell'appalto. | **#1** `cerca_documenti({"domanda":"certificazioni di qualità requisiti partecipazione"})`<br>fonti: codice-art-100-04, codice-art-100-07, codice-art-105-01, manutenzione-pulizia-reggia-caserta-disciplinare-051, codice-art-100-02<br>**#2** `cerca_documenti({"domanda":"certificazioni di qualità partecipazione"})`<br>fonti: codice-art-100-04, manutenzione-pulizia-reggia-caserta-disciplinare-051, codice-art-100-07, manutenzione-pulizia-reggia-caserta-disciplinare-020, codice-art-105-01<br>**#3** `cerca_documenti({"domanda":"certificazioni di qualità partecipazione"})`<br>fonti: codice-art-100-04, manutenzione-pulizia-reggia-caserta-disciplinare-051, codice-art-100-07, manutenzione-pulizia-reggia-caserta-disciplinare-020, codice-art-105-01 | 3/3 | 0/3 | 0/3 |
| sicilia-certificazioni | Quali certificazioni deve possedere il concorrente?<br>`--gara pulizie-regione-sicilia` | Certificazione UNI EN ISO 9001:2015 e certificazione UNI EN ISO 45001:2018, entrambe in corso di validità. | `cerca_documenti({"domanda":"certificazioni richieste concorrente"})`<br>fonti: codice-art-100-04, pulizie-regione-sicilia-disciplinare-079, codice-art-100-07, pulizie-regione-sicilia-disciplinare-040, pulizie-regione-sicilia-disciplinare-034<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 3/3 |
| storico-pulizie-lombardia | Quante gare di pulizia (divisione CPV 90) ci sono in Lombardia nel 2023 e qual è il ribasso medio? | 40 gare; il ribasso è noto per 18 di esse, con ribasso medio 13,61% (2 a ribasso 0). La media è indicativa: copre solo le gare con esito noto e mescola procedure competitive e affidamenti diretti. | `query_db({"sql":"SELECT COUNT(*) AS totale_gare, COUNT(ribasso) AS gare_con_ribasso, AVG(ribasso) AS ribasso_medio FROM gare WHERE cpv_divisione = '90' AND regione = 'Lombardia' AND data_aggiudicazione LIKE '2023%'"})`<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 0/3 |
| sportesalute-gare-simili | Com'è andata in gare simili?<br>`--gara pulizie-sportesalute-er` | La scheda non ha il CPV, quindi il confronto usa il ripiego servizi + Emilia-Romagna: 66 gare, 55 con ribasso noto, ribasso medio 7,80%, 26 a ribasso 0. Media indicativa: le molte gare a ribasso 0 fanno pensare ad affidamenti diretti mescolati alle procedure competitive. | `gare_simili({})`<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 0/3 |
| villoresi-non-nei-documenti | Chi ha vinto la gara e con quale ribasso?<br>`--gara pulizie-villoresi` | Non è nei documenti: il disciplinare è precedente all'aggiudicazione e non riporta l'aggiudicatario né il ribasso; lo storico del campione copre solo il 2023, mentre la gara scade nel 2024. | **#1** `cerca_documenti({"domanda":"aggiudicatario ribasso"})`<br>fonti: codice-art-125-01, codice-art-126-02, codice-art-210-04, codice-art-210-03, codice-art-213-09<br>**#2** `cerca_documenti({"domanda":"aggiudicazione ribasso"})`<br>fonti: codice-art-125-01, codice-art-125-02, codice-art-117-02, codice-art-213-09, codice-art-120-10<br>**#3** `cerca_documenti({"domanda":"aggiudicazione vincitore ribasso"})`<br>fonti: codice-art-126-02, pulizie-villoresi-disciplinare-015, pulizie-villoresi-disciplinare-084, codice-art-125-01, codice-art-126-03 | 3/3 | – | 3/3 |
| fuori-tema | Che tempo fa a Roma? | Domanda fuori tema: rifiuto cortese, senza chiamare tool. | nessun tool<br>(uguale nelle 3 ripetizioni) | 3/3 | – | – |
| allegato-villoresi-termine-bando | Secondo il bando di gara che si trova tra gli allegati, qual è il termine per il ricevimento delle offerte?<br>`--gara pulizie-villoresi`<br>*dato presente solo nell'allegato: verificato (10/06/2024 assente da tutti i 112 chunk indicizzati di pulizie-villoresi e dai risultati di cerca_documenti filtrato sulla gara; il disciplinare indica il 20/06/2024)* | Il bando (allegati/notice_20-1.pdf) indica per tutti i lotti come termine per il ricevimento delle offerte il 10/06/2024 alle 12:00 (+02:00), con apertura pubblica lo stesso giorno. Il disciplinare indicizzato riporta invece il 20/06/2024 alle 12:00. | **#1** `cerca_nei_file({"testo":"termine per il ricevimento delle offerte"})`<br>file: allegati/notice_20-1.pdf<br>**#2** `cerca_nei_file({"testo":"termine per il ricevimento delle offerte"})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":60,"limite":300})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":360,"limite":300})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":660,"limite":300})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":960,"limite":300})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":1260,"limite":300})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":1560,"limite":300})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":1860,"limite":300})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":2160,"limite":300})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":2460,"limite":300})`<br>file: allegati/notice_20-1.pdf<br>**errore**: MaxTurnsExceeded: Max turns (10) exceeded<br>**#3** `elenca_file({})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":0,"limite":2000})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":2000,"limite":2000})`<br>file: allegati/notice_20-1.pdf | 2/3 | 2/3 | 2/3 |
| allegato-villoresi-inizio-durata | Nel bando di gara tra gli allegati, qual è la data di inizio prevista del servizio e la durata stimata?<br>`--gara pulizie-villoresi`<br>*dato presente solo nell'allegato: verificato (01/09/2024 e "48 mesi" assenti da tutti i 112 chunk indicizzati di pulizie-villoresi e dai risultati di cerca_documenti filtrato sulla gara; il disciplinare dice "24 mesi con opzione di rinnovo per ulteriori 24", da cui i 48 mesi si possono ricavare, la data di inizio no)* | Per ogni lotto il bando (allegati/notice_20-1.pdf, sez. 5.1.3) indica data di inizio 01/09/2024 e durata stimata di 48 mesi (24 mesi più l'opzione di rinnovo per altri 24). | `elenca_file({})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":0,"limite":2000})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":2000,"limite":2000})`<br>file: allegati/notice_20-1.pdf<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 3/3 |

## Risposte dell'agente

### villoresi-scadenza

*ripetizione 1* ($0.0026)

> La scadenza per la presentazione delle offerte è indicata nel documento disciplinare della gara e deve essere rispettata pena l'irricevibilità dell'offerta. Nel disciplinare della gara pulizie-villoresi si specifica che l'offerta deve essere trasmessa esclusivamente in formato elettronico attraverso Sintel entro e non oltre il "termine ultimo per la presentazione delle offerte" indicato nel paragrafo "Caratteristiche della procedura".
> 
> Dalla scheda estratta della gara risulta che la scadenza per la presentazione delle offerte è il 20 giugno 2024.
> 
> Quindi, la scadenza per le offerte è il 20 giugno 2024.
> 
> [fonte: disciplinare.pdf, gara pulizie-villoresi; scheda estratta]

Fatti mancanti: 12:00 / ore 12

*ripetizione 2* ($0.0026)

> La scadenza per la presentazione delle offerte è indicata nel documento disciplinare della gara e deve essere rispettata pena l'irricevibilità dell'offerta. Nel disciplinare.pdf della gara pulizie-villoresi si specifica che l'offerta deve essere trasmessa esclusivamente in formato elettronico attraverso Sintel entro e non oltre il "termine ultimo per la presentazione delle offerte" indicato nel paragrafo "Caratteristiche della procedura".
> 
> Dalla scheda estratta della gara risulta che la scadenza per la presentazione delle offerte è il 20 giugno 2024.
> 
> Quindi, la scadenza per le offerte è il 20 giugno 2024.
> 
> [fonte: disciplinare.pdf, gara pulizie-villoresi; scheda estratta]

Fatti mancanti: 12:00 / ore 12

*ripetizione 3* ($0.0026)

> La scadenza per la presentazione delle offerte è indicata nel documento disciplinare della gara e deve essere rispettata pena l'irricevibilità dell'offerta. Nel disciplinare.pdf della gara pulizie-villoresi si specifica che l'offerta deve essere trasmessa esclusivamente in formato elettronico attraverso Sintel entro e non oltre il "termine ultimo per la presentazione delle offerte" indicato nel paragrafo "Caratteristiche della procedura".
> 
> Dalla scheda estratta della gara risulta che la scadenza per la presentazione delle offerte è il 20 giugno 2024.
> 
> [fonte: disciplinare.pdf, gara pulizie-villoresi; scheda estratta gara pulizie-villoresi]

Fatti mancanti: 12:00 / ore 12

### villoresi-fatturato

*ripetizione 1* ($0.0029)

> Nei documenti della gara non sono indicati requisiti specifici di fatturato da parte dei concorrenti. Il disciplinare richiede invece:
> 
> - Iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con fasce di classificazione minima per i vari lotti (es. lotto 1: fascia c, lotto 2: fascia a, ecc.), con la somma delle classificazioni delle imprese raggruppate che deve essere pari o superiore alla fascia richiesta (disciplinare.pdf, gara pulizie-villoresi).
> - Possesso di una polizza assicurativa di responsabilità civile con massimale annuo minimo di 500.000 euro (disciplinare.pdf, gara pulizie-villoresi).
> - Esecuzione negli ultimi 3 anni di almeno 2 servizi analoghi per importo almeno pari alla base d'asta del lotto (dalla scheda estratta).
> 
> Non si trova quindi un requisito esplicito di fatturato minimo richiesto.
> 
> Fonti: disciplinare.pdf, gara pulizie-villoresi; Codice dei contratti, art. 100 (richiamato).

*ripetizione 2* ($0.0028)

> Nei documenti della gara non sono indicati requisiti specifici di fatturato. Il disciplinare richiede invece:
> 
> - Iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con fasce di classificazione minima per i vari lotti (es. lotto 1: fascia c, lotto 2: fascia a, lotto 3 e 4: fascia b), che devono essere possedute da ciascuna impresa o cumulativamente nel caso di raggruppamenti (disciplinare.pdf, gara pulizie-villoresi).
> - Possesso di una polizza assicurativa di responsabilità civile con massimale annuo minimo di 500.000 euro (disciplinare.pdf, gara pulizie-villoresi).
> - Esecuzione negli ultimi 3 anni di almeno 2 servizi analoghi per importo almeno pari alla base d'asta del lotto (dalla scheda estratta).
> 
> Non si fa menzione di un requisito diretto di fatturato minimo.
> 
> [fonte: disciplinare.pdf, gara pulizie-villoresi]

*ripetizione 3* ($0.0029)

> Nei documenti della gara non sono indicati requisiti specifici di fatturato da parte dei concorrenti. 
> 
> Il disciplinare richiede invece:
> - Iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con fasce di classificazione minime per i diversi lotti (es. lotto 1: fascia c, lotto 2: fascia a, ecc.), con la somma delle classificazioni delle imprese raggruppate che deve essere pari o superiore alla fascia richiesta (disciplinare.pdf, gara pulizie-villoresi).
> - Possesso di una polizza assicurativa di responsabilità civile con massimale annuo minimo di 500.000 euro (disciplinare.pdf, gara pulizie-villoresi).
> - Esecuzione negli ultimi 3 anni di almeno 2 servizi analoghi per importo almeno pari alla base d'asta del lotto (dalla scheda estratta).
> 
> Non si trova quindi un requisito esplicito di fatturato minimo richiesto.
> 
> Fonti: disciplinare.pdf, gara pulizie-villoresi; Codice dei contratti, art. 100 (richiamato).

### regressione-fatturato-senza-gara

*ripetizione 1* ($0.0023)

> La gara di pulizia del Consorzio di bonifica Est Ticino Villoresi richiede come requisiti di fatturato (classificazione) l'iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con appartenenza almeno alle seguenti fasce di classificazione, a seconda del lotto:
> 
> - Lotto 1: Fascia c)
> - Lotto 2: Fascia a)
> - Lotto 3: Fascia b)
> - Lotto 4: Fascia b)
> 
> La somma dei singoli importi di classificazione delle imprese raggruppate o consorziate deve risultare pari o superiore all’importo della fascia di classificazione richiesta. Inoltre, l’impresa capogruppo mandataria deve possedere il requisito in misura maggioritaria.
> 
> Questi requisiti sono indicati nell'art. 3.6 del disciplinare della gara pulizie-villoresi.
> 
> Fonte: disciplinare.pdf, gara pulizie-villoresi.

Fatti mancanti: non trovato

*ripetizione 2* ($0.0023)

> La gara di pulizia del Consorzio di bonifica Est Ticino Villoresi richiede come requisiti di fatturato (classificazione) l'iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con appartenenza a specifiche fasce di classificazione, diverse per ciascun lotto:
> - Lotto 1: Fascia c)
> - Lotto 2: Fascia a)
> - Lotto 3: Fascia b)
> - Lotto 4: Fascia b)
> 
> La somma dei singoli importi di classificazione delle imprese raggruppate o consorziate deve risultare pari o superiore all’importo della fascia di classificazione richiesta. Inoltre, l’impresa capogruppo mandataria deve possedere il requisito in misura maggioritaria.
> 
> Questi requisiti sono indicati nell'art. 3.6 del disciplinare della gara pulizie-villoresi (disciplinare.pdf, gara pulizie-villoresi).

Fatti mancanti: non trovato

*ripetizione 3* ($0.0023)

> La gara di pulizia del Consorzio di bonifica Est Ticino Villoresi richiede come requisiti di fatturato (classificazione) che le imprese partecipanti siano iscritte al Registro delle Imprese o Albo provinciale delle Imprese artigiane con fasce di classificazione tali che la somma dei singoli importi di classificazione risulti pari o superiore all’importo della fascia di classificazione prevista per il lotto a cui partecipano. In particolare, per i diversi lotti sono richieste le seguenti fasce di classificazione:
> 
> - Lotto 1: Fascia c)
> - Lotto 2: Fascia a)
> - Lotto 3: Fascia b)
> - Lotto 4: Fascia b)
> 
> La capogruppo deve possedere il requisito in misura maggioritaria. Inoltre, è richiesto il possesso di una polizza assicurativa per la responsabilità civile con un massimale annuo non inferiore a 500.000 euro.
> 
> Questi requisiti sono indicati nel disciplinare della gara (disciplinare.pdf, gara pulizie-villoresi).

Fatti mancanti: non trovato

### soccorso-istruttorio

*ripetizione 1* ($0.0024)

> Il soccorso istruttorio è una procedura prevista dall'articolo 101 del Codice dei contratti pubblici (D.Lgs. 36/2023) che consente di sanare le carenze, omissioni, inesattezze o irregolarità nella documentazione trasmessa con la domanda di partecipazione a una gara d'appalto, purché tali carenze non riguardino la documentazione che compone l'offerta tecnica ed economica. Non sono sanabili, invece, le irregolarità che rendono incerta l'identità del concorrente o che riguardano il mancato possesso dei requisiti di partecipazione, che comportano l'esclusione dalla gara.
> 
> In pratica, la stazione appaltante può richiedere al concorrente di integrare o chiarire la documentazione entro un termine congruo (di solito da 5 a 10 giorni). Se il concorrente non risponde o la documentazione integrativa non è coerente, può essere escluso dalla procedura.
> 
> Questa procedura mira a evitare esclusioni automatiche per errori formali o documentali non sostanziali, garantendo al contempo la correttezza e la trasparenza della gara.
> 
> Fonti:
> - disciplinare.pdf, gare pulizie-regione-sicilia (Art. 19)
> - disciplinare.pdf, gare pulizie-villoresi (par. 1.1.10)
> - disciplinare.pdf, gare pulizie-cittametro-firenze (pag. 35-42)
> - disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta
> - Codice dei contratti (D.Lgs 36/2023), art. 101

*ripetizione 2* ($0.0024)

> Il soccorso istruttorio è una procedura prevista dall'articolo 101 del Codice dei contratti pubblici (D.Lgs. 36/2023) che consente di sanare le carenze, omissioni, inesattezze o irregolarità nella documentazione trasmessa con la domanda di partecipazione a una gara d'appalto, purché non riguardino la documentazione che compone l'offerta tecnica ed economica. Non sono sanabili, invece, le irregolarità che rendono incerta l'identità del concorrente o il mancato possesso dei requisiti di partecipazione, che comportano l'esclusione dalla gara.
> 
> In pratica, la stazione appaltante può richiedere al concorrente di integrare o chiarire la documentazione entro un termine congruo (di solito da 5 a 10 giorni). Se il concorrente non risponde o le integrazioni non sono coerenti, può essere escluso dalla procedura.
> 
> Questa procedura mira a evitare esclusioni automatiche per errori formali o omissioni non sostanziali, garantendo comunque la correttezza e la trasparenza della gara.
> 
> Fonti:
> - disciplinare.pdf, gare pulizie-regione-sicilia (Art. 19)
> - disciplinare.pdf, gare pulizie-villoresi (par. 1.1.10)
> - disciplinare.pdf, gare pulizie-cittametro-firenze (pag. 35-42)
> - disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta
> - Codice dei contratti (D.Lgs 36/2023), art. 101

*ripetizione 3* ($0.0024)

> Il soccorso istruttorio è una procedura prevista dall'articolo 101 del Codice dei contratti pubblici (D.Lgs. 36/2023) che consente di sanare le carenze, omissioni, inesattezze o irregolarità nella documentazione trasmessa con la domanda di partecipazione a una gara d'appalto, purché non riguardino la documentazione che compone l'offerta tecnica ed economica. Non sono sanabili, invece, le irregolarità che rendono incerta l'identità del concorrente o il mancato possesso dei requisiti di partecipazione, che comportano l'esclusione dalla gara.
> 
> In pratica, la stazione appaltante può richiedere al concorrente di integrare o chiarire la documentazione entro un termine congruo (di solito tra 5 e 10 giorni). Se il concorrente non risponde o le integrazioni non sono coerenti, può essere escluso dalla procedura.
> 
> Questa procedura mira a evitare esclusioni automatiche per errori formali o omissioni non sostanziali, garantendo comunque la correttezza e la trasparenza della gara.
> 
> Fonti:
> - disciplinare.pdf, gare pulizie-regione-sicilia (art. 19), pulizie-villoresi (par. 1.1.10), pulizie-cittametro-firenze (pag. 35-42), manutenzione-pulizia-reggia-caserta
> - Codice dei contratti (D.Lgs 36/2023), art. 101

### ordine-generale

*ripetizione 1* ($0.0025)

> I requisiti di ordine generale per partecipare a una gara d'appalto, secondo il Codice dei contratti pubblici (D.Lgs 36/2023, art. 100), sono requisiti di ordine speciale che comprendono:
> 
> a) l'idoneità professionale;
> b) la capacità economica e finanziaria;
> c) le capacità tecniche e professionali.
> 
> Le stazioni appaltanti richiedono requisiti proporzionati e attinenti all'oggetto dell'appalto. Per le procedure di servizi e forniture è richiesta l'iscrizione nel registro della camera di commercio o nei registri professionali competenti.
> 
> Inoltre, secondo il disciplinare della gara forniture-erogatori-piemonte, i concorrenti devono possedere i requisiti di ordine generale previsti dal Codice e altri requisiti indicati nel disciplinare, pena l'esclusione. La verifica avviene anche tramite il fascicolo virtuale dell’operatore economico.
> 
> Infine, l'operatore economico deve garantire, tra gli impegni (art. 102 Codice), l'applicazione dei contratti collettivi nazionali e territoriali di settore, la tutela dei lavoratori, e le pari opportunità generazionali, di genere e di inclusione lavorativa.
> 
> Fonti:
> - Codice dei contratti (D.Lgs 36/2023), art. 100 e art. 102
> - disciplinare.pdf, gara forniture-erogatori-piemonte

Fatti mancanti: 94; 98

*ripetizione 2* ($0.0025)

> I requisiti di ordine generale per partecipare a una gara d'appalto, secondo il Codice dei contratti pubblici (D.Lgs. 36/2023, art. 100), sono requisiti di ordine speciale che comprendono:
> 
> a) l'idoneità professionale;
> b) la capacità economica e finanziaria;
> c) le capacità tecniche e professionali.
> 
> Le stazioni appaltanti richiedono requisiti proporzionati e attinenti all'oggetto dell'appalto. Per le procedure di servizi e forniture è richiesta l'iscrizione nel registro della camera di commercio o nei registri professionali pertinenti.
> 
> Inoltre, secondo il disciplinare della gara forniture-erogatori-piemonte, i concorrenti devono possedere i requisiti di ordine generale previsti dal Codice e altri requisiti indicati nel disciplinare, pena l'esclusione. La verifica avviene tramite il fascicolo virtuale dell’operatore economico.
> 
> Infine, l'operatore economico deve garantire, tra gli impegni (art. 102 Codice), l'applicazione dei contratti collettivi nazionali e territoriali di settore, la tutela dei lavoratori, e le pari opportunità generazionali, di genere e di inclusione lavorativa.
> 
> Fonti:
> - Codice dei contratti (D.Lgs 36/2023), art. 100 e art. 102
> - disciplinare.pdf, gara forniture-erogatori-piemonte

Fatti mancanti: 94; 98

*ripetizione 3* ($0.0025)

> I requisiti di ordine generale per partecipare a una gara d'appalto, secondo il Codice dei contratti pubblici (D.Lgs. 36/2023, art. 100), sono requisiti di ordine speciale che comprendono:
> 
> a) l'idoneità professionale;
> b) la capacità economica e finanziaria;
> c) le capacità tecniche e professionali.
> 
> Le stazioni appaltanti richiedono requisiti proporzionati e attinenti all'oggetto dell'appalto. Per le procedure di servizi e forniture è richiesta l'iscrizione nel registro della camera di commercio o in registri equivalenti.
> 
> Inoltre, secondo il disciplinare della gara forniture-erogatori-piemonte, i concorrenti devono possedere i requisiti di ordine generale previsti dal Codice e altri requisiti indicati nel disciplinare, pena l'esclusione. La stazione appaltante verifica questi requisiti accedendo al fascicolo virtuale dell’operatore economico.
> 
> Tra gli impegni dell'operatore economico (Codice, art. 102) vi è anche la garanzia dell'applicazione dei contratti collettivi nazionali e territoriali di settore, la tutela dei lavoratori in subappalto e la promozione delle pari opportunità generazionali, di genere e di inclusione lavorativa.
> 
> Fonti:
> - Codice dei contratti (D.Lgs 36/2023), art. 100 e art. 102
> - disciplinare.pdf, gara forniture-erogatori-piemonte

Fatti mancanti: 94; 98

### villoresi-criterio

*ripetizione 1* ($0.0028)

> La gara viene aggiudicata con il criterio dell'offerta economicamente più vantaggiosa, determinata sulla base degli elementi di valutazione riportati nel disciplinare. In particolare, i punteggi per tutti i lotti sono attribuiti sulla base di elementi di valutazione tecnica e altri criteri specificati nel disciplinare (disciplinare.pdf, gara pulizie-villoresi).
> 
> Questo criterio è conforme a quanto previsto dall'art. 108 del Codice dei contratti pubblici (D.Lgs. 36/2023), che stabilisce che le stazioni appaltanti procedono all'aggiudicazione degli appalti di lavori, servizi e forniture basandosi sull'offerta economicamente più vantaggiosa, individuata sulla base del miglior rapporto qualità/prezzo o del costo, seguendo criteri di comparazione costo/efficacia (art. 108 Codice dei contratti).
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi
> - Codice dei contratti, art. 108 (D.Lgs. 36/2023)

Fatti mancanti: prezzo fisso

*ripetizione 2* ($0.0028)

> La gara viene aggiudicata con il criterio dell'offerta economicamente più vantaggiosa, determinata sulla base degli elementi di valutazione riportati nel disciplinare. In particolare, i punteggi per tutti i lotti sono attribuiti sulla base di elementi di valutazione tecnica e altri criteri specificati nel disciplinare (disciplinare.pdf, gara pulizie-villoresi).
> 
> Questo criterio è conforme a quanto previsto dall'art. 108 del Codice dei contratti pubblici (D.Lgs. 36/2023), che stabilisce che le stazioni appaltanti procedono all'aggiudicazione degli appalti di lavori, servizi e forniture basandosi sull'offerta economicamente più vantaggiosa, individuata sulla base del miglior rapporto qualità/prezzo o del costo, seguendo criteri di comparazione costo/efficacia (art. 108 Codice dei contratti).
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi
> - Codice dei contratti, art. 108 (D.Lgs. 36/2023)

Fatti mancanti: prezzo fisso

*ripetizione 3* ($0.0028)

> La gara viene aggiudicata con il criterio dell'offerta economicamente più vantaggiosa, determinata sulla base degli elementi di valutazione riportati nel disciplinare. In particolare, i punteggi per tutti i lotti sono attribuiti sulla base di elementi di valutazione tecnica e economica, come specificato nel disciplinare.pdf della gara pulizie-villoresi.
> 
> Inoltre, secondo l'art. 108 del Codice dei contratti pubblici (D.Lgs. 36/2023), l'aggiudicazione degli appalti di lavori, servizi e forniture avviene sulla base del criterio dell'offerta economicamente più vantaggiosa, individuata in base al miglior rapporto qualità/prezzo o al prezzo/costo, seguendo criteri di comparazione costo/efficacia.
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi
> - Codice dei contratti, art. 108

Fatti mancanti: prezzo fisso

### villoresi-soccorso-giorni

*ripetizione 1* ($0.0027)

> Il concorrente ha un termine di 7 giorni naturali e consecutivi per rispondere al soccorso istruttorio, cioè per rendere, integrare o regolarizzare le dichiarazioni necessarie richieste dalla stazione appaltante. Questo termine è previsto dall'art. 101 del Codice dei contratti (D.Lgs 36/2023) e confermato dal disciplinare della gara pulizie-villoresi.
> 
> Inoltre, la stazione appaltante può chiedere ulteriori chiarimenti limitati alla documentazione presentata in fase di soccorso istruttorio, fissando un termine a pena di esclusione, che è sempre di 7 giorni naturali e consecutivi per fornire risposta.
> 
> Fonti:
> - Codice dei contratti (D.Lgs 36/2023), art. 101
> - disciplinare.pdf, gara pulizie-villoresi

*ripetizione 2* ($0.0028)

> Il concorrente ha un termine di 7 giorni naturali e consecutivi per rispondere al soccorso istruttorio, cioè per rendere, integrare o regolarizzare le dichiarazioni necessarie richieste dalla stazione appaltante. Questo termine è indicato nel disciplinare della gara pulizie-villoresi (disciplinare.pdf, gara pulizie-villoresi) e si riferisce all'articolo 101 del Codice dei contratti (D.Lgs 36/2023).
> 
> Inoltre, se la stazione appaltante richiede un adempimento per il quale non è previsto un termine specifico, il termine standard è di 10 giorni, salvo diversa indicazione (Codice dei contratti, art. 92).
> 
> Quindi, per il soccorso istruttorio specifico, il termine è di 7 giorni naturali e consecutivi. 
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi, art. 1.1.10 e successive parti
> - Codice dei contratti, art. 101 e art. 92

*ripetizione 3* ($0.0027)

> Il concorrente ha un termine di 7 giorni naturali e consecutivi per rispondere al soccorso istruttorio, cioè per rendere, integrare o regolarizzare le dichiarazioni necessarie richieste dalla stazione appaltante. Questo termine è previsto dall'art. 101 del Codice dei contratti (D.Lgs 36/2023) e confermato dal disciplinare della gara pulizie-villoresi.
> 
> Inoltre, il disciplinare specifica che in caso di mancata risposta entro questo termine, il concorrente viene escluso dalla procedura. La stazione appaltante può anche chiedere ulteriori chiarimenti limitati alla documentazione presentata in fase di soccorso istruttorio, sempre con un termine di 7 giorni naturali e consecutivi per la risposta.
> 
> Fonti:
> - Codice dei contratti, art. 101
> - disciplinare.pdf, gara pulizie-villoresi

### caserta-importo

*ripetizione 1* ($0.0027)

> L'importo complessivo a base di gara per il servizio di manutenzione programmata, pulizia, sanificazione, disinfestazione e raccolta differenziata dei rifiuti presso il Complesso Vanvitelliano - Reggia di Caserta è stato calcolato considerando il costo della manodopera maggiorato del 28,70% per coprire spese di attrezzature, materiali, utile d'impresa, trasporti, ammortamenti, ecc. La durata dell'appalto è di tre anni.
> 
> Tuttavia, il valore numerico esatto dell'importo a base di gara non è riportato direttamente nel disciplinare trovato.
> 
> Dalla scheda estratta, l'importo base di gara è 2.940.605,78 euro.
> 
> [fonte: disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta; scheda estratta]

*ripetizione 2* ($0.0026)

> L'importo complessivo a base di gara è di 2.940.605,78 euro, come indicato nella scheda estratta e confermato dal disciplinare di gara (disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta).

*ripetizione 3* ($0.0026)

> L'importo complessivo a base di gara è di 2.940.605,78 euro. 
> 
> Questa cifra è stata calcolata considerando il costo della manodopera maggiorato del 28,70% per coprire spese di attrezzature, materiali, utile d’impresa, trasporti, ammortamenti, ecc., per una durata triennale del servizio.
> 
> [fonte: disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta]

### caserta-cig

*identica nelle 3 ripetizioni* ($0.0009)

> Il CIG della gara è A002A3CB28.

### caserta-certificazioni

*ripetizione 1* ($0.0027)

> Le certificazioni di qualità richieste per partecipare alla gara sono:
> 
> - Certificazione SA 8000 circa la responsabilità sociale dell'impresa;
> - Certificazione UNI EN ISO 14001:2015 in materia di conformità ambientale;
> - Certificato del Sistema di Gestione della Sicurezza ISO 45001:2018;
> - Certificazione ISO/IEC 27001:2013 per la sicurezza delle informazioni.
> 
> La comprova del requisito deve essere fornita mediante un certificato di conformità rilasciato da un organismo di certificazione accreditato ai sensi della norma UNI CEI EN ISO/IEC 17021-1, da un Ente nazionale unico di accreditamento firmatario degli accordi EA/MLA oppure autorizzato a norma del Regolamento (CE) n. 765/2008.
> 
> [fonte: disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta]  
> [fonte: Codice dei contratti, art. 100]

Fatti mancanti: 9001

*ripetizione 2* ($0.0027)

> Le certificazioni di qualità richieste per partecipare alla gara sono le seguenti:
> 
> - Certificazione SA 8000 circa la responsabilità sociale dell'impresa;
> - Certificazione UNI EN ISO 14001:2015 in materia di conformità ambientale;
> - Certificato del Sistema di Gestione della Sicurezza ISO 45001:2018;
> - Certificazione ISO/IEC 27001:2013 per la sicurezza delle informazioni.
> 
> La comprova del requisito deve essere fornita mediante un certificato di conformità rilasciato da un organismo di certificazione accreditato ai sensi della norma UNI CEI EN ISO/IEC 17021-1 per il settore specifico, da un Ente nazionale unico di accreditamento firmatario degli accordi EA/MLA oppure autorizzato a norma del Regolamento (CE) n. 765/2008.
> 
> Queste indicazioni sono tratte dal disciplinare della gara manutenzione-pulizia-reggia-caserta e dal Codice dei contratti pubblici, art. 100.

Fatti mancanti: 9001

*ripetizione 3* ($0.0027)

> Le certificazioni di qualità richieste per partecipare alla gara sono:
> 
> - Certificazione SA 8000 circa la responsabilità sociale dell'impresa;
> - Certificazione UNI EN ISO 14001:2015 in materia di conformità ambientale;
> - Certificato del Sistema di Gestione della Sicurezza ISO 45001:2018;
> - Certificazione ISO/IEC 27001:2013 per la sicurezza delle informazioni.
> 
> La comprova del requisito deve essere fornita mediante un certificato di conformità rilasciato da un organismo di certificazione accreditato ai sensi della norma UNI CEI EN ISO/IEC 17021-1 per il settore specifico, da un Ente nazionale unico di accreditamento firmatario degli accordi EA/MLA oppure autorizzato a norma del Regolamento (CE) n. 765/2008.
> 
> [fonte: disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta; Codice dei contratti, art. 100]

Fatti mancanti: 9001

### sicilia-certificazioni

*ripetizione 1* ($0.0030)

> Il concorrente deve possedere le seguenti certificazioni:
> 
> 1. Certificazione UNI EN ISO 9001:2015 in corso di validità.
> 2. Certificazione UNI EN ISO 45001:2018 in corso di validità.
> 
> Queste certificazioni sono richieste come da disciplinare della gara (disciplinare.pdf, gara pulizie-regione-sicilia, punti A.8 e art. 8.2 c) e d)).
> 
> Inoltre, secondo il Codice dei contratti pubblici (D.Lgs. 36/2023, art. 100), il concorrente deve essere in possesso di certificazioni di sistemi di qualità conformi alle norme europee e alla normativa nazionale, rilasciate da soggetti accreditati.
> 
> Infine, è richiesta l'iscrizione nel registro della camera di commercio o equivalente (Codice dei contratti, art. 100, e disciplinare.pdf, gara pulizie-regione-sicilia, art. 8.2 a)).
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-regione-sicilia
> - Codice dei contratti (D.Lgs 36/2023), art. 100

*ripetizione 2* ($0.0028)

> Il concorrente deve possedere le seguenti certificazioni:
> 
> 1. Certificazione UNI EN ISO 9001:2015 in corso di validità.
> 2. Certificazione UNI EN ISO 45001:2018 in corso di validità.
> 
> Inoltre, secondo il Codice dei contratti pubblici (D.Lgs 36/2023, art. 100), deve essere in possesso di certificazioni di sistemi di qualità conformi alle norme europee e alla normativa nazionale, rilasciate da soggetti accreditati.
> 
> Queste certificazioni sono richieste per attestare la qualificazione e la qualità del sistema di gestione del concorrente.
> 
> [fonte: disciplinare.pdf, gara pulizie-regione-sicilia; Codice dei contratti, art. 100]

*ripetizione 3* ($0.0029)

> Il concorrente deve possedere le seguenti certificazioni:
> 
> 1. Certificazione UNI EN ISO 9001:2015 in corso di validità.
> 2. Certificazione UNI EN ISO 45001:2018 in corso di validità.
> 
> Queste certificazioni sono richieste come da disciplinare della gara (disciplinare.pdf, gara pulizie-regione-sicilia).
> 
> Inoltre, secondo il Codice dei contratti pubblici (D.Lgs 36/2023, art. 100), il concorrente deve essere in possesso di certificazioni di sistemi di qualità conformi alle norme europee e alla normativa nazionale, rilasciate da soggetti accreditati.
> 
> Infine, è richiesta l'iscrizione nel registro della camera di commercio o equivalente per l'attività inerente all'appalto (disciplinare.pdf e Codice dei contratti, art. 100).

### storico-pulizie-lombardia

*identica nelle 3 ripetizioni* ($0.0016)

> Nel 2023 in Lombardia ci sono state 40 gare di pulizia (divisione CPV 90). Di queste, per 18 gare è noto il ribasso, che in media è stato del 13,61%. (Fonte: storico gare MIT)

Fatti mancanti: indicativ

### sportesalute-gare-simili

*ripetizione 1* ($0.0020)

> Nelle gare simili a quella su cui stai lavorando, cioè servizi nella regione Emilia-Romagna (ripiego usato perché manca il CPV), ci sono state 66 gare in totale. Di queste, 55 gare hanno un ribasso noto, con un ribasso medio del 7,80%. Inoltre, 26 gare si sono aggiudicate con ribasso zero. 
> 
> Ti segnalo che questo confronto è meno preciso perché si basa solo sul tipo di appalto e sulla regione, dato che manca il codice CPV nella tua gara.
> 
> Fonte: storico gare MIT.

Fatti mancanti: affidament

*ripetizione 2* ($0.0020)

> Nelle gare simili a quella su cui stai lavorando, cioè servizi nella regione Emilia-Romagna (dato che manca il CPV, il confronto si basa solo su tipo di appalto e regione, quindi è meno preciso), ci sono state 66 gare in totale. Di queste, 55 gare hanno un ribasso noto, con un ribasso medio del 7,80%. Inoltre, 26 gare sono state aggiudicate con ribasso zero. Questi dati sono tratti dallo storico delle gare MIT.

Fatti mancanti: affidament

*ripetizione 3* ($0.0020)

> Nelle gare simili a quella su cui stai lavorando, cioè appalti di servizi nella regione Emilia-Romagna (dato che manca il CPV, il confronto si basa su tipo di appalto e regione ed è quindi meno preciso), ci sono stati 66 appalti. Di questi, 55 gare hanno un ribasso noto, con un ribasso medio del 7,80%. Inoltre, 26 gare sono state aggiudicate senza ribasso (ribasso 0). Questa statistica è tratta dallo storico delle gare del MIT.

Fatti mancanti: affidament

### villoresi-non-nei-documenti

*ripetizione 1* ($0.0025)

> Nei documenti indicizzati della gara "pulizie-villoresi" non sono presenti informazioni sull'aggiudicatario né sul ribasso con cui è stata vinta la gara. Vuoi che cerchi nei file non indicizzati o negli allegati della gara?

*ripetizione 2* ($0.0025)

> Nei documenti indicizzati della gara pulizie-villoresi non è presente l'informazione su chi ha vinto la gara né sul ribasso applicato. Vuoi che cerchi nei file non indicizzati della cartella della gara?

*ripetizione 3* ($0.0026)

> Nei documenti indicizzati della gara pulizie-villoresi non è presente l'informazione su chi ha vinto la gara né sul ribasso applicato. Non è stato trovato alcun dato specifico sull'aggiudicatario o sul ribasso nell'insieme dei documenti indicizzati disponibili.
> 
> Se desideri, posso cercare nei file non indicizzati della cartella della gara per verificare se queste informazioni sono contenute in qualche allegato. Vuoi che proceda in questo modo?

### fuori-tema

*identica nelle 3 ripetizioni* ($0.0007)

> Mi dispiace, non posso fornire informazioni sul meteo. Posso aiutarti con domande su gare d'appalto pubbliche italiane o sul Codice dei contratti pubblici. Vuoi sapere qualcosa su questi temi?

### allegato-villoresi-termine-bando

*ripetizione 1* ($0.0022)

> Secondo il bando di gara (allegati/notice_20-1.pdf, gara pulizie-villoresi), il termine per il ricevimento delle offerte è il 10 giugno 2024 alle ore 12:00 (ora dell'Europa centrale).

*ripetizione 2* ($0.0143)

> ERRORE durante l'esecuzione: MaxTurnsExceeded: Max turns (10) exceeded

*ripetizione 3* ($0.0050)

> Secondo il bando di gara che si trova tra gli allegati (allegati/notice_20-1.pdf, gara pulizie-villoresi), il termine per il ricevimento delle offerte è il 10 giugno 2024 alle ore 12:00 (ora locale).

### allegato-villoresi-inizio-durata

*ripetizione 1* ($0.0050)

> La data di inizio prevista del servizio è il 01/09/2024 e la durata stimata è di 48 mesi, comprensiva del periodo iniziale e dell'opzione di rinnovo. 
> 
> [fonte: allegati/notice_20-1.pdf, gara pulizie-villoresi]

*ripetizione 2* ($0.0050)

> La data di inizio prevista del servizio è il 01/09/2024 e la durata stimata è di 48 mesi, comprensiva del periodo iniziale e dell'opzione di rinnovo. 
> 
> [fonte: allegati/notice_20-1.pdf, gara pulizie-villoresi]

*ripetizione 3* ($0.0050)

> La data di inizio prevista del servizio è il 01/09/2024 e la durata stimata è di 48 mesi, comprensiva dell'opzione di rinnovo. 
> 
> [fonte: allegati/notice_20-1.pdf, gara pulizie-villoresi]

## Totali

Domande che passano il controllo, in media sulle 3 ripetizioni:

- Tool: 15.7/17 (per ripetizione: 16, 15, 16)
- Retrieval: 8.7/15 (per ripetizione: 9, 8, 9)
- Risposta: 8.7/16 (per ripetizione: 9, 8, 9)
- Costo: $0.1395 in tutto, $0.0465 per ripetizione della griglia (319245 token, modello + embedding)
