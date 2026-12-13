#!/usr/bin/env bash
# Déploie l'application sur le cluster Kubernetes du contexte kubectl courant,
# avec les images taguées TAG. Utilisé par le pipeline CI/CD et en local.
#   TAG=1.0.1 ./scripts/deploy.sh
set -euo pipefail
cd "$(dirname "$0")/.."

REGISTRY="${REGISTRY:-docker.io}"
REGISTRY_NAMESPACE="${REGISTRY_NAMESPACE:-vincealvarez}"
TAG="${TAG:?TAG est obligatoire}"
NAMESPACE=gestion-produits
PREFIX="$REGISTRY/$REGISTRY_NAMESPACE/gestion-produits"

# Overlay Kustomize temporaire : réutilise k8s/ en remplaçant les images
overlay="$(mktemp -d "${TMPDIR:-/tmp}/gp-deploy.XXXXXX")"
trap 'rm -rf "$overlay"' EXIT
cp -R k8s "$overlay/base"
cat > "$overlay/kustomization.yaml" <<YAML
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - base
images:
  - name: docker.io/vincealvarez/gestion-produits-app
    newName: $PREFIX-app
    newTag: "$TAG"
  - name: docker.io/vincealvarez/gestion-produits-db
    newName: $PREFIX-db
    newTag: "$TAG"
YAML

echo ">> Déploiement de la version $TAG sur le contexte $(kubectl config current-context 2>/dev/null || echo in-cluster)"
kubectl apply -k "$overlay"
kubectl -n "$NAMESPACE" annotate deployment/app deployment/db --overwrite \
  kubernetes.io/change-cause="Déploiement version $TAG${CI_PIPELINE_URL:+ (pipeline $CI_PIPELINE_URL)}"
kubectl -n "$NAMESPACE" rollout status deployment/db  --timeout=300s
kubectl -n "$NAMESPACE" rollout status deployment/app --timeout=300s
kubectl -n "$NAMESPACE" get deploy,pods,svc -o wide
