-- Test singulier : le montant attendu d'un tiers payant ne peut pas dépasser
-- le tarif de l'acte auquel il est lié.
-- dbt considère le test réussi si cette requête ne renvoie aucune ligne.

select
    tp.tiers_payant_id,
    tp.acte_id,
    tp.organisme,
    tp.montant_attendu,
    a.tarif
from {{ ref('stg_tiers_payant') }} as tp
inner join {{ ref('stg_actes') }} as a
    on tp.acte_id = a.acte_id
where tp.montant_attendu > a.tarif
