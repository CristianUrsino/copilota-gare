# Milestone 13: specialisti in parallelo e critico (piano)

**Esito: scartata** (nessuna versione supera le soglie, verdetti ed esiti peggiori della
baseline). Numeri e motivi in `docs/note-griglia.md`, sezione "Milestone 13".

Obiettivo (PIANO.md): una scheda "partecipare o no" migliore di quella della milestone 12 sulle
stesse 6 gare, a un costo misurato. Baseline di un lancio in `docs/controllo-schede.md`: verdetti
5/6, esiti 31/33, flag obbligatorio 25/37, 4 fonti non pertinenti su 41, $0,028 e 17,8 s per gara
(da rifare con 3 lanci, vedi "Confronto").

## Flusso

1. **Codice, una volta per gara**: scheda, profilo, passi dei documenti per ogni requisito (la
   ricerca di oggi, `chat.cerca` con `solo_gara`), storico, controlli su importo, regione e
   settore. Tutti gli specialisti ricevono gli stessi passi, con gli stessi id.
2. **Due specialisti in parallelo** (`asyncio.gather` su `AsyncOpenAI().responses.parse`), ognuno
   con il suo schema Pydantic, temperatura 0:
   - **requisiti**: la classificazione di oggi (cosa chiede, righe del profilo, confronto, esito,
     fonte), ma **senza il flag obbligatorio**;
   - **normativo**: per ogni voce della scheda il **tipo** (requisito di partecipazione / obbligo
     di esecuzione / regola di gara / elemento premiante) con la **fonte** (id del passo che lo
     mostra) e un breve motivo; in più ordine generale o speciale (artt. 94-98 / art. 100 del
     Codice) e gli articoli del Codice citati nel passo, solo informativi. **Obbligatorio lo
     deriva il codice dal tipo**: obbligatorio se e solo se "requisito di partecipazione".
   - **Specialista economico = solo codice**: storico per procedura e controlli su importo e
     settore, come alla milestone 12. Il commento generato dal modello è stato tolto dopo il primo
     confronto (scartato dal controllo sui numeri in 16 lanci su 18).
3. **Critico ristretto** (solo versione B, una chiamata): controlla esclusivamente che ogni voce
   sia supportata dal passo citato e che la fonte (dei due specialisti) sia pertinente; non
   ridiscute esiti, tipi o righe del profilo, e non ha controlli specifici sul settore dei
   servizi analoghi. Uscita strutturata: lista di `{indice, specialista, problema, correzione}`.
4. **Al massimo un giro di revisione** (solo B): si rilanciano, in parallelo, solo gli specialisti
   chiamati in causa, solo sulle voci segnalate, con le note del critico. Decide il codice: un
   esito o un tipo cambiato si tiene solo se la revisione cita un passo nuovo, tra quelli
   forniti; altrimenti resta la prima risposta. Niente secondo critico. Le note del critico
   restano nella scheda; restano anche i controlli in codice di oggi (esito posseduto/mancante
   senza passo o senza righe del profilo → da verificare).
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
| critico (solo B) | gpt-4.1 | deve trovare gli errori di gpt-4.1: un modello più debole li confermerebbe | ~$0,030 |
| revisione (se serve, solo B) | come lo specialista | solo le voci segnalate | ~$0,010 |

Stima: A circa $0,06 per gara (2 volte la baseline), B $0,08-0,10. I costi si misurano per ruolo
e si salvano in `decisione.json`.

## Confronto con la baseline

Stesse 6 gare, stesso controllo a mano (nel repo prima di ogni lancio, non si cambia dopo aver
visto i risultati). **3 lanci per gara per entrambe le versioni**: la baseline si rifà con 3 lanci
della scheda della milestone 12, prima di toccare il codice. Metriche, sulla media dei 3 lanci:
verdetti, esiti, flag obbligatorio (anche divisi per tipo atteso), tipo (solo versione nuova),
fonti non pertinenti, costo e tempo per gara. Lanci e conteggi con uno script
(`scripts/valuta_schede.py`) che legge gli attesi da un file dati, come `valuta.py` per la griglia;
le fonti non previste nel file si controllano a mano e si registrano.

Soglie, sulla media dei 3 lanci: verdetti 6/6, flag ≥ 33/37, esiti ≥ 31/33, fonti non
pertinenti ≤ 1, costo ≤ $0,12 e tempo ≤ 45 s per gara.

Dopo un primo confronto (critico largo ed economico con commento: soglie non raggiunte) si
misurano due versioni, sempre 3 lanci × 6 gare: **A** = solo normativo (niente critico); **B** =
normativo + critico ristretto. Scelta: se una versione supera tutte le soglie si tiene (a parità,
la più semplice); altrimenti si tiene quella che non peggiora la baseline su verdetti, esiti e
fonti e migliora i flag, preferendo A se equivalenti; se nessuna, la milestone si scarta.

## Problemi noti che dovrebbe risolvere

- **Sport e Salute, obblighi di esecuzione segnati obbligatori** (note-griglia, 6 flag) → tipo
  dal normativo; il verdetto resta "con riserva" per "documentazione incompleta", non per sei
  requisiti obbligatori sbagliati.
- **Regole di gara come requisiti** (Firenze: avvalimento, subappalto, garanzia, CCNL; Sicilia:
  obblighi ambientali e contratti collettivi; 6 flag) → normativo.
- **Fasce di iscrizione lette come fatturato** (note-griglia, regressione-fatturato-senza-gara):
  nella scheda non si è visto nella baseline; nella chat resta, perché la chat non passa dagli
  specialisti (fuori da questa milestone).
- **Fuori settore** (Piemonte: verdetto sbagliato) → controllo settore (rischio alto). Il
  verdetto atteso "non partecipare" arriva solo se i servizi analoghi risultano mancanti;
  altrimenti il controllo porta a "con riserva".
- **Fonti non pertinenti** (Villoresi 034 e 107, Caserta 046 e capitolato 034) → critico
  ristretto (versione B).

Fuori da questa milestone: ricerche ripetute e query generiche della chat (note-griglia), che
riguardano l'agente della chat e non la scheda.

## Rischi

- **Tarare sulle gare di prova**: le due regole nuove nascono da Piemonte e Sport e Salute.
  Sono scritte qui in forma generale prima di misurare, ma il risultato sulle 6 gare va letto
  con questo limite.
- **Il critico può peggiorare** (falsi allarmi che spingono la revisione a cambiare esiti giusti):
  successo nel primo confronto, da qui il critico ristretto alle fonti e la regola del passo nuovo.
