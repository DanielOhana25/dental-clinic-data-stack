-- Test singulier : le montant attendu d'un tiers payant ne peut pas dépasser
-- le tarif de l'acte auquel il est lié.
-- dbt considère le test réussi si cette requête ne renvoie aucune ligne.

select
    tp.acte_id,
    sum(tp.montant_attendu) as total_attendu,
    max(a.tarif)            as tarif
from {{ ref('stg_tiers_payant') }} as tp
inner join {{ ref('stg_actes') }} as a
    on tp.acte_id = a.acte_id
group by tp.acte_id
having sum(tp.montant_attendu) > max(a.tarif)
