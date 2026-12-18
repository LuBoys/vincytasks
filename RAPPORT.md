# Rapport de TP – CI/CD M1

Nom : Lucas

Dépôt : https://github.com/LuBoys/vincytasks

## Jour 1 – Contrôle des changements et pipeline CI

### TP 1A – Protection de `main` et première PR

J’ai travaillé seul et demandé une relecture à un camarade. Le [modèle de PR](.github/pull_request_template.md) rappelle les tests à vérifier. [CODEOWNERS](.github/CODEOWNERS) indique qui doit relire les changements.

- Une pull request est obligatoire pour éviter les modifications directes sur `main`.
- Une approbation est demandée pour qu'une autre personne relise le code.
- La revue d'un propriétaire du code est requise lorsqu'un fichier a un propriétaire.
- Une approbation est annulée si du nouveau code est ajouté après la revue.
- Les conversations doivent être résolues avant la fusion pour ne pas oublier les remarques.
- La suppression de la branche et les pushs forcés sont interdits pour protéger l'historique.
- La liste de contournement est vide : aucun compte n'est prévu pour ignorer ces règles.
- La branche doit être à jour et les trois contrôles CI doivent passer pour éviter de fusionner du code qui casse les tests.

### Preuve du refus de push direct

GitHub a refusé le push direct vers `main` avec l'erreur `GH013` et indique qu'il faut
passer par une pull request.

![Refus du push direct vers main](captures/refus-push-direct.png)

### Ajout de la priorité aux tâches

Le champ `priority` accepte `basse`, `normale` et `haute`. Sans valeur donnée, il vaut
`normale`. Une valeur incorrecte est refusée avec le code 400.

### Pull requests, approbations et fusions

@khiyou a approuvé la [PR n°2 sur les priorités](https://github.com/LuBoys/vincytasks/pull/2#pullrequestreview-6349787478) et @grekszadalma la [PR n°3 sur la CI](https://github.com/LuBoys/vincytasks/pull/3#pullrequestreview-6349959391). Les deux ont été fusionnées.

![Approbation et fusion de la PR de priorité](captures/approbation-priorite.jpg)

![Approbation et fusion de la PR du pipeline](captures/approbation-pipeline.jpg)

Les commits de la priorité suivent le format demandé : `feat: ajout du champ priorité`
et `test: vérifier les priorités des tâches`.

### Vérification des tests dans le terminal

Commandes lancées en local avec Python 3.12 :

```text
$ .venv/bin/python --version
Python 3.12.16

$ .venv/bin/ruff check .
All checks passed!

$ .venv/bin/pytest -q
.................                                                        [100%]
17 passed in 0.07s
```

### TP 1B – Premier pipeline et test en échec

Le workflow se lance sur les pushs vers `main` et sur les pull requests qui visent `main`.
Il a seulement la permission `contents: read` pour lire le dépôt.

Lors de la [première exécution sans cache](https://github.com/LuBoys/vincytasks/actions/runs/49528268226),
le job a duré **16 secondes**, dont **5 secondes** pour installer les dépendances.

Pour tester le pipeline, j'ai modifié `test_health` pour qu'il attende `ko`, alors que
l'application renvoie `ok`. L'[exécution en échec](https://github.com/LuBoys/vincytasks/actions/runs/49530030955)
montre cette erreur dans les logs :

```text
AssertionError: assert 'ok' == 'ko'
```

![Pipeline GitHub Actions en échec](captures/pipeline-echec.jpg)

L'échec a été constaté environ **22 secondes après la fin du push**. Un retour rapide
permet à l'équipe de corriger le problème avant de continuer avec un test cassé.
La modification a été annulée avec `git revert` ; l'[exécution suivante](https://github.com/LuBoys/vincytasks/actions/runs/49536644882)
est revenue au vert.

![Pipeline GitHub Actions revenu au vert](captures/pipeline-succes.jpg)

### TP 1C – Deux jobs, rapports et cache

Dans le [workflow CI](.github/workflows/ci.yml), le job `lint` lance Ruff d'abord. Le job `test` dépend de
`lint` grâce à `needs: lint`, puis s'exécute avec une matrice Python 3.11 et 3.12.
Les deux versions ont chacune réussi les 17 tests et produit un rapport JUnit.

Après la fusion de la PR n°4, [les trois contrôles ont réussi](https://github.com/LuBoys/vincytasks/actions/runs/49561080786).
GitHub conserve les deux rapports JUnit même en cas d’échec grâce à `if: always()`.

![Ruff et tests Python 3.11 et 3.12 réussis sur GitHub Actions](captures/matrice-succes.jpg)

Temps de `pip install` relevés dans les logs.

| Python | Sans cache | [Premier passage](https://github.com/LuBoys/vincytasks/actions/runs/49557629465/attempts/1) | [Deuxième passage](https://github.com/LuBoys/vincytasks/actions/runs/49557629465/attempts/2) |
|---|---:|---:|---:|
| 3.12 | 5 s | 4 s | 2 s |
| 3.11 | Non mesuré | 3 s | 3 s |

Le premier passage crée le cache et le deuxième le réutilise. J’ai gagné 2 secondes sur Python 3.12 entre les deux passages. Sur 3.11, je n’ai vu aucune différence.

### Contrôles obligatoires et badge

La règle GitHub de `main` demande les trois contrôles `Lint (ruff)`,
`Tests (Python 3.11)` et `Tests (Python 3.12)`, avec une branche à jour. Pour vérifier
le blocage, j'ai de nouveau changé temporairement le résultat attendu de `test_health`
de `ok` à `ko`. [Cette exécution](https://github.com/LuBoys/vincytasks/actions/runs/49558325333)
a échoué en Python 3.12 ; Python 3.11 a été annulé automatiquement par la matrice,
et Ruff est resté au vert. Le rapport `rapport-tests-3.12` a bien été conservé : il
contient 17 tests, dont 1 en échec.

![Matrice GitHub Actions avec un test en échec](captures/matrice-echec.jpg)

La PR avait reçu une approbation, mais le bouton **Merge pull request** restait grisé
car les contrôles obligatoires n'étaient pas tous réussis :

![Approbation présente et fusion bloquée par les contrôles](captures/fusion-bloquee.jpg)

J'ai ensuite annulé le changement du test avec `git revert` pour remettre `ok`.
L'approbation précédente a été annulée par GitHub après le nouveau commit ;
`@grekszadalma` a ensuite approuvé la version corrigée avant sa fusion.
Le badge du [README](README.md) montre le résultat de la CI. Avec `cancel-in-progress: true`, un nouveau push annule le test en cours sur la même branche.

### Bonus – Équivalent GitLab CI

J’ai repris la CI dans [.gitlab-ci.yml](.gitlab-ci.yml). Les deux pipelines lancent Ruff avant les tests.

| Fonction | GitHub Actions | GitLab CI |
|---|---|---|
| Fichier | `.github/workflows/ci.yml` | `.gitlab-ci.yml` |
| Déclenchement | `push` et `pull_request` vers `main` | `workflow: rules` pour le push sur la branche par défaut et la merge request vers celle-ci |
| Tâches et ordre | `jobs` et `needs: lint` | `stages`, jobs et `needs: [lint]` |
| Versions de Python | `strategy.matrix` et `setup-python` | `parallel.matrix` et une image `python` par version |
| Cache des dépendances | Cache pip de `setup-python` | `cache` et `PIP_CACHE_DIR` dans le dossier du projet |
| Rapport des tests | `upload-artifact@v4` avec `if: always()` | `artifacts` avec `when: always` et `reports: junit` |
| Annulation | `concurrency` et `cancel-in-progress` | `workflow: auto_cancel` et jobs `interruptible` |

Le [pipeline GitLab](https://gitlab.com/LuBoys/vincytasks/-/pipelines/3206774627) a réussi en **71 secondes** sur la [merge request n°6](https://gitlab.com/LuBoys/vincytasks/-/merge_requests/6).

Ruff a réussi et les 17 tests sont passés sur chacune des deux versions de Python.

![Pipeline GitLab réussi pour Ruff et les tests](captures/pipeline-gitlab.png)

Le [pipeline sur main](https://gitlab.com/LuBoys/vincytasks/-/pipelines/3208281727) a aussi réussi. [Voir la capture](captures/jour2-gitlab-main.jpg).

### Bonus – Signature SSH des commits

J'ai créé une clé SSH `ed25519` dédiée au TP. La clé privée reste sur mon Mac,
protégée par une phrase secrète. J'ai ajouté la clé publique sur GitHub et GitLab
pour qu'ils puissent vérifier mes commits.

La configuration est locale à cette copie du dépôt, dans `.git/config` :

```bash
git config --local gpg.format ssh
git config --local user.signingkey ~/.ssh/id_ed25519_vincytask_signing.pub
git config --local commit.gpgsign true
```

La règle `required_signatures` est active sur `main`. Le commit
[`2a9f1eb`](https://github.com/LuBoys/vincytasks/commit/2a9f1ebaaadbdf5da19777ecde7f5e3cc475456f)
est indiqué `Verified` sur GitHub et
[vérifié sur GitLab](https://gitlab.com/api/v4/projects/90382716/repository/commits/2a9f1ebaaadbdf5da19777ecde7f5e3cc475456f/signature).

![Règle des commits signés et contrôles obligatoires](captures/regles-signature-controles.jpg)

![Badge Verified du commit signé](captures/signature-commit-verified.jpg)

### Bonus – Hook avant commit

Dans un dépôt de test, j’ai essayé de faire un commit avec un import inutilisé. Le [hook Ruff](.githooks/pre-commit) a refusé le commit avec l’erreur `F401`.

![Sortie enregistrée du hook Ruff](captures/bonus-jour1.jpg)

## Jour 2 – Build, versionnement et déploiement continu

### TP 2A – Construction de l'image Docker

Au jour 2, le [Dockerfile de la version 1.1.0](https://github.com/LuBoys/vincytasks/blob/v1.1.0/Dockerfile) utilisait deux étapes `python:3.12-slim` :
la première installait les dépendances, la seconde gardait le code nécessaire.
Au jour 3, la base a été remplacée par Alpine pour corriger les alertes Trivy.
`.dockerignore` exclut notamment `.git`, `.venv`, les tests et les bases SQLite.

L'application tourne avec Gunicorn sur le port 8000, sans être root. La version
vient de `APP_VERSION` et le `HEALTHCHECK` interroge `/health`. Essai du jour 2 :

```text
$ docker build --build-arg APP_VERSION=0.0.1-local -t vincitasks:local .
$ docker run -d --name vt -p 127.0.0.1:8000:8000 vincitasks:local
$ curl http://127.0.0.1:8000/health
{"status":"ok","version":"0.0.1-local"}
$ docker exec vt id
uid=10001(appuser) gid=10001(appgroup)
```

La base a été créée dans `/tmp`, une tâche a été ajoutée et le conteneur est passé
`healthy`. Sans `--build-arg`, `/health` donnait `0.1.0` ; avec
`APP_VERSION=2.0.0`, il donnait `2.0.0`.

Comparaison faite sur mon Mac `linux/arm64` :

| Base utilisée au jour 2 | Taille de l'image construite |
|---|---:|
| `python:3.12-slim` | 220 MB |
| `python:3.12` | 1,64 GB |

Le [workflow CD](.github/workflows/cd.yml) publie l’image sur GHCR pour les pushs sur `main` et les tags `v*.*.*`.

Le [CD sur `main`](https://github.com/LuBoys/vincytasks/actions/runs/49786093324)
a publié l'image du commit. Le [tag `v1.0.0`](https://github.com/LuBoys/vincytasks/actions/runs/49822171732)
a ensuite publié `ghcr.io/luboys/vincytasks:1.0.0`, avec le digest :

```text
sha256:9bc5284a2e1d6441715475ef40fcd8443561aecca7febd99e44e5d49ee851f29
```

Le tag donne un nom à une version et peut changer de cible. Le digest identifie le contenu exact de l’image.

![Construction de l'image 1.0.0 réussie sur GitHub Actions](captures/jour2-image-1-0-0-github.jpg)

### TP 2B – Environnements et création des scripts

Les environnements `recette` et `production` existent sur GitHub. Les deux autorisent
la branche `main` et les tags `v*`. La recette ne demande pas d'approbation ; la
production demande l'approbation de `@khiyou` ou `@grekszadalma` et empêche la
personne ayant déclenché le déploiement d'approuver son propre job. GitHub demande
l'accord d'une seule des personnes désignées.

En recette, [deploy.sh](scripts/deploy.sh) démarre l’image par son digest. Ensuite, [smoke-test.sh](scripts/smoke-test.sh) compare la version de `/health` à celle attendue. Après approbation, la production reprend la même image et refait le test.

[Contrôles de la PR n°10](captures/jour2-controles-pr10.jpg) · [Approbation et fusion](captures/jour2-pr10-fusionnee.jpg)

Après la fusion, le [pipeline de déploiement](https://github.com/LuBoys/vincytasks/actions/runs/49824219696)
a construit l'image et le job de recette a réussi, avec connexion à GHCR et test de
fumée. La capture suivante montre la production en attente d'une approbation :

![Production en attente d'approbation après une recette réussie](captures/jour2-attente-production.jpg)

Ces conteneurs tournent le temps du job GitHub Actions.

### TP 2C – Release et retour arrière

Le [workflow CD](.github/workflows/cd.yml) contient un job `release` qui attend la
production et ne s'exécute que pour un tag commençant par `v`. Il utilise
`gh release create` avec les notes automatiques et vérifie que le tag existe.

Le TP demande `1.1.0` pour la priorité. Ce serait une version mineure car les anciennes requêtes fonctionnent encore grâce à la valeur par défaut `normale`. Dans mon dépôt, cette option existait déjà dans `1.0.0`.

Après l’accord de @khiyou, le [job de production](https://github.com/LuBoys/vincytasks/actions/runs/49825535820/job/153519961290) a démarré l’image et vérifié la version. Le [pipeline](https://github.com/LuBoys/vincytasks/actions/runs/49825535820) a ensuite créé la [release v1.1.0](https://github.com/LuBoys/vincytasks/releases/tag/v1.1.0).

| Résumé du déploiement | Valeur |
|---|---|
| Image | `ghcr.io/luboys/vincytasks:1.1.0` |
| Digest utilisé | `sha256:e2d7b0b006c570e81a9f1a2120e89031a4f424e5b8780e7c04b7b6761fd3a271` |
| Commit et auteur | [cc6ed51](https://github.com/LuBoys/vincytasks/commit/cc6ed51) par @khiyou |

![Image 1.1.0 construite et recette réussie, production en attente](captures/jour2-version-1-1-recette.jpg)

![Pipeline 1.1.0 approuvé, production et release réussies](captures/jour2-production-release-reussie.jpg)

![Release GitHub v1.1.0](captures/jour2-release-1-1.jpg)

#### Retour de 1.1.0 à 1.0.0

Le [workflow de retour arrière](.github/workflows/rollback.yml) se lance manuellement
avec un numéro comme `1.0.0`. Il utilise l'environnement `production`, vérifie le
format de la version et la disponibilité de l'image, puis exécute le déploiement et
le test de fumée. Une version mal formée ou une image inaccessible arrête le job.

Pour réduire une durée de restauration, on pourrait garder l'image précédente déjà
disponible et prévenir le relecteur dès que la décision de revenir en arrière est prise.

Le [workflow de retour arrière](https://github.com/LuBoys/vincytasks/actions/runs/49826142596)
a ensuite été lancé avec la version `1.0.0`. La première capture montre l'attente de
l'approbation de production :

![Retour arrière en attente d'approbation](captures/jour2-retour-attente.jpg)

@khiyou a approuvé le retour arrière. GitHub a téléchargé l'image
`ghcr.io/luboys/vincytasks:1.0.0`, démarré le conteneur puis vérifié la version
avec le test de fumée. Le workflow s'est terminé en succès.

![Retour arrière approuvé et réussi sur GitHub](captures/jour2-retour-reussi.jpg)

![Étapes de téléchargement et de vérification du retour arrière](captures/jour2-retour-etapes.jpg)

Le retour arrière a pris **17 min 58 s** au total, dont **15 s** pour le job. L’attente de validation explique l’essentiel du délai. Le test utilisait un conteneur temporaire sur GitHub Actions.

### Bonus – Docker Compose et Kubernetes

J’ai lancé [Docker Compose](docker-compose.yml) avec `docker compose up --build`. Pour le test, j’ai choisi le port local 18763 et la version `2.3.0-local`. La route `/health` renvoie bien cette version.

Dans le [manifeste Kubernetes](k8s/vincytasks.yml), le `Deployment` utilise `RollingUpdate` et vérifie `/health` avant de recevoir du trafic. J’ai vérifié les ports et les sélecteurs du `Service` en local, sans déployer sur un cluster.

![Sortie de Compose, réponse de health et extrait du manifeste](captures/bonus-jour2.jpg)

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

### TP 3A – Recherche de secrets

#### 1. Inventaire

| Fichier et ligne | Règle | Résultat | Justification |
|---|---|---|---|
| `app/config.py:10`, commit `f90a587` | `generic-api-key` | Exemple fictif | Valeur fournie par le professeur, retirée du code actuel mais présente dans l'historique. |

Gitleaks trouvait un signalement avant l'exception et zéro après. Bandit trouvait
2 alertes `B105` dans une copie de l'ancien fichier ; avant la correction 3C, il
signalait aussi `B104` dans `wsgi.py`. Les outils ne donnent pas la même liste :
Gitleaks cherche aussi dans l'historique, Bandit analyse les fichiers Python donnés.

#### 2. Si la clé avait été réelle

1. La révoquer sans attendre, au plus tard sous 24 h, puis créer une nouvelle clé
   avec les droits nécessaires.
2. Prévenir le propriétaire du service, l'équipe et le responsable sécurité sans
   recopier le secret.
3. Vérifier les journaux pour chercher un usage anormal.
4. Mettre la nouvelle clé dans un gestionnaire de secrets et relancer les contrôles.
5. Envisager de réécrire l'historique avec l'équipe : cela demande de resynchroniser
   les clones, ne nettoie pas automatiquement les copies et ne remplace pas la révocation.

#### 3. Variables d'environnement

Dans [app/config.py](app/config.py), les trois valeurs utilisent `os.environ.get`.
`SECRET_KEY` a été ajoutée à l'environnement GitHub `production` et est passée au
conteneur par [deploy.sh](scripts/deploy.sh). Le passage a été testé en local sans
afficher la clé ; 27 tests passaient sur Python 3.11 et 3.12.

#### 4. Gitleaks et hook

[.gitleaksignore](.gitleaksignore) ignore uniquement l'empreinte de l'exemple
fictif confirmé le 17/12/2026 : il n'y avait pas de vraie clé à révoquer. Elle reste
visible dans l'historique et une nouvelle fuite reste détectable.

Le [workflow sécurité](.github/workflows/security.yml) récupère l'historique avec
`fetch-depth: 0`. Comme l'action peut ne scanner que les commits de la PR, une étape
`gitleaks git --log-opts='--all'` vérifie tout l'historique. La version v3 est
utilisée à la place de la v2 ancienne indiquée dans le TP.

Avec [.pre-commit-config.yaml](.pre-commit-config.yaml), Ruff et Gitleaks se lancent
avant le commit. Dans un dépôt temporaire, un faux jeton a été refusé et l'historique
n'a pas changé. La [sortie enregistrée](captures/jour3-hook-sortie.txt) et la capture
ci-dessous montrent ce résultat ; la capture montre le fichier, pas le terminal au
moment du test. Secret scanning et Push protection étaient déjà activés sur GitHub.

![Sortie enregistrée du test du hook](captures/jour3-hook-preuve.jpg)

#### 5. Workflows et 6. Dependabot

Les workflows utilisent `permissions: {}` puis les droits utiles par job,
`persist-credentials: false` et les SHA complets pour `checkout` et `setup-python`.
Les workflows passent `actionlint` en local.

[Dependabot](.github/dependabot.yml) vérifie chaque semaine les dépendances Python, les actions GitHub et Docker.
J’ai relevé huit PR ouvertes, de la [n°15](https://github.com/LuBoys/vincytasks/pull/15) à la [n°22](https://github.com/LuBoys/vincytasks/pull/22), dont une pour [PyYAML](https://github.com/LuBoys/vincytasks/pull/16).

### TP 3B – Pipeline de sécurité

Le [workflow sécurité](.github/workflows/security.yml) lance les analyses en parallèle sur les PR vers `main`, les pushs sur `main`, le lundi à 6 h UTC ou sur demande.
Semgrep envoie son rapport SARIF à Code scanning sans bloquer la fusion. L’inventaire local de l’image (SBOM) comptait 103 composants.

#### Résultats avant les corrections 3C

En local le 17/12/2026 : 27 tests par version Python, Ruff et pip-audit réussis ;
Bandit a trouvé 1 alerte, Semgrep 13 avertissements et Trivy 11 signalements HIGH.
Le SBOM local contenait 103 composants.

| Outil | Règle | Fichier et lignes | Sévérité / constat |
|---|---|---|---|
| Bandit | `B104` | `wsgi.py:6` | MEDIUM : le serveur de développement écoute sur toutes les interfaces. |
| Semgrep | `avoid_app_run_with_bad_host` | `wsgi.py:6` | warning : même point signalé sur l'adresse d'écoute. |
| Semgrep | `dependabot-missing-cooldown` | `.github/dependabot.yml:3, 7, 11` | warning : délai d'attente absent pour les trois écosystèmes. |
| Semgrep | `github-actions-mutable-action-tag` | `.github/workflows/cd.yml:27, 30, 38, 47, 85, 116` ; `ci.yml:51` ; `rollback.yml:28` | warning : huit actions utilisent un tag au lieu d'un SHA complet. |
| Semgrep | `allow-privilege-escalation-no-securitycontext` | `k8s/vincytasks.yml:21` | warning : réglage de sécurité du conteneur Kubernetes à vérifier. |

Trivy a trouvé les signalements suivants dans l'image locale basée sur
`python:3.12-slim` utilisée à cette étape, pas dans les fichiers Python :

| CVE | Paquets concernés dans l'image | Version installée → corrigée | Sévérité |
|---|---|---|---|
| `CVE-2026-136270` | `libc-bin`, `libc6` | `2.41-12+deb13u5` → `2.41-12+deb13u6` | HIGH |
| `CVE-2026-107494` | `libssl3t64`, `openssl`, `openssl-provider-legacy` | `3.5.9-1~deb13u1` → `3.5.10-1~deb13u1` | HIGH |
| `CVE-2026-124709` | `libssl3t64`, `openssl`, `openssl-provider-legacy` | `3.5.9-1~deb13u1` → `3.5.10-1~deb13u1` | HIGH |
| `CVE-2026-124851` | `libzstd1` | `1.5.7+dfsg-1` → `1.5.7+dfsg-1+deb13u1` | HIGH |
| `CVE-2026-150246` | `login.defs`, `passwd` | `1:4.17.4-2` → `1:4.17.5-0+deb13u1` | HIGH |

#### Vérification sur GitHub

J'ai ouvert la [PR n°13](https://github.com/LuBoys/vincytasks/pull/13) en brouillon.
Sur la [première exécution de sécurité](https://github.com/LuBoys/vincytasks/actions/runs/50032467943),
pour le commit `e2a4aaa`, on voit :

| Contrôle | Résultat sur GitHub |
|---|---|
| Ruff, tests Python 3.11 et 3.12 | Réussis. |
| Secrets (Gitleaks) | Réussi, avec vérification de l'historique. |
| Semgrep | Analyse et envoi SARIF réussis ; 13 avertissements dans Code scanning pour la PR. |
| SCA | pip-audit et Trivy sur les fichiers réussis. |
| Bandit | Échec : `B104` dans `wsgi.py:6`, sévérité MEDIUM. |
| Image Trivy | Échec : 11 signalements HIGH, listés dans le tableau ci-dessus. |

Le [SBOM CycloneDX](https://github.com/LuBoys/vincytasks/actions/runs/50032467943/artifacts/17105281322)
a été créé malgré l’échec du scan. GitHub le conserve 90 jours.

Sur `main`, Gitleaks, Bandit, SCA et le scan de l’image sont obligatoires en plus de Ruff et des deux tests Python.
La [PR n°13](https://github.com/LuBoys/vincytasks/pull/13) était donc bloquée.

![CI de la PR n°13 : Ruff et les deux versions de Python réussis](captures/jour3-ci-pr13.jpg)

![Analyses de sécurité de la PR n°13 : Bandit et image en échec](captures/jour3-securite-pr13.jpg)

![SBOM enregistré comme artefact GitHub](captures/jour3-sbom-pr13.jpg)

### TP 3C – Corrections et conformité

| Étape | Travail réalisé |
|---|---|
| 9. Code et tests | `debug=False` et écoute sur `127.0.0.1`. Tests de sécurité regroupés dans `tests/test_security.py`. Actions fixées par SHA, délai Dependabot et sécurité Kubernetes ajoutés après les alertes Semgrep. |
| 10. Dépendances | `pip-audit` ne trouve rien dans `requirements.txt`. L'image est passée à Python Alpine et ses paquets sont mis à jour. |
| 11. Exception | Le risque ARM est noté dans `.trivyignore`, en commentaire et sans masquer l'alerte. Validation du responsable sécurité en attente. |
| 12. PSSI | Matrice des règles R1 à R10 ci-dessous. |

Pour les tests SQL et YAML, j'ai rejoué les tests existants dans une copie avec
`routes.py` du commit `d7333b2` : ils échouent sur cet ancien fichier et passent
sur le code déjà corrigé au jour 2. Les deux tests du serveur échouent avant la
correction puis passent après. Le [détail des sorties](captures/jour3-tests-securite.txt)
est conservé.

```text
Python 3.11 et 3.12 : 31 tests réussis chacun
Ruff et Bandit : OK
pip-audit : aucune vulnérabilité connue
Semgrep : 0 alerte sur le code et les configurations analysés
Trivy image amd64 : 0 alerte HIGH/CRITICAL, sans filtre des correctifs
```

Sur mon Mac ARM, Trivy trouve encore `CVE-2026-119586` dans `sqlite-libs` : le
correctif annoncé n'est pas encore disponible dans le dépôt Alpine pour cette
architecture au moment du test. Le scan local ne l'ignore pas ; il faudra le
revérifier. La CI ignore les alertes sans correctif. Le
[résumé Trivy](captures/jour3-trivy-local.txt) montre les deux architectures.

![Sorties des tests de sécurité avant et après correction](captures/jour3-tests-securite.jpg)

Sur la [PR n°14](https://github.com/LuBoys/vincytasks/pull/14), les
[contrôles de sécurité](https://github.com/LuBoys/vincytasks/actions/runs/50072271949)
du commit `0273ae9` passent. CodeQL et Semgrep ne trouvent aucune alerte.
Ruff et les tests Python passent aussi. Le
[SBOM](https://github.com/LuBoys/vincytasks/actions/runs/50072271949/artifacts/17126290055)
est conservé 90 jours.

![Contrôles de sécurité réussis sur la PR n°14](captures/jour3-securite-pr14.jpg)

#### Matrice de conformité PSSI

| Règle | Contrôle automatique | Où | Preuve | Limite ou suite |
|---|---|---|---|---|
| R1 Secrets | Gitleaks | Hook et job `secrets` | Hook refusé, Gitleaks vert sur PR n°14 | Exemple fictif encore dans l'historique ; une fuite peut être manquée. |
| R2 Revue | Approbation requise | Règle de `main` et environnement `production` | Réglages GitHub | Vérifier aussi l'origine des tags de déploiement. |
| R3 Vulnérabilités | pip-audit et Trivy | Jobs `sca` et `image` | Résultats locaux | Une alerte ARM reste ; Trivy ignore celles sans correctif dans la CI. |
| R4 Analyse du code | Bandit, Semgrep, CodeQL | Workflow sécurité | PR n°14 et rapports locaux | Semgrep et CodeQL ne sont pas des contrôles obligatoires. |
| R5 Image | Utilisateur non root et Trivy | Dockerfile et job `image` | Image locale testée | Le CD peut publier une image avant la fin du scan. |
| R6 SBOM | Génération CycloneDX | Job `image` | Artefact de la PR n°14 | Le SBOM décrit l’image de test. Il manque un SBOM par version publiée. |
| R7 Permissions | Droits par job et secret d'environnement | Workflows et GitHub | Fichiers et réglages | Les droits restent à vérifier régulièrement. |
| R8 Exceptions | Non couverte | `.trivyignore` commenté | Validation en attente | Faire valider par le responsable et limiter à 30 jours. |
| R9 Tests dynamiques | Non couverte | Aucun job DAST | Aucune preuve | Ajouter un contrôle DAST en recette. |
| R10 Conservation | Conservation 90 jours | Réglage Actions et artefact SBOM | Réglage GitHub et artefact | Vérifier le réglage de conservation régulièrement. |

#### Bonus – CodeQL, Semgrep et Cosign

| Analyse locale | Ancienne copie | Après correction |
|---|---:|---:|
| CodeQL (`security-extended`) | 3 alertes | 0 |
| Semgrep | 16 alertes | 0 |

CodeQL a signalé la recherche SQL, le mode debug et l’import YAML. Semgrep a aussi analysé les fichiers de configuration. [Détail des résultats](captures/jour3-codeql-resultats.txt).

J’ai testé [ma règle Semgrep](.semgrep/debug.yml) sur deux versions de `wsgi.py`. Seule la copie de `v1.1.0`, appelée `ancien.py`, a déclenché l’alerte `debug=True`.

[Cosign a signé l’image avec OIDC](https://github.com/LuBoys/vincytasks/actions/runs/50089061635). La vérification a réussi avant le démarrage en recette. Le [test local](captures/jour3-cosign-local.txt) a aussi rejeté un fichier modifié.

![Extraits des résultats de Semgrep et de GitHub CLI](captures/bonus-jour3.jpg)

## Jour 4 – DAST et performance

### Étape 1 – DAST avec ZAP

ZAP est un outil qui teste le site pendant qu’il fonctionne. Il envoie des demandes au site et regarde ses réponses pour trouver des problèmes de sécurité.

Dans le workflow, Docker construit et démarre VinciTasks sur la machine temporaire de GitHub. Le workflow attend que `/health` réponde, puis envoie une demande `POST /tasks` pour créer une tâche de test. ZAP peut alors analyser l’application.


Le [workflow DAST](.github/workflows/dast.yml) démarre une recette temporaire après un CD réussi. Il crée une tâche, puis ZAP analyse `/tasks`. Le lancement manuel est aussi possible. Les rapports HTML et JSON sont archivés par GitHub Actions.

Les règles viennent de [zap-rules.tsv](zap-rules.tsv).

| Règle | Choix | Pourquoi |
|---|---|---|
| 10021 | FAIL | Sans `nosniff`, le navigateur peut interpréter un contenu avec un mauvais type. |
| 10038 | WARN | La politique CSP limite les sources autorisées. À vérifier avant de la rendre bloquante. |
| 10049 | IGNORE | Une réponse non stockable n’est pas une faille à bloquer. Le cache sera vérifié à l’étape 2. |

En local, ZAP a terminé avec **0 FAIL, 4 WARN, 1 IGNORE et 63 PASS**. Les [rapports HTML](captures/jour4-zap-rapport.html) et [JSON](captures/jour4-zap-rapport.json) viennent de ce scan. Le spider a aussi visité la page d’accueil.

| Alerte observée | Décision | Justification |
|---|---|---|
| 10055 CSP | WARN | Une directive manque. À corriger pour limiter les sources. |
| 90004 COEP, COOP, CORP | WARN | Les en-têtes d’isolation sont absents. Vérifier les besoins de la page. |
| 10063 Permissions Policy | WARN | Les permissions du navigateur ne sont pas limitées. |
| 10031 Attribut HTML contrôlable | WARN | Vérifier l’échappement des données affichées. |
| 10049 Cache | IGNORE | Le stockage en cache seul ne prouve pas une faille. |

La règle 10021 reste en FAIL si l’en-tête `nosniff` manque. La règle 10038 reste en WARN pour la CSP absente. La PSSI R9 demande un scan avant production. Le workflow GitHub reste à lancer sur le dépôt pour vérifier son déclenchement et l’archive.

### Étape 2 – En-têtes de sécurité

Les en-têtes `nosniff` et CSP existaient déjà dans [app/__init__.py](app/__init__.py). J’ai ajouté `Cache-Control: no-store` et mis `default-src 'none'` dans la CSP. Les scripts et styles du site restent autorisés.

Les [tests des en-têtes](tests/test_en_tetes.py) passent sur quatre routes, dont une réponse 404. Les 35 tests du projet et Ruff passent en local.

Le nouveau [rapport ZAP HTML](captures/jour4-zap-entetes.html) et le [JSON](captures/jour4-zap-entetes.json) donnent **0 FAIL, 4 WARN, 1 IGNORE et 63 PASS**. Les avertissements restants concernent la CSP, les en-têtes d’isolation, les permissions et un attribut HTML à vérifier.

### Étape 3 – Comprendre le marqueur du test IAST

Un marqueur est un texte spécial comme `ZZTAINTZZ`. Le test fourni envoie ce texte comme donnée de test. Une sonde regarde les requêtes SQL. Si le marqueur se retrouve dans le texte de la requête SQL, elle signale un risque. Quand la valeur est passée séparément comme paramètre, la sonde ne signale rien.

Le [test fourni](tests/test_iast.py) a été ajouté. Sur une copie avec les anciennes routes, la recherche échoue. Sur le code actuel, les trois tests IAST passent. Les 38 tests du projet et Ruff passent aussi.

![Test IAST sur les anciennes routes](captures/jour4-iast-ancien.png)

![Tests IAST et en-têtes réussis](captures/jour4-tests-ok.png)

### Étape 4 – Performance du pipeline

| Workflow | Durée avant | Optimisation | Durée après sur GitHub |
|---|---|---|---|
| CI | [48 s](https://github.com/LuBoys/vincytasks/actions/runs/50272947101) | Aucune | À mesurer |
| Sécurité | [56 s](https://github.com/LuBoys/vincytasks/actions/runs/50272947161) | Annuler les anciennes analyses de la même branche | À mesurer |
| CD | [15 min 02 s](https://github.com/LuBoys/vincytasks/actions/runs/49826981507) | Cache Docker déjà présent | À mesurer |
| DAST | Non disponible sur la branche principale | Cache Docker et limite de 30 min | À mesurer |

Les durées sont calculées entre le début et la dernière mise à jour des exécutions retenues. Elles peuvent inclure une attente d’approbation. Le workflow DAST utilise un cache Docker pour éviter de reconstruire les mêmes couches. La sécurité annule une ancienne exécution si une nouvelle démarre sur la même branche.

En local, une construction sans cache a pris 31,2 s, puis 3,7 s avec cache, soit 27,5 s de moins. Le test utilise un cache local Buildx. Les durées GitHub après modification restent à mesurer après lancement.

![Durées de la mesure Docker locale](captures/jour4-cache-durees.png)

### Étape 5 – Indicateurs DORA et SLO

La commande `python scripts/dora.py --jours 7` utilise GitHub CLI pour lire les exécutions du dépôt. La sortie du 18 décembre est conservée [ici](captures/jour4-dora-sortie.txt).

![Sortie du script DORA dans le terminal](captures/jour4-resultat-dora.png)

Le script compte 6 CD réussis, soit 0,86 par jour. Le délai médian est d’environ 11,9 min. Il affiche 17 % d’échecs avec 1 rollback de 18 min. Sur 48 CI, la médiane est de 0,6 min, le p95 de 1,1 min et le taux de succès de 96 %. Le SLO de 10 min est respecté.

Un CD réussi ne prouve pas toujours qu’une version a été livrée à des utilisateurs. Un rollback de test est compté comme un échec. La durée du rollback ne mesure pas toute la durée de l’incident. Sept jours donnent aussi peu de recul. Pour une vraie équipe, il faudrait compter les mises en production réelles, relier les incidents aux versions et suivre le SLO sur une période plus longue.

### Étape 6 – Analyse d’un échec réel

Le [job Bandit en échec](https://github.com/LuBoys/vincytasks/actions/runs/50033475406/job/154236959080) du workflow Sécurité a signalé B104 dans `wsgi.py`, ligne 6. Le job image a aussi échoué dans cette exécution. Nous analysons Bandit ici. [Extrait du journal](captures/jour4-bandit-erreur.txt).

![Job Bandit en échec sur GitHub](captures/jour4-bandit-echec-github.png)

Les cinq pourquoi

1. Pourquoi le job échoue ? Bandit signale B104 et renvoie le code 1.
2. Pourquoi B104 ? Le serveur écoute sur toutes les interfaces réseau.
3. Pourquoi ? Le serveur de développement utilise `host="0.0.0.0"`.
4. Pourquoi ce réglage pose problème ? Le serveur de développement est exposé sur le réseau et `debug=True` est aussi activé.
5. Pourquoi cela a-t-il pu rester ? Les tests de départ ne vérifiaient pas ces deux options.

Le composant en cause était la configuration de `wsgi.py`. Le [commit de correction](https://github.com/LuBoys/vincytasks/commit/0aa8fdb56203a633d29310b74b2943a4246a9b0e) limite le serveur à `127.0.0.1` et met `debug=False`. Les tests de `tests/test_security.py` vérifient ces options. Les 6 tests de ce fichier passent en local.

![Job Bandit réussi sur GitHub](captures/jour4-bandit-corrige-github.png)

Le [job Bandit après correction](https://github.com/LuBoys/vincytasks/actions/runs/50089061619/job/154430027972) réussit. La raison historique du choix initial du réglage réseau reste inconnue.
