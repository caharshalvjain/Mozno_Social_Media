---
description: Use the GitHub repository as the single source of truth for this project.
---

# GitHub-Only Workflow

- **Source of truth:** `https://github.com/caharshalvjain/Mozno_Social_Media.git` (`origin/main`).
- **Before starting work:** Sync with `origin/main` (`git pull`) so changes are based on the latest GitHub repository state rather than stale local-only folders.
- **After completing work:** Commit and push changes to `origin/main` (`git push`) so all project files, outputs, and updates live in the GitHub repository.
- **Local-only exceptions:** Keep secrets and heavy local dependencies (`.env`, `config/secrets.json`, `config/usage_stats.json`, `venv/`, `node_modules/`, `__pycache__/`) local-only via `.gitignore`; never commit or push secrets.
