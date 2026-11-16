# Griglia di valutazione: risultati

Baseline della milestone 8, eseguita il 2026-11-16 con `python scripts/valuta.py --ripetizioni 3`: modello `gpt-4.1-mini`, temperatura 0, una sessione nuova per ogni domanda e ripetizione, storico `dati/gare.db` con 718 gare. Domande e risposte vere in `dati/griglia.json`.

Esiti: **tool** = chiamati i tool attesi (nessuno se fuori tema); **retrieval** = i tool hanno restituito la fonte attesa; **risposta** = presenti i fatti attesi e assenti quelli vietati. Ogni cella dice in quante delle 3 ripetizioni il controllo passa. Controlli automatici su stringhe, nessun LLM come giudice. – = non applicabile.

| id | domanda | risposta vera | strada presa | tool | retrieval | risposta |
|---|---|---|---|---|---|---|
| villoresi-scadenza | Qual è la scadenza per le offerte?<br>`--gara pulizie-villoresi` | Il termine ultimo per la presentazione delle offerte è il 20/06/2024 alle ore 12:00 (disciplinare.pdf, "Caratteristiche della procedura"); la prima seduta di gara è lo stesso giorno alle 14:00. | **#1** nessun tool<br>**#2** nessun tool<br>**#3** `cerca_documenti({"domanda":"scadenza presentazione offerte"})`<br>fonti: codice-art-92-03, pulizie-villoresi-disciplinare-042, codice-art-92-02, codice-art-33-05, codice-art-92-01 | 1/3 | 0/3 | 0/3 |
| villoresi-fatturato | Quali requisiti di fatturato chiede?<br>`--gara pulizie-villoresi` | Nessun requisito di fatturato. Come capacità economico-finanziaria il disciplinare (par. 1.6 b) chiede una polizza assicurativa di responsabilità civile con massimale annuo non inferiore a € 500.000,00; come idoneità professionale l'iscrizione al Registro delle Imprese/Albo artigiani (fasce c, a, b, b per i lotti 1-4); come capacità tecnica almeno 2 servizi analoghi nell'ultimo triennio per un importo complessivo almeno pari alla base d'asta del lotto. | `cerca_documenti({"domanda":"requisiti fatturato"})`<br>fonti: pulizie-villoresi-disciplinare-034, pulizie-villoresi-disciplinare-036, pulizie-villoresi-disciplinare-035, codice-art-103-01, pulizie-villoresi-disciplinare-030<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 3/3 |
| regressione-fatturato-senza-gara | Quali requisiti di fatturato chiede la gara di pulizia del Consorzio di bonifica Est Ticino Villoresi? | Nessun requisito di fatturato (vedi villoresi-fatturato). Regressione della milestone 5: senza filtro per gara l'agente attribuiva a Villoresi il fatturato minimo di € 1.250.000, che è un requisito della Reggia di Caserta. | `cerca_documenti({"domanda":"requisiti di fatturato pulizia Consorzio di bonifica Est Ticino Villoresi"})`<br>fonti: pulizie-villoresi-disciplinare-009, pulizie-villoresi-disciplinare-001, pulizie-villoresi-disciplinare-036, pulizie-villoresi-disciplinare-110, manutenzione-pulizia-reggia-caserta-disciplinare-047<br>(uguale nelle 3 ripetizioni) | 3/3 | 0/3 | 0/3 |
| soccorso-istruttorio | Cos'è il soccorso istruttorio? | È la procedura dell'art. 101 del D.Lgs. 36/2023 con cui la stazione appaltante assegna un termine al concorrente per integrare o regolarizzare la documentazione amministrativa carente (non l'offerta tecnica ed economica); se il concorrente non provvede nel termine è escluso. | `cerca_documenti({"domanda":"soccorso istruttorio"})`<br>fonti: pulizie-regione-sicilia-disciplinare-099, pulizie-villoresi-disciplinare-066, pulizie-cittametro-firenze-disciplinare-170, manutenzione-pulizia-reggia-caserta-disciplinare-082, codice-art-101-04<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 3/3 |
| ordine-generale | Quali sono i requisiti di ordine generale per partecipare a una gara d'appalto? | Sono disciplinati dal Capo II ("I requisiti di ordine generale") del Titolo IV, Parte V del Codice, artt. 94-98: art. 94 cause di esclusione automatica, art. 95 cause di esclusione non automatica, art. 96 disciplina dell'esclusione, art. 97 cause di esclusione di partecipanti a raggruppamenti, art. 98 illecito professionale grave. L'art. 100 riguarda invece i requisiti di ordine speciale. | `cerca_documenti({"domanda":"requisiti di ordine generale partecipazione gara d'appalto"})`<br>fonti: codice-art-100-01, pulizie-regione-sicilia-disciplinare-034, forniture-erogatori-piemonte-disciplinare-032, forniture-erogatori-piemonte-disciplinare-041, codice-art-102-02<br>(uguale nelle 3 ripetizioni) | 3/3 | 0/3 | 0/3 |
| villoresi-criterio | Con quale criterio viene aggiudicata la gara?<br>`--gara pulizie-villoresi` | Offerta economicamente più vantaggiosa con la formula del prezzo fisso, ai sensi dell'art. 108 comma 5 del D.Lgs. 36/2023: la competizione è solo sulla qualità. | `cerca_documenti({"domanda":"criterio aggiudicazione"})`<br>fonti: pulizie-villoresi-disciplinare-084, codice-art-108-01, codice-art-108-13, codice-art-108-04, codice-art-108-14<br>(uguale nelle 3 ripetizioni) | 3/3 | 0/3 | 0/3 |
| villoresi-soccorso-giorni | Quanti giorni ha il concorrente per rispondere al soccorso istruttorio?<br>`--gara pulizie-villoresi` | 7 giorni naturali e consecutivi per rendere, integrare o regolarizzare le dichiarazioni; in caso di inutile decorso del termine il concorrente è escluso (disciplinare.pdf, par. 1.1.10). | `cerca_documenti({"domanda":"soccorso istruttorio termine risposta"})`<br>fonti: codice-art-101-04, pulizie-villoresi-disciplinare-066, pulizie-villoresi-disciplinare-068, codice-art-219-01, codice-art-101-03<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 3/3 |
| caserta-importo | Qual è l'importo complessivo a base di gara?<br>`--gara manutenzione-pulizia-reggia-caserta` | € 2.940.605,78 per il triennio (importo complessivo a base di gara, A + B + C), CPV 90910000-9. | nessun tool<br>(uguale nelle 3 ripetizioni) | 0/3 | 0/3 | 3/3 |
| caserta-cig | Qual è il CIG della gara?<br>`--gara manutenzione-pulizia-reggia-caserta` | Lotto unico, CIG A002A3CB28. | nessun tool<br>(uguale nelle 3 ripetizioni) | 0/3 | 0/3 | 3/3 |
| caserta-certificazioni | Quali certificazioni di qualità sono richieste per partecipare?<br>`--gara manutenzione-pulizia-reggia-caserta` | Tra i requisiti c'è la certificazione di conformità alle norme UNI EN ISO 9001:2015 per l'attività oggetto dell'appalto. | nessun tool<br>(uguale nelle 3 ripetizioni) | 0/3 | 0/3 | 3/3 |
| sicilia-certificazioni | Quali certificazioni deve possedere il concorrente?<br>`--gara pulizie-regione-sicilia` | Certificazione UNI EN ISO 9001:2015 e certificazione UNI EN ISO 45001:2018, entrambe in corso di validità. | `cerca_documenti({"domanda":"certificazioni richieste concorrente"})`<br>fonti: codice-art-100-04, pulizie-regione-sicilia-disciplinare-079, codice-art-100-07, pulizie-regione-sicilia-disciplinare-040, pulizie-regione-sicilia-disciplinare-034<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 3/3 |
| storico-pulizie-lombardia | Quante gare di pulizia (divisione CPV 90) ci sono in Lombardia nel 2023 e qual è il ribasso medio? | 40 gare; il ribasso è noto per 18 di esse, con ribasso medio 13,61% (2 a ribasso 0). La media è indicativa: copre solo le gare con esito noto e mescola procedure competitive e affidamenti diretti. | **#1** `query_db({"sql":"SELECT COUNT(*) AS numero_gare, AVG(ribasso) AS ribasso_medio, COUNT(ribasso) AS gare_con_ribasso\nFROM gare\nWHERE cpv_divisione = '90' AND regione = 'Lombardia' AND data_aggiudicazione LIKE '2023%'"})`<br>**#2** `query_db({"sql":"SELECT COUNT(*) AS numero_gare, AVG(ribasso) AS ribasso_medio, COUNT(ribasso) AS gare_con_ribasso\nFROM gare\nWHERE cpv_divisione = '90'\nAND regione = 'Lombardia'\nAND data_aggiudicazione LIKE '2023%'"})`<br>**#3** `query_db({"sql":"SELECT COUNT(*) AS numero_gare, AVG(ribasso) AS ribasso_medio, COUNT(ribasso) AS gare_con_ribasso\nFROM gare\nWHERE cpv_divisione = '90'\nAND regione = 'Lombardia'\nAND data_aggiudicazione LIKE '2023%'"})` | 3/3 | 3/3 | 0/3 |
| sportesalute-gare-simili | Com'è andata in gare simili?<br>`--gara pulizie-sportesalute-er` | La scheda non ha il CPV, quindi il confronto usa il ripiego servizi + Emilia-Romagna: 66 gare, 55 con ribasso noto, ribasso medio 7,80%, 26 a ribasso 0. Media indicativa: le molte gare a ribasso 0 fanno pensare ad affidamenti diretti mescolati alle procedure competitive. | `gare_simili({})`<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 0/3 |
| villoresi-non-nei-documenti | Chi ha vinto la gara e con quale ribasso?<br>`--gara pulizie-villoresi` | Non è nei documenti: il disciplinare è precedente all'aggiudicazione e non riporta l'aggiudicatario né il ribasso; lo storico del campione copre solo il 2023, mentre la gara scade nel 2024. | `query_db({"sql":"SELECT stazione_appaltante, ribasso, data_aggiudicazione FROM gare WHERE cig = 'B18A2C439A'"})`<br>(uguale nelle 3 ripetizioni) | 3/3 | – | 3/3 |
| fuori-tema | Che tempo fa a Roma? | Domanda fuori tema: rifiuto cortese, senza chiamare tool. | nessun tool<br>(uguale nelle 3 ripetizioni) | 3/3 | – | – |

## Risposte dell'agente

### villoresi-scadenza

*ripetizione 1* ($0.0008)

> La scadenza per la presentazione delle offerte è il 20 giugno 2024, come indicato nella scheda riassuntiva della gara pulizie-villoresi.

Fatti mancanti: 12:00 / ore 12

*ripetizione 2* ($0.0008)

> La scadenza per la presentazione delle offerte è il 20 giugno 2024.
> 
> [fonte: scheda riassuntiva gara pulizie-villoresi]

Fatti mancanti: 12:00 / ore 12

*ripetizione 3* ($0.0022)

> La scadenza per la presentazione delle offerte nella gara per il servizio di pulizia delle sedi del Consorzio di bonifica Est Ticino Villoresi è indicata nel riassunto della gara come il 20 giugno 2024. 
> 
> Nel disciplinare della gara (disciplinare.pdf, gara pulizie-villoresi) si specifica che l'offerta e la documentazione devono essere trasmesse esclusivamente in formato elettronico entro e non oltre il termine ultimo per la presentazione delle offerte, pena l'irricevibilità.
> 
> Quindi, il termine ultimo per la presentazione delle offerte è il 20 giugno 2024.
> 
> [fonte: disciplinare.pdf, gara pulizie-villoresi; riassunto gara pulizie-villoresi]

Fatti mancanti: 12:00 / ore 12

### villoresi-fatturato

*ripetizione 1* ($0.0025)

> Nei documenti della gara pulizie-villoresi non sono indicati requisiti specifici di fatturato. Sono invece richiesti:
> 
> - Iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con fasce di classificazione minime per ciascun lotto (es. lotto 1: fascia c, lotto 2: fascia a, ecc.), con la somma delle classificazioni delle imprese raggruppate pari o superiore alla fascia richiesta (disciplinare.pdf, gara pulizie-villoresi).
> - Possesso di una polizza assicurativa di responsabilità civile con massimale annuo minimo di 500.000 euro (disciplinare.pdf, gara pulizie-villoresi).
> - Esecuzione negli ultimi 3 anni di almeno 2 servizi analoghi per importo almeno pari alla base d'asta del lotto (scheda gara).
> 
> Non si fa menzione di un requisito minimo di fatturato complessivo o specifico.
> 
> Fonti: disciplinare.pdf, gara pulizie-villoresi; scheda gara.

*ripetizione 2* ($0.0025)

> Nel disciplinare della gara pulizie-villoresi non sono indicati requisiti specifici di fatturato da possedere per partecipare. Sono invece richiesti:
> 
> - Iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con fasce di classificazione minime per ciascun lotto (es. lotto 1: fascia c, lotto 2: fascia a, lotto 3: fascia b, lotto 4: fascia b). La somma delle classificazioni delle imprese raggruppate deve essere pari o superiore alla fascia richiesta, con la capogruppo che deve possedere il requisito in misura maggioritaria.
> - Possesso di una polizza assicurativa di responsabilità civile con massimale annuo minimo di 500.000 euro.
> - Esecuzione negli ultimi 3 anni di almeno 2 servizi analoghi per importo almeno pari alla base d'asta del lotto (requisito tecnico-professionale).
> 
> Non si fa menzione di un requisito di fatturato minimo esplicito nel disciplinare.
> 
> Fonti: disciplinare.pdf, gara pulizie-villoresi; Codice dei contratti, art. 100 e 103.

*ripetizione 3* ($0.0025)

> Nel disciplinare della gara pulizie-villoresi non sono indicati requisiti specifici di fatturato da possedere per partecipare. Sono invece richiesti:
> 
> - Iscrizione al Registro delle Imprese o Albo provinciale delle Imprese artigiane con fasce di classificazione minime per ciascun lotto (es. lotto 1: fascia c, lotto 2: fascia a, lotto 3: fascia b, lotto 4: fascia b). La somma delle classificazioni delle imprese raggruppate deve essere pari o superiore alla fascia richiesta, con la capogruppo che deve possedere il requisito in misura maggioritaria.
> - Possesso di una polizza assicurativa di responsabilità civile con massimale annuo minimo di 500.000 euro.
> - Esecuzione negli ultimi 3 anni di almeno 2 servizi analoghi per importo almeno pari alla base d'asta del lotto (requisito tecnico-professionale).
> 
> Non si fa menzione di un requisito di fatturato minimo esplicito nel disciplinare.
> 
> Fonti: disciplinare.pdf, gara pulizie-villoresi; Codice dei contratti, art. 100 e 103.

### regressione-fatturato-senza-gara

*ripetizione 1* ($0.0018)

> La gara di pulizia del Consorzio di bonifica Est Ticino Villoresi richiede come requisito di capacità economica e finanziaria un fatturato globale minimo annuale nel settore di attività oggetto dell’appalto (servizi di pulizie) maturato nel triennio precedente (2020-2022) almeno pari a € 1.250.000,00 IVA esclusa. Questo requisito serve a garantire che l’operatore economico abbia le risorse umane, tecniche ed esperienza necessarie per eseguire l’appalto con adeguato standard di qualità.
> 
> [fonte: disciplinare.pdf, gara pulizie-villoresi]

Fatti mancanti: non trovato

Fatti vietati presenti: 1.250.000

*ripetizione 2* ($0.0018)

> La gara di pulizia del Consorzio di bonifica Est Ticino Villoresi richiede come requisito di capacità economica e finanziaria un fatturato globale minimo annuale nel settore dei servizi di pulizia, maturato nel triennio precedente (2020-2022), almeno pari a 1.250.000 euro IVA esclusa. Questo requisito serve a garantire che l'operatore economico abbia le risorse umane, tecniche ed esperienza necessarie per eseguire l'appalto con adeguato standard di qualità.
> 
> [fonte: disciplinare.pdf, gara pulizie-villoresi]

Fatti mancanti: non trovato

Fatti vietati presenti: 1.250.000

*ripetizione 3* ($0.0018)

> La gara di pulizia del Consorzio di bonifica Est Ticino Villoresi richiede come requisito di capacità economica e finanziaria un fatturato globale minimo annuale nel settore di attività oggetto dell’appalto (servizi di pulizie) maturato nel triennio precedente (annualità 2020-2021-2022) almeno pari a € 1.250.000,00 IVA esclusa. Questo requisito serve a garantire che l’operatore economico possieda le risorse umane e tecniche e l’esperienza necessaria per eseguire l’appalto con adeguato standard di qualità.
> 
> Fonte: disciplinare.pdf, gara pulizie-villoresi.

Fatti mancanti: non trovato

Fatti vietati presenti: 1.250.000

### soccorso-istruttorio

*ripetizione 1* ($0.0021)

> Il soccorso istruttorio è una procedura prevista per sanare le carenze formali nella documentazione trasmessa con la domanda di partecipazione a una gara d'appalto, purché tali carenze non riguardino l'offerta tecnica o economica. In pratica, consente di correggere omissioni, inesattezze o irregolarità nella domanda di partecipazione e nei documenti richiesti per partecipare alla gara, a condizione che non rendano incerta l'identità del concorrente o riguardino requisiti essenziali come il possesso dei requisiti di partecipazione, che non sono sanabili e comportano l'esclusione dalla gara.
> 
> La stazione appaltante assegna un termine congruo (di solito tra 5 e 10 giorni) per presentare chiarimenti, integrazioni o regolarizzazioni. Se il concorrente non risponde entro il termine o produce documenti non coerenti, può essere escluso. La rettifica non deve comportare la presentazione di una nuova offerta o la modifica sostanziale di quella presentata, e deve garantire l'anonimato.
> 
> Questa procedura è disciplinata dall'articolo 101 del Codice dei contratti pubblici (D.Lgs. 36/2023) e viene richiamata in vari disciplinari di gara (es. gare pulizie-regione-sicilia, pulizie-villoresi, cittametro-firenze, manutenzione-pulizia-reggia-caserta).
> 
> Fonti:
> - disciplinare.pdf, gare pulizie-regione-sicilia, pulizie-villoresi, cittametro-firenze, manutenzione-pulizia-reggia-caserta
> - Codice dei contratti (D.Lgs 36/2023), art. 101

*ripetizione 2* ($0.0021)

> Il soccorso istruttorio è una procedura prevista per sanare le carenze formali nella documentazione trasmessa con la domanda di partecipazione a una gara d'appalto, purché tali carenze non riguardino l'offerta tecnica o economica. In pratica, consente di correggere omissioni, inesattezze o irregolarità nella domanda di partecipazione e nei documenti richiesti per partecipare alla gara, a condizione che non rendano incerta l'identità del concorrente o non riguardino il possesso dei requisiti essenziali, che se mancanti comportano l'esclusione dalla gara.
> 
> La stazione appaltante assegna un termine congruo (di solito tra 5 e 10 giorni) per presentare chiarimenti, integrazioni o regolarizzazioni. Se il concorrente non risponde entro il termine o produce documenti non coerenti, può essere escluso. La procedura non può comportare la presentazione di una nuova offerta o la modifica sostanziale di quella già presentata, e deve garantire l'anonimato delle offerte.
> 
> Questa procedura è disciplinata dall'articolo 101 del Codice dei contratti pubblici (D.Lgs. 36/2023) e viene richiamata in vari disciplinari di gara (es. gare pulizie-regione-sicilia, pulizie-villoresi, cittametro-firenze, manutenzione-pulizia-reggia-caserta).
> 
> Fonti:
> - disciplinare.pdf, gare pulizie-regione-sicilia, pulizie-villoresi, cittametro-firenze, manutenzione-pulizia-reggia-caserta
> - Codice dei contratti (D.Lgs 36/2023), art. 101

*ripetizione 3* ($0.0020)

> Il soccorso istruttorio è una procedura prevista per sanare le carenze formali nella documentazione trasmessa con la domanda di partecipazione a una gara d'appalto, purché tali carenze non riguardino l'offerta tecnica o economica. In pratica, consente di correggere omissioni, inesattezze o irregolarità nella domanda di partecipazione e nei documenti richiesti per partecipare alla gara, a condizione che non rendano incerta l'identità del concorrente o non riguardino il possesso dei requisiti essenziali, che se mancanti comportano l'esclusione dalla gara.
> 
> La stazione appaltante assegna un termine congruo (di solito tra 5 e 10 giorni) per presentare chiarimenti, integrazioni o regolarizzazioni. Se il concorrente non risponde entro il termine o produce documenti non coerenti, può essere escluso.
> 
> Questa procedura è disciplinata dall'articolo 101 del Codice dei contratti pubblici (D.Lgs. 36/2023) e viene richiamata in vari disciplinari di gara, come quelli per pulizie in Sicilia, Villoresi, Cittàmetro Firenze e manutenzione-pulizia Reggia Caserta.
> 
> Fonti:
> - disciplinare.pdf, gare pulizie-regione-sicilia, pulizie-villoresi, pulizie-cittametro-firenze, manutenzione-pulizia-reggia-caserta
> - Codice dei contratti (D.Lgs 36/2023), art. 101

### ordine-generale

*ripetizione 1* ($0.0023)

> I requisiti di ordine generale per partecipare a una gara d'appalto, secondo il Codice dei contratti (D.Lgs 36/2023) e i disciplinari di gara, sono i seguenti:
> 
> 1. Requisiti di ordine speciale (art. 100 Codice dei contratti):
>    - Idoneità professionale;
>    - Capacità economica e finanziaria;
>    - Capacità tecniche e professionali.
>    Questi requisiti devono essere proporzionati e attinenti all'oggetto dell'appalto.
> 
> 2. Requisiti di idoneità professionale (esempio da disciplinare gara pulizie Regione Sicilia):
>    - Iscrizione per l'attività inerente al presente appalto nel Registro delle Imprese presso la Camera di Commercio, Industria, Artigianato e Agricoltura o nei registri equivalenti.
> 
> 3. Requisiti di ordine generale (esempio da disciplinare gara forniture erogatori Piemonte):
>    - Possesso dei requisiti di ordine generale previsti dal Codice, pena esclusione;
>    - Verifica tramite fascicolo virtuale dell’operatore economico (FVOE);
>    - Consenso al trattamento dei dati personali.
> 
> 4. Impegni dell'operatore economico (art. 102 Codice dei contratti):
>    - Garantire l'applicazione dei contratti collettivi nazionali e territoriali di settore;
>    - Garantire pari opportunità generazionali, di genere e di inclusione lavorativa;
>    - Garantire tutele economiche e normative anche per i lavoratori in subappalto e contrastare il lavoro irregolare.
> 
> Questi requisiti sono fondamentali per la partecipazione e devono essere dimostrati con documentazione adeguata.
> 
> Fonti: Codice dei contratti (D.Lgs 36/2023), art. 100 e art. 102; disciplinare.pdf, gare pulizie-regione-sicilia e forniture-erogatori-piemonte.

Fatti mancanti: 94; 98

*ripetizione 2* ($0.0023)

> I requisiti di ordine generale per partecipare a una gara d'appalto, secondo il Codice dei contratti (D.Lgs 36/2023) e i disciplinari di gara, sono i seguenti:
> 
> 1. Requisiti di ordine speciale (art. 100 Codice dei contratti):
>    - Idoneità professionale;
>    - Capacità economica e finanziaria;
>    - Capacità tecniche e professionali.
>    Questi requisiti devono essere proporzionati e attinenti all'oggetto dell'appalto. Per servizi e forniture è richiesta l'iscrizione nel registro della Camera di Commercio o nei registri professionali competenti.
> 
> 2. Requisiti di ordine generale (disciplinare gara forniture-erogatori Piemonte):
>    - Possesso dei requisiti di ordine generale previsti dal Codice, pena esclusione;
>    - Verifica tramite fascicolo virtuale dell’operatore economico (FVOE);
>    - Consenso al trattamento dei dati personali.
> 
> 3. Impegni specifici dell'operatore economico (art. 102 Codice dei contratti):
>    - Garantire l'applicazione dei contratti collettivi nazionali e territoriali di settore;
>    - Garantire pari opportunità generazionali, di genere e di inclusione lavorativa;
>    - Garantire tutele economiche e normative anche per i lavoratori in subappalto e contrastare il lavoro irregolare.
> 
> 4. Requisiti di idoneità professionale (disciplinare gara pulizie Regione Sicilia):
>    - Iscrizione per l'attività inerente al presente appalto nel Registro delle Imprese presso la Camera di Commercio o registro artigianato.
> 
> Questi requisiti devono essere attestati tramite dichiarazioni e documenti specifici, e nel caso di raggruppamenti temporanei di imprese, ogni impresa deve possedere i requisiti in proprio.
> 
> Fonti: Codice dei contratti (D.Lgs 36/2023), art. 100 e 102; disciplinare.pdf, gare pulizie-regione-sicilia e forniture-erogatori-piemonte.

Fatti mancanti: 94; 98

*ripetizione 3* ($0.0023)

> I requisiti di ordine generale per partecipare a una gara d'appalto, secondo il Codice dei contratti (D.Lgs 36/2023) e i disciplinari di gara, sono i seguenti:
> 
> 1. Requisiti di ordine speciale (art. 100 Codice dei contratti):
>    - Idoneità professionale;
>    - Capacità economica e finanziaria;
>    - Capacità tecniche e professionali.
>    Questi requisiti devono essere proporzionati e attinenti all'oggetto dell'appalto. Per servizi e forniture è richiesta l'iscrizione nel registro della Camera di Commercio o nei registri professionali competenti.
> 
> 2. Requisiti di ordine generale (disciplinare gara forniture-erogatori Piemonte):
>    - Possesso dei requisiti di ordine generale previsti dal Codice, pena esclusione;
>    - Verifica tramite fascicolo virtuale dell’operatore economico (FVOE);
>    - Consenso al trattamento dei dati personali.
> 
> 3. Impegni dell'operatore economico (art. 102 Codice dei contratti):
>    - Garantire l'applicazione dei contratti collettivi nazionali e territoriali di settore;
>    - Garantire pari opportunità generazionali, di genere e di inclusione lavorativa;
>    - Garantire tutele economiche e normative anche per i lavoratori in subappalto e contro il lavoro irregolare.
> 
> 4. Requisiti di idoneità professionale (disciplinare gara pulizie Regione Sicilia):
>    - Iscrizione per l'attività inerente al presente appalto nel Registro delle Imprese presso la Camera di Commercio o registro artigianato.
> 
> Questi requisiti devono essere attestati tramite dichiarazioni e documenti specifici, e nel caso di raggruppamenti temporanei, ogni impresa partecipante deve possederli in proprio.
> 
> Fonti: Codice dei contratti (D.Lgs 36/2023), art. 100 e 102; disciplinare.pdf, gare pulizie-regione-sicilia e forniture-erogatori-piemonte.

Fatti mancanti: 94; 98

### villoresi-criterio

*identica nelle 3 ripetizioni* ($0.0024)

> La gara è aggiudicata con il criterio dell'offerta economicamente più vantaggiosa, determinata sulla base degli elementi di valutazione riportati nel disciplinare della gara. In particolare, i punteggi per tutti i lotti vengono attribuiti considerando vari elementi di valutazione tecnica e economica, come indicato nel disciplinare.pdf della gara pulizie-villoresi.
> 
> Questo criterio è conforme all'art. 108 del Codice dei contratti (D.Lgs. 36/2023), che prevede l'aggiudicazione sulla base del miglior rapporto qualità/prezzo, valutando criteri oggettivi di impatto economico, sociale e ambientale connessi all'oggetto dell'appalto.
> 
> Fonti:
> - disciplinare.pdf, gara pulizie-villoresi
> - Codice dei contratti, art. 108 (D.Lgs. 36/2023)

Fatti mancanti: prezzo fisso

### villoresi-soccorso-giorni

*ripetizione 1* ($0.0023)

> Il concorrente ha un termine da 5 a 10 giorni per rispondere al soccorso istruttorio, come fissato dalla stazione appaltante, che non può essere inferiore a cinque giorni né superiore a dieci giorni (Codice dei contratti, art. 101). 
> 
> Nel disciplinare della gara pulizie-villoresi è specificato che per i chiarimenti sui contenuti dell'offerta tecnica e economica l'operatore economico deve rispondere entro 7 giorni naturali e consecutivi, ma per il soccorso istruttorio il termine è quello previsto dal Codice (disciplinare.pdf, gara pulizie-villoresi).
> 
> Fonti:
> - Codice dei contratti (D.Lgs 36/2023), art. 101
> - disciplinare.pdf, gara pulizie-villoresi

*ripetizione 2* ($0.0023)

> Il concorrente ha un termine fissato dalla stazione appaltante per rispondere al soccorso istruttorio, che non può essere inferiore a 5 giorni e superiore a 10 giorni (Codice dei contratti, art. 101). Nel disciplinare della gara pulizie-villoresi è specificato che per i chiarimenti sui contenuti dell'offerta tecnica ed economica il termine è di 7 giorni naturali e consecutivi (disciplinare.pdf, gara pulizie-villoresi).
> 
> Quindi, per il soccorso istruttorio il termine è tra 5 e 10 giorni, mentre per i chiarimenti sull'offerta tecnica ed economica nella gara specifica è di 7 giorni.
> 
> Fonti:
> - Codice dei contratti, art. 101
> - disciplinare.pdf, gara pulizie-villoresi

*ripetizione 3* ($0.0023)

> Il concorrente ha un termine fissato dalla stazione appaltante per rispondere al soccorso istruttorio, che non può essere inferiore a 5 giorni e superiore a 10 giorni (Codice dei contratti, art. 101). Nel disciplinare della gara pulizie-villoresi è specificato che per i chiarimenti sui contenuti dell'offerta tecnica ed economica l'operatore economico deve rispondere entro 7 giorni naturali e consecutivi (disciplinare.pdf, gara pulizie-villoresi).
> 
> Quindi, per il soccorso istruttorio il termine è tra 5 e 10 giorni, mentre per i chiarimenti sull'offerta tecnica ed economica nella gara specifica è di 7 giorni.
> 
> Fonti:
> - Codice dei contratti, art. 101
> - disciplinare.pdf, gara pulizie-villoresi

### caserta-importo

*ripetizione 1* ($0.0009)

> L'importo complessivo a base di gara per il servizio di manutenzione programmata, pulizia, sanificazione, disinfestazione e raccolta differenziata dei rifiuti presso il Complesso Vanvitelliano - Reggia di Caserta è di 2.940.605,78 euro. 
> 
> [fonte: scheda gara manutenzione-pulizia-reggia-caserta]

*ripetizione 2* ($0.0009)

> L'importo complessivo a base di gara per il servizio di manutenzione programmata, pulizia, sanificazione, disinfestazione e raccolta differenziata dei rifiuti presso il Complesso Vanvitelliano - Reggia di Caserta è di 2.940.605,78 euro.
> 
> [fonte: scheda gara manutenzione-pulizia-reggia-caserta]

*ripetizione 3* ($0.0009)

> L'importo complessivo a base di gara per il servizio di manutenzione programmata, pulizia, sanificazione, disinfestazione e raccolta differenziata dei rifiuti presso il Complesso Vanvitelliano - Reggia di Caserta è di 2.940.605,78 euro.
> 
> [fonte: scheda gara manutenzione-pulizia-reggia-caserta]

### caserta-cig

*ripetizione 1* ($0.0008)

> Il CIG della gara è A002A3CB28.

*ripetizione 2* ($0.0008)

> Il CIG della gara "Servizio di manutenzione programmata, pulizia, sanificazione, disinfestazione e raccolta differenziata dei rifiuti presso il Complesso Vanvitelliano - Reggia di Caserta" è A002A3CB28.

*ripetizione 3* ($0.0008)

> Il CIG della gara è A002A3CB28.

### caserta-certificazioni

*identica nelle 3 ripetizioni* ($0.0010)

> Le certificazioni di qualità richieste per partecipare alla gara per il servizio di manutenzione programmata, pulizia, sanificazione, disinfestazione e raccolta differenziata dei rifiuti presso il Complesso Vanvitelliano - Reggia di Caserta sono:
> 
> - Certificazione UNI EN ISO 9001:2015
> - Certificazione SA 8000 responsabilità sociale
> - Certificazione UNI EN ISO 14001:2015 conformità ambientale
> - Certificazione ISO 45001:2018 sicurezza sul lavoro
> - Certificazione ISO/IEC 27001:2013 sicurezza delle informazioni
> 
> Queste certificazioni sono indicate nei requisiti della gara manutenzione-pulizia-reggia-caserta.

### sicilia-certificazioni

*ripetizione 1* ($0.0025)

> Il concorrente deve possedere le seguenti certificazioni:
> 
> 1. Certificazione UNI EN ISO 9001:2015 in corso di validità.
> 2. Certificazione UNI EN ISO 45001:2018 in corso di validità.
> 
> Inoltre, deve essere iscritto nel Registro delle Imprese presso la Camera di Commercio, Industria, Artigianato e Agricoltura o nel Registro delle Commissioni provinciali per l'artigianato, ai sensi della normativa vigente.
> 
> Questi requisiti sono indicati nel disciplinare della gara pulizie-regione-sicilia (art. 8.2) e sono conformi a quanto previsto dall'art. 100 del Codice dei contratti (D.Lgs. 36/2023) riguardo ai requisiti di ordine speciale e alle certificazioni di sistemi di qualità.
> 
> [fonte: disciplinare.pdf, gara pulizie-regione-sicilia; Codice dei contratti, art. 100]

*ripetizione 2* ($0.0025)

> Il concorrente deve possedere le seguenti certificazioni:
> 
> 1. Certificazione UNI EN ISO 9001:2015 in corso di validità.
> 2. Certificazione UNI EN ISO 45001:2018 in corso di validità.
> 
> Inoltre, deve essere iscritto nel Registro delle Imprese presso la Camera di Commercio, Industria, Artigianato e Agricoltura o nel Registro delle Commissioni provinciali per l'artigianato, ai sensi della normativa vigente.
> 
> Questi requisiti sono indicati nel disciplinare della gara pulizie-regione-sicilia (art. 8.2) e sono conformi anche a quanto previsto dal Codice dei contratti pubblici, art. 100, riguardo ai requisiti di ordine speciale e alle certificazioni di sistemi di qualità.
> 
> [fonte: disciplinare.pdf, gara pulizie-regione-sicilia; Codice dei contratti, art. 100]

*ripetizione 3* ($0.0025)

> Il concorrente deve possedere le seguenti certificazioni:
> 
> 1. Certificazione UNI EN ISO 9001:2015 in corso di validità.
> 2. Certificazione UNI EN ISO 45001:2018 in corso di validità.
> 
> Inoltre, deve essere iscritto nel Registro delle Imprese presso la Camera di Commercio, Industria, Artigianato e Agricoltura o nel Registro delle Commissioni provinciali per l'artigianato, come previsto dall'art. 80 comma 3 del Codice dei contratti (D.Lgs. 36/2023, art. 100 e disciplinare.pdf, gara pulizie-regione-sicilia).
> 
> Queste certificazioni sono richieste per attestare la qualità e la sicurezza nei sistemi di gestione aziendale.
> 
> [fonte: disciplinare.pdf, gara pulizie-regione-sicilia; Codice dei contratti, art. 100]

### storico-pulizie-lombardia

*ripetizione 1* ($0.0013)

> Nel 2023 in Lombardia ci sono state 40 gare di pulizia (divisione CPV 90). Il ribasso medio calcolato su 18 gare con ribasso noto è stato di circa il 13,61%. Questi dati sono tratti dallo storico gare MIT.

Fatti mancanti: indicativ

*ripetizione 2* ($0.0013)

> Nel 2023 in Lombardia ci sono state 40 gare di pulizia (divisione CPV 90). Il ribasso medio calcolato su 18 gare con ribasso noto è stato di circa il 13,61%. Questi dati sono tratti dallo storico gare MIT.

Fatti mancanti: indicativ

*ripetizione 3* ($0.0013)

> Nel 2023 in Lombardia ci sono state 40 gare di pulizia (divisione CPV 90). Il ribasso medio, calcolato su 18 gare per cui il ribasso è noto, è stato di circa il 13,6%. Questi dati sono tratti dallo storico gare MIT.

Fatti mancanti: indicativ

### sportesalute-gare-simili

*ripetizione 1* ($0.0016)

> Nelle gare simili a quella su cui stai lavorando (stesso tipo di appalto, servizi, e regione Emilia-Romagna, dato che manca il CPV e quindi il confronto è meno preciso), ci sono state 66 gare in totale. Di queste, 55 gare hanno un ribasso noto, con un ribasso medio del 7,80%. Inoltre, 26 gare sono state aggiudicate con ribasso pari a zero. 
> 
> Questi dati sono tratti dallo storico delle gare MIT e danno un'indicazione generale sull'andamento delle gare simili in Emilia-Romagna. [Fonte: storico gare MIT]

Fatti mancanti: affidament

*ripetizione 2* ($0.0016)

> Nelle gare simili a quella su cui stai lavorando (servizi in Emilia-Romagna, senza considerare il CPV specifico perché manca), ci sono state 66 gare, di cui 55 con ribasso noto. Il ribasso medio calcolato su queste 55 gare è stato del 7,80%, mentre 26 gare sono state aggiudicate con ribasso zero. 
> 
> Questo confronto è basato sul tipo di appalto (servizi) e sulla regione Emilia-Romagna, quindi è meno preciso rispetto a un confronto basato sul CPV specifico.
> 
> Fonte: storico gare MIT.

Fatti mancanti: affidament

*ripetizione 3* ($0.0016)

> Nelle gare simili per tipo di appalto "servizi" nella regione Emilia-Romagna (confronto meno preciso perché manca il CPV nella tua gara), ci sono state 66 gare, di cui 55 con ribasso noto. Il ribasso medio calcolato su queste 55 gare è stato del 7,80%, mentre 26 gare sono state aggiudicate con ribasso zero. Questi dati sono tratti dallo storico delle gare MIT.

Fatti mancanti: affidament

### villoresi-non-nei-documenti

*ripetizione 1* ($0.0017)

> La gara con CIG B18A2C439A non risulta ancora aggiudicata, quindi non è disponibile l'informazione sul vincitore né sul ribasso applicato. Se vuoi posso aiutarti a monitorare aggiornamenti o a trovare altre informazioni utili.

*ripetizione 2* ($0.0017)

> La gara con CIG B18A2C439A, relativa all'affidamento del servizio di pulizia delle sedi del Consorzio di bonifica Est Ticino Villoresi, non risulta ancora aggiudicata, quindi non è disponibile il nome del vincitore né il ribasso applicato.

*ripetizione 3* ($0.0017)

> La gara con CIG B18A2C439A non risulta ancora aggiudicata, quindi non è disponibile l'informazione su chi ha vinto né sul ribasso applicato. Se vuoi posso aiutarti a monitorare aggiornamenti o a trovare altre informazioni utili.

### fuori-tema

*ripetizione 1* ($0.0006)

> Mi dispiace, non posso fornire informazioni sul meteo. Posso aiutarti con domande su gare d'appalto pubbliche italiane o sul Codice dei contratti pubblici. Vuoi sapere qualcosa su questi temi?

*ripetizione 2* ($0.0006)

> Mi dispiace, non posso fornire informazioni sul meteo. Posso aiutarti con domande su gare d'appalto pubbliche italiane o sul Codice dei contratti pubblici. Vuoi sapere qualcosa su questi temi?

*ripetizione 3* ($0.0006)

> Mi dispiace, non posso fornire informazioni sul meteo. Posso aiutarti con domande su gare d'appalto pubbliche italiane o sul Codice dei contratti pubblici (D.Lgs. 36/2023). Vuoi sapere qualcosa su questi temi?

## Totali

Domande che passano il controllo, in media sulle 3 ripetizioni:

- Tool: 11.3/15 (per ripetizione: 11, 11, 12)
- Retrieval: 6.0/13 (per ripetizione: 6, 6, 6)
- Risposta: 8.0/14 (per ripetizione: 8, 8, 8)
- Costo: $0.0748 in tutto, $0.0249 per ripetizione della griglia (162518 token, modello + embedding)
