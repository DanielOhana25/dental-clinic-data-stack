# Dental Clinic Data Platform

Pipeline de bout en bout sur **Snowflake · dbt · Airflow**, à partir des données fictives d'un cabinet dentaire (3 praticiens, 2 ans, ~25 000 actes).

## Architecture

```
Python (Faker) → CSV → Snowflake RAW → dbt (staging → intermediate → marts) → Dashboard
                         └──────────── orchestré par Airflow (DAG cabinet_daily) ────────────┘
```

## Lancer le projet

```bash
py -m venv .venv                # Windows (macOS/Linux : python3 -m venv .venv)
.venv\Scripts\activate          # Windows  (macOS/Linux : source .venv/bin/activate)
pip install -r requirements.txt   # faker + dbt v2
python scripts/generate_data.py # écrit les 5 CSV dans data/raw/
```

## Données

| Table | Lignes | Défauts volontaires |
|---|---|---|
| praticiens | 3 | — |
| patients | 2 000 | — |
| actes | ~25 000 | doublons, dates vides, patients inexistants |
| encaissements | ~25 000 | montants négatifs, dates vides, moyens mal saisis |
| tiers_payant | ~45 000 | — (date vide = impayé, c'est normal) |

Les défauts sont là exprès : les tests dbt doivent les attraper.

## Structure

```
scripts/   génération des données
data/raw/  CSV générés (non versionnés)
dbt/       projet dbt (semaine 2)
airflow/   DAG Airflow (semaine 3)
```
