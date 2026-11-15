# ContaFlow UI-1 — prototipo indipendente

**Questo non è ContaFlow in produzione.** Il prototipo usa solo un archivio sintetico creato in una `TemporaryDirectory`, poi letto con SQLite `mode=ro` e `PRAGMA query_only=ON`. Non apre `%LOCALAPPDATA%\ContaFlow`, non modifica l'applicazione o il suo database.

## Avvio su Windows 11 / Python 3.12

Dalla radice del repository (con Python 3.12 installato):

```cmd
py -3.12 -m prototypes.ui.run --tema nativo
```

Per confrontare i temi esterni, crea un **venv separato** solo per il prototipo:

```cmd
py -3.12 -m venv prototypes\ui\.venv-ui1
prototypes\ui\.venv-ui1\Scripts\python.exe -m pip install -r prototypes\ui\requirements-prototype.txt
prototypes\ui\.venv-ui1\Scripts\python.exe -m prototypes.ui.run --tema ttkbootstrap
prototypes\ui\.venv-ui1\Scripts\python.exe -m prototypes.ui.run --tema sv-ttk
```

La modalità nativa non richiede pacchetti esterni. Non installare le librerie nella Python di produzione: sono esclusivamente opzioni del prototipo.

## Confronto guidato

1. Apri Panoramica e individua saldo EUR e CHF: non vanno mai sommati; saldo calcolato, variazione netta e saldo riconciliato sono etichette distinte.
2. Entra in Movimenti e individua un movimento "In attesa" o "Proposto"; verifica dettagli, ricerca, filtri collassabili, "N di M" e "Azzera filtri".
3. Verifica leggibilità e interazioni a 900×620, 1120×760, massimizzata e, se possibile, scaling Windows 125% e 150%.
4. Prova ognuno dei tre temi sullo stesso layout. Le restanti tre aree sono segnaposto dichiarati; le azioni di importazione e modifica multipla non operano.

## Test

```cmd
py -3.12 -m unittest prototypes.ui.test_presentation -v
py -3.12 -m unittest discover -s tests -v
```

I sei test puri sono eseguibili senza display. Le prove del campione su SQLite e della GUI su Windows richiedono un ambiente con il repository completo. **La modalità di esecuzione non modifica alcun dato personale.**

## Licenze e versioni verificate su PyPI (2026-11-06)

| Pacchetto | Versione fissata per il prototipo | Licenza e Python | Fonte |
|---|---|---|---|
| ttkbootstrap | 2.2.7 | MIT AND (Apache-2.0 OR BSD-2-Clause), Python ≥3.10 | https://pypi.org/project/ttkbootstrap/2.2.7/ |
| sv-ttk | 2.6.1 | MIT, Python ≥3.9 (classifier 3.12) | https://pypi.org/project/sv-ttk/2.6.1/ |
| Pillow | 12.1.0 | MIT-CMU; classificatore Python 3.12 | https://pypi.org/project/pillow/12.1.0/ |

`ttkbootstrap` dichiara Pillow come dipendenza. Non è stato effettuato il collaudo delle dipendenze transitive o la verifica delle dimensioni e delle licenze del bundle Windows. **Nessuna di queste dipendenze è stata aggiunta all'EXE ContaFlow.**

## Perimetro

I moduli in `prototypes/ui/` non sono importati dal pacchetto principale e non sono inclusi nel comando di build Windows dell'app. Il prototipo richiama i servizi esistenti solo per creare e leggere il campione temporaneo. Non include funzionalità di scrittura, import reali, migrazioni dell'utente o riclassificazioni. La decisione su UI-2 resta all'utente.

## UI-1B — avvio semplificato e riferimento temporale

Apri con doppio clic `prototypes\ui\avvia.bat` su Windows con Python 3.12
(Tcl/Tk e launcher `py`). Il menu crea `.venv-ui1` se manca. Scegli 1 per il
nativo; scegli 4 per installare le versioni fissate nel solo venv, poi 2 o 3.
Chiudendo la finestra torni al menu. Se l'installazione è vietata, resta il tema
nativo; consulta i comandi manuali sopra, senza modificare restrizioni o PATH.
Il file BAT è stato ispezionato, ma non eseguito su Windows in questa sessione.

La data di riferimento dei filtri è l'ultima data dei movimenti sintetici
(05/11/2026), visibile in Panoramica. Non segue l'orologio del PC.
Per provare un altro periodo in modo riproducibile:

```cmd
prototypes\ui\.venv-ui1\Scripts\python.exe -m prototypes.ui.run --tema nativo --data-riferimento 2026-12-01
```

L'avvio mostra tutti i movimenti. Il periodo è selezionabile anche nei filtri
del Registro. Le schede distinguono variazione netta, saldo calcolato e importo
riconciliato alla data; il valore riconciliato proviene dal saldo dichiarato
salvato e non dal saldo corrente.

### Test riproducibili UI-1B

Dal terminale nella radice (su Windows):

```cmd
prototypes\ui\.venv-ui1\Scripts\python.exe -m unittest discover -s prototypes\ui -v
set UI1_TEST_THEME=ttkbootstrap
prototypes\ui\.venv-ui1\Scripts\python.exe -m unittest prototypes.ui.test_ui_smoke -v
set UI1_TEST_THEME=sv-ttk
prototypes\ui\.venv-ui1\Scripts\python.exe -m unittest prototypes.ui.test_ui_smoke -v
set UI1_TEST_THEME=
prototypes\ui\.venv-ui1\Scripts\python.exe -m unittest discover -s tests -v
prototypes\ui\.venv-ui1\Scripts\python.exe -m pip check
```

Il test GUI controlla ricerca, reset, stato, selezione/dettaglio, filtri
collassabili, navigazione e due geometrie; i messaggi segnaposto sono mockati
per non bloccare il test. La leggibilità visiva richiede comunque il confronto
manuale: stessa ricerca, conto e periodo per tutti i temi, 900×620 e 1120×760,
DPI 125/150%. Il Registro ha scrollbar orizzontale: verificare l'accesso a tutte
le sei colonne e al pannello dettagli. Salvare screenshot solo sintetici.

### Confronto e proposta UI-2 (provvisoria)

| Criterio | Nativo | ttkbootstrap | sv-ttk |
|---|---|---|---|
| Aspetto moderno | Clam con stili comuni; giudizio visivo pendente | Flatly con stili comuni; giudizio pendente | Light con stili comuni; giudizio pendente |
| Leggibilità e densità | Stesse sei colonne, dettagli laterali; prova visiva pendente | Identico layout; prova pendente | Identico layout; prova pendente |
| Navigazione | Panoramica → Registro; tre segnaposto | Stessi percorsi | Stessi percorsi |
| Ridimensionamento | Test preparato, non eseguito senza display | Come nativo | Come nativo |
| Compatibilità Tkinter | Import disponibile; GUI non verificata qui | Pacchetto installato; GUI non verificata | Pacchetto installato; GUI non verificata |
| PyInstaller Windows | NON VERIFICATO | NON VERIFICATO | NON VERIFICATO |
| Dipendenze | Nessuna esterna | ttkbootstrap 2.2.7 + Pillow 12.1.0 | sv-ttk 2.6.1 |
| Manutenzione / UI-2 | Nessuna dipendenza extra, più stili propri | Nuova dipendenza e verifica bundle | Tema aggiuntivo, verifica bundle |

Proposta: dopo confronto Windows e scelta dell'utente, portare gradualmente
Panoramica e Registro nella GUI principale conservando servizi e semantica.
Mantenere un layout unico riduce le differenze funzionali tra temi; costo e
rischio UI-2 dipendono soprattutto dal raccordo con azioni e test esistenti.
Nessun tema definitivo scelto; UI-2 non avviata.
