#!/usr/bin/env bash
# Tests de bon fonctionnement après déploiement :
#  - 3 réplicas prêts, application joignable via le Service
#  - répartition de charge entre les pods
#  - connexion (admin/password) et session conservée quel que soit le pod
#  - scaling à 5 réplicas puis retour à 3
#   URL=http://localhost:8081 ./scripts/smoke-test.sh
set -euo pipefail
URL="${URL:-http://localhost:8081}"
NS=gestion-produits
EXPECTED_VERSION="${TAG:-}"

echo "== Réplicas"
kubectl -n "$NS" get deploy app db
ready=$(kubectl -n "$NS" get deploy app -o jsonpath='{.status.readyReplicas}')
[ "$ready" -ge 3 ] || { echo "ECHEC : $ready réplica(s) prêt(s), 3 attendus"; exit 1; }

echo "== Santé de l'application ($URL)"
for i in $(seq 1 30); do curl -fsS "$URL/health.php?db" && break; sleep 2; done; echo
if [ -n "$EXPECTED_VERSION" ]; then
  curl -fsS "$URL/health.php" | grep -q "\"version\":\"$EXPECTED_VERSION\"" \
    || { echo "ECHEC : la version $EXPECTED_VERSION n'est pas servie"; exit 1; }
  echo "Version servie : $EXPECTED_VERSION"
fi

echo "== Load balancing (60 requêtes)"
kubectl -n "$NS" get endpointslices -l kubernetes.io/service-name=app -o wide
for attempt in 1 2 3 4 5 6; do
  dist=$(for i in $(seq 1 60); do curl -fsS "$URL/health.php" | sed 's/.*"hostname":"\([^"]*\)".*/\1/'; echo; done | sort | uniq -c)
  echo "$dist"
  [ "$(echo "$dist" | wc -l)" -ge 2 ] && break
  [ "$attempt" = 6 ] && { echo "ECHEC : un seul pod a répondu"; exit 1; }
  echo "(un seul pod a répondu, nouvel essai dans 5 s)"; sleep 5
done

echo "== Connexion et session partagée"
jar="$(mktemp)"
curl -fsS -c "$jar" -b "$jar" -o /dev/null -d "US_login=admin&US_password=password" "$URL/auth.php"
for i in $(seq 1 6); do
  page=$(curl -fsS -b "$jar" "$URL/home.php")
  echo "$page" | grep -q "Ajouter un produit" || { echo "ECHEC : session perdue"; exit 1; }
  echo "$page" | tr -d '\n' | grep -o 'servi par [^ <]*'
done
echo "$(echo "$page" | grep -o '<tr onClick' | wc -l | tr -d ' ') produits listés"

echo "== Scaling 3 -> 5 -> 3"
kubectl -n "$NS" scale deployment/app --replicas=5
kubectl -n "$NS" rollout status deployment/app --timeout=180s
kubectl -n "$NS" get pods -l tier=web -o wide
kubectl -n "$NS" scale deployment/app --replicas=3
kubectl -n "$NS" rollout status deployment/app --timeout=180s

echo "OK : application déployée, répartie sur plusieurs pods et scalable"
