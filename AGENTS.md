# Codex development protocol
Fetch origin at session start, inspect status and branch, and synchronize only with fast-forward. Never force-push, reset hard, or overwrite user files. Keep financial exports, databases, credentials, tokens, logs and backups out of Git. Use synthetic tests. After verified changes, commit and push to `codex/contaflow-sviluppo`; never merge to main without explicit instruction.

Before work listed in `playbooks/INDEX.md`, read and follow its `SKILL.md` only when its state is `approvato`. If it is `bozza` or `da creare`, do not apply it and report that status.

## Super Prompt v2.6.1 — adozione autorizzata

L'utente ha autorizzato il Super Prompt v2.6.1 come protocollo operativo permanente per ContaFlow. **Leggi sempre `docs/ADOZIONE_SUPER_PROMPT_V2.6.1.md`** prima delle attività Codex, insieme a `STATO_SVILUPPO.md` e alla documentazione specifica del task. Il documento registra le regole verificabili e i limiti dell'adozione; **non equivale al testo canonico integrale**, attualmente non disponibile nel repository. Non inventare sezioni o autorizzazioni mancanti. In caso di conflitto conserva i vincoli di sicurezza già presenti e chiedi conferma per decisioni non autorizzate. Quando il testo autentico è disponibile, verifica e allinea il riferimento senza eliminare regole esistenti. I job CI `skipped` non equivalgono a PASS; i risultati devono indicare evidenze reali.
