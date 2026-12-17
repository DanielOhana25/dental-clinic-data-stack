# Contexte du projet

Projet portfolio de Daniel (BI Developer Qlik qui se forme au métier d'Analytics / Data Engineer).
Pipeline de bout en bout sur des données fictives de cabinet dentaire :
Python (Faker) -> CSV -> base (DuckDB en local, Snowflake ensuite) -> dbt v2 -> dashboard, orchestré par Airflow (Docker).

## Règle n°1 : c'est un projet d'apprentissage

- Daniel écrit lui-même les modèles SQL, le YAML et les DAG.
- Ton rôle : expliquer, relire, poser des questions, débloquer les erreurs.
- N'écris ou ne modifie pas ses modèles dbt sans qu'il le demande explicitement.
- Explique en français, de façon concise, avec des analogies Qlik quand c'est utile.

## Conventions dbt

- dbt v2 (Fusion) : `data_tests:` (pas `tests:`), arguments des tests sous `arguments:`.
- staging : une vue par table source, renommer / typer / nettoyer, **aucune jointure**.
- marts : tables finales (jointures, faits et dimensions), matérialisées en `table`.
- On teste d'abord, on corrige ensuite. Toute correction de donnée laisse une trace (colonne booléenne).

## Défauts volontaires dans les données (matière aux tests)

- actes : doublons, dates vides, ~50 actes avec un patient_id inexistant
- encaissements : montants négatifs (signe inversé), moyens de paiement mal saisis, dates vides
- tiers_payant : date_paiement vide = impayé (normal, pas un défaut)

## Où on en est

- Fait : semaine 1 (repo, données, Docker + Airflow, dbt v2) et les 5 modèles staging testés.
- En cours : patients orphelins dans stg_actes. Décision prise : les rattacher à un
  "patient inconnu" (id -1) dans la couche marts (dim_patients + fct_actes),
  le test relationships du staging passe en severity: warn.

## Commandes utiles (Windows, PowerShell)

    .venv\Scripts\activate
    python scripts/generate_data.py --out dbt/seeds
    cd dbt ; dbt build
