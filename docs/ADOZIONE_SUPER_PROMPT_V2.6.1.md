# ContaFlow — adozione del Super Prompt v2.6.1

**Decisione dell'utente:** 15 novembre 2026 — adottare stabilmente il Super Prompt v2.6.1 come protocollo operativo di ContaFlow, incluso lo sviluppo della GUI.

**Stato di questa registrazione:** autorizzazione verificata dalla conversazione; **testo integrale canonico v2.6.1 non ancora presente/verificato in questo repository**. Questo documento è un *registro di adozione e di applicazione delle regole note*, non una copia, né un sostituto dichiarato equivalente, della v2.6.1. Quando sarà disponibile il testo esatto, conservarlo come documento versionato, verificare le differenze e allineare AGENTS.md senza sovrascrivere le regole esistenti.

## Regole operative già confermate da applicare

1. **Continuità:** leggere HEAD remoto effettivo, AGENTS.md, STATO_SVILUPPO.md, docs/DECISIONI_E_ROADMAP_GUI.md e la documentazione del task. Non ripetere attività concluse; non resettare repository o file locali.
2. **Autonomia proporzionata (livelli A/B/C della v2.6.1):** procedere autonomamente soltanto per attività ordinarie entro uno scope già autorizzato; chiedere conferma per cambiamenti strategici, rischi di perdita dati, nuovi costi, implementazioni non autorizzate e operazioni fuori scope. I dettagli e l'elenco *esatto* dei livelli richiedono il testo canonico e non vanno inventati.
3. **Modalità LEGGERA / COMPLETA:** scegliere controlli proporzionati al rischio e alla modifica. QUICK sui cambiamenti locali; FULL ai passaggi critici, release e quando richiesto. Evitare ripetizioni senza nuove modifiche rilevanti, ma mai saltare controlli necessari per sicurezza e dati.
4. **PASS / FAIL con evidenze reali:** indicare comandi effettivamente eseguiti, numero e risultato test, commit/SHA, status CI, ambiente e limiti. Distinguere test automatici, test GUI, build Windows, collaudo dell'utente, SKIP e PENDENTE. Nessun PASS su test non eseguiti; un workflow GitHub Actions *skipped* non equivale a CI verde.
5. **Casa / Ufficio:** non modificare ambiente aziendale/Windows, PATH, PowerShell, ACL, installazioni globali o impostazioni protette. Usare ambienti isolati e dati sintetici, senza esportare dati personali.
6. **GitHub:** consentiti solo i push ordinari su rami di lavoro `codex/<attività>` già autorizzati e PR in bozza, rispettando i controlli del progetto. Nessun merge, force-push, reset distruttivo, deploy o modifica di `main`/`develop` senza approvazione esplicita. **Compatibilità da risolvere:** il workflow storico di ContaFlow usa `codex/contaflow-sviluppo`; nel repository non risulta attualmente un ramo `develop`. Non crearne uno né cambiare base delle PR per deduzione. Per l'attività corrente mantenere il branch esistente e nessun merge.
7. **Conoscenza persistente:** aggiornare una sola volta a milestone documentate lo stato GitHub, evitando duplicati e documenti in contraddizione. I playbook in `playbooks/INDEX.md` non sono approvati e non vanno applicati finché non cambiano stato.
8. **Riuso open source:** valutare codice/librerie mature prima di scrivere componenti nuovi, solo con vantaggio dimostrato e licenze verificate. `openpyxl` e `RapidFuzz` restano sospesi finché non vengono autorizzati nuovi interventi.

## Prossimo sviluppo GUI: vincoli attuali

- **UI-1:** prototipo indipendente in `prototypes/ui/`; la GUI di produzione non è stata modificata.
- **Passo prioritario:** UI-1B, completare test del campione sintetico e GUI, test dei tre temi, documentare confronto di leggibilità a 900×620 e 1120×760, DPI e Windows/PyInstaller quando disponibile; rendere semplice l'avvio Windows.
- **UI-2 non autorizzata:** non migrare il toolkit, non alterare backend, migrazioni, backup, import, contabilità o database personale. Scelta del tema rimessa all'utente.
- **CI:** fino a diversa prova, lo stato GitHub Actions è `skipped` per il guard `vars.CONTAFLOW_INCLUDED_USAGE_ONLY`; non trasformarlo in PASS.

## Elementi ancora da allineare alla versione canonica

- Recuperare **il testo integrale autentico** del Super Prompt v2.6.1; verificare sezioni e definizioni esatte dei livelli A/B/C, protocollo Casa/Ufficio, report e GitHub. **Non sostituirlo con una parafrasi inventata**.
- Riconciliare l'eventuale regola PR verso `develop` con la struttura effettiva ContaFlow, che oggi usa `main` e `codex/contaflow-sviluppo`, senza creare rami automaticamente.
- Successivamente aggiornare solo i riferimenti pertinenti in AGENTS.md e negli altri documenti.

## Ripresa obbligatoria

Ogni sessione Codex deve partire da: `AGENTS.md` → questo documento → `STATO_SVILUPPO.md` → `docs/DECISIONI_E_ROADMAP_GUI.md` → task corrente; verificare HEAD GitHub e distinguere quanto è completato da quanto è ancora pendente.
