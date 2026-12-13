# Image de l'application PHP "gestion-produits"
FROM php:8.3-apache

ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION}

LABEL org.opencontainers.image.title="gestion-produits-app" \
      org.opencontainers.image.version="${APP_VERSION}"

# Extension PDO MySQL nécessaire à connect.php
RUN docker-php-ext-install pdo_mysql

# Configuration PHP (uploads, sessions partagées)
COPY docker/php.ini /usr/local/etc/php/conf.d/zz-app.ini

# Code de l'application
COPY www/ /var/www/html/

# Les images d'exemple sont conservées dans /opt/uploads-seed : elles sont copiées
# dans le volume persistant au premier démarrage (voir entrypoint).
RUN mkdir -p /opt/uploads-seed /var/lib/php/sessions \
 && cp -a /var/www/html/uploads/. /opt/uploads-seed/ \
 && chown -R www-data:www-data /var/www/html /var/lib/php/sessions

COPY docker/entrypoint.sh /usr/local/bin/app-entrypoint
RUN chmod +x /usr/local/bin/app-entrypoint

# Données persistantes : images uploadées et sessions PHP
VOLUME ["/var/www/html/uploads"]

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD curl -fsS http://localhost/health.php || exit 1

ENTRYPOINT ["app-entrypoint"]
CMD ["apache2-foreground"]
