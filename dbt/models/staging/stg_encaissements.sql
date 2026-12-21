-- Staging = "laver" la donnée brute : renommer, typer, nettoyer.
-- Une vue par table source, aucune jointure ici.

with source as (

    select * from {{ ref('encaissements') }}

)

select
    cast(encaissement_id as integer)           as encaissement_id,
    cast(acte_id as integer)                   as acte_id,
    cast(date_encaissement as date)            as date_encaissement,
    date_encaissement is null                  as date_encaissement_manquante,
    case
      when upper(trim(moyen)) in ('CB','CARTE')   then 'CB'
      when upper(trim(moyen)) in ('ESPECES','ESPÈCES') then 'ESPECES'
      else upper(trim(moyen))
    end                                        as moyen,
    abs(cast(montant as decimal(10, 2)))       as montant,
    cast(montant as decimal(10, 2)) < 0       as montant_corrige

from source
   