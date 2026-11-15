# Codex development protocol
Fetch origin at session start, inspect status and branch, and synchronize only with fast-forward. Never force-push, reset hard, or overwrite user files. Keep financial exports, databases, credentials, tokens, logs and backups out of Git. Use synthetic tests. After verified changes, commit and push to `codex/contaflow-sviluppo`; never merge to main without explicit instruction.

Before work listed in `playbooks/INDEX.md`, read and follow its `SKILL.md` only when its state is `approvato`. If it is `bozza` or `da creare`, do not apply it and report that status.

## Super Prompt v2.6.1 — adozione autorizzata

L'utente ha autorizzato il Super Prompt v2.6.1 come protocollo operativo permanente per ContaFlow. **Leggi sempre `docs/SUPER_PROMPT_V2.6.md`** prima delle attività Codex, insieme a `STATO_SVILUPPO.md` e alla documentazione specifica del task. Il documento registra le regole verificabili e i limiti dell'adozione; **non equivale al testo canonico integrale**, attualmente non disponibile nel repository. Non inventare sezioni o autorizzazioni mancanti. In caso di conflitto conserva i vincoli di sicurezza già presenti e chiedi conferma per decisioni non autorizzate. Quando il testo autentico è disponibile, verifica e allinea il riferimento senza eliminare regole esistenti. I job CI `skipped` non equivalgono a PASS; i risultati devono indicare evidenze reali.

## Estensione autorizzata del protocollo GitHub — 2026-11-11

- Sono autorizzati in automatico il push ordinario sui rami di lavoro `codex/<nome-attività>` (un ramo per attività) e l’apertura di PR **in BOZZA**.
- Su questi rami si applicano **tutti** i controlli del protocollo Casa/Ufficio già presenti.
- Prima di ogni push verificare i workflow: se possono avviare deploy o effetti esterni, **fermarsi e chiedere autorizzazione**.
- Le PR devono avere come base `develop`. Se `develop` non esiste, **non crearlo**: fermarsi e chiedere all’utente.
- Richiedono sempre il permesso esplicito dell’utente: merge, force push, eliminazione di rami, modifiche a `main` o `develop`, deploy, DNS e operazioni su database reali.
- Elencare nel rapporto finale ogni ramo e ogni PR creati.

La presente estensione non autorizza operazioni sul progetto in questa sessione: il proprietario richiede il diff completo e una conferma prima di qualsiasi commit.
