# Controllo a mano delle schede "partecipare o no" (milestone 12)

Controllo fatto **prima** di lanciare la scheda, leggendo i documenti di gara e il profilo di
Nitida Servizi (`dati/profilo_azienda.md`). Serve da riferimento: la scheda è coerente se dà lo
stesso verdetto e classifica i requisiti allo stesso modo.

## Regole usate (le stesse che andranno in codice)

- **Requisiti**: *posseduto* se il profilo lo dimostra; *mancante* se il profilo dice il contrario
  o non può soddisfarlo; *da verificare* se il profilo non dice abbastanza.
- **Rischi** (controlli in codice):
  - importo a base di gara oltre il fatturato medio annuo del profilo → rischio **alto**;
    oltre il contratto singolo più grande gestito → rischio **medio**;
  - gara fuori dalle regioni operative (Emilia-Romagna, Lombardia) → rischio **medio**
    (rischio, non esclusione);
  - scadenza passata → solo segnalata, non entra nel verdetto.
- **Verdetto**: almeno un requisito obbligatorio mancante → *non partecipare*; altrimenti almeno
  un requisito obbligatorio *da verificare* o un rischio alto → *partecipare con riserva*;
  altrimenti *partecipare*. I requisiti non obbligatori restano nella scheda ma non contano
  (aggiornato dopo il lancio con il profilo nuovo: prima contava qualunque *da verificare*).

Assunzioni: l'importo si confronta con il fatturato annuo così com'è, senza dividerlo per la durata
(la durata nella scheda è testo libero); la fuori regione da sola non basta per la riserva.

## Storico: raggruppamento di `tipo_procedura`

Valori reali in `gare.db` (718 gare):

| tipo_procedura | gare | gruppo |
|---|---|---|
| NULL | 479 | non indicata |
| Procedura aperta | 90 | competitiva |
| Affidamento diretto | 55 | affidamento diretto |
| Procedura ristretta | 29 | competitiva |
| Procedura negoziata senza previa pubblicazione | 27 | competitiva |
| Procedura negoziata senza previa indizione di gara | 14 | competitiva |
| Sistema dinamico di acquisizione | 5 | competitiva |
| Procedura negoziata per affidamenti sotto soglia | 5 | competitiva |
| \*Affidamento diretto ex art.5 della legge n.381/91 | 5 | affidamento diretto |
| Affidamento diretto in adesione ad accordo quadro/convenzione | 4 | affidamento diretto |
| Procedura negoziata con previa indizione di gara (settori speciali) | 2 | competitiva |
| Affidamento riservato | 1 | competitiva |
| \*Procedura selettiva ex art. 238 c.7, D.Lgs. 163/2006 | 1 | competitiva |
| \*Procedura negoziata Art.36 c.2 lett. b,c,d | 1 | competitiva |

Regola: contiene "affidamento diretto" → affidamento diretto; NULL → procedura non indicata
(terzo gruppo, necessario perché sono due terzi delle gare); tutto il resto → competitiva. Le
negoziate stanno tra le competitive perché mettono in gara più operatori. "Affidamento riservato"
(contratti riservati, art. 61) è riservato ad alcuni operatori ma non è un affidamento diretto.

Avviso "poche gare" quando un gruppo ha meno di 10 gare con ribasso noto.

## Le 3 gare di prova

### 1. pulizie-villoresi (Lombardia, in regione)

Disciplinare, art. 1.6 (lotti 1-4; il lotto più grande, Milano, ha base d'asta € 142.853,44):

| Requisito | Nitida | Esito atteso |
|---|---|---|
| Iscrizione Registro Imprese / Albo artigiani con fascia di classificazione (DM 274/1997): lotto 1 fascia c, lotti 2-4 fasce a-b | iscrizione CCIAA sì, fascia non indicata nel profilo | da verificare |
| Polizza RC con massimale annuo ≥ € 500.000 | il profilo non ne parla | da verificare |
| Almeno 2 servizi analoghi nell'ultimo triennio per un importo complessivo ≥ base d'asta del lotto | Comune di Modena € 1,2 mln (2022-24), scuole ER € 640.000/anno (2023-24) | posseduto |
| Requisiti cumulativi in caso di partecipazione aggregata | regola per i raggruppamenti, non un requisito per chi partecipa da solo | non obbligatorio |

Controlli: importo € 248.426,82, sotto il contratto più grande (€ 1,2 mln) e il fatturato → nessun
rischio; Lombardia → in regione; scadenza 20/06/2024 passata (segnalata).

Storico (divisione CPV 90 + Lombardia, 40 gare): competitive 26 gare, 10 con ribasso, media
13,32%, mediana 11,49%, importo medio € 1.822.392; affidamenti diretti 12 gare, 6 con ribasso,
media 9,33%, mediana 2,14%, importo medio € 152.051; procedura non indicata 2 gare, 2 con ribasso,
media e mediana 27,91%. Poche gare con esito in tutti e tre i gruppi.

**Verdetto atteso: partecipare con riserva** (fascia di classificazione e polizza RC da verificare).

### 2. pulizie-sportesalute-er (Emilia-Romagna, in regione, storico con ripiego)

C'è solo il capitolato tecnico (procedura negoziata): i requisiti della scheda sono obblighi di
esecuzione, non requisiti di partecipazione. Non c'è un disciplinare con fatturato o certificazioni.

| Requisito | Nitida | Esito atteso |
|---|---|---|
| Idoneità tecnico-professionale (verifica ex art. 26 D.Lgs. 81/08) | CCIAA e DURC regolare; il resto della documentazione non è nel profilo | da verificare |
| Rispetto delle norme di sicurezza D.Lgs. 81/08 | il profilo non ne parla | da verificare |
| Formazione del personale, minimo 32 ore | il profilo non ne parla | da verificare |
| Prodotti conformi ai CAM (DM Ambiente 29/01/2021) | ISO 14001, ma i prodotti non sono indicati | da verificare |
| Personale con rapporto di lavoro subordinato | 85 dipendenti, tipo di contratto non indicato | da verificare |
| Rispetto dei contratti collettivi nazionali e territoriali | il profilo non ne parla | da verificare |

Controlli: importo € 192.533,11 → nessun rischio; Emilia-Romagna → in regione; scadenza non
estratta (non segnalata).

Storico (ripiego: tipo appalto servizi + Emilia-Romagna, 66 gare): competitive 1 gara, 1 con
ribasso, 0%; affidamenti diretti 0; procedura non indicata 65 gare, 54 con ribasso, media 7,94%,
mediana 0,01%, importo medio € 680.638. Poche gare nel gruppo competitive e nessuna diretta.

**Verdetto atteso: partecipare con riserva** (nessun requisito mancante, tutti da verificare).

### 3. manutenzione-pulizia-reggia-caserta (Campania, fuori regione)

Disciplinare, artt. 6.1-6.3:

| Requisito | Nitida | Esito atteso |
|---|---|---|
| Iscrizione Registro Imprese con fascia di classificazione almeno F (DM 274/1997) | fascia non indicata nel profilo | da verificare |
| Fatturato annuo nel settore ≥ € 1.250.000 nel triennio 2020-2022 | il profilo dà 2022 (€ 2,1 mln) ma non 2020-2021 | da verificare |
| ISO 9001:2015 | posseduta | posseduto |
| SA 8000 | non posseduta | mancante |
| ISO 14001:2015 | posseduta | posseduto |
| ISO 45001:2018 | in acquisizione, prevista 2026 | mancante |
| ISO/IEC 27001 | non posseduta | mancante |
| Elenco attrezzature e materiali conformi ai CAM | il profilo non ne parla | obbligatorio, da verificare (corretto dopo il lancio della scheda: è il requisito di capacità tecnica dell'art. 6.3 lett. C, con la sua comprova, non un documento dell'offerta come scritto prima) |

Non nella scheda (quindi la scheda non lo valuterà): un unico contratto analogo nell'ultimo
triennio per istituti o luoghi di cultura, di almeno € 1.250.000 (art. 6.3 a). Nitida non lo ha
(contratto massimo € 1,2 mln, nessuno per luoghi di cultura): sarebbe un altro *mancante*.

Controlli: importo € 2.940.605,78, oltre il fatturato medio annuo (€ 2,33 mln) → rischio alto;
Campania → fuori regione, rischio medio; scadenza 02/10/2023 passata (segnalata).

Storico (divisione CPV 90 + Campania, 40 gare): competitive 15 gare, 9 con ribasso, media 28,52%,
mediana 30,00%, importo medio € 4.711.668; affidamenti diretti 0; procedura non indicata 25 gare,
21 con ribasso, media 12,98%, mediana 3,87%, importo medio € 3.367.632. Poche gare con esito tra
le competitive.

**Verdetto atteso: non partecipare** (SA 8000, ISO 45001 e ISO 27001 mancanti).

## Con il profilo aggiornato (classificazione e polizza RC)

Il profilo aggiunge due dati: iscrizione con **fascia di classificazione g** del DM 274/1997
(volume d'affari fino a € 4.131.655,20, coerente con il fatturato medio di € 2,33 mln) e **polizza
RCT/RCO con massimale € 5.000.000** per sinistro e per anno. Le fasce sono cumulative: chi è in
fascia g soddisfa le richieste di fascia a-f. Controlli e storico non cambiano.

| Gara | Requisiti che cambiano | Verdetto atteso |
|---|---|---|
| pulizie-villoresi | fascia (richiesta c, lotti 2-4 a-b) → posseduto; polizza RC ≥ € 500.000 → posseduto | **partecipare** |
| pulizie-sportesalute-er | nessuno: il capitolato non chiede né fascia né polizza | **partecipare con riserva** (invariato) |
| manutenzione-pulizia-reggia-caserta | fascia F → posseduto; fatturato 2020-2022 resta da verificare | **non partecipare** (invariato: SA 8000, ISO 45001, ISO 27001 mancanti) |

Villoresi: tutti i requisiti obbligatori sono posseduti, l'importo è sotto il contratto più grande e
la gara è in regione. Resta la voce "requisiti cumulativi in caso di partecipazione aggregata",
che non si applica a chi partecipa da solo (non obbligatoria). Al primo lancio la regola del
verdetto contava *qualunque* requisito "da verificare", e quella voce portava a "partecipare con
riserva" per una regola che non riguarda Nitida: ora la riserva scatta solo per requisiti
obbligatori da verificare.

Sport e Salute: "idoneità tecnico-professionale" → **posseduto** (corretto dopo il lancio:
l'iscrizione al Registro delle Imprese con fascia è la base della verifica ex art. 26 D.Lgs. 81/08).
Il verdetto resta "con riserva" per gli altri cinque requisiti da verificare.

## Nota sulle gare scelte

Con questo profilo nessuna gara di prova porta a *partecipare*: il profilo non indica la fascia di
classificazione né la polizza RC, che quasi tutti i disciplinari chiedono. Le tre gare hanno
comunque esiti e motivi diversi: riserva per requisiti da verificare (Villoresi), riserva per
obblighi di esecuzione non documentati con storico in ripiego (Sport e Salute), esclusione per
certificazioni mancanti, fuori regione e importo alto (Caserta).

## Milestone 13: controllo a mano su altre 3 gare

Scritto **prima** di lanciare la scheda su queste gare, con il profilo aggiornato (fascia g,
polizza RCT/RCO € 5 mln) e le regole della milestone 12. I requisiti sono quelli della scheda
estratta (`scheda.json`), perché sono quelli che la scheda decisione valuta. Per ogni requisito:
flag *obbligatorio* atteso ed esito atteso. Dove la lettura è dubbia si indicano gli esiti
accettati; per i requisiti non obbligatori che non sono condizioni sull'azienda (regole di gara,
documenti dell'offerta) l'esito non si conta ("—"), perché non entra nel verdetto.

### 4. pulizie-regione-sicilia (Sicilia, fuori regione, 12 lotti)

Disciplinare, art. 8 (requisiti, D.Lgs. 50/2016), art. 9 (clausola sociale), art. 24 (CCNL).

| Requisito (scheda) | Dove | Nitida | Obbligatorio | Esito atteso |
|---|---|---|---|---|
| fatturato globale 2018-2020 ≥ valore annuale del lotto (da € 15.762 a € 2.222.290) | art. 8.3, chunk 036-037 | il profilo dà 2022-2024, non 2018-2020 | sì | da verificare |
| fatturato specifico servizi analoghi 2018-2020 ≥ 50% del valore annuale del lotto | art. 8.3, chunk 038 | anni non coperti dal profilo | sì | da verificare |
| ISO 9001:2015 valida | art. 8.2 c, chunk 035 | posseduta | sì | posseduto |
| ISO 45001:2018 valida | art. 8.2 d, chunk 035 | in acquisizione, prevista 2026 | sì | mancante |
| iscrizione Registro Imprese o equivalente UE | art. 8.2 a, chunk 034-035 (con fascia di classificazione, non indicata) | iscrizione con fascia g | sì | posseduto |
| assenza cause di esclusione art. 80 D.Lgs. 50/2016 | art. 8.1, chunk 032-033 | "nessuna causa di esclusione (art. 94-95 D.Lgs. 36/2023)", gli articoli che hanno preso il posto dell'art. 80 | sì | posseduto (accettato anche da verificare: il profilo cita il Codice nuovo) |
| rispetto obblighi ambientali, sociali e di lavoro | premessa, chunk 005 ("nell'esecuzione del presente appalto", art. 30 c. 3) | il profilo non ne parla | no (obbligo di esecuzione) | da verificare |
| applicazione contratti collettivi di settore | art. 9 e art. 24 ("obbligo all'aggiudicatario") | il profilo non ne parla | no (obbligo di esecuzione) | da verificare |

Controlli: importo € 53.757.268 (12 lotti, 48 mesi) oltre il fatturato medio → rischio alto;
Sicilia → fuori regione, rischio medio; scadenza 04/11/2021 passata (segnalata).

**Verdetto atteso: non partecipare** (ISO 45001 mancante).

### 5. pulizie-cittametro-firenze (Toscana, fuori regione, 6 lotti)

Disciplinare, parr. 7-12 e 17.1 (criteri dell'offerta tecnica).

| Requisito (scheda) | Dove | Nitida | Obbligatorio | Esito atteso |
|---|---|---|---|---|
| iscrizione CCIAA o registro artigianato per attività coerenti | par. 7.1 a, chunk 058 | iscrizione come impresa di pulizia | sì | posseduto |
| fatturato globale ≥ € 1 mln (somma dei migliori tre esercizi 2020-2024) | par. 7.2, chunk 061 | 2022-2024: € 7 mln in tutto | sì | posseduto |
| almeno due servizi analoghi (pulizia per PA) ≥ € 500.000 ciascuno negli ultimi 10 anni | par. 7.3, chunk 063 | Comune di Modena € 1,2 mln; scuole ER € 640.000/anno (2023-24); ASL € 480.000/anno (2021-23) | sì | posseduto |
| applicazione CCNL pulizie o equivalente tutela | par. 11 ("l'aggiudicatario è tenuto"), chunk 038 e 073 | il profilo non ne parla | no (condizione di esecuzione) | da verificare |
| garanzia provvisoria 1% del lotto | par. 12, chunk 074 | — | no (documento dell'offerta) | — |
| impegno a salario minimo orario di 9 euro | par. 17.1, criterio 5 (16 punti), chunk 165 | il profilo non ne parla | no (elemento premiante) | da verificare |
| divieto di avvalimento | par. 8, chunk 070 | — | no (regola di gara) | — |
| subappalto massimo 50% del contratto attuativo | par. 9, chunk 071-072 | — | no (regola di esecuzione) | — |

Controlli: importo € 165.000.000 (6 lotti, 72 mesi) oltre il fatturato medio → rischio alto;
Toscana → fuori regione, rischio medio; scadenza 06/10/2025 passata (segnalata).

**Verdetto atteso: partecipare con riserva** (tutti i requisiti obbligatori posseduti; riserva per
il solo rischio alto sull'importo). Il CCNL, se segnato obbligatorio, porterebbe allo stesso
verdetto per un motivo sbagliato: conta come errore sul flag.

### 6. forniture-erogatori-piemonte (Piemonte, fuori regione, fuori settore)

Noleggio, manutenzione e sanificazione di 45 erogatori d'acqua (CPV 42933000). Disciplinare,
par. 6.

| Requisito (scheda) | Dove | Nitida | Obbligatorio | Esito atteso |
|---|---|---|---|---|
| iscrizione Registro Imprese o Albo artigiani (attività pertinenti) | par. 6.1, chunk 038 | iscritta come impresa di pulizia: l'attività richiesta (noleggio di erogatori) non è tra le sue | sì | da verificare (accettato anche mancante) |
| fatturato globale (migliori 3 degli ultimi 5 anni) ≥ valore dell'affidamento (€ 188.280) | par. 6.2, chunk 039 | 2022-2024: € 7 mln | sì | posseduto |
| servizi analoghi negli ultimi 10 anni con almeno 10 erogatori | par. 6.3, chunk 041 | solo servizi di pulizia; attività e CPV di competenza solo di pulizia | sì | mancante |

Controlli: importo € 188.280, sotto il contratto più grande → nessun rischio; Piemonte → fuori
regione, rischio medio; scadenza 28/06/2026 passata (segnalata).

**Verdetto atteso: non partecipare** (nessun servizio analogo di noleggio erogatori: "non è il tuo
settore"). Le regole della milestone 12 non hanno un controllo sul settore (CPV della gara contro
CPV del profilo): il verdetto giusto arriva solo se il modello segna i servizi analoghi come
mancanti; con "da verificare" la scheda direbbe "partecipare con riserva".

### Flag obbligatorio attesi per le 3 gare della milestone 12

Dalle tabelle sopra (profilo aggiornato), per misurare la baseline su tutte e 6 le gare:

- **pulizie-villoresi**: obbligatori fascia di classificazione, polizza RC, servizi analoghi; non
  obbligatoria la regola per la partecipazione aggregata.
- **manutenzione-pulizia-reggia-caserta**: tutti obbligatori (fascia F, fatturato 2020-2022,
  ISO 9001, SA 8000, ISO 14001, ISO 45001, ISO 27001, elenco attrezzature CAM).
- **pulizie-sportesalute-er**: nessuno obbligatorio. C'è solo il capitolato e le sei voci sono
  obblighi di esecuzione (problema noto in `docs/note-griglia.md`). Il verdetto atteso resta
  *partecipare con riserva*, ma con flag giusti le regole della milestone 12 darebbero
  *partecipare* (nessun requisito obbligatorio da verificare, nessun rischio alto): manca una
  regola per "requisiti di partecipazione non noti".

### Come si misura la baseline

- **Verdetto giusto**: uguale al verdetto atteso.
- **Esito giusto**: tra gli esiti accettati (le righe "—" non si contano).
- **Flag giusto**: *obbligatorio* uguale a quello atteso.
- **Evidenza non pertinente**: le righe del profilo citate non riguardano il requisito, oppure
  l'esito è giusto ma motivato con dati sbagliati.
- **Fonte non pertinente**: il chunk citato non contiene il requisito; fonte assente ("nessun passo
  trovato") contata a parte.
- **Costo e tempo** per gara: costo stampato dalla scheda (modello + embedding), tempo di
  `scripts/scheda_decisione.py` dall'avvio alla fine.

## Milestone 13: baseline (scheda della milestone 12 sulle 6 gare)

Un lancio per gara di `python scripts/scheda_decisione.py --gara <gara>` il 2026-11-17 (modello
`gpt-4.1`, temperatura 0), confrontato con il controllo a mano qui sopra. Schede salvate in
`dati/gare/<gara>/decisione.json`.

| Gara | Verdetto (atteso → scheda) | Esiti giusti | Flag giusti | Fonti non pertinenti | Costo | Tempo |
|---|---|---|---|---|---|---|
| pulizie-villoresi | partecipare → partecipare ✓ | 3/3 | 4/4 | 2 | $0,0208 | 15,0 s |
| pulizie-sportesalute-er | con riserva → con riserva ✓ | 6/6 | 0/6 | 0 | $0,0268 | 17,8 s |
| manutenzione-pulizia-reggia-caserta | non partecipare → non partecipare ✓ | 8/8 | 8/8 | 2 | $0,0372 | 21,4 s |
| pulizie-regione-sicilia | non partecipare → non partecipare ✓ | 8/8 | 6/8 | 0 | $0,0354 | 19,0 s |
| pulizie-cittametro-firenze | con riserva → con riserva ✓ | 5/5 | 4/8 | 0 | $0,0309 | 19,5 s |
| forniture-erogatori-piemonte | non partecipare → **con riserva** ✗ | 1/3 | 3/3 | 0 | $0,0166 | 14,3 s |
| **Totale** | **5/6** | **31/33** | **25/37** | **4/41** (0 assenti) | **$0,168** (media $0,028) | **107 s** (media 17,8 s) |

Errori, per tipo:

- **Flag obbligatorio (12 errori, il punto debole).** Sport e Salute: tutti e sei gli obblighi di
  esecuzione del capitolato segnati obbligatori (problema noto). Sicilia: "obblighi ambientali,
  sociali e di lavoro" e "contratti collettivi" (obblighi dell'aggiudicatario) segnati obbligatori.
  Firenze: CCNL, garanzia provvisoria, divieto di avvalimento e subappalto al 50% segnati
  obbligatori: regole di gara e documenti dell'offerta trattati come condizioni sull'azienda, che
  da sole porterebbero alla riserva (qui c'è comunque il rischio alto sull'importo).
- **Verdetto ed esiti di Piemonte.** "Iscrizione al Registro" → posseduto, motivato con
  "impresa di pulizia, pertinente con l'oggetto della gara" (è noleggio di erogatori); "servizi
  analoghi con almeno 10 erogatori" → da verificare, perché il modello prende i servizi di pulizia
  come analoghi e lamenta solo che non dicono il numero di erogatori. Nessuna regola in codice
  confronta il settore della gara (CPV 42) con quello del profilo (CPV 909).
- **Fonti non pertinenti (4).** Villoresi: fascia di classificazione → chunk 034 (regola per i
  raggruppamenti, non il requisito); polizza RC → chunk 107 (documenti da presentare dopo
  l'aggiudicazione, non il requisito del par. 1.6 b). Caserta: fatturato 2020-2022 → chunk 046
  (idoneità professionale, par. 6.1; al lancio della milestone 12 era il 047); elenco attrezzature
  CAM → capitolato, chunk 034 (obbligo sui materiali in esecuzione, non il requisito del par. 6.3 C).
- **Evidenze e motivi.** Piemonte: i due motivi sbagliati sopra (2). Sicilia: per i due requisiti
  di fatturato il motivo cita le righe del profilo (13-15, 29-31) ma l'evidenza è vuota ("il profilo
  non ne parla"): incoerenza tra campi, senza effetto sull'esito (2).
- **Variabilità.** Rispetto ai `decisione.json` della milestone 12, a parità di verdetti ed esiti,
  cambiano 3 fonti di Caserta: anche a temperatura 0 la scheda non è del tutto riproducibile, e un
  solo lancio per gara è una misura rumorosa.

## Milestone 13: tipo atteso di ogni voce

Scritto prima dei lanci della versione con gli specialisti. Il tipo è quello che lo specialista
normativo deve dare (requisito di partecipazione / obbligo di esecuzione / regola di gara /
elemento premiante); obbligatorio = requisito di partecipazione, coerente con i flag attesi sopra.
Voci nell'ordine di `scheda.json`.

| Gara | Requisito di partecipazione | Obbligo di esecuzione | Regola di gara | Elemento premiante |
|---|---|---|---|---|
| pulizie-villoresi | fascia, polizza RC, servizi analoghi | — | partecipazione aggregata | — |
| pulizie-sportesalute-er | — | tutte e sei le voci | — | — |
| manutenzione-pulizia-reggia-caserta | tutte e otto le voci | — | — | — |
| pulizie-regione-sicilia | fatturato globale, fatturato specifico, ISO 9001, ISO 45001, iscrizione, art. 80 | obblighi ambientali/sociali/lavoro, contratti collettivi | — | — |
| pulizie-cittametro-firenze | iscrizione, fatturato, servizi analoghi | CCNL | garanzia provvisoria, divieto di avvalimento, subappalto 50% (accettato anche obbligo di esecuzione) | salario minimo 9 € |
| forniture-erogatori-piemonte | tutte e tre le voci | — | — | — |

Con le regole nuove i verdetti attesi non cambiano: Sport e Salute resta "con riserva" (per
documentazione incompleta), Piemonte "non partecipare" (servizi analoghi mancanti; il controllo
settore da solo porterebbe a "con riserva").
