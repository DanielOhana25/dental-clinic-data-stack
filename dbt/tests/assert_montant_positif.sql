-- Test singulier : un encaissement ne peut pas avoir un montant négatif.
-- dbt considère le test réussi si cette requête ne renvoie aucune ligne.

select
    encaissement_id,
    montant
from {{ ref('stg_encaissements') }}
where montant < 0
