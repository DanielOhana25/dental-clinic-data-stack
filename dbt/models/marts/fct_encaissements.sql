with encasissements as (
    select *
    from {{ref('stg_encaissements')}}
),

-- fct_actes et pas stg_actes : patient_id y est déjà corrigé (-1)
actes as(
    select *
    from {{ref('stg_actes')}}
),

final as ( 
    select 
    e.encaissement_id,
    a.patient_id,
    a.praticien_id,
    e.acte_id,
    e.date_encaissement,
    e.date_encaissement_manquante,
    e.moyen,
    e.montant,
    e.montant_corrige
    from encasissements e
    left join actes a 
        on e.acte_id = a.acte_id
)

select * from final