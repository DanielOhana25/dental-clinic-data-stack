-- Staging = "laver" la donnée brute : renommer, typer, nettoyer.
-- Une vue par table source, aucune jointure ici.

with source as (

    select * from {{ ref('praticiens') }}

)

select
    cast(praticien_id as integer)           as praticien_id,
    nom                                     as praticien_nom,
    specialite,
    cast(taux_retrocession as decimal(4, 2)) as taux_retrocession
from source
