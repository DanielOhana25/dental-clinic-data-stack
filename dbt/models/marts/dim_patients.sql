with patients as (
    select
       patient_id,
       date_naissance,
       ville,
       a_mutuelle
    from
       {{ ref('stg_patients') }}
),

patient_inconnu as (
    select
       cast('-1' as integer) as patient_id,
       cast(null as date) as date_naissance,
       'Inconnue' as ville,
       cast(null as boolean) as a_mutuelle
)

select
   patient_id,
   date_naissance,
   ville,
   a_mutuelle
from patients

union all

select
   patient_id,
   date_naissance,
   ville,
   a_mutuelle
from patient_inconnu
