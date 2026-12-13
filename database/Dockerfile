# Image MySQL pré-initialisée avec la base "gestion_produits"
FROM mysql:8.4

ARG APP_VERSION=dev
LABEL org.opencontainers.image.title="gestion-produits-db" \
      org.opencontainers.image.version="${APP_VERSION}"

# Les scripts de /docker-entrypoint-initdb.d sont exécutés uniquement
# lorsque le répertoire de données (/var/lib/mysql) est vide.
COPY gestion_produits.sql /docker-entrypoint-initdb.d/01-gestion_produits.sql

# Données persistantes
VOLUME ["/var/lib/mysql"]

EXPOSE 3306
