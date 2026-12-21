-- Staging = "laver" la donnée brute : renommer, typer, nettoyer.
-- Une vue par table source, aucune jointure ici.

with source as (

    select * from {{ ref('actes') }}

)

select Distinct
    cast(acte_id as integer)           as acte_id,
    cast(patient_id as integer)        as patient_id,
    cast(praticien_id as integer)      as praticien_id,
    cast(date_acte as date)            as date_acte,
    date_acte is null                  as date_acte_manquante,

    code_acte,
    libelle,
    cast(tarif as decimal(10, 2))      as tarif
from source
