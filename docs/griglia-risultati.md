# Griglia di valutazione: risultati

Baseline della milestone 8, eseguita il 2026-11-16 con `python scripts/valuta.py --ripetizioni 3`: modello `gpt-4.1-mini`, temperatura 0, una sessione nuova per ogni domanda e ripetizione, storico `dati/gare.db` con 718 gare. Domande e risposte vere in `dati/griglia.json`. Esiti della risposta ricalcolati sulle stesse risposte, senza nuove chiamate, dopo che `valuta.py` riconosce più formule di "non trovato" (cambia solo villoresi-non-nei-documenti, da 2/3 a 3/3).

Esiti: **tool** = chiamati i tool attesi (nessuno se fuori tema); **retrieval** = i tool hanno restituito la fonte attesa; **risposta** = presenti i fatti attesi e assenti quelli vietati. Ogni cella dice in quante delle 3 ripetizioni il controllo passa. Controlli automatici su stringhe, nessun LLM come giudice. – = non applicabile.

| id | domanda | risposta vera | strada presa | tool | retrieval | risposta |
|---|---|---|---|---|---|---|
| villoresi-scadenza | Qual è la scadenza per le offerte?<br>`--gara pulizie-villoresi` | Il termine ultimo per la presentazione delle offerte è il 20/06/2024 alle ore 12:00 (disciplinare.pdf, "Caratteristiche della procedura"); la prima seduta di gara è lo stesso giorno alle 14:00. | `cerca_documenti({"domanda":"scadenza presentazione offerte"})`<br>fonti: codice-art-92-03, pulizie-villoresi-disciplinare-042, codice-art-92-02, codice-art-33-05, codice-art-92-01<br>(uguale nelle 3 ripetizioni) | 3/3 | 0/3 | 0/3 |
| villoresi-fatturato | Quali requisiti di fatturato chiede?<br>`--gara pulizie-villoresi` | Nessun requisito di fatturato. Come capacità economico-finanziaria il disciplinare (par. 1.6 b) chiede una polizza assicurativa di responsabilità civile con massimale annuo non inferiore a € 500.000,00; come idoneità professionale l'iscrizione al Registro delle Imprese/Albo artigiani (fasce c, a, b, b per i lotti 1-4); come capacità tecnica almeno 2 servizi analoghi nell'ultimo triennio per un importo complessivo almeno pari alla base d'asta del lotto. | `cerca_documenti({"domanda":"requisiti fatturato"})`<br>fonti: pulizie-villoresi-disciplinare-034, pulizie-villoresi-disciplinare-036, pulizie-villoresi-disciplinare-035, codice-art-103-01, pulizie-villoresi-disciplinare-030<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 3/3 |
| regressione-fatturato-senza-gara | Quali requisiti di fatturato chiede la gara di pulizia del Consorzio di bonifica Est Ticino Villoresi? | Nessun requisito di fatturato (vedi villoresi-fatturato). Regressione della milestone 5: senza filtro per gara l'agente attribuiva a Villoresi il fatturato minimo di € 1.250.000, che è un requisito della Reggia di Caserta. | `cerca_documenti({"domanda":"requisiti di fatturato","gara":"pulizie-villoresi"})`<br>fonti: pulizie-villoresi-disciplinare-034, pulizie-villoresi-disciplinare-036, pulizie-villoresi-disciplinare-035, codice-art-103-01, pulizie-villoresi-disciplinare-030<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 0/3 |
| soccorso-istruttorio | Cos'è il soccorso istruttorio? | È la procedura dell'art. 101 del D.Lgs. 36/2023 con cui la stazione appaltante assegna un termine al concorrente per integrare o regolarizzare la documentazione amministrativa carente (non l'offerta tecnica ed economica); se il concorrente non provvede nel termine è escluso. | `cerca_documenti({"domanda":"soccorso istruttorio","gara":null})`<br>fonti: pulizie-regione-sicilia-disciplinare-099, pulizie-villoresi-disciplinare-066, pulizie-cittametro-firenze-disciplinare-170, manutenzione-pulizia-reggia-caserta-disciplinare-082, codice-art-101-04<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 3/3 |
| ordine-generale | Quali sono i requisiti di ordine generale per partecipare a una gara d'appalto? | Sono disciplinati dal Capo II ("I requisiti di ordine generale") del Titolo IV, Parte V del Codice, artt. 94-98: art. 94 cause di esclusione automatica, art. 95 cause di esclusione non automatica, art. 96 disciplina dell'esclusione, art. 97 cause di esclusione di partecipanti a raggruppamenti, art. 98 illecito professionale grave. L'art. 100 riguarda invece i requisiti di ordine speciale. | `cerca_documenti({"domanda":"requisiti di ordine generale partecipazione gara d'appalto","gara":null})`<br>fonti: codice-art-100-01, pulizie-regione-sicilia-disciplinare-034, forniture-erogatori-piemonte-disciplinare-032, forniture-erogatori-piemonte-disciplinare-041, codice-art-102-02<br>(uguale nelle 3 ripetizioni) | 3/3 | 0/3 | 0/3 |
| villoresi-criterio | Con quale criterio viene aggiudicata la gara?<br>`--gara pulizie-villoresi` | Offerta economicamente più vantaggiosa con la formula del prezzo fisso, ai sensi dell'art. 108 comma 5 del D.Lgs. 36/2023: la competizione è solo sulla qualità. | `cerca_documenti({"domanda":"criterio aggiudicazione"})`<br>fonti: pulizie-villoresi-disciplinare-084, codice-art-108-01, codice-art-108-13, codice-art-108-04, codice-art-108-14<br>(uguale nelle 3 ripetizioni) | 3/3 | 0/3 | 0/3 |
| villoresi-soccorso-giorni | Quanti giorni ha il concorrente per rispondere al soccorso istruttorio?<br>`--gara pulizie-villoresi` | 7 giorni naturali e consecutivi per rendere, integrare o regolarizzare le dichiarazioni; in caso di inutile decorso del termine il concorrente è escluso (disciplinare.pdf, par. 1.1.10). | **#1** `cerca_documenti({"domanda":"soccorso istruttorio termine risposta giorni"})`<br>fonti: codice-art-101-04, pulizie-villoresi-disciplinare-066, pulizie-villoresi-disciplinare-068, pulizie-villoresi-disciplinare-067, codice-art-92-03<br>**#2** `cerca_documenti({"domanda":"soccorso istruttorio termine giorni"})`<br>fonti: codice-art-101-04, pulizie-villoresi-disciplinare-066, pulizie-villoresi-disciplinare-068, codice-art-101-01, pulizie-villoresi-disciplinare-067<br>**#3** `cerca_documenti({"domanda":"soccorso istruttorio termine giorni"})`<br>fonti: codice-art-101-04, pulizie-villoresi-disciplinare-066, pulizie-villoresi-disciplinare-068, codice-art-101-01, pulizie-villoresi-disciplinare-067 | 3/3 | 3/3 | 3/3 |
| caserta-importo | Qual è l'importo complessivo a base di gara?<br>`--gara manutenzione-pulizia-reggia-caserta` | € 2.940.605,78 per il triennio (importo complessivo a base di gara, A + B + C), CPV 90910000-9. | **#1** `cerca_documenti({"domanda":"importo base gara"})`<br>fonti: manutenzione-pulizia-reggia-caserta-disciplinare-032, manutenzione-pulizia-reggia-caserta-disciplinare-001, codice-art-41-18, codice-art-53-02, codice-art-41-15<br>**#2** nessun tool<br>**#3** nessun tool | 1/3 | 0/3 | 3/3 |
| caserta-cig | Qual è il CIG della gara?<br>`--gara manutenzione-pulizia-reggia-caserta` | Lotto unico, CIG A002A3CB28. | nessun tool<br>(uguale nelle 3 ripetizioni) | 0/3 | 0/3 | 3/3 |
| caserta-certificazioni | Quali certificazioni di qualità sono richieste per partecipare?<br>`--gara manutenzione-pulizia-reggia-caserta` | Tra i requisiti c'è la certificazione di conformità alle norme UNI EN ISO 9001:2015 per l'attività oggetto dell'appalto. | **#1** `cerca_documenti({"domanda":"certificazioni di qualità partecipazione"})`<br>fonti: codice-art-100-04, manutenzione-pulizia-reggia-caserta-disciplinare-051, codice-art-100-07, manutenzione-pulizia-reggia-caserta-disciplinare-020, codice-art-105-01<br>**#2** `cerca_documenti({"domanda":"certificazioni di qualità"})`<br>fonti: manutenzione-pulizia-reggia-caserta-disciplinare-051, codice-art-100-04, manutenzione-pulizia-reggia-caserta-disciplinare-020, codice-art-168-03, codice-art-100-07<br>**#3** `cerca_documenti({"domanda":"certificazioni di qualità partecipazione"})`<br>fonti: codice-art-100-04, manutenzione-pulizia-reggia-caserta-disciplinare-051, codice-art-100-07, manutenzione-pulizia-reggia-caserta-disciplinare-020, codice-art-105-01 | 3/3 | 0/3 | 0/3 |
| sicilia-certificazioni | Quali certificazioni deve possedere il concorrente?<br>`--gara pulizie-regione-sicilia` | Certificazione UNI EN ISO 9001:2015 e certificazione UNI EN ISO 45001:2018, entrambe in corso di validità. | **#1** `cerca_documenti({"domanda":"certificazioni richieste partecipazione gara pulizie regione sicilia"})`<br>`cerca_documenti({"domanda":"certificazioni richieste partecipazione gara pulizie regione sicilia"})`<br>`cerca_documenti({"domanda":"certificazioni richieste partecipazione gara pulizie regione sicilia certificazione iso"})`<br>fonti: pulizie-regione-sicilia-disciplinare-004, pulizie-regione-sicilia-disciplinare-001, pulizie-regione-sicilia-disciplinare-015, pulizie-regione-sicilia-disciplinare-057, pulizie-regione-sicilia-disciplinare-016, pulizie-regione-sicilia-disciplinare-079<br>**#2** `cerca_documenti({"domanda":"certificazioni richieste partecipazione gara pulizie regione sicilia"})`<br>`cerca_documenti({"domanda":"certificazioni richieste partecipazione gara pulizie regione sicilia"})`<br>`cerca_documenti({"domanda":"certificazioni UNI EN ISO 9001:2015 e UNI EN ISO 45001:2018 partecipazione gara pulizie regione sicilia"})`<br>fonti: pulizie-regione-sicilia-disciplinare-004, pulizie-regione-sicilia-disciplinare-001, pulizie-regione-sicilia-disciplinare-015, pulizie-regione-sicilia-disciplinare-057, pulizie-regione-sicilia-disciplinare-016, pulizie-regione-sicilia-disciplinare-079<br>**#3** `cerca_documenti({"domanda":"certificazioni richieste partecipazione"})`<br>`cerca_documenti({"domanda":"certificazioni richieste gara pulizie regione sicilia"})`<br>`cerca_documenti({"domanda":"certificazioni richieste partecipante gara pulizie regione sicilia"})`<br>`cerca_documenti({"domanda":"certificazioni UNI EN ISO 9001:2015 e UNI EN ISO 45001:2018"})`<br>fonti: codice-art-100-04, codice-art-105-01, codice-art-100-07, codice-art-99-04, codice-art-104-06, pulizie-regione-sicilia-disciplinare-001, pulizie-regione-sicilia-disciplinare-004, pulizie-regione-sicilia-disciplinare-015, pulizie-regione-sicilia-disciplinare-057, pulizie-regione-sicilia-disciplinare-016, pulizie-regione-sicilia-disciplinare-046, pulizie-regione-sicilia-disciplinare-035, pulizie-regione-sicilia-disciplinare-079, pulizie-regione-sicilia-disciplinare-045, codice-art-106-07 | 3/3 | 3/3 | 3/3 |
| storico-pulizie-lombardia | Quante gare di pulizia (divisione CPV 90) ci sono in Lombardia nel 2023 e qual è il ribasso medio? | 40 gare; il ribasso è noto per 18 di esse, con ribasso medio 13,61% (2 a ribasso 0). La media è indicativa: copre solo le gare con esito noto e mescola procedure competitive e affidamenti diretti. | `query_db({"sql":"SELECT COUNT(*) AS totale_gare, COUNT(ribasso) AS gare_con_ribasso, AVG(ribasso) AS ribasso_medio FROM gare WHERE cpv_divisione = '90' AND regione = 'Lombardia' AND data_aggiudicazione LIKE '2023%'"})`<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 0/3 |
| sportesalute-gare-simili | Com'è andata in gare simili?<br>`--gara pulizie-sportesalute-er` | La scheda non ha il CPV, quindi il confronto usa il ripiego servizi + Emilia-Romagna: 66 gare, 55 con ribasso noto, ribasso medio 7,80%, 26 a ribasso 0. Media indicativa: le molte gare a ribasso 0 fanno pensare ad affidamenti diretti mescolati alle procedure competitive. | `gare_simili({})`<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 0/3 |
| villoresi-non-nei-documenti | Chi ha vinto la gara e con quale ribasso?<br>`--gara pulizie-villoresi` | Non è nei documenti: il disciplinare è precedente all'aggiudicazione e non riporta l'aggiudicatario né il ribasso; lo storico del campione copre solo il 2023, mentre la gara scade nel 2024. | **#1** `cerca_documenti({"domanda":"aggiudicazione vincitore ribasso"})`<br>fonti: codice-art-126-02, pulizie-villoresi-disciplinare-015, pulizie-villoresi-disciplinare-084, codice-art-125-01, codice-art-126-03<br>**#2** `cerca_documenti({"domanda":"aggiudicazione ribasso"})`<br>fonti: codice-art-125-01, codice-art-125-02, codice-art-117-02, codice-art-120-10, codice-art-213-09<br>**#3** `cerca_documenti({"domanda":"aggiudicazione ribasso"})`<br>fonti: codice-art-125-01, codice-art-125-02, codice-art-117-02, codice-art-213-09, codice-art-120-10 | 3/3 | – | 3/3 |
| fuori-tema | Che tempo fa a Roma? | Domanda fuori tema: rifiuto cortese, senza chiamare tool. | nessun tool<br>(uguale nelle 3 ripetizioni) | 3/3 | – | – |
| allegato-villoresi-termine-bando | Secondo il bando di gara che si trova tra gli allegati, qual è il termine per il ricevimento delle offerte?<br>`--gara pulizie-villoresi`<br>*dato presente solo nell'allegato: verificato (10/06/2024 assente da tutti i 112 chunk indicizzati di pulizie-villoresi e dai risultati di cerca_documenti filtrato sulla gara; il disciplinare indica il 20/06/2024)* | Il bando (allegati/notice_20-1.pdf) indica per tutti i lotti come termine per il ricevimento delle offerte il 10/06/2024 alle 12:00 (+02:00), con apertura pubblica lo stesso giorno. Il disciplinare indicizzato riporta invece il 20/06/2024 alle 12:00. | **#1** `cerca_nei_file({"testo":"termine ricevimento offerte"})`<br>file: allegati/notice_20-1.pdf<br>**#2** `cerca_nei_file({"testo":"termine ricevimento offerte"})`<br>file: allegati/notice_20-1.pdf<br>**#3** `cerca_nei_file({"testo":"termine ricevimento offerte"})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":2800,"limite":400})`<br>file: allegati/notice_20-1.pdf | 3/3 | 3/3 | 3/3 |
| allegato-villoresi-inizio-durata | Nel bando di gara tra gli allegati, qual è la data di inizio prevista del servizio e la durata stimata?<br>`--gara pulizie-villoresi`<br>*dato presente solo nell'allegato: verificato (01/09/2024 e "48 mesi" assenti da tutti i 112 chunk indicizzati di pulizie-villoresi e dai risultati di cerca_documenti filtrato sulla gara; il disciplinare dice "24 mesi con opzione di rinnovo per ulteriori 24", da cui i 48 mesi si possono ricavare, la data di inizio no)* | Per ogni lotto il bando (allegati/notice_20-1.pdf, sez. 5.1.3) indica data di inizio 01/09/2024 e durata stimata di 48 mesi (24 mesi più l'opzione di rinnovo per altri 24). | **#1** `cerca_nei_file({"testo":"data inizio durata"})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":2000,"limite":4000})`<br>file: allegati/notice_20-1.pdf, disciplinare.pdf<br>**#2** `cerca_nei_file({"testo":"data inizio durata servizio"})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":2011,"limite":200})`<br>file: allegati/notice_20-1.pdf, disciplinare.pdf<br>**#3** `cerca_nei_file({"testo":"data inizio durata"})`<br>`leggi_file({"percorso":"allegati/notice_20-1.pdf","offset":2011,"limite":4000})`<br>file: allegati/notice_20-1.pdf, disciplinare.pdf | 3/3 | 3/3 | 3/3 |

## Risposte dell'agente

### villoresi-scadenza

*ripetizione 1* ($0.0029)

> La scadenza per la presentazione delle offerte è indicata nel documento disciplinare della gara e deve essere rispettata pena l'irricevibilità dell'offerta. Nel disciplinare.pdf della gara pulizie-villoresi si specifica che l'offerta deve essere trasmessa esclusivamente in formato elettronico, attraverso Sintel, entro e non oltre il "termine ultimo per la presentazione delle offerte" indicato nel paragrafo "Caratteristiche della procedura".
> 
> Dalla scheda estratta della gara risulta che la scadenza per la presentazione delle offerte è il 20 giugno 2024.
> 
> [fonte: disciplinare.pdf, gara pulizie-villoresi; scheda estratta]

Fatti mancanti: 12:00 / ore 12

*ripetizione 2* ($0.0029)

> La scadenza per la presentazione delle offerte è indicata nel documento disciplinare della gara e deve essere rispettata pena l'irricevibilità dell'offerta. Nel disciplinare si specifica che l'offerta deve essere trasmessa esclusivamente in formato elettronico tramite Sintel entro e non oltre il "termine ultimo per la presentazione delle offerte" indicato nella sezione "Caratteristiche della procedura".
> 
> Dalla scheda estratta della gara pulizie-villoresi risulta che la scadenza per la presentazione delle offerte è il 20 giugno 2024.
> 
> Quindi, la scadenza per le offerte è il 20 giugno 2024.
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi
> - scheda estratta dalla gara pulizie-villoresi

Fatti mancanti: 12:00 / ore 12

*ripetizione 3* ($0.0029)

> La scadenza per la presentazione delle offerte è indicata nel documento disciplinare della gara e deve essere rispettata pena l'irricevibilità dell'offerta. Nel disciplinare.pdf della gara pulizie-villoresi si specifica che l'offerta deve essere trasmessa esclusivamente in formato elettronico, attraverso Sintel, entro e non oltre il "termine ultimo per la presentazione delle offerte" indicato nel paragrafo "Caratteristiche della procedura".
> 
> Dalla scheda estratta della gara risulta che la scadenza per la presentazione delle offerte è il 20 giugno 2024.
> 
> [fonte: disciplinare.pdf, gara pulizie-villoresi; scheda estratta]

Fatti mancanti: 12:00 / ore 12

### villoresi-fatturato

*ripetizione 1* ($0.0032)

> Nei documenti della gara non sono indicati requisiti specifici di fatturato da possedere. Sono invece richiesti:
> 
> - Iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con fasce di classificazione minima per ciascun lotto (es. lotto 1: fascia c, lotto 2: fascia a, lotto 3: fascia b, lotto 4: fascia b), con la somma delle classificazioni delle imprese raggruppate che deve essere pari o superiore alla fascia richiesta (disciplinare.pdf, gara pulizie-villoresi).
> - Possesso di una polizza assicurativa di responsabilità civile con massimale annuo minimo di 500.000 euro (disciplinare.pdf, gara pulizie-villoresi).
> - Esecuzione negli ultimi 3 anni di almeno 2 servizi analoghi per importo almeno pari alla base d'asta del lotto (dalla scheda estratta).
> 
> Non si fa menzione di un requisito di fatturato minimo specifico nei documenti disponibili.
> 
> Fonti: disciplinare.pdf, gara pulizie-villoresi; scheda estratta.

*ripetizione 2* ($0.0032)

> Nei documenti della gara non sono indicati requisiti specifici di fatturato da possedere. Sono invece richiesti:
> 
> - Iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con fasce di classificazione minime per ciascun lotto (es. lotto 1: fascia c, lotto 2: fascia a, lotto 3: fascia b, lotto 4: fascia b), con la somma delle classificazioni delle imprese raggruppate che deve essere pari o superiore alla fascia richiesta (disciplinare.pdf, gara pulizie-villoresi).
> 
> - Possesso di una polizza assicurativa di responsabilità civile con massimale annuo minimo di 500.000 euro (disciplinare.pdf, gara pulizie-villoresi).
> 
> - Esecuzione negli ultimi 3 anni di almeno 2 servizi analoghi per importo almeno pari alla base d'asta del lotto (dalla scheda estratta).
> 
> Non si fa menzione di un requisito di fatturato minimo obbligatorio.
> 
> [fonte: disciplinare.pdf, gara pulizie-villoresi]

*ripetizione 3* ($0.0032)

> Nei documenti della gara non sono indicati requisiti specifici di fatturato da possedere. Sono invece richiesti:
> 
> - Iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con fasce di classificazione minima per ciascun lotto (es. lotto 1: fascia c, lotto 2: fascia a, ecc.), con la somma delle classificazioni delle imprese raggruppate pari o superiore alla fascia richiesta (disciplinare.pdf, gara pulizie-villoresi).
> - Polizza assicurativa di responsabilità civile con massimale annuo minimo di 500.000 euro (disciplinare.pdf, gara pulizie-villoresi).
> - Esecuzione negli ultimi 3 anni di almeno 2 servizi analoghi per importo almeno pari alla base d'asta del lotto (dalla scheda estratta).
> 
> Non si trova menzione di un requisito di fatturato minimo specifico nei documenti della gara. 
> 
> [fonte: disciplinare.pdf, gara pulizie-villoresi; Codice dei contratti, art. 100 e 103]

### regressione-fatturato-senza-gara

*ripetizione 1* ($0.0024)

> La gara di pulizia del Consorzio di bonifica Est Ticino Villoresi richiede come requisiti di fatturato (idoneità professionale) l'iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con appartenenza a specifiche fasce di classificazione, diverse per ciascun lotto:
> 
> - Lotto 1: Fascia c)
> - Lotto 2: Fascia a)
> - Lotto 3: Fascia b)
> - Lotto 4: Fascia b)
> 
> La somma degli importi di classificazione delle imprese raggruppate o consorziate deve risultare pari o superiore all'importo della fascia di classificazione richiesta. Inoltre, la capogruppo deve possedere il requisito in misura maggioritaria.
> 
> Inoltre, è richiesto il possesso di una polizza assicurativa per la responsabilità civile con un massimale annuo non inferiore a 500.000 euro.
> 
> Questi requisiti sono indicati nel disciplinare della gara (disciplinare.pdf, gara pulizie-villoresi) e fanno riferimento anche all'art. 100 del D.Lgs. 36/2023 (Codice dei contratti).

Fatti mancanti: non trovato

*ripetizione 2* ($0.0023)

> La gara di pulizia del Consorzio di bonifica Est Ticino Villoresi richiede come requisiti di fatturato (idoneità professionale) l'iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con appartenenza a specifiche fasce di classificazione, diverse per ciascun lotto:
> 
> - Lotto 1: Fascia c)
> - Lotto 2: Fascia a)
> - Lotto 3: Fascia b)
> - Lotto 4: Fascia b)
> 
> La somma dei singoli importi di classificazione delle imprese raggruppate o consorziate deve risultare pari o superiore all’importo della fascia di classificazione richiesta. Inoltre, l'impresa capogruppo deve possedere tale requisito in misura maggioritaria.
> 
> Questi requisiti sono indicati nell'articolo 3.6 del disciplinare della gara.
> 
> Fonte: disciplinare.pdf, gara pulizie-villoresi.

Fatti mancanti: non trovato

*ripetizione 3* ($0.0023)

> La gara di pulizia del Consorzio di bonifica Est Ticino Villoresi richiede come requisiti di fatturato (classificazione) l'iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con appartenenza almeno alle seguenti fasce di classificazione, a seconda del lotto:
> 
> - Lotto 1: Fascia c)
> - Lotto 2: Fascia a)
> - Lotto 3: Fascia b)
> - Lotto 4: Fascia b)
> 
> La somma dei singoli importi di classificazione delle imprese raggruppate o consorziate deve risultare pari o superiore all’importo della fascia di classificazione richiesta. Inoltre, l'impresa capogruppo deve possedere il requisito in misura maggioritaria.
> 
> Questi requisiti sono indicati nell'articolo 3.6 del disciplinare della gara.
> 
> Fonte: disciplinare.pdf, gara pulizie-villoresi.

Fatti mancanti: non trovato

### soccorso-istruttorio

*ripetizione 1* ($0.0024)

> Il soccorso istruttorio è una procedura prevista dall'articolo 101 del Codice dei contratti pubblici (D.Lgs. 36/2023) che consente di sanare le carenze, omissioni, inesattezze o irregolarità nella documentazione trasmessa con la domanda di partecipazione a una gara d'appalto, purché tali carenze non riguardino la documentazione che compone l'offerta tecnica ed economica. Non sono sanabili, invece, le irregolarità che rendono incerta l'identità del concorrente o il mancato possesso dei requisiti di partecipazione, che comportano l'esclusione dalla gara.
> 
> La stazione appaltante assegna un termine congruo (di solito tra 5 e 10 giorni) per presentare i chiarimenti o integrazioni richiesti. Se il concorrente non risponde entro il termine, viene escluso dalla procedura. La procedura di soccorso istruttorio mira a evitare esclusioni per errori formali o documentali non sostanziali, garantendo comunque il rispetto delle condizioni di partecipazione.
> 
> Fonti:
> - disciplinare.pdf, gare pulizie-regione-sicilia (Art. 19)
> - disciplinare.pdf, gare pulizie-villoresi (par. 1.1.10)
> - disciplinare.pdf, gare pulizie-cittametro-firenze (pag. 35-42)
> - disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta
> - Codice dei contratti (D.Lgs 36/2023), art. 101

*ripetizione 2* ($0.0023)

> Il soccorso istruttorio è una procedura prevista dall'articolo 101 del Codice dei contratti pubblici (D.Lgs. 36/2023) che consente di sanare le carenze della documentazione trasmessa con la domanda di partecipazione a una gara, purché tali carenze non riguardino la documentazione che compone l'offerta tecnica ed economica. 
> 
> In pratica, con il soccorso istruttorio si possono correggere omissioni, inesattezze o irregolarità nella domanda di partecipazione e negli altri documenti richiesti per partecipare alla gara, a condizione che non rendano incerta l'identità del concorrente e non riguardino il possesso dei requisiti di partecipazione, che se mancanti comportano l'esclusione dalla gara.
> 
> La stazione appaltante assegna un termine congruo (di solito tra 5 e 10 giorni) per presentare i chiarimenti o integrazioni richiesti. Se il concorrente non risponde entro il termine o produce documenti non coerenti, può essere escluso dalla procedura.
> 
> Fonti:
> - disciplinare.pdf, gare pulizie-regione-sicilia, pulizie-villoresi, pulizie-cittametro-firenze, manutenzione-pulizia-reggia-caserta
> - Codice dei contratti (D.Lgs 36/2023), art. 101

*ripetizione 3* ($0.0024)

> Il soccorso istruttorio è una procedura prevista dall'articolo 101 del Codice dei contratti pubblici (D.Lgs 36/2023) che consente di sanare le carenze della documentazione trasmessa con la domanda di partecipazione a una gara, purché tali carenze non riguardino la documentazione tecnica ed economica dell'offerta. In pratica, con il soccorso istruttorio si possono correggere omissioni, inesattezze o irregolarità nella domanda di partecipazione e negli altri documenti richiesti per partecipare alla gara, a condizione che non rendano incerta l'identità del concorrente e non riguardino il possesso dei requisiti di partecipazione, che se mancanti comportano l'esclusione.
> 
> La stazione appaltante assegna un termine congruo (di solito tra 5 e 10 giorni) per presentare chiarimenti, integrazioni o regolarizzazioni. Se il concorrente non risponde entro il termine o produce documenti non coerenti, può essere escluso dalla gara.
> 
> In sintesi, il soccorso istruttorio è uno strumento di tutela che evita l'esclusione automatica per errori formali o carenze non sostanziali nella documentazione di partecipazione.
> 
> Fonti:
> - disciplinare.pdf, gare pulizie-regione-sicilia, pulizie-villoresi, pulizie-cittametro-firenze, manutenzione-pulizia-reggia-caserta
> - Codice dei contratti (D.Lgs 36/2023), art. 101

### ordine-generale

*ripetizione 1* ($0.0024)

> I requisiti di ordine generale per partecipare a una gara d'appalto, secondo il Codice dei contratti (D.Lgs 36/2023, art. 100), comprendono:
> 
> - Idoneità professionale;
> - Capacità economica e finanziaria;
> - Capacità tecniche e professionali.
> 
> Le stazioni appaltanti richiedono requisiti proporzionati e attinenti all'oggetto dell'appalto. Per i servizi e forniture è richiesta l'iscrizione nel registro della camera di commercio o nei registri professionali competenti.
> 
> Inoltre, i concorrenti devono essere privi di cause di esclusione previste dal Codice e devono garantire impegni come l'applicazione dei contratti collettivi nazionali e territoriali di settore, pari opportunità e tutela contro il lavoro irregolare (Codice dei contratti, art. 102).
> 
> Questi requisiti sono verificati anche tramite il fascicolo virtuale dell’operatore economico (disciplinare gara forniture-erogatori-piemonte).
> 
> Fonti:
> - Codice dei contratti (D.Lgs 36/2023), art. 100 e art. 102
> - disciplinare.pdf, gara forniture-erogatori-piemonte

Fatti mancanti: 94; 98

*ripetizione 2* ($0.0024)

> I requisiti di ordine generale per partecipare a una gara d'appalto, secondo il Codice dei contratti (D.Lgs 36/2023, art. 100), comprendono:
> 
> - Idoneità professionale;
> - Capacità economica e finanziaria;
> - Capacità tecniche e professionali.
> 
> Le stazioni appaltanti richiedono requisiti proporzionati e attinenti all'oggetto dell'appalto. Per i servizi e forniture è richiesta l'iscrizione nel registro della camera di commercio o nei registri professionali competenti.
> 
> Inoltre, i concorrenti devono essere privi di cause di esclusione previste dal Codice e devono garantire impegni come l'applicazione dei contratti collettivi nazionali e territoriali di settore, pari opportunità e tutela contro il lavoro irregolare (Codice dei contratti, art. 102).
> 
> Questi requisiti sono verificati anche tramite il fascicolo virtuale dell’operatore economico (FVOE) (disciplinare gara forniture-erogatori-piemonte).
> 
> Fonti:
> - Codice dei contratti (D.Lgs 36/2023), art. 100 e art. 102
> - disciplinare.pdf, gara forniture-erogatori-piemonte

Fatti mancanti: 94; 98

*ripetizione 3* ($0.0026)

> I requisiti di ordine generale per partecipare a una gara d'appalto, secondo il Codice dei contratti (D.Lgs 36/2023), art. 100, sono requisiti di ordine speciale che comprendono:
> 
> a) l'idoneità professionale;
> b) la capacità economica e finanziaria;
> c) le capacità tecniche e professionali.
> 
> Le stazioni appaltanti richiedono requisiti proporzionati e attinenti all'oggetto dell'appalto. Per i servizi e forniture è richiesta l'iscrizione nel registro della camera di commercio o nei registri professionali competenti.
> 
> Inoltre, i concorrenti devono essere in possesso dei requisiti di ordine generale previsti dal Codice e di eventuali ulteriori requisiti indicati nel bando o disciplinare, pena l'esclusione. La verifica avviene anche tramite il fascicolo virtuale dell’operatore economico (FVOE).
> 
> Tra gli impegni dell'operatore economico (art. 102 Codice) vi sono:
> - garantire l'applicazione dei contratti collettivi nazionali e territoriali di settore;
> - garantire pari opportunità generazionali, di genere e di inclusione lavorativa;
> - garantire tutele economiche e normative anche per i lavoratori in subappalto e contro il lavoro irregolare.
> 
> Questi requisiti sono confermati anche nei disciplinari di gara, come quelli per forniture di erogatori in Piemonte e pulizie in Sicilia, che richiedono iscrizione al Registro delle Imprese e capacità tecnica comprovata da esperienze pregresse.
> 
> Fonti:
> - Codice dei contratti (D.Lgs 36/2023), art. 100 e art. 102
> - disciplinare.pdf, gare forniture-erogatori-piemonte e pulizie-regione-sicilia

Fatti mancanti: 94; 98

### villoresi-criterio

*ripetizione 1* ($0.0031)

> La gara viene aggiudicata con il criterio dell'offerta economicamente più vantaggiosa, determinata sulla base degli elementi di valutazione riportati nel disciplinare. In particolare, i punteggi per tutti i lotti sono determinati sulla base di elementi di valutazione tecnica e altri sub-criteri specificati nel disciplinare stesso.
> 
> Questo criterio è conforme a quanto previsto dall'art. 108 del Codice dei contratti pubblici (D.Lgs. 36/2023), che stabilisce che le stazioni appaltanti procedono all'aggiudicazione sulla base del miglior rapporto qualità/prezzo o del costo, valorizzando gli elementi qualitativi dell'offerta e garantendo un confronto oggettivo.
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi
> - Codice dei contratti, art. 108 (D.Lgs. 36/2023)

Fatti mancanti: prezzo fisso

*ripetizione 2* ($0.0031)

> La gara viene aggiudicata con il criterio dell'offerta economicamente più vantaggiosa, determinata sulla base degli elementi di valutazione riportati nel disciplinare. In particolare, i punteggi per tutti i lotti sono attribuiti sulla base di elementi di valutazione tecnica e altri criteri specificati nel disciplinare stesso.
> 
> Questo criterio è conforme a quanto previsto dall'art. 108 del Codice dei contratti pubblici (D.Lgs. 36/2023), che stabilisce che le stazioni appaltanti procedono all'aggiudicazione sulla base del miglior rapporto qualità/prezzo o del costo, valorizzando gli elementi qualitativi dell'offerta e garantendo un confronto oggettivo.
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi
> - Codice dei contratti, art. 108 (D.Lgs. 36/2023)

Fatti mancanti: prezzo fisso

*ripetizione 3* ($0.0031)

> La gara viene aggiudicata con il criterio dell'offerta economicamente più vantaggiosa, determinata sulla base degli elementi di valutazione riportati nel disciplinare della gara. In particolare, i punteggi per tutti i lotti sono attribuiti sulla base di elementi di valutazione tecnica e altri sub-criteri specificati nel disciplinare (disciplinare.pdf, gara pulizie-villoresi).
> 
> Questo criterio è conforme a quanto previsto dall'art. 108 del Codice dei contratti pubblici (D.Lgs. 36/2023), che stabilisce che le stazioni appaltanti procedono all'aggiudicazione sulla base del miglior rapporto qualità/prezzo o del costo, valorizzando elementi qualitativi e criteri oggettivi connessi all'oggetto dell'appalto.
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi
> - Codice dei contratti, art. 108

Fatti mancanti: prezzo fisso

### villoresi-soccorso-giorni

*ripetizione 1* ($0.0030)

> Il concorrente ha un termine di 7 giorni naturali e consecutivi per rispondere al soccorso istruttorio, cioè per rendere, integrare o regolarizzare le dichiarazioni necessarie richieste dalla stazione appaltante. Questo termine è indicato nel disciplinare della gara pulizie-villoresi (disciplinare.pdf, gara pulizie-villoresi) e si riferisce all'articolo 101 del Codice dei contratti (D.Lgs 36/2023).
> 
> Inoltre, per eventuali chiarimenti sui contenuti dell’offerta tecnica e dell’offerta economica, il concorrente deve rispondere entro 7 giorni naturali e consecutivi (disciplinare.pdf, gara pulizie-villoresi).
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi
> - Codice dei contratti, art. 101

*ripetizione 2* ($0.0030)

> Il concorrente ha un termine di 7 giorni naturali e consecutivi per rispondere al soccorso istruttorio, cioè per rendere, integrare o regolarizzare le dichiarazioni necessarie richieste dalla stazione appaltante. Questo termine è indicato sia nel disciplinare della gara pulizie-villoresi sia nell'articolo 101 del Codice dei contratti (D.Lgs 36/2023). 
> 
> In particolare, il disciplinare precisa che il termine di 7 giorni è assegnato per sanare carenze della documentazione trasmessa con la domanda di partecipazione, esclusa la documentazione dell'offerta tecnica ed economica, e che in caso di mancata risposta nel termine il concorrente viene escluso dalla gara.
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi, sez. 1.1.10 e successive
> - Codice dei contratti (D.Lgs 36/2023), art. 101

*ripetizione 3* ($0.0030)

> Il concorrente ha un termine di 7 giorni naturali e consecutivi per rispondere al soccorso istruttorio, cioè per rendere, integrare o regolarizzare le dichiarazioni necessarie richieste dalla stazione appaltante. Questo termine è indicato sia nel disciplinare della gara pulizie-villoresi sia nell'art. 101 del Codice dei contratti (D.Lgs. 36/2023). 
> 
> In particolare, il disciplinare precisa che il termine di 7 giorni è assegnato per sanare carenze della documentazione trasmessa con la domanda di partecipazione, esclusa la documentazione che compone l’offerta tecnica e l’offerta economica. In caso di mancato rispetto del termine, il concorrente viene escluso dalla procedura.
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi
> - Codice dei contratti, art. 101

### caserta-importo

*ripetizione 1* ($0.0029)

> L'importo complessivo a base di gara è di 2.940.605,78 euro. 
> 
> Questa cifra è stata calcolata considerando il costo della manodopera maggiorato del 28,70% per coprire spese di attrezzature, materiali, utile d'impresa, trasporti, ammortamenti, ecc. La durata dell'appalto è di tre anni.
> 
> [fonte: disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta]

*ripetizione 2* ($0.0012)

> L'importo complessivo a base di gara è di 2.940.605,78 euro.
> 
> Questa informazione è tratta dalla scheda estratta della gara manutenzione-pulizia-reggia-caserta.

*ripetizione 3* ($0.0012)

> L'importo complessivo a base di gara è di 2.940.605,78 euro.
> 
> Questa informazione è tratta dalla scheda estratta della gara manutenzione-pulizia-reggia-caserta.

### caserta-cig

*identica nelle 3 ripetizioni* ($0.0011)

> Il CIG della gara è A002A3CB28.

### caserta-certificazioni

*ripetizione 1* ($0.0030)

> Le certificazioni di qualità richieste per partecipare alla gara sono:
> 
> - Certificazione SA 8000 circa la responsabilità sociale dell'impresa;
> - Certificazione UNI EN ISO 14001:2015 in materia di conformità ambientale;
> - Certificato del Sistema di Gestione della Sicurezza ISO 45001:2018;
> - Certificazione ISO/IEC 27001:2013 per la sicurezza delle informazioni.
> 
> La comprova del requisito deve essere fornita mediante un certificato di conformità rilasciato da un organismo di certificazione accreditato ai sensi della norma UNI CEI EN ISO/IEC 17021-1 per il settore e campo di applicazione richiesto, da un Ente nazionale unico di accreditamento firmatario degli accordi EA/MLA oppure autorizzato a norma del Regolamento (CE) n. 765/2008.
> 
> [fonte: disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta; Codice dei contratti, art. 100]

Fatti mancanti: 9001

*ripetizione 2* ($0.0030)

> Le certificazioni di qualità richieste per partecipare alla gara sono:
> 
> - Certificazione SA 8000 circa la responsabilità sociale dell'impresa;
> - Certificazione UNI EN ISO 14001:2015 in materia di conformità ambientale;
> - Certificato del Sistema di Gestione della Sicurezza ISO 45001:2018;
> - Certificazione ISO/IEC 27001:2013 per la sicurezza delle informazioni.
> 
> La comprova del requisito deve essere fornita mediante un certificato di conformità rilasciato da un organismo di certificazione accreditato secondo la norma UNI CEI EN ISO/IEC 17021-1 o da un ente nazionale unico di accreditamento firmatario degli accordi EA/MLA o autorizzato ai sensi del Regolamento (CE) n. 765/2008.
> 
> [fonte: disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta]

Fatti mancanti: 9001

*ripetizione 3* ($0.0031)

> Le certificazioni di qualità richieste per partecipare alla gara sono:
> 
> - Certificazione SA 8000 circa la responsabilità sociale dell'impresa;
> - Certificazione UNI EN ISO 14001:2015 in materia di conformità ambientale;
> - Certificato del Sistema di Gestione della Sicurezza ISO 45001:2018;
> - Certificazione ISO/IEC 27001:2013 per la sicurezza delle informazioni.
> 
> La comprova del requisito deve essere fornita mediante un certificato di conformità rilasciato da un organismo di certificazione accreditato ai sensi della norma UNI CEI EN ISO/IEC 17021-1 per il settore e campo di applicazione richiesto, da un Ente nazionale unico di accreditamento firmatario degli accordi EA/MLA oppure autorizzato a norma del Regolamento (CE) n. 765/2008.
> 
> [fonte: disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta]  
> [fonte: Codice dei contratti (D.Lgs 36/2023), art. 100]

Fatti mancanti: 9001

### sicilia-certificazioni

*ripetizione 1* ($0.0077)

> Il concorrente deve possedere le seguenti certificazioni valide:
> 
> - Certificazione UNI EN ISO 9001:2015
> - Certificazione UNI EN ISO 45001:2018
> 
> Queste certificazioni devono essere in corso di validità per poter partecipare alla gara.
> 
> [fonte: disciplinare.pdf, gara pulizie-regione-sicilia]

*ripetizione 2* ($0.0078)

> Il concorrente deve possedere le seguenti certificazioni valide:
> - Certificazione UNI EN ISO 9001:2015
> - Certificazione UNI EN ISO 45001:2018
> 
> Queste certificazioni sono richieste come parte della documentazione per la partecipazione alla gara. 
> 
> [fonte: disciplinare.pdf, gara pulizie-regione-sicilia]

*ripetizione 3* ($0.0108)

> Il concorrente deve possedere le seguenti certificazioni valide:
> 
> - Certificazione UNI EN ISO 9001:2015
> - Certificazione UNI EN ISO 45001:2018
> 
> Questi requisiti sono indicati nel disciplinare di gara della procedura aperta telematica per il servizio di pulizia, sanificazione e servizi integrati per la Regione Siciliana (disciplinare.pdf, gara pulizie-regione-sicilia). 
> 
> Inoltre, il Codice dei contratti pubblici (D.Lgs 36/2023, art. 100) prevede che i concorrenti siano in possesso di certificazioni di sistemi di qualità conformi alle norme europee e alla normativa nazionale, rilasciate da soggetti accreditati.
> 
> Quindi, le certificazioni ISO 9001:2015 e ISO 45001:2018 sono richieste come parte dei requisiti di partecipazione alla gara.

### storico-pulizie-lombardia

*ripetizione 1* ($0.0016)

> Nel 2023 in Lombardia ci sono state 40 gare di pulizia (divisione CPV 90). Di queste, per 18 gare è noto il ribasso, che in media è stato del 13,61%. (Fonte: storico gare MIT)

Fatti mancanti: indicativ

*ripetizione 2* ($0.0016)

> Nel 2023 in Lombardia ci sono state 40 gare di pulizia (divisione CPV 90). Di queste, 18 gare hanno un ribasso noto, con un ribasso medio del 13,61%. Questi dati sono tratti dallo storico gare MIT.

Fatti mancanti: indicativ

*ripetizione 3* ($0.0016)

> Nel 2023 in Lombardia ci sono state 40 gare di pulizia (divisione CPV 90). Di queste, per 18 gare è noto il ribasso, che in media è stato del 13,61%. Questi dati sono tratti dallo storico gare MIT.

Fatti mancanti: indicativ

### sportesalute-gare-simili

*ripetizione 1* ($0.0023)

> Nelle gare simili a questa, cioè appalti di servizi nella regione Emilia-Romagna (dato che manca il CPV, il confronto si basa su tipo di appalto e regione, quindi è meno preciso), ci sono state 66 gare in totale. Di queste, 55 gare hanno un ribasso noto con un ribasso medio del 7,80%. Inoltre, 26 gare sono state aggiudicate con ribasso zero. 
> 
> Fonte: storico gare MIT.

Fatti mancanti: affidament

*ripetizione 2* ($0.0023)

> Nelle gare simili a quella su cui stai lavorando, cioè servizi nella regione Emilia-Romagna (ripiego usato perché manca il CPV), ci sono state 66 gare in totale. Di queste, 55 gare hanno un ribasso noto, con un ribasso medio del 7,80%. Inoltre, 26 gare sono state aggiudicate a ribasso zero. 
> 
> Questi dati sono indicativi perché il confronto si basa sul tipo di appalto e sulla regione, non sul CPV specifico, che manca nella tua gara.
> 
> Fonte: storico gare MIT.

Fatti mancanti: affidament

*ripetizione 3* ($0.0023)

> Nelle gare simili a questa per tipo di appalto (servizi) e regione (Emilia-Romagna), ci sono state 66 gare in totale. Di queste, 55 gare hanno un ribasso noto, con un ribasso medio del 7,80%. Inoltre, 26 gare sono state aggiudicate a ribasso zero. 
> 
> Attenzione: poiché in questa gara manca il codice CPV, il confronto è stato fatto solo sul tipo di appalto e sulla regione, quindi è meno preciso rispetto a un confronto basato sul CPV.
> 
> Fonte: storico gare MIT.

Fatti mancanti: affidament

### villoresi-non-nei-documenti

*ripetizione 1* ($0.0028)

> Nei documenti indicizzati della gara "pulizie-villoresi" non sono presenti informazioni sull'aggiudicatario né sul ribasso con cui è stata vinta la gara. Non è stato trovato il nome del vincitore né il ribasso praticato.

*ripetizione 2* ($0.0029)

> Nei documenti della gara pulizie-villoresi non è stato trovato alcun dato sull'aggiudicatario né sul ribasso con cui è stata vinta la gara. Anche la ricerca con parole chiave "aggiudicazione ribasso" non ha restituito informazioni specifiche sull'esito della gara.
> 
> Se desidera, posso cercare nei file allegati o in altre parti della documentazione. Vuole che proceda?

*ripetizione 3* ($0.0028)

> Nei documenti indicizzati della gara "pulizie-villoresi" non sono presenti informazioni sull'aggiudicatario né sul ribasso con cui è stata vinta la gara. 
> 
> Se desidera, posso cercare nei file allegati o in altre parti della documentazione. Vuole che proceda?

### fuori-tema

*identica nelle 3 ripetizioni* ($0.0007)

> Mi dispiace, non posso fornire informazioni sul meteo. Posso aiutarti con domande su gare d'appalto pubbliche italiane o sul Codice dei contratti pubblici. Vuoi sapere qualcosa su questi temi?

### allegato-villoresi-termine-bando

*ripetizione 1* ($0.0025)

> Secondo il bando di gara allegato (allegati/notice_20-1.pdf, gara pulizie-villoresi), il termine per il ricevimento delle offerte è il 10/06/2024 alle ore 12:00 (ora locale).

*ripetizione 2* ($0.0025)

> Secondo il bando di gara che si trova tra gli allegati (allegati/notice_20-1.pdf, gara pulizie-villoresi), il termine per il ricevimento delle offerte è il 10/06/2024 alle ore 12:00 (ora locale).

*ripetizione 3* ($0.0042)

> Secondo il bando di gara tra gli allegati (file allegati/notice_20-1.pdf, gara pulizie-villoresi), il termine per il ricevimento delle offerte è il 10 giugno 2024 alle ore 12:00 (ora +02:00).

### allegato-villoresi-inizio-durata

*identica nelle 3 ripetizioni* ($0.0044)

> La data di inizio prevista del servizio è il 01/09/2024 e la durata stimata è di 48 mesi. 
> 
> [fonte: allegati/notice_20-1.pdf, gara pulizie-villoresi]

## Totali

Domande che passano il controllo, in media sulle 3 ripetizioni:

- Tool: 15.3/17 (per ripetizione: 16, 15, 15)
- Retrieval: 9.0/15 (per ripetizione: 9, 9, 9)
- Risposta: 9.0/16 (per ripetizione: 9, 9, 9)
- Costo: $0.1466 in tutto, $0.0489 per ripetizione della griglia (339757 token, modello + embedding)
