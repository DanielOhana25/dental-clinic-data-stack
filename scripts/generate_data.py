"""
Génère les données fictives d'un cabinet dentaire (5 tables CSV).

Usage :
    python scripts/generate_data.py                 # 2 ans d'historique -> data/raw/
    python scripts/generate_data.py --out data/raw  # autre dossier

Les défauts sont VOLONTAIRES : ils servent de matière aux tests dbt.
  - doublons d'actes (même ligne exportée deux fois)
  - montants négatifs dans les encaissements
  - dates manquantes (actes et encaissements)
  - moyens de paiement mal saisis ("cb", "Carte", "CHEQUE ")
  - actes qui pointent vers un patient inexistant (clé orpheline)
"""

import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path

from faker import Faker

SEED = 42  # même graine = mêmes données à chaque lancement
random.seed(SEED)
fake = Faker("fr_FR")
Faker.seed(SEED)

START = date(2024, 12, 1)
END = date(2026, 11, 30)

# Catalogue d'actes fictif : code -> (libellé, tarif €, part Sécu)
ACTES = {
    "CONS": ("Consultation", 30.00, 0.70),
    "DETA": ("Détartrage", 43.38, 0.70),
    "SOIN": ("Soin carie", 50.00, 0.70),
    "RADI": ("Radio panoramique", 70.00, 0.70),
    "EXTR": ("Extraction", 60.00, 0.70),
    "ENDO": ("Dévitalisation", 120.00, 0.70),
    "COUR": ("Couronne", 500.00, 0.25),
    "IMPL": ("Implant", 1200.00, 0.00),
}
POIDS_ACTES = [30, 20, 20, 10, 7, 7, 4, 2]  # fréquence relative

MOYENS = ["CB", "CHEQUE", "ESPECES"]
MOYENS_MAL_SAISIS = ["cb", "Carte", "CHEQUE ", "espèces"]

# Taux de défauts
TAUX_DOUBLON = 0.01
TAUX_NEGATIF = 0.005
TAUX_DATE_VIDE = 0.005
TAUX_MOYEN_SALE = 0.01
TAUX_ORPHELIN = 0.002
TAUX_IMPAYE_PATIENT = 0.04
TAUX_IMPAYE_TIERS = 0.08


def jours_ouvres(debut, fin):
    d = debut
    while d <= fin:
        if d.weekday() < 5:  # lundi -> vendredi
            yield d
        d += timedelta(days=1)


def gen_praticiens():
    return [
        {"praticien_id": 1, "nom": fake.name(), "specialite": "Omnipratique", "taux_retrocession": 1.00},
        {"praticien_id": 2, "nom": fake.name(), "specialite": "Omnipratique", "taux_retrocession": 0.40},
        {"praticien_id": 3, "nom": fake.name(), "specialite": "Implantologie", "taux_retrocession": 0.45},
    ]


def gen_patients(n=2000):
    rows = []
    for i in range(1, n + 1):
        rows.append({
            "patient_id": i,
            "date_naissance": fake.date_of_birth(minimum_age=3, maximum_age=90).isoformat(),
            "ville": fake.city(),
            "a_mutuelle": random.random() < 0.85,
        })
    return rows


def gen_actes(patients, praticiens):
    rows = []
    acte_id = 0
    n_patients = len(patients)
    for jour in jours_ouvres(START, END):
        for p in praticiens:
            for _ in range(random.randint(13, 19)):  # actes par praticien et par jour
                acte_id += 1
                code = random.choices(list(ACTES), weights=POIDS_ACTES)[0]
                # l'implantologue fait plus d'implants
                if p["praticien_id"] == 3 and random.random() < 0.15:
                    code = random.choice(["IMPL", "COUR"])
                patient_id = random.randint(1, n_patients)
                if random.random() < TAUX_ORPHELIN:
                    patient_id = n_patients + random.randint(1, 500)  # défaut : patient inexistant
                rows.append({
                    "acte_id": acte_id,
                    "patient_id": patient_id,
                    "praticien_id": p["praticien_id"],
                    "date_acte": "" if random.random() < TAUX_DATE_VIDE else jour.isoformat(),
                    "code_acte": code,
                    "libelle": ACTES[code][0],
                    "tarif": ACTES[code][1],
                })
    # défaut : doublons (même acte exporté deux fois)
    doublons = random.sample(rows, int(len(rows) * TAUX_DOUBLON))
    rows.extend(dict(r) for r in doublons)
    random.shuffle(rows)
    return rows


def gen_paiements(actes, patients):
    mutuelle = {p["patient_id"]: p["a_mutuelle"] for p in patients}
    tiers, encaissements = [], []
    tp_id = enc_id = 0
    vus = set()

    for a in actes:
        if a["acte_id"] in vus:  # on ne paie pas deux fois un doublon
            continue
        vus.add(a["acte_id"])
        jour = date.fromisoformat(a["date_acte"]) if a["date_acte"] else START
        tarif = a["tarif"]
        part_secu = round(tarif * ACTES[a["code_acte"]][2], 2)
        a_mut = mutuelle.get(a["patient_id"], False)
        part_mut = round((tarif - part_secu) * 0.6, 2) if a_mut else 0.0

        # Tiers payant : le cabinet attend l'argent de la Sécu et de la mutuelle
        for organisme, montant in (("SECU", part_secu), ("MUTUELLE", part_mut)):
            if montant <= 0:
                continue
            tp_id += 1
            delai = random.randint(5, 45)
            paye = random.random() > TAUX_IMPAYE_TIERS and jour + timedelta(days=delai) <= END
            tiers.append({
                "tiers_payant_id": tp_id,
                "acte_id": a["acte_id"],
                "organisme": organisme,
                "montant_attendu": montant,
                "date_paiement": (jour + timedelta(days=delai)).isoformat() if paye else "",
            })

        # Reste à charge patient, payé en 1 à 3 fois
        reste = round(tarif - part_secu - part_mut, 2)
        if reste <= 0 or random.random() < TAUX_IMPAYE_PATIENT:
            continue
        n_fois = 1 if reste < 300 else random.randint(1, 3)
        for k in range(n_fois):
            enc_id += 1
            montant = round(reste / n_fois, 2)
            if random.random() < TAUX_NEGATIF:
                montant = -montant  # défaut : signe inversé à la saisie
            moyen = random.choices(MOYENS, weights=[65, 25, 10])[0]
            if random.random() < TAUX_MOYEN_SALE:
                moyen = random.choice(MOYENS_MAL_SAISIS)
            d = jour + timedelta(days=30 * k)
            encaissements.append({
                "encaissement_id": enc_id,
                "acte_id": a["acte_id"],
                "date_encaissement": "" if random.random() < TAUX_DATE_VIDE else d.isoformat(),
                "moyen": moyen,
                "montant": montant,
            })
    return tiers, encaissements


def ecrire_csv(rows, chemin):
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print(f"  {chemin.name:<22} {len(rows):>7} lignes")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="data/raw")
    out = Path(parser.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)

    praticiens = gen_praticiens()
    patients = gen_patients()
    actes = gen_actes(patients, praticiens)
    tiers, encaissements = gen_paiements(actes, patients)

    print(f"Données générées dans {out}/ :")
    ecrire_csv(praticiens, out / "praticiens.csv")
    ecrire_csv(patients, out / "patients.csv")
    ecrire_csv(actes, out / "actes.csv")
    ecrire_csv(encaissements, out / "encaissements.csv")
    ecrire_csv(tiers, out / "tiers_payant.csv")


if __name__ == "__main__":
    main()
