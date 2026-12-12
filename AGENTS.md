# Codex development protocol
Fetch origin at session start, inspect status and branch, and synchronize only with fast-forward. Never force-push, reset hard, or overwrite user files. Keep financial exports, databases, credentials, tokens, logs and backups out of Git. Use synthetic tests. After verified changes, commit and push to `codex/contaflow-sviluppo`; never merge to main without explicit instruction.

## Font (regola obbligatoria)
- Tutti i font devono essere scaricati e ospitati nel repository: pacchetti `@fontsource` / `@fontsource-variable` oppure file WOFF2 in una cartella del progetto (es. `public/fonts`) dichiarati con `@font-face` locale.
- Vietato caricare font o icon font da servizi di terzi: `fonts.googleapis.com`, `fonts.gstatic.com`, `next/font/google`, Adobe Fonts / Typekit, Bunny Fonts, Font Awesome Kit, CDN esterne.
- Verifica prima di ogni PR: il workflow `.github/workflows/font-self-hosted.yml` deve risultare PASS.
