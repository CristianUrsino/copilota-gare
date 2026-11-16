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
