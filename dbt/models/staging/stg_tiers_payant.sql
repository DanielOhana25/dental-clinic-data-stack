

with source as (
    select * from {{ref('tiers_payant')}}
)

select 

cast(tiers_payant_id as integer)          as tiers_payant_id,
cast(acte_id as integer)                 as acte_id,
organisme,
cast(montant_attendu as decimal(10,2))   as montant_attendu,
cast(date_paiement as date)              as date_paiement,
date_paiement is not null                as est_paye
from source


--tiers_payant_id,acte_id,organisme,montant_attendu,date_paiement
--1,1090,SECU,49.0,2025-01-30
--2,16990,SECU,21.0,2026-05-23
--3,16990,MUTUELLE,5.4,2026-05-02