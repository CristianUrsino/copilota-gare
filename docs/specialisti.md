# Milestone 13: specialisti in parallelo e critico (piano)

Obiettivo (PIANO.md): una scheda "partecipare o no" migliore di quella della milestone 12 sulle
stesse 6 gare, a un costo misurato. Baseline di un lancio in `docs/controllo-schede.md`: verdetti
5/6, esiti 31/33, flag obbligatorio 25/37, 4 fonti non pertinenti su 41, $0,028 e 17,8 s per gara
(da rifare con 3 lanci, vedi "Confronto").

## Flusso

1. **Codice, una volta per gara**: scheda, profilo, passi dei documenti per ogni requisito (la
   ricerca di oggi, `chat.cerca` con `solo_gara`), storico, controlli su importo, regione e
   settore. Tutti gli specialisti ricevono gli stessi passi, con gli stessi id.
2. **Tre specialisti in parallelo** (`asyncio.gather` su `AsyncOpenAI().responses.parse`), ognuno
   con il suo schema Pydantic, temperatura 0:
   - **requisiti**: la classificazione di oggi (cosa chiede, righe del profilo, confronto, esito,
     fonte), ma **senza il flag obbligatorio**;
   - **normativo**: per ogni voce della scheda il **tipo** (requisito di partecipazione / obbligo
     di esecuzione / regola di gara / elemento premiante) con la **fonte** (id del passo che lo
     mostra) e un breve motivo; in più ordine generale o speciale (artt. 94-98 / art. 100 del
     Codice) e gli articoli del Codice citati nel passo, solo informativi. **Obbligatorio lo
     deriva il codice dal tipo**: obbligatorio se e solo se "requisito di partecipazione";
   - **economico**: riceve dal codice i numeri già calcolati (storico per procedura, importo
     contro fatturato medio e contratto più grande) e i passi dei requisiti. Non produce numeri:
     per ogni voce dice se è fatturato globale, fatturato specifico, fascia di classificazione
     (DM 274/1997: idoneità professionale, non fatturato), polizza, altro requisito economico o
     non economica, e scrive un commento sulla competitività che può citare solo i numeri
     ricevuti (il codice scarta il commento se contiene un numero che non gli è stato dato).
3. **Critico** (una chiamata): riceve le tre uscite, i passi e le righe del profilo. Per ogni
   affermazione verifica che il passo citato contenga la voce e che le righe del profilo
   sostengano l'esito; segnala incoerenze tra campi e tra specialisti (es. motivo che cita righe
   non indicate, fascia letta come fatturato, servizi di un altro settore presi come analoghi,
   tipo che non torna con il passo). Uscita strutturata: lista di
   `{indice, specialista, campo, problema, correzione}`.
4. **Al massimo un giro di revisione**: se il critico segnala problemi, si rilanciano (sempre in
   parallelo) solo gli specialisti chiamati in causa, solo sulle voci segnalate, con le note del
   critico. La revisione è l'ultima parola: niente secondo critico. Le note del critico restano
   nella scheda accanto alla voce. Restano anche i controlli in codice di oggi (esito
   posseduto/mancante senza passo o senza righe del profilo → da verificare).
5. **Verdetto in codice**: regole di oggi (obbligatorio mancante → non partecipare; obbligatorio da
   verificare o rischio alto → con riserva) più due nuove:
   - **fuori settore**: nessun CPV del profilo nella stessa divisione CPV della gara → controllo
     "settore" a rischio alto, quindi al massimo "con riserva" (niente esclusione automatica);
     passato anche agli specialisti come contesto;
   - **documentazione incompleta**: nessuna voce di tipo "requisito di partecipazione" → con
     riserva, motivo "documentazione incompleta" (es. Sport e Salute, solo capitolato).

## Modelli e costo stimato

| Ruolo | Modello | Motivo | Costo stimato per gara |
|---|---|---|---|
| requisiti | gpt-4.1 | come oggi: gpt-4.1-mini sbagliava evidenze ed esiti (milestone 12) | ~$0,025 |
| normativo | gpt-4.1 | il flag è l'errore principale della baseline (12/37): serve il modello più forte | ~$0,020 |
| economico | gpt-4.1-mini | compito stretto (classificare le voci, commentare numeri dati), output piccolo | ~$0,004 |
| critico | gpt-4.1 | deve trovare gli errori di gpt-4.1: un modello più debole li confermerebbe | ~$0,030 |
| revisione (se serve) | come lo specialista | solo le voci segnalate | ~$0,010 |

Totale stimato **$0,07-0,09 per gara** (circa 3 volte la baseline). Tempo: il più lento degli
specialisti, più critico e revisione, circa **30-40 s** per gara (oggi 18 s). I costi si misurano
per ruolo e si salvano in `decisione.json`.

## Confronto con la baseline

Stesse 6 gare, stesso controllo a mano (nel repo prima di ogni lancio, non si cambia dopo aver
visto i risultati). **3 lanci per gara per entrambe le versioni**: la baseline si rifà con 3 lanci
della scheda della milestone 12, prima di toccare il codice. Metriche, sulla media dei 3 lanci:
verdetti, esiti, flag obbligatorio (anche divisi per tipo atteso), tipo (solo versione nuova),
fonti non pertinenti, costo e tempo per gara. Lanci e conteggi con uno script
(`scripts/valuta_schede.py`) che legge gli attesi da un file dati, come `valuta.py` per la griglia;
le fonti non previste nel file si controllano a mano e si registrano.

Si tiene la versione nuova se, sulla media dei 3 lanci: verdetti 6/6, flag ≥ 33/37, esiti
≥ 31/33, fonti non pertinenti ≤ 1, costo ≤ $0,12 e tempo ≤ 45 s per gara. Altrimenti ci si ferma
e si guarda il confronto prima di cambiare qualcosa.

## Problemi noti che dovrebbe risolvere

- **Sport e Salute, obblighi di esecuzione segnati obbligatori** (note-griglia, 6 flag) → tipo
  dal normativo; il verdetto resta "con riserva" per "documentazione incompleta", non per sei
  requisiti obbligatori sbagliati.
- **Regole di gara come requisiti** (Firenze: avvalimento, subappalto, garanzia, CCNL; Sicilia:
  obblighi ambientali e contratti collettivi; 6 flag) → normativo.
- **Fasce di iscrizione lette come fatturato** (note-griglia, regressione-fatturato-senza-gara)
  → specialista economico e critico. Nella scheda non si è visto nella baseline; nella chat
  resta, perché la chat non passa dal critico (fuori da questa milestone).
- **Fuori settore** (Piemonte: verdetto sbagliato) → controllo settore (rischio alto) e critico
  sui servizi "analoghi" di un altro settore. Il verdetto atteso "non partecipare" arriva solo se
  i servizi analoghi risultano mancanti; altrimenti il controllo porta a "con riserva".
- **Fonti non pertinenti** (Villoresi 034 e 107, Caserta 046 e capitolato 034) e **incoerenze**
  motivo/evidenza (Sicilia) → critico.

Fuori da questa milestone: ricerche ripetute e query generiche della chat (note-griglia), che
riguardano l'agente della chat e non la scheda.

## Rischi

- **Tarare sulle gare di prova**: le due regole nuove nascono da Piemonte e Sport e Salute.
  Sono scritte qui in forma generale prima di misurare, ma il risultato sulle 6 gare va letto
  con questo limite.
- **Il critico può peggiorare** (falsi allarmi che spingono la revisione a cambiare esiti giusti):
  si vede negli esiti, che non devono scendere sotto 31/33.
