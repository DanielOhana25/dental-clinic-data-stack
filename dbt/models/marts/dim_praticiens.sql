select
  praticien_id,
  praticien_nom,
  specialite,
  taux_retrocession
from
  {{ ref('stg_praticiens') }}
