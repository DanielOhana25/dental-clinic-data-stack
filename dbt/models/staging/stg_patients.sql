-- Staging = "laver" la donnée brute : renommer, typer, nettoyer.
-- Une vue par table source, aucune jointure ici.

with source as (

    select * from {{ ref('patients') }}

)

select
    cast(patient_id as integer)           as patient_id,
    cast(date_naissance as date)          as date_naissance,
    ville,
    cast(a_mutuelle as boolean)            as a_mutuelle
from source




