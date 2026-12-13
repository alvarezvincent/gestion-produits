#!/bin/sh
set -e

UPLOADS_DIR=/var/www/html/uploads
SESSIONS_DIR=/var/lib/php/sessions

mkdir -p "$UPLOADS_DIR" "$SESSIONS_DIR"

# Premier démarrage sur un volume vide : on y copie les images d'exemple
# (sans écraser les fichiers déjà présents).
cp -an /opt/uploads-seed/. "$UPLOADS_DIR"/ 2>/dev/null || true

# Le serveur web (www-data) doit pouvoir écrire dans les volumes
chown -R www-data:www-data "$UPLOADS_DIR" "$SESSIONS_DIR"

exec docker-php-entrypoint "$@"
