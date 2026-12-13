# Mise en place du pipeline CI/CD (GitLab)

## 1. Variables du projet
*Settings → CI/CD → Variables* :

| Variable | Type | Valeur |
|---|---|---|
| `REGISTRY_USER` | Variable | compte Docker Hub |
| `REGISTRY_PASSWORD` | Variable, masquée | access token Docker Hub (*Account settings → Personal access tokens*, droits Read & Write) |
| `KUBECONFIG` | **File** | kubeconfig du cluster (voir ci-dessous) |

## 2. Runner qui a accès au cluster Kind local
Un cluster Kind tourne sur le poste : les runners partagés de GitLab ne peuvent pas l'atteindre.
On enregistre donc un runner sur ce même poste. Ses jobs tournent dans des conteneurs Docker branchés sur le réseau `kind`.

```bash
# kubeconfig "interne" : il pointe vers gestion-produits-control-plane:6443, joignable depuis le réseau kind
kind get kubeconfig --internal --name gestion-produits > kubeconfig-kind.yaml
# -> coller le contenu dans la variable File KUBECONFIG
```

1. GitLab : *Settings → CI/CD → Runners → New project runner*, tag **`kind`**, puis copier le token `glrt-…`.
2. Sur le poste :
```bash
brew install gitlab-runner
gitlab-runner register --non-interactive \
  --url https://gl.avalone-fr.com \
  --token glrt-XXXXXXXX \
  --executor docker \
  --docker-image alpine:latest \
  --docker-privileged \
  --docker-network-mode kind
gitlab-runner run        # ou : brew services start gitlab-runner
```
`--docker-privileged` sert au job `build` (Docker-in-Docker), qui peut aussi passer par ce runner.

Pour un cluster distant (GKE, EKS, AKS) : on met son kubeconfig dans `KUBECONFIG` et on retire le bloc `tags: [kind]` du job `deploy`.

## 3. Démonstration
```bash
# modifier l'application (ex. un libellé dans home.php), puis :
git commit -am "Nouvelle fonctionnalité" && git push            # build + deploy (tag = SHA)
git tag v1.2.0 && git push --tags                              # build + deploy (tag = 1.2.0)
```
Pendant le pipeline :
```bash
kubectl -n gestion-produits get pods -w                        # remplacement des pods un par un
while true; do curl -s localhost:8081/health.php; echo; sleep .5; done   # la version change sans coupure
kubectl -n gestion-produits rollout history deployment/app     # historique des versions déployées
```
Retour arrière si besoin : `kubectl -n gestion-produits rollout undo deployment/app`.

## Variante GitHub Actions
`.github/workflows/ci-cd.yml` reprend les mêmes étapes avec les mêmes scripts. Secrets à créer : `DOCKERHUB_USERNAME` et
`DOCKERHUB_TOKEN`. Le déploiement passe par un runner auto-hébergé (labels `self-hosted, kind`) installé sur le poste du cluster.
