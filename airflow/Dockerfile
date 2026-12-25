# Image Airflow du projet cabinet : l'image officielle + les outils du pipeline.
FROM apache/airflow:3.4.0

USER root

# Certificats d'entreprise (proxy qui inspecte le HTTPS) : tout fichier .crt
# déposé dans airflow/certs/ devient un certificat de confiance du conteneur.
# Ces fichiers ne sont pas versionnés (.gitignore) : sur une machine sans
# proxy, le dossier ne contient que .gitkeep et cette étape ne change rien.
COPY certs/ /usr/local/share/ca-certificates/cabinet/
RUN update-ca-certificates
ENV SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt \
    REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt

# dbt et Faker vont dans un venv séparé (/opt/cabinet_venv) plutôt que dans le
# Python d'Airflow : leurs dépendances ne peuvent pas entrer en conflit avec
# celles d'Airflow. Mêmes versions que le .venv local.
RUN python -m venv /opt/cabinet_venv \
    && /opt/cabinet_venv/bin/pip install --no-cache-dir "dbt==2.0.19" "faker==40.69.0" \
    && chown -R airflow: /opt/cabinet_venv

USER airflow

# Ajouté à la FIN du PATH : la commande `dbt` est trouvée, mais `python`
# reste celui d'Airflow. Pour générer les données, appeler explicitement
# /opt/cabinet_venv/bin/python.
ENV PATH="${PATH}:/opt/cabinet_venv/bin"
