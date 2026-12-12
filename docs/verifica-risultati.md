# Valutazione su `dati/verifica.json`: risultati

Eseguita il 2026-12-12 con `python scripts/valuta.py --ripetizioni 3 --domande dati/verifica.json --report docs/verifica-risultati.md`: modello `gpt-4.1-mini`, temperatura 0, una sessione nuova per ogni domanda e ripetizione, storico `dati/gare.db` con 718 gare. Domande e risposte vere in `dati/verifica.json`.

Esiti: **tool** = chiamati i tool attesi (nessuno se fuori tema); **retrieval** = i tool hanno restituito la fonte attesa; **risposta** = presenti i fatti attesi e assenti quelli vietati. Ogni cella dice in quante delle 3 ripetizioni il controllo passa. Controlli automatici su stringhe, nessun LLM come giudice. – = non applicabile.

| id | domanda | risposta vera | strada presa | tool | retrieval | risposta |
|---|---|---|---|---|---|---|
| codice-garanzia-provvisoria | Quanto vale la garanzia provvisoria secondo il Codice dei contratti? | Art. 106, comma 1: la garanzia provvisoria è pari al 2 per cento del valore complessivo della procedura indicato nel bando o nell'invito; la stazione appaltante può motivatamente ridurla fino all'1 per cento o aumentarla fino al 4 per cento. Nelle procedure aggregate delle centrali di committenza è fissata nel bando nella misura massima del 2 per cento. | **#1** `cerca_documenti({"domanda":"garanzia provvisoria valore","gara":null})`<br>fonti: pulizie-villoresi-disciplinare-060, pulizie-villoresi-disciplinare-061, pulizie-villoresi-disciplinare-062, pulizie-villoresi-disciplinare-063, pulizie-villoresi-disciplinare-056, pulizie-villoresi-disciplinare-057, pulizie-cittametro-firenze-disciplinare-075, pulizie-cittametro-firenze-disciplinare-076, pulizie-cittametro-firenze-disciplinare-073, pulizie-cittametro-firenze-disciplinare-074<br>**#2** `cerca_documenti({"domanda":"garanzia provvisoria importo","gara":null})`<br>fonti: pulizie-villoresi-disciplinare-062, pulizie-villoresi-disciplinare-063, pulizie-cittametro-firenze-disciplinare-073, pulizie-cittametro-firenze-disciplinare-074, codice-art-53-01, codice-art-53-02, pulizie-villoresi-disciplinare-060, pulizie-villoresi-disciplinare-061, pulizie-villoresi-disciplinare-056, pulizie-villoresi-disciplinare-057<br>**#3** `cerca_documenti({"domanda":"garanzia provvisoria valore","gara":null})`<br>fonti: pulizie-villoresi-disciplinare-060, pulizie-villoresi-disciplinare-061, pulizie-villoresi-disciplinare-062, pulizie-villoresi-disciplinare-063, pulizie-villoresi-disciplinare-056, pulizie-villoresi-disciplinare-057, pulizie-cittametro-firenze-disciplinare-075, pulizie-cittametro-firenze-disciplinare-076, pulizie-cittametro-firenze-disciplinare-073, pulizie-cittametro-firenze-disciplinare-074 | 3/3 | 0/3 | 3/3 |
| codice-termine-stipula | Dopo l'aggiudicazione, quanti giorni bisogna aspettare prima di poter stipulare il contratto? | Art. 18, comma 3: il contratto non può essere stipulato prima di 32 giorni (trentadue, dopo il correttivo D.Lgs. 209/2024) dall'invio dell'ultima comunicazione del provvedimento di aggiudicazione. Il termine non si applica, tra l'altro, se è stata presentata una sola offerta senza impugnazioni, agli appalti basati su accordo quadro o sistema dinamico di acquisizione e ai contratti sotto soglia europea. La stipula avviene poi entro 60 giorni (comma 2). | **#1** `cerca_documenti({"domanda":"termine stipula contratto dopo aggiudicazione","gara":null})`<br>fonti: pulizie-villoresi-disciplinare-103, pulizie-villoresi-disciplinare-104, forniture-erogatori-piemonte-disciplinare-088, forniture-erogatori-piemonte-disciplinare-089, manutenzione-pulizia-reggia-caserta-disciplinare-128, manutenzione-pulizia-reggia-caserta-disciplinare-129, manutenzione-pulizia-reggia-caserta-disciplinare-126, manutenzione-pulizia-reggia-caserta-disciplinare-127, forniture-erogatori-piemonte-disciplinare-090<br>**#2** `cerca_documenti({"domanda":"stipula contratto dopo aggiudicazione","gara":null})`<br>fonti: pulizie-villoresi-disciplinare-103, pulizie-villoresi-disciplinare-104, manutenzione-pulizia-reggia-caserta-disciplinare-128, manutenzione-pulizia-reggia-caserta-disciplinare-129, forniture-erogatori-piemonte-disciplinare-088, forniture-erogatori-piemonte-disciplinare-089, forniture-erogatori-piemonte-disciplinare-090, pulizie-cittametro-firenze-disciplinare-195, pulizie-cittametro-firenze-disciplinare-196<br>**#3** `cerca_documenti({"domanda":"stipula contratto dopo aggiudicazione giorni","gara":null})`<br>fonti: pulizie-villoresi-disciplinare-103, pulizie-villoresi-disciplinare-104, forniture-erogatori-piemonte-disciplinare-088, forniture-erogatori-piemonte-disciplinare-089, manutenzione-pulizia-reggia-caserta-disciplinare-127, manutenzione-pulizia-reggia-caserta-disciplinare-128, manutenzione-pulizia-reggia-caserta-disciplinare-129, forniture-erogatori-piemonte-disciplinare-090 | 3/3 | 0/3 | 1/3 |
| sicilia-punteggi | Come sono ripartiti i punti tra offerta tecnica e offerta economica?<br>`--gara pulizie-regione-sicilia` | Offerta tecnica fino a 70 punti (punteggio tecnico riparametrato a 70), offerta economica fino a 30 punti. | `cerca_documenti({"domanda":"ripartizione punti offerta tecnica offerta economica"})`<br>fonti: pulizie-regione-sicilia-disciplinare-047, pulizie-regione-sicilia-disciplinare-048, pulizie-regione-sicilia-disciplinare-049, pulizie-regione-sicilia-disciplinare-042, pulizie-regione-sicilia-disciplinare-043, pulizie-regione-sicilia-disciplinare-050, pulizie-regione-sicilia-disciplinare-079, pulizie-regione-sicilia-disciplinare-080<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 3/3 |
| piemonte-contributo-anac | Quanto si deve pagare di contributo ANAC per partecipare?<br>`--gara forniture-erogatori-piemonte` | € 18,00 (par. 12 del disciplinare); il pagamento è condizione di ammissibilità dell'offerta, regolarizzabile con soccorso istruttorio. | `cerca_documenti({"domanda":"contributo ANAC"})`<br>fonti: forniture-erogatori-piemonte-disciplinare-049, forniture-erogatori-piemonte-disciplinare-050, codice-art-222-11, codice-art-222-12, codice-art-222-13, codice-art-222-14, codice-art-222-06, codice-art-222-07, codice-art-222-02, codice-art-222-03<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 3/3 |
| piemonte-garanzia-provvisoria | È richiesta la garanzia provvisoria?<br>`--gara forniture-erogatori-piemonte` | No: l'amministrazione si avvale della facoltà dell'art. 53, comma 1 del Codice di non richiedere la garanzia provvisoria, perché l'affidamento rientra nell'art. 50, comma 1, lett. e) (par. 10 del disciplinare). | `cerca_documenti({"domanda":"garanzia provvisoria"})`<br>`cerca_documenti({"domanda":"garanzia provvisoria richiesta"})`<br>`cerca_documenti({"domanda":"garanzia provvisoria disciplinare"})`<br>fonti: codice-art-117-06, codice-art-117-07, codice-art-117-08, codice-art-53-01, codice-art-53-02, codice-art-117-09, codice-art-117-10, codice-art-117-04, codice-art-117-05, forniture-erogatori-piemonte-disciplinare-056, forniture-erogatori-piemonte-disciplinare-057, codice-art-106-06, codice-art-106-07<br>(uguale nelle 3 ripetizioni) | 3/3 | 0/3 | 2/3 |
| sportesalute-penale-chiamata | Qual è la penale per i ritardi negli interventi di pulizia a chiamata?<br>`--gara pulizie-sportesalute-er` | € 500,00 per ogni ritardo a intervenire nelle pulizie a chiamata (capitolato, art. 14 Penali, lett. e)). | `cerca_documenti({"domanda":"penale ritardi interventi pulizia a chiamata"})`<br>fonti: pulizie-sportesalute-er-capitolato-070, pulizie-sportesalute-er-capitolato-071, pulizie-sportesalute-er-capitolato-072, pulizie-sportesalute-er-capitolato-074, pulizie-sportesalute-er-capitolato-075, pulizie-sportesalute-er-capitolato-030, pulizie-sportesalute-er-capitolato-031, pulizie-sportesalute-er-capitolato-028, pulizie-sportesalute-er-capitolato-029<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 3/3 |
| firenze-termine-chiarimenti | Fino a quando si possono chiedere chiarimenti sulla gara?<br>`--gara pulizie-cittametro-firenze` | Fino a 10 giorni prima della scadenza del termine per le offerte, solo per iscritto nella sezione Chiarimenti della piattaforma START; le risposte arrivano non oltre 6 giorni prima della scadenza (art. 159 del Codice). Non sono ammessi chiarimenti telefonici. | `cerca_documenti({"domanda":"termine richieste chiarimenti"})`<br>fonti: pulizie-cittametro-firenze-disciplinare-172, pulizie-cittametro-firenze-disciplinare-173, pulizie-cittametro-firenze-disciplinare-025, pulizie-cittametro-firenze-disciplinare-026, pulizie-cittametro-firenze-disciplinare-176, pulizie-cittametro-firenze-disciplinare-177, codice-art-166-01, codice-art-166-02, pulizie-cittametro-firenze-disciplinare-199, pulizie-cittametro-firenze-disciplinare-200<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 3/3 |
| storico-ribasso-max-campania | Nel 2023, qual è stato il ribasso più alto tra le gare della divisione CPV 90 (pulizia e servizi ambientali) in Campania, e quale ente ha bandito quella gara? | 70,85% (ribasso 70,8471), Comune di Terzigno, CIG 98286656F0. Su 40 gare della divisione 90 in Campania il ribasso è noto per 30. | `query_db({"sql":"SELECT ribasso, stazione_appaltante FROM gare WHERE cpv_divisione = '90' AND regione = 'Campania' AND data_aggiudicazione LIKE '2023%' ORDER BY ribasso DESC LIMIT 1"})`<br>(uguale nelle 3 ripetizioni) | 3/3 | 3/3 | 3/3 |

## Risposte dell'agente

### codice-garanzia-provvisoria

*ripetizione 1* ($0.0027)

> Secondo il Codice dei contratti (D.lgs. 36/2023, art. 106), la garanzia provvisoria deve essere pari al 2% del valore complessivo della procedura per ciascun lotto a cui si partecipa. In alcune gare, come quella "pulizie-cittametro-firenze", la garanzia provvisoria è pari all'1% dell'importo del valore complessivo di ciascun lotto, con importi specifici indicati per ogni lotto.
> 
> In sintesi:
> - Garanzia provvisoria standard: 2% del valore complessivo della procedura (art. 106 D.lgs. 36/2023).
> - Riduzioni possibili in presenza di certificazioni specifiche (art. 93, c.7 D.lgs. 50/2016).
> - Esempio pratico: nella gara "pulizie-cittametro-firenze" la garanzia è l'1% del valore di ciascun lotto.
> 
> Fonti: disciplinare.pdf, gare pulizie-villoresi e pulizie-cittametro-firenze.

*ripetizione 2* ($0.0030)

> Secondo il Codice dei contratti pubblici (D.Lgs. 36/2023), l'importo della garanzia provvisoria non può superare l'1% dell'importo previsto nell'avviso o nell'invito per il contratto oggetto di affidamento (art. 53, comma 2). La garanzia provvisoria può essere costituita sotto forma di cauzione oppure di fideiussione con le modalità di cui all'articolo 106 (art. 53, comma 3).
> 
> Nel disciplinare della gara pulizie-cittametro-firenze, ad esempio, la garanzia provvisoria è pari all'1% dell'importo del valore complessivo di ciascun lotto (disciplinare.pdf, gara pulizie-cittametro-firenze).
> 
> In un'altra gara (pulizie-villoresi), la garanzia provvisoria è indicata pari al 2% del valore complessivo della procedura per ciascun lotto, ai sensi dell'art. 106 del Codice, ma questo potrebbe essere un valore specifico della gara e non in contrasto con il limite generale dell'1% previsto dall'art. 53 (disciplinare.pdf, gara pulizie-villoresi).
> 
> Riassumendo, il Codice stabilisce un limite massimo dell'1% dell'importo a base di gara per la garanzia provvisoria, salvo specifiche esigenze indicate dalla stazione appaltante (Codice dei contratti, art. 53). 
> 
> Fonti: Codice dei contratti (D.Lgs 36/2023), art. 53; disciplinare.pdf, gare pulizie-cittametro-firenze e pulizie-villoresi.

*ripetizione 3* ($0.0028)

> Secondo il Codice dei contratti (D.lgs. 36/2023) e come riportato nei disciplinari delle gare consultate, la garanzia provvisoria deve essere pari al 2% del valore complessivo della procedura per ciascun lotto a cui si partecipa (art. 106 D.lgs. 36/2023). 
> 
> Ad esempio, nel disciplinare della gara "pulizie-villoresi" si specifica che la garanzia provvisoria è pari al 2% del valore complessivo della procedura per ciascun lotto (disciplinare.pdf, gara pulizie-villoresi).
> 
> In un'altra gara, "pulizie-cittametro-firenze", la garanzia provvisoria è pari all'1% dell'importo del valore complessivo di ciascun lotto, con importi specifici indicati per ogni lotto (disciplinare.pdf, gara pulizie-cittametro-firenze).
> 
> Quindi, il valore della garanzia provvisoria è generalmente il 2% del valore della gara, salvo diverse indicazioni specifiche nel bando o disciplinare, come l'1% in alcuni casi.
> 
> Fonte: disciplinare.pdf, gare pulizie-villoresi e pulizie-cittametro-firenze, art. 106 D.lgs. 36/2023.

### codice-termine-stipula

*ripetizione 1* ($0.0027)

> Dopo l'aggiudicazione, il contratto può essere stipulato non prima di 32 giorni dall'invio dell'ultima delle comunicazioni del provvedimento di aggiudicazione e comunque entro 60 giorni dall'aggiudicazione, salvo quanto previsto dall'articolo 18 comma 2 del Codice dei contratti pubblici (D.Lgs. 36/2023). In un'altra gara è indicato un termine simile, non prima di 35 giorni dall'invio dell'ultima comunicazione del provvedimento di aggiudicazione.
> 
> Inoltre, la stipula del contratto è subordinata alla verifica del possesso e persistenza dei requisiti dichiarati dall'aggiudicatario e all'approvazione dell'aggiudicazione da parte dell'organo decisionale della stazione appaltante.
> 
> Fonti:
> - disciplinare.pdf, gara forniture-erogatori-piemonte (pagg. 29-31)
> - disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta (pagg. 34-36)
> - disciplinare.pdf, gara pulizie-villoresi

Fatti vietati presenti: 35 giorni

*ripetizione 2* ($0.0028)

> Dopo l'aggiudicazione, il contratto deve essere stipulato entro 60 giorni dall'aggiudicazione, salvo quanto previsto dall'articolo 18 comma 2 del Codice dei contratti pubblici (D.Lgs. 36/2023). In alcune gare, come quella per la fornitura di erogatori in Piemonte, è previsto che il contratto non possa essere stipulato prima di 32 giorni dall'invio dell'ultima comunicazione del provvedimento di aggiudicazione, ma comunque entro 60 giorni dall'aggiudicazione.
> 
> Se la stipula non avviene entro questo termine per fatto della stazione appaltante, l'aggiudicatario può farne constatare il silenzio inadempimento o sciogliersi da ogni vincolo mediante atto notificato, senza diritto a indennizzi salvo il rimborso delle spese contrattuali. Se il ritardo è imputabile all'aggiudicatario, ciò può costituire motivo di revoca dell'aggiudicazione.
> 
> Queste indicazioni si trovano nei disciplinari delle gare "manutenzione-pulizia-reggia-caserta", "forniture-erogatori-piemonte" e "pulizie-cittametro-firenze" (disciplinare.pdf).

*ripetizione 3* ($0.0027)

> Dai documenti delle gare emerge che, dopo l'aggiudicazione, il contratto non può essere stipulato prima di un certo numero di giorni dall'invio dell'ultima comunicazione del provvedimento di aggiudicazione. In particolare:
> 
> - Nella gara "forniture-erogatori-piemonte" il contratto è stipulato non prima di 32 giorni dall'invio dell'ultima comunicazione del provvedimento di aggiudicazione e comunque entro 60 giorni dall'aggiudicazione (disciplinare.pdf, gara forniture-erogatori-piemonte).
> 
> - Nella gara "manutenzione-pulizia-reggia-caserta" il contratto è stipulato non prima di 35 giorni dall'invio dell'ultima comunicazione del provvedimento di aggiudicazione e comunque entro 60 giorni dall'aggiudicazione (disciplinare.pdf, gara manutenzione-pulizia-reggia-caserta).
> 
> Quindi, in generale, si deve attendere almeno circa un mese (32-35 giorni) dall'ultima comunicazione di aggiudicazione prima di poter stipulare il contratto, con un termine massimo di 60 giorni dall'aggiudicazione stessa.
> 
> Fonte: disciplinare.pdf, gare forniture-erogatori-piemonte e manutenzione-pulizia-reggia-caserta.

Fatti mancanti: 18

Fatti vietati presenti: 35 giorni

### sicilia-punteggi

*ripetizione 1* ($0.0034)

> La ripartizione dei punti tra offerta tecnica e offerta economica nella gara è la seguente:
> 
> - Offerta tecnica: punteggio massimo conseguibile 70 punti. Il punteggio tecnico finale (PTF) di ciascun concorrente viene calcolato proporzionalmente rispetto al punteggio tecnico più alto ottenuto tra tutte le offerte.
> - Offerta economica: punteggio massimo conseguibile 30 punti. Il punteggio economico viene assegnato in base al prezzo offerto rispetto all'importo posto a base di gara, con esclusione di offerte pari o superiori all'importo base.
> 
> Il punteggio complessivo finale (PCF) per ciascun concorrente e lotto è dato dalla somma del punteggio tecnico finale (PTF) e del punteggio economico finale (PEF).
> 
> Fonte: disciplinare.pdf, gara pulizie-regione-sicilia.

*ripetizione 2* ($0.0034)

> La ripartizione dei punti tra offerta tecnica e offerta economica nella gara è la seguente:
> 
> - Offerta tecnica: punteggio massimo conseguibile 70 punti. Il punteggio tecnico finale (PTF) viene calcolato riparametrando il punteggio tecnico ottenuto da ciascun concorrente rispetto al punteggio tecnico massimo tra tutte le offerte, con formula PTFi = PTi/PTmax * 70.
> - Offerta economica: punteggio massimo conseguibile 30 punti. Il punteggio economico viene assegnato in base al prezzo offerto rispetto all'importo a base di gara, con esclusione di offerte pari o superiori all'importo base.
> 
> Il punteggio complessivo finale (PCF) per ciascun concorrente e lotto è dato dalla somma del punteggio tecnico finale e del punteggio economico finale: PCF = PTF + PEF.
> 
> Fonte: disciplinare.pdf, gara pulizie-regione-sicilia.

*ripetizione 3* ($0.0034)

> La ripartizione dei punti tra offerta tecnica e offerta economica nella gara è la seguente:
> 
> - Offerta tecnica: punteggio massimo conseguibile 70 punti. Il punteggio tecnico finale (PTF) di ciascun concorrente viene calcolato proporzionalmente rispetto al punteggio tecnico più alto ottenuto tra tutte le offerte.
> - Offerta economica: punteggio massimo conseguibile 30 punti. Il punteggio economico viene assegnato in base al prezzo offerto rispetto all'importo posto a base di gara, con esclusione di offerte pari o superiori all'importo base.
> 
> Il punteggio complessivo finale (PCF) per ciascun concorrente e lotto è dato dalla somma del punteggio tecnico finale (PTF) e del punteggio economico finale (PEF).
> 
> Fonte: disciplinare.pdf, gara pulizie-regione-sicilia, Art. 11 e sezioni correlate.

### piemonte-contributo-anac

*ripetizione 1* ($0.0034)

> Il contributo da pagare a favore dell'ANAC per partecipare alla gara è di 18,00 euro. Il pagamento del contributo è condizione di ammissibilità dell'offerta e deve essere effettuato secondo le modalità indicate nelle delibere ANAC pubblicate al link https://www.anticorruzione.it/-/gestione-contributi-gara. Il pagamento viene verificato prima della valutazione dell'offerta e, in caso di mancato pagamento o mancata regolarizzazione, l'offerta è dichiarata inammissibile.
> 
> [fonte: disciplinare.pdf, gara forniture-erogatori-piemonte]

*ripetizione 2* ($0.0034)

> Il contributo da pagare a favore dell'ANAC per partecipare alla gara è di 18,00 euro. Il pagamento del contributo è condizione di ammissibilità dell’offerta e deve essere effettuato secondo le modalità indicate nelle delibere ANAC pubblicate al link https://www.anticorruzione.it/-/gestione-contributi-gara. Il pagamento viene verificato prima della valutazione dell’offerta e, in caso di mancato pagamento o mancata regolarizzazione, l’offerta è dichiarata inammissibile.
> 
> [fonte: disciplinare.pdf, gara forniture-erogatori-piemonte]

*ripetizione 3* ($0.0034)

> Il contributo da pagare all'ANAC per partecipare alla gara è di 18,00 euro. Il pagamento del contributo è condizione di ammissibilità dell'offerta e deve essere effettuato secondo le modalità indicate nelle delibere ANAC disponibili al link https://www.anticorruzione.it/-/gestione-contributi-gara. Il pagamento viene verificato prima della valutazione dell'offerta e, in caso di mancato pagamento, l'offerta può essere dichiarata inammissibile anche dopo soccorso istruttorio.
> 
> [fonte: disciplinare.pdf, gara forniture-erogatori-piemonte]

### piemonte-garanzia-provvisoria

*ripetizione 1* ($0.0105)

> Dai documenti della gara forniture-erogatori-piemonte non emerge esplicitamente se la garanzia provvisoria sia richiesta o meno. Tuttavia, dal disciplinare della gara si evince che la garanzia provvisoria è considerata tra i documenti la cui mancata produzione può essere sanata, a condizione che sia preesistente e comprovabile con data certa anteriore al termine di presentazione dell'offerta (disciplinare.pdf, gara forniture-erogatori-piemonte).
> 
> Dal Codice dei contratti pubblici (D.Lgs. 36/2023), art. 53, si specifica che nelle procedure di affidamento non si richiedono garanzie provvisorie salvo particolari esigenze indicate nell'avviso o nell'atto equivalente. Quando richiesta, la garanzia provvisoria non può superare l'1% dell'importo a base di gara (art. 53).
> 
> Quindi, per questa gara in particolare, la richiesta della garanzia provvisoria dipende da quanto indicato nell'avviso o altro atto equivalente, che non è stato trovato nei documenti indicizzati. La sua mancata presentazione può essere sanata se la garanzia è preesistente e con data certa.
> 
> In sintesi: la garanzia provvisoria potrebbe essere richiesta, ma la sua mancata presentazione è sanabile se conforme a quanto detto. Per conferma definitiva occorrerebbe verificare l'avviso o altro atto equivalente della gara.
> 
> Fonti:
> - disciplinare.pdf, gara forniture-erogatori-piemonte
> - Codice dei contratti, art. 53 e art. 117

Fatti mancanti: non richied / non è richiest / non viene richiest / non è prevista / non è dovuta / non è necessari / non deve essere presentat / non occorre

*ripetizione 2* ($0.0105)

> Dai documenti della gara forniture-erogatori-piemonte non emerge esplicitamente se la garanzia provvisoria sia richiesta o meno. Tuttavia, dal disciplinare della gara si evince che la garanzia provvisoria è considerata tra i documenti la cui mancata produzione può essere sanata, purché preesistente e comprovabile con data certa anteriore al termine di presentazione dell'offerta (disciplinare.pdf, gara forniture-erogatori-piemonte).
> 
> Dal Codice dei contratti pubblici (D.Lgs. 36/2023), art. 53, si specifica che nelle procedure di affidamento di cui all'articolo 50, comma 1, la stazione appaltante non richiede le garanzie provvisorie salvo particolari esigenze indicate nell'avviso o nell'atto equivalente. Quindi la richiesta della garanzia provvisoria dipende da quanto indicato nell'avviso o nella decisione di contrarre.
> 
> In sintesi, per questa gara la garanzia provvisoria è prevista come possibile documento da presentare e la sua mancata produzione può essere sanata se correttamente documentata, ma non è esplicitamente indicato che sia obbligatoria. Per conferma definitiva occorrerebbe verificare l'avviso o la decisione di contrarre, che non sono stati trovati nei documenti indicizzati.
> 
> Fonti:
> - disciplinare.pdf, gara forniture-erogatori-piemonte
> - Codice dei contratti, art. 53 e art. 117

*ripetizione 3* ($0.0104)

> Nel disciplinare della gara forniture-erogatori-piemonte è prevista la possibilità di sanare la mancata produzione della garanzia provvisoria, purché questa sia preesistente e comprovabile con data certa anteriore al termine di presentazione dell'offerta (disciplinare.pdf, gara forniture-erogatori-piemonte).
> 
> Dal Codice dei contratti pubblici (D.Lgs. 36/2023), art. 53, risulta che nelle procedure di affidamento la stazione appaltante non richiede le garanzie provvisorie salvo particolari esigenze indicate nell'avviso o nell'atto equivalente. Quando è richiesta, la garanzia provvisoria non può superare l'1% dell'importo a base di gara e può essere costituita sotto forma di cauzione o fideiussione (art. 53).
> 
> Quindi, per questa gara in particolare, la garanzia provvisoria è richiesta e la sua mancata produzione può essere sanata se preesistente e con data certa anteriore alla scadenza delle offerte.
> 
> Fonti:
> - disciplinare.pdf, gara forniture-erogatori-piemonte
> - Codice dei contratti, art. 53

### sportesalute-penale-chiamata

*identica nelle 3 ripetizioni* ($0.0031)

> La penale per i ritardi negli interventi di pulizia a chiamata è pari a 500 euro (cinquecento/00). 
> 
> Questa penale è specificata nel capitolato tecnico della gara, sotto la sezione delle penali, che elenca varie tipologie di inadempienze e relative sanzioni pecuniarie.
> 
> [fonte: capitolato.pdf, gara pulizie-sportesalute-er]

### firenze-termine-chiarimenti

*ripetizione 1* ($0.0034)

> Le richieste di chiarimenti relative alla procedura di gara devono essere formulate esclusivamente in lingua italiana attraverso l’apposita sezione CHIARIMENTI nell’area riservata alla gara sulla piattaforma START. Tali richieste possono essere presentate fino a 10 giorni prima della scadenza per la presentazione delle offerte. Le risposte alle richieste presentate in tempo utile saranno fornite non più tardi di 6 giorni prima della scadenza del termine fissato per la presentazione delle offerte.
> 
> Quindi, considerando che la scadenza per le offerte è il 6 ottobre 2025, i chiarimenti possono essere richiesti fino al 26 settembre 2025.
> 
> [fonte: disciplinare.pdf, gara pulizie-cittametro-firenze, sezione 3.2 CHIARIMENTI]

*ripetizione 2* ($0.0034)

> Le richieste di chiarimenti relative alla procedura di gara devono essere formulate esclusivamente in lingua italiana attraverso l’apposita sezione CHIARIMENTI nell’area riservata alla gara sulla piattaforma START. Tali richieste possono essere presentate fino a 10 giorni prima della scadenza per la presentazione delle offerte. Le risposte ai chiarimenti presentati in tempo utile saranno fornite non più tardi di 6 giorni prima della scadenza del termine fissato per la presentazione delle offerte.
> 
> Quindi, considerando che la scadenza per la presentazione delle offerte è il 6 ottobre 2025, le richieste di chiarimenti si possono fare fino al 26 settembre 2025.
> 
> [fonte: disciplinare.pdf, gara pulizie-cittametro-firenze, sezione 3.2 CHIARIMENTI]

*ripetizione 3* ($0.0034)

> Le richieste di chiarimenti relative alla procedura di gara devono essere formulate esclusivamente in lingua italiana attraverso l’apposita sezione CHIARIMENTI nell’area riservata alla gara sulla piattaforma START. Tali richieste possono essere presentate fino a 10 giorni prima della scadenza per la presentazione delle offerte. Le risposte ai chiarimenti di interesse generale vengono pubblicate sulla piattaforma nella sezione COMUNICAZIONI DELL’AMMINISTRAZIONE. Ai sensi dell’art. 159 del Codice dei contratti, le risposte alle richieste presentate in tempo utile saranno fornite non più tardi di 6 giorni prima della scadenza del termine per la presentazione delle offerte. Non sono ammessi chiarimenti telefonici.
> 
> [fonte: disciplinare.pdf, gara pulizie-cittametro-firenze, pag. 6-7]

### storico-ribasso-max-campania

*identica nelle 3 ripetizioni* ($0.0016)

> Nel 2023, il ribasso più alto tra le gare della divisione CPV 90 (pulizia e servizi ambientali) in Campania è stato del 70,85%, ed è stato registrato in una gara bandita dal Comune di Terzigno (storico gare MIT).

## Totali

Domande che passano il controllo, in media sulle 3 ripetizioni:

- Tool: 8.0/8 (per ripetizione: 8, 8, 8)
- Retrieval: 5.0/8 (per ripetizione: 5, 5, 5)
- Risposta: 7.0/8 (per ripetizione: 6, 8, 7)
- Costo: $0.0930 in tutto, $0.0310 per ripetizione della griglia (216215 token, modello + embedding)

## Rilettura manuale

Rilettura delle risposte dopo il lancio. Domande, codice e numeri sopra non sono stati cambiati.

- **Le due domande sul Codice (codice-garanzia-provvisoria, codice-termine-stipula) non recuperano l'articolo atteso.** Senza `--gara` la ricerca restituisce soprattutto i passi dei disciplinari, che parlano degli stessi temi, e non gli articoli 106 e 18 del Codice: retrieval 0/3 su entrambe. Sulla garanzia provvisoria la risposta resta giusta (2%, art. 106), ma cita anche l'art. 93 del vecchio Codice (D.Lgs. 50/2016).
- **Il "35 giorni" nel termine di stipula.** L'agente risponde con i termini scritti nei disciplinari invece che con l'art. 18: 32 giorni nel disciplinare del Piemonte, 35 in quello della Reggia di Caserta, scritto prima che il correttivo (D.Lgs. 209/2024) portasse il termine a 32. Il "35 giorni" vietato compare nella 1ª e nella 3ª ripetizione, e nella 3ª manca anche il riferimento all'art. 18; passa solo la 2ª (1/3).
- **piemonte-garanzia-provvisoria: falso positivo.** Il controllo dà 2/3, ma nessuna delle tre risposte dice che per questa gara la garanzia non è richiesta (par. 10 del disciplinare, non recuperato: retrieval 0/3). Le due risposte contate come giuste contengono la frase dell'art. 53 "la stazione appaltante non richiede le garanzie provvisorie", che soddisfa il controllo su stringhe; una delle due conclude anzi che la garanzia "è richiesta". A una rilettura la domanda è sbagliata in tutte e 3 le ripetizioni: risposte giuste 6/8 invece di 7/8.
