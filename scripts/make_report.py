#!/usr/bin/env python3
"""Génère docs/rapport/Rapport-TP.html (converti ensuite en PDF par Chrome headless)."""
import html, os, sys, json

ROOT = sys.argv[1]
RUN = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else {}
RUN_LOG = open(sys.argv[3]).read() if len(sys.argv) > 3 else ""
OUT = os.path.join(ROOT, "docs", "rapport", "Rapport-TP.html")


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


def code(p, lang=""):
    return f'<div class="file">{html.escape(p)}</div><pre class="code">{html.escape(read(p).rstrip())}</pre>'


def term(text):
    return f'<pre class="term">{html.escape(text.rstrip())}</pre>'


def img(name, caption):
    import base64
    data = base64.b64encode(open(os.path.join(ROOT, "docs", "captures", name), "rb").read()).decode()
    return (f'<figure><img src="data:image/jpeg;base64,{data}"><figcaption>{html.escape(caption)}</figcaption></figure>')


def excerpt(p, start, end=None):
    t = read(p)
    i = t.index(start)
    j = t.index(end, i + 1) if end else len(t)
    return t[i:j]


p1 = read("docs/preuves/partie1-docker.txt")
p2a = read("docs/preuves/partie2-deploiement.txt")
p2b = read("docs/preuves/partie2-scaling.txt")
p3 = read("docs/preuves/partie3-simulation-pipeline.txt")

jobs_rows = ""
for j in RUN.get("jobs", []):
    ok = "✅" if j.get("conclusion") == "success" else ("⏭️" if j.get("conclusion") == "skipped" else "❌")
    jobs_rows += f"<tr><td>{ok}</td><td>{html.escape(j['name'])}</td><td>{html.escape(j.get('conclusion') or '')}</td></tr>"

run_url = RUN.get("url", "")
run_block = ""
if RUN:
    run_block = f"""
<p>Exécution n°{RUN.get('number', '')} du workflow <b>CI/CD</b>, déclenchée par un <code>git push</code> sur
<code>master</code> (commit <code>{html.escape(RUN.get('headSha', '')[:7])}</code>) — résultat : <b>{html.escape(RUN.get('conclusion', ''))}</b>.<br>
Lien : <a href="{html.escape(run_url)}">{html.escape(run_url)}</a></p>
<table><tr><th></th><th>Job</th><th>Résultat</th></tr>{jobs_rows}</table>
"""

doc = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<title>TP Renforcement Développement Web — Vincent Alvarez</title>
<style>
@page {{ size: A4; margin: 16mm 14mm 18mm 14mm; }}
body {{ font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; font-size: 10.5pt; color: #1d2330; line-height: 1.45; }}
h1 {{ font-size: 22pt; color: #0b5cad; margin: 0 0 4px; }}
h2 {{ font-size: 15pt; color: #0b5cad; border-bottom: 2px solid #0b5cad; padding-bottom: 3px; margin-top: 26px; page-break-after: avoid; }}
h3 {{ font-size: 12pt; margin: 18px 0 6px; page-break-after: avoid; }}
.cover {{ height: 245mm; display: flex; flex-direction: column; justify-content: center; page-break-after: always; }}
.cover .sub {{ font-size: 14pt; color: #444; }}
.cover table {{ margin-top: 30px; font-size: 11pt; }}
.new {{ page-break-before: always; }}
pre {{ font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 7.6pt; line-height: 1.35; white-space: pre-wrap; word-break: break-all; border-radius: 4px; padding: 7px 9px; margin: 0 0 10px; }}
pre.code {{ background: #f4f6f9; border: 1px solid #dde3ea; }}
pre.term {{ background: #1e2430; color: #e6edf3; }}
.file {{ font-family: Menlo, monospace; font-size: 8pt; background: #0b5cad; color: white; display: inline-block; padding: 2px 8px; border-radius: 4px 4px 0 0; margin-top: 8px; }}
figure {{ margin: 10px 0 14px; page-break-inside: avoid; text-align: center; }}
figure img {{ max-width: 100%; max-height: 105mm; border: 1px solid #ccd3dc; border-radius: 4px; }}
figcaption {{ font-size: 9pt; color: #555; font-style: italic; margin-top: 3px; }}
table {{ border-collapse: collapse; margin: 6px 0 12px; font-size: 9.5pt; }}
th, td {{ border: 1px solid #ccd3dc; padding: 4px 8px; text-align: left; vertical-align: top; }}
th {{ background: #eef3f9; }}
.note {{ background: #fff8e5; border-left: 4px solid #f0b400; padding: 6px 10px; font-size: 9.5pt; margin: 8px 0; }}
.ok {{ background: #eaf7ee; border-left: 4px solid #2e9e4f; padding: 6px 10px; font-size: 9.5pt; margin: 8px 0; }}
code {{ font-family: Menlo, monospace; font-size: 9pt; background: #f1f3f6; padding: 0 3px; border-radius: 3px; }}
ul {{ margin: 4px 0 8px; }}
a {{ color: #0b5cad; }}
</style></head><body>

<div class="cover">
  <h1>Renforcement Développement Web</h1>
  <div class="sub">TP noté — M1 DEV — Conteneurisation, orchestration et CI/CD</div>
  <div class="sub" style="margin-top:6px">Application « Gestion des produits » (PHP 8 / MySQL 8.4)</div>
  <table>
    <tr><th>Étudiant</th><td>Vincent Alvarez</td></tr>
    <tr><th>Date de rendu</th><td>13/12/2026</td></tr>
    <tr><th>Code source</th><td><a href="https://github.com/alvarezvincent/gestion-produits">github.com/alvarezvincent/gestion-produits</a> (dépôt privé, accès sur demande — archive jointe)</td></tr>
    <tr><th>Images Docker</th><td><a href="https://hub.docker.com/r/vincealvarez/gestion-produits-app">hub.docker.com/r/vincealvarez/gestion-produits-app</a><br>
      <a href="https://hub.docker.com/r/vincealvarez/gestion-produits-db">hub.docker.com/r/vincealvarez/gestion-produits-db</a></td></tr>
    <tr><th>Pipeline CI/CD</th><td>{('<a href="'+html.escape(run_url)+'">'+html.escape(run_url)+'</a>') if run_url else 'GitHub Actions'}</td></tr>
  </table>
  <h3 style="margin-top:30px">Sommaire</h3>
  <ol>
    <li>Partie 1 — Conteneurisation avec Docker (Dockerfiles, build, publication, docker compose)</li>
    <li>Partie 2 — Orchestration avec Kubernetes (Deployment, Service, stockage persistant, scaling, load balancing)</li>
    <li>Partie 3 — Pipeline CI/CD (GitHub Actions, variante GitLab CI)</li>
    <li>Annexes — structure du dépôt, modifications du code, scripts</li>
  </ol>
</div>

<h2>Architecture générale</h2>
<p>L'application est découpée en deux conteneurs : <b>app</b> (PHP 8.3 + Apache + extension <code>pdo_mysql</code>) et
<b>db</b> (MySQL 8.4 initialisé avec le dump fourni). Les deux images sont construites à partir du dépôt, publiées sur
Docker Hub, puis exécutées soit avec <code>docker compose</code> (poste de développement), soit dans un cluster Kubernetes
(3 réplicas de l'application derrière un Service). Un pipeline CI/CD automatise build, publication, déploiement et tests.</p>
<table>
<tr><th>Donnée persistante</th><th>Chemin dans le conteneur</th><th>Docker Compose</th><th>Kubernetes</th></tr>
<tr><td>Base de données</td><td><code>/var/lib/mysql</code></td><td>volume <code>db-data</code></td><td>PVC <code>mysql-data</code></td></tr>
<tr><td>Images des produits (uploads)</td><td><code>/var/www/html/uploads</code></td><td>volume <code>uploads</code></td><td>PVC <code>app-data</code> (subPath <code>uploads</code>)</td></tr>
<tr><td>Sessions PHP</td><td><code>/var/lib/php/sessions</code></td><td>— (un seul conteneur)</td><td>PVC <code>app-data</code> (subPath <code>sessions</code>)</td></tr>
</table>
<p>Les sessions sont placées sur le volume partagé pour que l'utilisateur reste connecté quel que soit le réplica qui
répond (sinon chaque pod aurait ses propres sessions et le load balancing déconnecterait l'utilisateur).</p>

<h2 class="new">Partie 1 — Conteneurisation avec Docker</h2>
<h3>1.1 Préparation de l'application</h3>
<ul>
<li><code>connect.php</code> lit désormais la configuration dans les variables d'environnement (<code>DB_HOST</code>,
<code>DB_PORT</code>, <code>DB_NAME</code>, <code>DB_USER</code>, <code>DB_PASSWORD</code>) avec les valeurs d'origine par défaut :
le même code tourne en local, dans Docker et dans Kubernetes.</li>
<li>Le dump <code>gestion_produits.sql</code> commençait par la ligne parasite <code>Enter password:</code> (sortie de
<code>mysqldump</code>) qui faisait échouer l'import automatique : ligne supprimée.</li>
<li>Correctif : <code>deco.php</code> n'appelait pas <code>session_start()</code>, la déconnexion ne détruisait pas la session.</li>
<li>Ajout de <code>health.php</code> (sonde de santé utilisée par Docker et Kubernetes, qui renvoie aussi la version et le nom
du conteneur/pod) et d'un pied de page « Version X — servi par &lt;pod&gt; » pour visualiser le load balancing.</li>
</ul>

<h3>1.2 Dockerfiles</h3>
<p><b>Image application</b> : base officielle <code>php:8.3-apache</code>, installation de <code>pdo_mysql</code>, copie du code.
Les images d'exemple sont gardées dans <code>/opt/uploads-seed</code> et copiées dans le volume au premier démarrage par
l'entrypoint (un volume vide, notamment un PVC Kubernetes, masquerait sinon le contenu de l'image).</p>
{code("php/Dockerfile")}
{code("php/docker/entrypoint.sh")}
{code("php/docker/php.ini")}
<p><b>Image base de données</b> : base officielle <code>mysql:8.4</code> ; le dump est placé dans
<code>/docker-entrypoint-initdb.d</code>, il est donc importé uniquement au premier démarrage (volume vide).</p>
{code("database/Dockerfile")}

<h3>1.3 Commandes de construction et de publication</h3>
{term('''# Construction locale (tag = version de l'application)
docker build --build-arg APP_VERSION=1.1.0 -t vincealvarez/gestion-produits-app:1.1.0 php/
docker build --build-arg APP_VERSION=1.1.0 -t vincealvarez/gestion-produits-db:1.1.0  database/
#   ou :  docker compose build      ou :  TAG=1.1.0 ./scripts/build.sh

# Publication multi-architecture (amd64 + arm64) sur Docker Hub
docker login -u vincealvarez
docker buildx build --platform linux/amd64,linux/arm64 --build-arg APP_VERSION=1.1.0 \\
  -t vincealvarez/gestion-produits-app:1.1.0 -t vincealvarez/gestion-produits-app:latest --push php/
docker buildx build --platform linux/amd64,linux/arm64 --build-arg APP_VERSION=1.1.0 \\
  -t vincealvarez/gestion-produits-db:1.1.0  -t vincealvarez/gestion-produits-db:latest  --push database/
#   ou :  TAG=1.1.0 EXTRA_TAGS=latest PLATFORMS=linux/amd64,linux/arm64 PUSH=1 ./scripts/build.sh''')}
<table>
<tr><th>Image publiée</th><th>Tags</th><th>URL</th></tr>
<tr><td><code>vincealvarez/gestion-produits-app</code></td><td>1.0.0, 1.1.0, latest</td><td><a href="https://hub.docker.com/r/vincealvarez/gestion-produits-app">hub.docker.com/r/vincealvarez/gestion-produits-app</a></td></tr>
<tr><td><code>vincealvarez/gestion-produits-db</code></td><td>1.0.0, 1.1.0, latest</td><td><a href="https://hub.docker.com/r/vincealvarez/gestion-produits-db">hub.docker.com/r/vincealvarez/gestion-produits-db</a></td></tr>
</table>
{img("06-dockerhub-tags.jpg", "Docker Hub : image gestion-produits-app publiée en linux/amd64 et linux/arm64")}

<h3>1.4 Docker Compose</h3>
<p>Un seul fichier lance les deux conteneurs (<code>docker compose up -d</code>). Les ports externes, la version de
l'application (tag des images), le registre et les mots de passe sont paramétrables via le fichier <code>.env</code> ou
directement en ligne de commande (<code>APP_VERSION=1.1.0 APP_EXTERNAL_PORT=9000 docker compose up -d</code>).
L'application attend que MySQL soit « healthy » avant de démarrer.</p>
{code("docker-compose.yml")}
{code(".env.example")}

<h3>1.5 Tests locaux</h3>
{term(p1)}
<div class="ok">Test de persistance : un produit avec photo a été ajouté via l'application, puis
<code>docker compose down</code> / <code>docker compose up -d</code> : le produit et sa photo étaient toujours présents
(volumes <code>db-data</code> et <code>uploads</code>).</div>
{img("01-docker-connexion.jpg", "Page de connexion — http://localhost:8080 (conteneurs Docker Compose)")}
{img("02-docker-liste-produits.jpg", "Liste des produits après connexion (admin / password) — pied de page : version 1.0.0, servie par le conteneur 951218ffd21b")}
{img("03-docker-fiche-produit.jpg", "Fiche produit avec ses images (servies depuis le volume persistant uploads)")}
{img("04-docker-modification-produit.jpg", "Formulaire de modification d'un produit")}

<h2 class="new">Partie 2 — Orchestration avec Kubernetes</h2>
<h3>2.1 Préparation du cluster</h3>
<p>Cluster local <b>Kind</b> (Kubernetes 1.37) ; le NodePort 30080 du Service est publié sur le port 8081 de la machine.
<code>kind create cluster</code> configure automatiquement <code>kubectl</code> (contexte <code>kind-gestion-produits</code>).</p>
{code("k8s/kind-config.yaml")}
{term('''brew install kind kubectl
kind create cluster --config k8s/kind-config.yaml
kubectl cluster-info --context kind-gestion-produits
kubectl apply -k k8s/                       # namespace, secret, PVC, Deployments, Services
kubectl -n gestion-produits get all,pvc''')}

<h3>2.2 Déploiement — Deployment.yaml</h3>
<p>Deux Deployments : <b>db</b> (1 réplica, stratégie <code>Recreate</code> car un seul MySQL peut utiliser le volume)
et <b>app</b> (3 réplicas, <code>RollingUpdate</code> avec <code>maxUnavailable: 0</code>). Les identifiants viennent
d'un Secret ; les sondes <i>readiness</i>/<i>liveness</i> s'appuient sur <code>health.php</code> et <code>mysqladmin ping</code>;
un hook <code>preStop</code> laisse au Service le temps de retirer un pod avant son arrêt (mises à jour sans coupure).</p>
{code("k8s/Deployment.yaml")}
<h3>Stockage persistant, Secret et namespace</h3>
{code("k8s/pvc.yaml")}
{code("k8s/secret.yaml")}
{code("k8s/kustomization.yaml")}

<h3>2.3 Service.yaml</h3>
<p>Service <code>db</code> de type ClusterIP (interne, résolu par l'application sous le nom <code>db</code>) et Service
<code>app</code> de type <b>NodePort</b> (30080) qui répartit le trafic entre les réplicas.</p>
{code("k8s/Service.yaml")}

<h3>2.4 Application déployée et load balancing</h3>
{term(p2a)}
{img("05-k8s-liste-produits.jpg", "Application servie par le cluster Kubernetes — http://localhost:8081 — version 1.1.0, servie par le pod app-7c64964b9b-pzcrl")}

<h3>2.5 Scalabilité, résilience et persistance</h3>
{term(p2b)}
<div class="ok">Scaling 3 → 5 → 3 réplicas, répartition de la charge sur tous les pods, recréation automatique d'un pod
supprimé sans aucune requête perdue, et données conservées après suppression du pod MySQL (PVC).</div>

<h2 class="new">Partie 3 — Pipeline CI/CD</h2>
<p>Pipeline <b>GitHub Actions</b> (<code>.github/workflows/ci-cd.yml</code>) déclenché à chaque <code>git push</code> sur
<code>master</code> et à chaque tag <code>vX.Y.Z</code>. Il réutilise les scripts du dépôt (<code>scripts/build.sh</code>,
<code>scripts/deploy.sh</code>, <code>scripts/smoke-test.sh</code>) : le même processus tourne en local et en CI.</p>
<ol>
<li><b>Tests</b> : <code>php -l</code> sur tous les fichiers PHP, validation des manifestes Kubernetes et de
<code>docker-compose.yml</code>.</li>
<li><b>Build &amp; push</b> : construction des images <code>app</code> et <code>db</code>, taguées avec le SHA du commit (ou la
version pour un tag Git) + <code>latest</code>, publiées sur le registre (GitHub Container Registry avec le jeton
fourni automatiquement, ou Docker Hub si le secret <code>DOCKERHUB_TOKEN</code> est défini).</li>
<li><b>Déploiement Kubernetes</b> : création d'un cluster Kind dans le runner, récupération des images publiées,
<code>kubectl apply -k</code> avec les nouveaux tags, attente du rollout.</li>
<li><b>Tests post-déploiement</b> : 3 réplicas prêts, version attendue servie, répartition de charge, connexion et session
conservée entre pods, scaling 3 → 5 → 3.</li>
</ol>
<p>Un job optionnel <code>deploy-local</code> déploie la même version sur le cluster Kind du poste de développement via un
runner auto-hébergé (activé par la variable <code>DEPLOY_LOCAL=true</code>). Une variante <b>GitLab CI</b>
(<code>.gitlab-ci.yml</code>) est également fournie.</p>
{code(".github/workflows/ci-cd.yml")}
{code("scripts/deploy.sh")}

<h3>3.1 Démonstration du pipeline en action</h3>
{run_block}
{term(RUN_LOG) if RUN_LOG else ''}
<h3>3.2 Déploiement continu sur le cluster local (rolling update sans interruption)</h3>
<p>Même script de déploiement exécuté sur le cluster Kind local pour passer de la version 1.0.0 à 1.1.0 pendant qu'une
boucle interroge l'application en continu :</p>
{term(p3)}

<h2 class="new">Annexes</h2>
<h3>Structure du dépôt</h3>
{term('''.
├── php/                      Dockerfile, docker/ (php.ini, entrypoint.sh), www/ (code de l'application)
├── database/                 Dockerfile, gestion_produits.sql
├── docker-compose.yml        .env.example
├── k8s/                      kind-config, namespace, secret, pvc, Deployment.yaml, Service.yaml, kustomization
├── scripts/                  build.sh, deploy.sh, smoke-test.sh, demo.sh
├── .github/workflows/        ci-cd.yml (GitHub Actions)
├── .gitlab-ci.yml            variante GitLab CI
└── docs/                     CICD.md, preuves/ (sorties de commandes), captures/, rapport/''')}
<h3>Variante GitLab CI</h3>
{code(".gitlab-ci.yml")}
<h3>Script de tests post-déploiement</h3>
{code("scripts/smoke-test.sh")}
<h3>Script de build</h3>
{code("scripts/build.sh")}
</body></html>"""

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(doc)
print(OUT)
