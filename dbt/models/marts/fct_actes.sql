with actes as(
    select 
       *
    from {{ref('stg_actes')}}
),

patients as (
    select 
        patient_id
    from {{ref('stg_patients')}}
),

final as ( 
    select 
    a.acte_id,
    -- patient not exist in the patients table : -1
    coalesce(p.patient_id, -1) as patient_id,
    -- for patient not found
    p.patient_id is null as patient_inconnu,
    a.patient_id,
    a.praticien_id,
    a.date_acte,
    a.date_acte_manquante,
    a.code_acte,
    a.libelle,
    a.tarif
    from actes a 

Left Join patients p 
    on p.patient_id = a.patient_id

)

select *
from final