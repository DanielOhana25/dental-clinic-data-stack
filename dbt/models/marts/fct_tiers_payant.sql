with tiers_payant as (
    select *
    from {{ref('stg_tiers_payant')}}
),

-- fct_actes et pas stg_actes : patient_id y est déjà corrigé (-1)
actes as(
    select *
    from {{ref('fct_actes')}}
),

final as ( 
    select 
    tp.tiers_payant_id,
    tp.acte_id,
    tp.organisme,
    a.patient_id,
    a.praticien_id,
    tp.montant_attendu,
    tp.date_paiement,
    tp.est_paye
    from tiers_payant tp
    left join actes a 
        on tp.acte_id = a.acte_id
)
select * from final
