# GESTION PRODUITS

## Prérequis
Cette application est compatible `PHP8` et a été testée avec une base de données `MySQL 8.4`.

## Installation
- Copier les fichiers du dossier `www` dans un dossier accessible par le serveur Web.
- Assurez vous que le dossier `uploads` est accessible en lecture et écriture par le serveur Web : `chmod 777 uploads`
- Importez la base de données test à partir du dump SQL `database/gestion_produits.sql`.
- Connectez vous à l'application avec l'url adaptée avec les informations suivantes :
    - Login : `admin`
    - Mot de passe : `password`

## Fonctionnalités
L'application permet de :
- Lister les produits
- Afficher la fiche produit en lecture seule
- Ajouter des produits
- Modifier les produits
- Supprimer les produits
- Pour chaque produit, il est possible d'ajouter autant de photos que nécessaire
---

# TP Renforcement Développement Web : Docker, Kubernetes, CI/CD

## Structure du dépôt

```
.
├── php/
│   ├── Dockerfile              # image de l'application (PHP 8.3 + Apache + pdo_mysql)
│   ├── docker/php.ini          # config PHP (uploads, répertoire des sessions)
│   ├── docker/entrypoint.sh    # initialise les volumes (images d'exemple, droits)
│   └── www/                    # code de l'application
├── database/
│   ├── Dockerfile              # image MySQL 8.4 pré-chargée avec le dump
│   └── gestion_produits.sql
├── docker-compose.yml          # Partie 1 : les 2 conteneurs en une commande
├── .env.example                # ports externes, version, registre, mots de passe
├── k8s/                        # Partie 2
│   ├── kind-config.yaml        # cluster local Kind
│   ├── namespace.yaml  secret.yaml  pvc.yaml
│   ├── Deployment.yaml         # MySQL (1 réplica) + application (3 réplicas)
│   ├── Service.yaml            # db (ClusterIP) + app (NodePort 30080)
│   └── kustomization.yaml      # kubectl apply -k k8s/
├── scripts/
│   ├── build.sh                # construit / publie les images
│   ├── deploy.sh               # déploie une version sur le cluster
│   ├── smoke-test.sh           # tests après déploiement (réplicas, LB, session, scaling)
│   ├── demo.sh                 # démonstration commentée (pour la vidéo)
│   └── make_report.py          # génère le rapport docs/rapport/
├── .gitlab-ci.yml              # Partie 3 : pipeline GitLab CI
├── .github/workflows/ci-cd.yml # variante GitHub Actions
└── docs/preuves/               # sorties des commandes (déploiement, scaling, pipeline)
```

Modifications apportées au code d'origine :
- `connect.php` lit l'hôte, le port, l'utilisateur et le mot de passe dans les variables d'environnement (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`). Sans variable, les anciennes valeurs restent utilisées.
- `database/gestion_produits.sql` : suppression de la 1re ligne `Enter password:` (reste de `mysqldump`) qui faisait échouer l'import.
- `deco.php` : ajout de `session_start()`, sans quoi la déconnexion ne détruisait pas la session.
- Ajout de `health.php` (sonde de santé qui renvoie la version et le nom du conteneur ou du pod) et d'un pied de page « Version X servi par <pod> » sur la liste des produits. Ces deux ajouts servent à démontrer le load balancing.

## Partie 1 : Docker

### Données persistantes
| Donnée | Emplacement dans le conteneur | Volume compose | PVC Kubernetes |
|---|---|---|---|
| Base MySQL | `/var/lib/mysql` | `db-data` | `mysql-data` |
| Images uploadées | `/var/www/html/uploads` | `uploads` | `app-data` (subPath `uploads`) |
| Sessions PHP | `/var/lib/php/sessions` | (inutile avec 1 conteneur) | `app-data` (subPath `sessions`) |

Au premier démarrage, les images d'exemple de l'application sont copiées dans le volume vide.
Le dump SQL n'est importé que si le volume MySQL est vide.

### Construire les images
```bash
# avec les scripts (tag = version)
TAG=1.0.0 ./scripts/build.sh

# ou directement
docker build --build-arg APP_VERSION=1.0.0 -t docker.io/vincealvarez/gestion-produits-app:1.0.0 php/
docker build --build-arg APP_VERSION=1.0.0 -t docker.io/vincealvarez/gestion-produits-db:1.0.0  database/

# ou via compose
docker compose build
```

### Publier les images (Docker Hub)
```bash
docker login -u vincealvarez          # avec un access token Docker Hub "Read & Write"
TAG=1.1.0 EXTRA_TAGS=latest PLATFORMS=linux/amd64,linux/arm64 PUSH=1 ./scripts/build.sh
```
Les images sont multi-architecture (amd64 + arm64) : elles tournent sur un Mac Apple Silicon comme sur un PC
ou un serveur Intel/AMD.

Images publiées (publiques) :

| Image | Tags | URL |
|---|---|---|
| `docker.io/vincealvarez/gestion-produits-app` | `1.0.0`, `1.1.0`, `latest` | https://hub.docker.com/r/vincealvarez/gestion-produits-app |
| `docker.io/vincealvarez/gestion-produits-db` | `1.0.0`, `1.1.0`, `latest` | https://hub.docker.com/r/vincealvarez/gestion-produits-db |

```bash
docker pull vincealvarez/gestion-produits-app:1.1.0
docker pull vincealvarez/gestion-produits-db:1.1.0
```

### Lancer l'application
```bash
cp .env.example .env      # puis ajuster APP_VERSION, APP_EXTERNAL_PORT, DB_EXTERNAL_PORT...
docker compose up -d
```
→ http://localhost:8080 (identifiants `admin` / `password`)

Les paramètres se changent dans `.env` ou directement sur la ligne de commande :
```bash
APP_VERSION=1.1.0 APP_EXTERNAL_PORT=9000 docker compose up -d
```

## Partie 2 : Kubernetes (Kind)

```bash
brew install kind kubectl
kind create cluster --config k8s/kind-config.yaml      # crée le contexte kubectl kind-gestion-produits
kubectl cluster-info --context kind-gestion-produits

# Images : téléchargées depuis Docker Hub, ou chargées directement dans le nœud sans registre
kind load docker-image docker.io/vincealvarez/gestion-produits-app:1.0.0 \
                       docker.io/vincealvarez/gestion-produits-db:1.0.0 --name gestion-produits

kubectl apply -k k8s/
kubectl -n gestion-produits get all,pvc
```
→ http://localhost:8081 (NodePort 30080 publié par Kind)

Scaling et tests :
```bash
kubectl -n gestion-produits scale deployment/app --replicas=5
for i in $(seq 1 20); do curl -s http://localhost:8081/health.php; echo; done   # le hostname change
kubectl -n gestion-produits delete pod <un-pod-app>                              # auto-réparation
```
Le `Deployment` de l'application tourne avec **3 réplicas**. Les sessions PHP sont stockées sur le volume
partagé : un utilisateur reste connecté quel que soit le pod qui répond.
Les sorties complètes sont dans [`docs/preuves/`](docs/preuves).

> Sur un cluster de plusieurs nœuds (GKE, EKS, AKS), le PVC `app-data` doit utiliser une StorageClass
> `ReadWriteMany` (NFS, EFS, Filestore…) pour que les réplicas répartis sur plusieurs nœuds puissent tous y accéder.

## Partie 3 : CI/CD

Le pipeline [`.gitlab-ci.yml`](.gitlab-ci.yml) enchaîne 3 étapes :
1. **test** : `php -l` sur tous les fichiers PHP et validation des manifestes Kubernetes ;
2. **build** : construction des 2 images avec Docker-in-Docker, puis publication sur Docker Hub, taguées
   avec le SHA du commit (ou la version pour un tag Git `vX.Y.Z`) et `latest` ;
3. **deploy** : `scripts/deploy.sh` applique `k8s/` avec les nouvelles images (rolling update sans interruption),
   attend la fin du déploiement et affiche l'état du cluster.

Mise en place, voir [`docs/CICD.md`](docs/CICD.md).

Le pipeline qui tourne réellement est **GitHub Actions** ([`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml)) :
tests → build et push des images → création d'un cluster Kubernetes (Kind) → déploiement → tests après déploiement
(3 réplicas, load balancing, session partagée, scaling).
Exécution réussie : https://github.com/alvarezvincent/gestion-produits/actions/runs/49100774542
(extrait dans [`docs/preuves/partie3-pipeline-github.txt`](docs/preuves/partie3-pipeline-github.txt)).

## Livrables
- Rapport commenté : [`docs/rapport/Rapport-TP.pdf`](docs/rapport/Rapport-TP.pdf)
- Captures d'écran : [`docs/captures/`](docs/captures)
- Sorties des commandes : [`docs/preuves/`](docs/preuves)
- Démo à filmer : `./scripts/demo.sh` (enregistrement d'écran avec Cmd+Shift+5)
