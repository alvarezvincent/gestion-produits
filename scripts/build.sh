#!/usr/bin/env bash
# Construit (et publie avec PUSH=1) les images Docker de l'application.
#   TAG=1.0.0 ./scripts/build.sh            -> build local
#   TAG=1.0.0 PUSH=1 ./scripts/build.sh     -> build + push (docker login au préalable)
# Variables : REGISTRY (docker.io), REGISTRY_NAMESPACE (compte), TAG, EXTRA_TAGS ("latest ..."),
#             PLATFORMS (ex. "linux/amd64,linux/arm64", avec PUSH=1)
set -euo pipefail
cd "$(dirname "$0")/.."

REGISTRY="${REGISTRY:-docker.io}"
REGISTRY_NAMESPACE="${REGISTRY_NAMESPACE:-vincealvarez}"
TAG="${TAG:-1.0.0}"
EXTRA_TAGS="${EXTRA_TAGS:-}"
PREFIX="$REGISTRY/$REGISTRY_NAMESPACE/gestion-produits"

for component in app db; do
  context=php; [ "$component" = db ] && context=database
  image="$PREFIX-$component"
  tags=(-t "$image:$TAG")
  # Lien image -> dépôt source (requis par GitHub Container Registry pour créer le paquet)
  [ -n "${IMAGE_SOURCE:-}" ] && tags+=(--label "org.opencontainers.image.source=$IMAGE_SOURCE")
  for t in $EXTRA_TAGS; do tags+=(-t "$image:$t"); done

  # PLATFORMS="linux/amd64,linux/arm64" PUSH=1 : image multi-architecture construite et publiée par buildx
  if [ -n "${PLATFORMS:-}" ] && [ "${PUSH:-0}" = 1 ]; then
    echo ">> Construction multi-architecture ($PLATFORMS) et publication de $image:$TAG"
    docker buildx build --pull --platform "$PLATFORMS" --build-arg APP_VERSION="$TAG" "${tags[@]}" --push "$context"
    continue
  fi

  echo ">> Construction de $image:$TAG ($context/)"
  docker build --pull --build-arg APP_VERSION="$TAG" "${tags[@]}" "$context"

  if [ "${PUSH:-0}" = 1 ]; then
    docker push "$image:$TAG"
    for t in $EXTRA_TAGS; do docker push "$image:$t"; done
  fi
done
