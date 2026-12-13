#!/usr/bin/env bash
# Démonstration commentée du TP, à lancer pendant un enregistrement d'écran
# (Cmd+Shift+5 sur macOS). Appuyer sur Entrée pour passer à l'étape suivante.
#   ./scripts/demo.sh
set -uo pipefail
cd "$(dirname "$0")/.."
NS=gestion-produits
c() { printf '\n\033[1;34m### %s\033[0m\n' "$*"; }
run() { printf '\033[1;32m$ %s\033[0m\n' "$*"; eval "$@"; }
pause() { printf '\n\033[2m[Entrée pour continuer]\033[0m'; read -r _; }

c "PARTIE 1 - Docker : deux conteneurs (PHP/Apache + MySQL) lancés par docker compose"
run "cat .env | grep -E 'APP_VERSION|EXTERNAL_PORT'"
run "docker compose up -d"
run "docker compose ps"
run "docker volume ls | grep gestion"
run "curl -s 'http://localhost:\${APP_EXTERNAL_PORT:-8080}/health.php?db'; echo"
c "Images publiées sur Docker Hub (multi-architecture amd64 + arm64)"
run "docker buildx imagetools inspect vincealvarez/gestion-produits-app:latest | grep -E 'Name|Platform' | grep -v unknown"
pause

c "PARTIE 2 - Kubernetes : cluster Kind, 1 pod MySQL + 3 réplicas de l'application"
run "kubectl config current-context"
run "kubectl get nodes"
run "kubectl -n $NS get deploy,pods,svc,pvc"
pause
c "Load balancing : chaque requête au Service peut être servie par un pod différent"
run "for i in \$(seq 1 9); do curl -s http://localhost:8081/health.php; echo; done"
pause
c "Scaling : passage à 5 réplicas"
run "kubectl -n $NS scale deployment/app --replicas=5"
run "kubectl -n $NS rollout status deployment/app"
run "kubectl -n $NS get pods -l tier=web"
c "Auto-réparation : on supprime un pod, Kubernetes le recrée"
run "kubectl -n $NS delete pod \$(kubectl -n $NS get pods -l tier=web -o jsonpath='{.items[0].metadata.name}')"
run "kubectl -n $NS get pods -l tier=web"
run "kubectl -n $NS scale deployment/app --replicas=3"
pause

c "PARTIE 3 - CI/CD : derniers passages du pipeline GitHub Actions"
run "gh run list --limit 5"
run "gh run view \$(gh run list --limit 1 --json databaseId -q '.[0].databaseId')"
c "Fin de la démonstration"
