![CI](https://github.com/LuBoys/vincytasks/actions/workflows/ci.yml/badge.svg)

# VinciTasks

API de gestion de tâches utilisée comme fil rouge du module **CI/CD – M1** (Mastère DevOps, Sup de Vinci 2026-2027).

## Lancer en local

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest                           # tests
ruff check .                     # analyse de style
python wsgi.py                   # API sur http://localhost:8000
```

### Vérification avant un commit

Pour activer les vérifications avant chaque commit, installe d'abord les dépendances
de développement et [Gitleaks](https://github.com/gitleaks/gitleaks). Ensuite :

```bash
pre-commit install
```

Le hook lance Ruff et cherche les secrets dans les changements ajoutés au commit.
Il refuse le commit si un contrôle échoue. Gitleaks doit être disponible dans le
`PATH`. Si l'ancien hook du TP a été activé avec `core.hooksPath`, supprime ce réglage
local avant `pre-commit install` : `git config --local --unset core.hooksPath`.

## Points d'entrée

| Méthode | Route | Rôle |
|---|---|---|
| GET | /health | État et version de l'application |
| GET | /tasks | Liste des tâches |
| POST | /tasks | Crée une tâche `{"title": "..."}` |
| GET | /tasks/<id> | Détail d'une tâche |
| POST | /tasks/<id>/done | Marque une tâche comme terminée |
| GET | /tasks/search?q= | Recherche par titre |
| POST | /tasks/import | Import YAML d'une liste de titres |
# vincytasks
