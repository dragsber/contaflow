# ContaFlow UI-2 — sv-ttk e andamento per categoria

Versione incrementale di consultazione separata: Panoramica, Registro, Budget e
report. L'applicazione precedente resta avviabile con `python -m contaflow`;
le sue funzioni di modifica, importazione e backup non sono state migrate.
UI-2 riusa layout UI-1B, Registro e servizi di lettura esistenti. Non è una
sostituzione completa dell'app né un rilascio Windows collaudato.

## Avvio Windows

Python 3.12 con Tcl/Tk e launcher `py`: doppio clic su `prototypes\ui2\avvia.bat`.
Il BAT usa il venv separato UI-1B e installa solo sv-ttk 2.6.1. Non modifica PATH,
registro o PowerShell. Errori di rete/installazione richiedono seguire le
restrizioni del PC, senza installazioni globali. Il BAT non è stato eseguito qui.
Avvio manuale dalla radice, dopo aver creato il venv UI-1B:

```cmd
prototypes\ui\.venv-ui1\Scripts\python.exe -m pip install -r prototypes\ui2\requirements.txt
prototypes\ui\.venv-ui1\Scripts\python.exe -m prototypes.ui2.run
```

Si avvia sempre con dati sintetici. Aprire **Budget e report**, selezionare un
conto: la valuta segue il conto. Con Tutti i conti occorre scegliere EUR o CHF.
Scegliere Mesi o Settimane ISO, date ISO inclusive oppure Tutto lo storico.
Ogni checkbox attiva/disattiva una serie; Raggruppate/Impilate cambia le colonne.
Passare il puntatore su una colonna per leggere categoria, periodo e importo
esatto. Scorrere orizzontalmente gli storici lunghi e la legenda. Le serie sono
identificate anche dal testo, senza dipendere dal colore. Molte categorie e
ridimensionamento richiedono ancora collaudo visivo Windows.

I totali per categoria sono mostrati sopra il grafico. Entrate positive e uscite
negative corrispondono al **Consuntivo per sottovoci** (non al budget legacy che
mostra le spese positive). Trasferimenti, prelievi, giroconti ed esclusi non
concorrono; rimborsi/storni mantengono segno e categoria esistenti. Commissioni
mostrate separatamente, come nel consuntivo: non sottrarle di nuovo alle serie.
Movimenti privi di categoria restano nel Registro ma non in una serie categoria.
I calcoli sono Decimal; soltanto le coordinate dei pixel usano float. I servizi
contabili non sono modificati. L'adattatore legge i movimenti dal servizio
Registro e applica le stesse condizioni del consuntivo; un test confronta i totali
con `services.subcategories.report`, che non supporta un filtro conto diretto.

## Consultazione di copia scelta dall'utente

Dal pulsante Consulta copia scegliere **una copia già esistente**, poi confermare
esplicitamente. Non viene cercato alcun database personale predefinito. Nessuna
copia, migrazione, importazione o esportazione automatica. SQLite mode=ro e
query_only, schema esatto corrente (11) e integrità controllati. Dati caricati
in memoria, connessioni chiuse; per rileggere scegliere di nuovo la copia.
File non validi/versioni diverse danno messaggi generici senza dati nei log.
La conferma non dimostra tecnicamente che sia una copia: è responsabilità
esplicita dell'utente selezionarla. Nessun database reale usato nei test.

## Verifica e build

```cmd
prototypes\ui\.venv-ui1\Scripts\python.exe -m unittest discover -s prototypes\ui2 -v
prototypes\ui\.venv-ui1\Scripts\python.exe -m unittest discover -s prototypes\ui -v
prototypes\ui\.venv-ui1\Scripts\python.exe -m unittest discover -s tests -v
prototypes\ui\.venv-ui1\Scripts\python.exe -m pip check
```

Build dedicata opzionale, su Windows, nel venv e senza modificare la build principale:

```cmd
prototypes\ui\.venv-ui1\Scripts\python.exe -m pip install -r requirements-build.txt
prototypes\ui\.venv-ui1\Scripts\python.exe -m prototypes.ui2.build_windows
```

Output `prototypes\ui2\dist\ContaFlow-UI2\`. La raccolta esplicita `sv_ttk`
include gli asset del tema; compatibilità effettiva PyInstaller/Windows **NON
VERIFICATA**. PyInstaller fissato dalla configurazione esistente 6.22.3.
sv-ttk 2.6.1 installato nel venv con Python 3.12; `pip check` passa.
Nessuna nuova libreria grafici: Canvas Tk, nessun costo/servizio esterno.

## Evidenze della sessione

Codice `cad34e55056b7f71704147537c0d502a0bc1a0dc`, Linux Python 3.12.14:
- UI-2: 5 PASS, 1 SKIP (display assente). Include oracolo consuntivo, Decimal,
  EUR/CHF, settimane ISO, mesi vuoti, filtri, rimborsi/esclusioni, commissioni,
  categorie disattivate, 31 anni di intervalli, integrità byte del campione.
- UI-1B: 8 PASS, classe GUI SKIP per display assente.
- Suite principale: 97 test, 83 PASS, 12 ERROR TclError senza display, 2 SKIP.
  FULL non superato. Nessun test principale modificato o disattivato.
- GUI, BAT, Windows/DPI e PyInstaller: NON ESEGUITI. Nessuno screenshot.

Consegna parziale: serve eseguire prove GUI/Windows, verificare legenda, etichette,
barre positive/negative, ridimensionamento e copia sintetica prima di autorizzare
qualsiasi prova reale. La migrazione delle azioni contabili nella UI-2 è incompleta;
restano nell'app principale. Nessuna scelta contabile o riclassificazione introdotta.

## UI-2.1 — uso e collaudo

Avvio invariato dal BAT sopra, dal ramo `codex/ui-2-1`. Nessuna nuova dipendenza.
La schermata Andamento ora dispone di quattro aree: conto/valuta/tipo di flusso,
periodi rapidi, banner categorie, grafico e riepilogo compatto.

- Predefiniti: **Ultimi 3 mesi**, **Uscite**. Ultimi 3/12 mesi significa mese
  corrente fino a oggi più i precedenti 2/11 mesi; 4 settimane include oggi e i
  precedenti 27 giorni. Le date seguono l'orologio locale, non la data campione.
- Se non ci sono movimenti nel periodo rapido, viene mostrato lo storico del
  conto/valuta disponibili, con avviso e date effettive. Archivio vuoto: nessun
  dato. Il cambio conto conserva il periodo rapido e ne ricalcola l'intervallo.
- Con Tutti i conti la valuta va scelta esplicitamente; tornando da un conto
  singolo la selezione valuta viene azzerata. Il conto singolo impone la valuta.
- Personalizzato apre i filtri avanzati, richiudibili. Date GG/MM/AAAA, validate
  durante la digitazione: testo incompleto o ordine invertito mostra un errore
  e non visualizza risultati ingannevoli. Digitare una data attiva Personalizzato.
- Calendario: frecce per giorni/settimane, Pag↑/Pag↓ per mese, Ctrl+Pag↑/Pag↓ per
  anno, Tab per controlli, Invio per confermare, Escape per chiudere. I pulsanti
  mese/anno sono disponibili anche senza scorciatoie. Il giorno attivo è evidenziato.
- Uscite/Entrate filtra il tipo della categoria, non il segno: un rimborso positivo
  in categoria di uscita resta visibile in Uscite, coerente con il consuntivo.
  Entrambe conserva le due direzioni. Commissioni restano separate.
- Banner con checkbox, colore stabile e nome; Seleziona tutte/Deseleziona tutte.
  La legenda ha altezza limitata e scorrimento orizzontale. Il riepilogo mostra
  totale selezionato e periodo; passando su una barra compaiono i dettagli.
- Barre raggruppate larghe al massimo 24 px, impilate 48 px. Scala a cinque
  riferimenti, margine monetario e larghezza grafico dipendente dai periodi,
  anziché dal numero di categorie. Con molte categorie le barre raggruppate
  diventano sottili: preferire Impilate o ridurre la selezione. Colori e testo
  identificano le serie; la leggibilità effettiva richiede collaudo Windows.

**Budget vs Consuntivo rimane distinto:** implementato in produzione da
`contaflow/subcategories.py` (confronto per sottovoce) e `contaflow/budget.py`
(legacy). Non migrato nel prototipo: Andamento non contiene budget pianificati.

### Evidenze UI-2.1

Codice `bcd7daeea41549dbab1ba152dab6540fd2d6701d`, Python 3.12.14 Linux:
- `python -m unittest discover -s prototypes/ui2 -v`: 9 PASS, 2 SKIP per display
  assente. Comprende nuove prove di periodi dinamici, anni, fallback, date rigorose,
  bisestili, navigazione mesi e larghezza per 1/pochi/100 periodi; preservate le
  prove precedenti di aggregazione, valute, oracolo consuntivo e isolamento.
- UI-1B: 8 PASS, classe GUI SKIP; FULL principale: 97 test, 83 PASS,
  12 ERROR TclError per display assente, 2 SKIP. Nessun test indebolito.
- `pip check`: nessuna dipendenza incompatibile. Backend, schema, migrazioni,
  importatori e build principale invariati. Nessun database reale aperto.
- Calendario popup, selezione categorie, resize, navigazione e cambi conto hanno
  test GUI predisposti, NON ESEGUITI qui. Windows/DPI/BAT/PyInstaller e verifica
  visiva NON ESEGUITI; nessun screenshot. CONSEGNA PARZIALE.

Collaudare su Windows: scegliere conto CHF poi EUR, tornare a Tutti i conti,
provare sei periodi, fallback, calendario a febbraio bisestile e passaggio anno,
Invio/Escape/Tab, date invalide, categorie tutte/nessuna/singole e tre tipi flusso.
Confrontare raggruppate/impilate a 900×620, 1120×760 e DPI 125/150%, usando pochi
periodi e molti. Verificare totali nel Consuntivo sottovoci con stessa valuta e
intervallo. Prima di qualunque prova reale usare soltanto copia sintetica.
