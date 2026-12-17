# Rapport de TP – CI/CD M1

Nom : Lucas

Dépôt : https://github.com/LuBoys/vincytasks

## Jour 1 – Contrôle des changements et pipeline CI

### Protection de la branche `main`

- Une pull request est obligatoire pour éviter les modifications directes sur `main`.
- Une approbation est demandée pour qu'une autre personne relise le code.
- La revue d'un propriétaire du code est requise lorsqu'un fichier a un propriétaire.
- Une approbation est annulée si du nouveau code est ajouté après la revue.
- Les conversations doivent être résolues avant la fusion pour ne pas oublier les remarques.
- La suppression de la branche et les pushs forcés sont interdits pour protéger l'historique.
- La liste de contournement est vide : aucun compte n'est prévu pour ignorer ces règles.
- Les trois contrôles CI sont obligatoires et la branche doit être à jour avant la fusion.

### Preuve du refus de push direct

GitHub a refusé le push direct vers `main` avec l'erreur `GH013` et indique qu'il faut
passer par une pull request.

![Refus du push direct vers main](captures/refus-push-direct.png)

### Ajout de la priorité aux tâches

Le champ `priority` accepte `basse`, `normale` et `haute`. Sans valeur donnée, il vaut
`normale`. Une valeur incorrecte est refusée avec le code 400.

### Pull requests, approbations et fusions

Une pull request sert à proposer les changements d'une branche vers `main`. Le relecteur
peut ajouter un commentaire et approuver la modification. Apres la revue, le merge ajoute
les changements à `main`.

- [PR n°1 : code de départ et règles](https://github.com/LuBoys/vincytasks/pull/1) :
  fusionnée avec le même commit que la PR n°2, qui contenait aussi ses changements.
  Aucune approbation séparée n'est enregistrée sur cette PR.
- [PR n°2 : priorité des tâches](https://github.com/LuBoys/vincytasks/pull/2) :
  `@khiyou` a [approuvé avec le commentaire « Test ok »](https://github.com/LuBoys/vincytasks/pull/2#pullrequestreview-6349787478),
  puis la PR a été fusionnée.
- [PR n°3 : premier pipeline](https://github.com/LuBoys/vincytasks/pull/3) :
  `@grekszadalma` a [approuvé avec le commentaire « ok for me »](https://github.com/LuBoys/vincytasks/pull/3#pullrequestreview-6349959391),
  puis la PR a été fusionnée.
- [PR n°4 : test d'échec et nouveau pipeline](https://github.com/LuBoys/vincytasks/pull/4) :
  elle regroupe le rapport, les améliorations du pipeline et le test de blocage de la fusion.
  Après correction du test, `@grekszadalma` a [approuvé la version finale](https://github.com/LuBoys/vincytasks/pull/4#pullrequestreview-6352854899),
  puis la PR a été fusionnée dans `main`.
- [PR n°6 : exercices bonus](https://github.com/LuBoys/vincytasks/pull/6) :
  `@khiyou` a [approuvé](https://github.com/LuBoys/vincytasks/pull/6#pullrequestreview-6369002101),
  puis la PR a été fusionnée dans `main`. Le [pipeline lancé sur `main`](https://github.com/LuBoys/vincytasks/actions/runs/49772819009)
  a ensuite réussi pour Ruff et les deux versions de Python.

Approbation de `@khiyou` et fusion de la PR de priorité :

![Approbation et fusion de la PR de priorité](captures/approbation-priorite.jpg)

Approbation de `@grekszadalma` et fusion de la PR du premier pipeline :

![Approbation et fusion de la PR du pipeline](captures/approbation-pipeline.jpg)

Les commits de la priorité suivent le format demandé : `feat: ajout du champ priorité`
et `test: vérifier les priorités des tâches`.

### Verification des tests dans le terminal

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

Les 17 tests passent et Ruff ne trouve pas d'erreur. Sur GitHub Actions, les 17 tests
passent aussi pour Python 3.11 et Python 3.12.

### TP 1B – Premier pipeline et test en echec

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

Capture de l'exécution en echec sur GitHub Actions :

![Pipeline GitHub Actions en échec](captures/pipeline-echec.jpg)

L'échec a été constaté environ **22 secondes après la fin du push**. Un retour rapide
permet à l'équipe de corriger le problème avant de continuer avec un test cassé.
La modification a été annulée avec `git revert` ; l'[exécution suivante](https://github.com/LuBoys/vincytasks/actions/runs/49536644882)
est revenue au vert.

![Pipeline GitHub Actions revenu au vert](captures/pipeline-succes.jpg)

### TP 1C – Deux jobs, rapports et cache

Dans le [workflow CI](.github/workflows/ci.yml), le job `lint` lance Ruff d'abord. Le job `test` dépend de
`lint` grâce à `needs: lint`, puis s'execute avec une matrice Python 3.11 et 3.12.
Les deux versions ont chacune réussi les 17 tests et produit un rapport JUnit.

Après la fusion de la PR n°4, le [pipeline sur main](https://github.com/LuBoys/vincytasks/actions/runs/49561080786)
est passé au vert. Voici les resultats relevés dans ses logs :

| Contrôle | Résultat dans les logs | Preuve GitHub |
|---|---|---|
| Ruff | `All checks passed!` | [Job Lint](https://github.com/LuBoys/vincytasks/actions/runs/49561080786/job/152600644506) |
| Python 3.11 | `17 passed in 0.17s` | [Job Python 3.11](https://github.com/LuBoys/vincytasks/actions/runs/49561080786/job/152600761277) |
| Python 3.12 | `17 passed in 0.14s` | [Job Python 3.12](https://github.com/LuBoys/vincytasks/actions/runs/49561080786/job/152600761322) |

La page de cette exécution contient aussi les deux fichiers `rapport-tests-3.11` et
`rapport-tests-3.12`, dans **Artifacts**. L'action `upload-artifact@v4` utilise
`if: always()` pour envoyer un rapport même si les tests échouent, sauf si le job est
annulé avant les tests. Le cache `pip` utilise `requirements.txt` et
`requirements-dev.txt` pour sa clé.

Capture du deuxième passage, avec les trois contrôles au vert :

![Ruff et tests Python 3.11 et 3.12 réussis sur GitHub Actions](captures/matrice-succes.jpg)

J'ai relevé la durée de l'étape d'installation des dépendances sur les executions :

| Installation des dépendances | Durée observée |
|---|---|
| Ancien pipeline sans cache, Python 3.12 | 5 secondes |
| Premier passage avec cache, Python 3.12 | 4 secondes |
| Deuxième passage avec cache, Python 3.12 | 2 secondes |
| Premier passage avec cache, Python 3.11 | 3 secondes |
| Deuxième passage avec cache, Python 3.11 | 3 secondes |

[Premier passage](https://github.com/LuBoys/vincytasks/actions/runs/49557629465/attempts/1) :
les caches sont créés. [Deuxième passage](https://github.com/LuBoys/vincytasks/actions/runs/49557629465/attempts/2) :
les logs indiquent que les caches sont retrouvés et restaurés. Sur ces passages,
l'installation de Python 3.12 est passée de 4 à 2 secondes ; celle de Python 3.11 est
restée à 3 secondes. Les durées sont arrondies à la seconde et peuvent varier.

### Controles obligatoires et badge

La règle GitHub de `main` demande les trois contrôles `Lint (ruff)`,
`Tests (Python 3.11)` et `Tests (Python 3.12)`, avec une branche à jour. Pour verifier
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
Un badge CI et l'annulation des anciennes exécutions sur une même branche ont été ajoutés.
Le badge se trouve en haut du [README](README.md) et reflète l'état du workflow sur GitHub.
Dans le workflow, `concurrency` regroupe les exécutions par branche ou pull request et
`cancel-in-progress: true` annule une execution encore en cours lorsqu'un nouveau commit arrive.

### Difficultés rencontrées

- La règle de protection devait cibler `main` pour être appliquée.
- Le code de départ a dû passer par une pull request car la protection était déjà active.
- Les relecteurs devaient accepter leur invitation pour pouvoir approuver les changements.
- Le test d'un échec annule une partie de la matrice : il faut regarder chaque job
  pour distinguer un test raté d'un job annulé.

### Bonus – Équivalent GitLab CI

Le fichier [.gitlab-ci.yml](.gitlab-ci.yml) est préparé à la racine du projet. Il
prévoit Ruff, puis les tests Python 3.11 et 3.12, un cache pip et les rapports JUnit.

| Fonction | GitHub Actions | GitLab CI |
|---|---|---|
| Fichier | `.github/workflows/ci.yml` | `.gitlab-ci.yml` |
| Déclenchement | `push` et `pull_request` vers `main` | `workflow: rules` pour le push sur la branche par défaut et la merge request vers celle-ci |
| Tâches et ordre | `jobs` et `needs: lint` | `stages`, jobs et `needs: [lint]` |
| Versions de Python | `strategy.matrix` et `setup-python` | `parallel.matrix` et une image `python` par version |
| Cache des dépendances | Cache pip de `setup-python` | `cache` et `PIP_CACHE_DIR` dans le dossier du projet |
| Rapport des tests | `upload-artifact@v4` avec `if: always()` | `artifacts` avec `when: always` et `reports: junit` |
| Annulation | `concurrency` et `cancel-in-progress` | `workflow: auto_cancel` et jobs `interruptible` |

Le projet a ensuite été importé sur [GitLab](https://gitlab.com/LuBoys/vincytasks).
L'import a repris la branche `bonus/bonus-exercice` et la [merge request GitLab n°6](https://gitlab.com/LuBoys/vincytasks/-/merge_requests/6),
avec le commit `179ac23`. Après la réussite de son pipeline, la merge request a été
fusionnée dans `main` sur GitLab avec le commit `5c4c9a10`. Sur GitHub, la PR du
bonus avait déjà été fusionnée dans `main`. Les autres modifications du jour 2 ne
sont pas automatiquement synchronisées entre les deux plateformes.

Le [pipeline GitLab n°1](https://gitlab.com/LuBoys/vincytasks/-/pipelines/3206774627)
a été lancé sur la merge request, sans envoyer de nouveau commit. Il a réussi en
**71 secondes**. Les trois jobs sont au vert :

| Job GitLab | Résultat | Preuve |
|---|---|---|
| `lint` | Ruff : `All checks passed!` | [Voir le job](https://gitlab.com/LuBoys/vincytasks/-/jobs/19030588559) |
| `test: [3.11]` | 17 tests réussis | [Voir le job](https://gitlab.com/LuBoys/vincytasks/-/jobs/19030588560) |
| `test: [3.12]` | 17 tests réussis | [Voir le job](https://gitlab.com/LuBoys/vincytasks/-/jobs/19030588561) |

GitLab a aussi reçu les deux rapports JUnit : son résumé compte **34 tests réussis**
au total, soit les mêmes 17 tests exécutés avec chaque version de Python.
Extraits des journaux des jobs :

```text
lint :          All checks passed!
test: [3.11] :  17 passed in 0.23s
test: [3.12] :  17 passed in 0.23s
```

Capture du pipeline GitLab :

![Pipeline GitLab réussi pour Ruff et les tests](captures/pipeline-gitlab.png)

Après la fusion, le [pipeline de la branche `main`](https://gitlab.com/LuBoys/vincytasks/-/pipelines/3208281727)
a également réussi : trois jobs et 34 tests exécutés au total sur les deux versions
de Python, en 1 min 17 s.

![Pipeline GitLab réussi sur main après la fusion](captures/jour2-gitlab-main.jpg)

La configuration prévoit un pipeline de merge request : il peut être relancé depuis
l'onglet **Pipelines** de celle-ci, sans envoyer un nouveau commit. Un pipeline
manuel ordinaire sur la branche utilise un autre événement et ne correspond pas aux
règles actuelles.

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

La première ligne choisit la signature SSH, la deuxième indique la clé et la
dernière signe les nouveaux commits. Le dossier `.git` n'est pas envoyé sur
GitHub. Après un redémarrage, je peux recharger la clé avec :

```bash
ssh-add ~/.ssh/id_ed25519_vincytask_signing
```

La règle `required_signatures` est active sur `main`. Le commit
[`2a9f1eb`](https://github.com/LuBoys/vincytasks/commit/2a9f1ebaaadbdf5da19777ecde7f5e3cc475456f)
est indiqué `Verified` sur GitHub et
[vérifié sur GitLab](https://gitlab.com/api/v4/projects/90382716/repository/commits/2a9f1ebaaadbdf5da19777ecde7f5e3cc475456f/signature).
Le commit [`179ac23`](https://github.com/LuBoys/vincytasks/commit/179ac2326a72c862dfbd99c5a535e7ef70df9a15)
reste indiqué [`unknown_key` sur GitLab](https://gitlab.com/api/v4/projects/90382716/repository/commits/179ac2326a72c862dfbd99c5a535e7ef70df9a15/signature) ;
la raison reste à confirmer.

![Règle des commits signés et contrôles obligatoires](captures/regles-signature-controles.jpg)

![Badge Verified du commit signé](captures/signature-commit-verified.jpg)

### Bonus – Hook avant commit

Le hook [.githooks/pre-commit](.githooks/pre-commit) lance Ruff avant le commit.
Dans un dépôt de test, un code correct a été accepté et un import inutilisé a été
refusé avec l'erreur `F401`. L'historique n'a pas changé après le refus ; la capture
originale du terminal n'a pas été prise.

Au jour 3, `pre-commit` lance aussi Gitleaks. Ruff contrôle le code du projet et
Gitleaks regarde les changements préparés pour le commit. Les tests `pytest` sont
lancés séparément et dans la CI.

## Jour 2 – Build, versionnement et déploiement continu

### TP 2A – Construction de l'image Docker

Au jour 2, le [Dockerfile](Dockerfile) utilisait deux étapes `python:3.12-slim` :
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

Le [workflow CD](.github/workflows/cd.yml) construit et publie l'image sur GHCR
pour les pushs sur `main` et les tags `v*.*.*`. La
[CI de la PR n°8](https://github.com/LuBoys/vincytasks/actions/runs/49785630970)
a réussi avec Ruff et les 17 tests sur les deux versions de Python. La
[PR n°8](https://github.com/LuBoys/vincytasks/pull/8) a été
[approuvée par @khiyou](https://github.com/LuBoys/vincytasks/pull/8#pullrequestreview-6370197990),
puis fusionnée.

Le [CD sur `main`](https://github.com/LuBoys/vincytasks/actions/runs/49786093324)
a publié l'image du commit. Le [tag `v1.0.0`](https://github.com/LuBoys/vincytasks/actions/runs/49822171732)
a ensuite publié `ghcr.io/luboys/vincytasks:1.0.0`, avec le digest :

```text
sha256:9bc5284a2e1d6441715475ef40fcd8443561aecca7febd99e44e5d49ee851f29
```

Le tag est le nom de la version ; le digest identifie précisément le contenu de
l'image.

![Construction de l'image 1.0.0 réussie sur GitHub Actions](captures/jour2-image-1-0-0-github.jpg)

### TP 2B – Environnements et création des scripts

Les environnements `recette` et `production` existent sur GitHub. Les deux autorisent
la branche `main` et les tags `v*`. La recette ne demande pas d'approbation ; la
production demande l'approbation de `@khiyou` ou `@grekszadalma` et empêche la
personne ayant déclenché le déploiement d'approuver son propre job. GitHub demande
l'accord d'une seule des personnes désignées.

Pour le point 1 de l'étape 6, j'ai créé :

- [.gitattributes](.gitattributes), pour garder les fins de ligne LF des scripts ;
- [scripts/deploy.sh](scripts/deploy.sh), qui démarre le conteneur de l'environnement ;
- [scripts/smoke-test.sh](scripts/smoke-test.sh), qui vérifie que `/health` répond avec
  la version attendue.

Le test de fumée utilise `grep -F` pour comparer la version comme du texte : un point
dans une version doit correspondre à un vrai point, pas à n'importe quel caractère.

Essai avec l'image locale ; les lignes indiquant les codes ont été affichées par la
commande de test après l'exécution des scripts :

```text
$ bash scripts/deploy.sh tp2b-test vincitasks:local
Déploiement de vincitasks:local sur tp2b-test
58b028deb8d7734412c41c9a767791fd34c4561c525e75c7c94190b12dc9b28a
$ bash scripts/smoke-test.sh 0.0.1-local
curl: (52) Empty reply from server
Version correcte : code 0
$ bash scripts/smoke-test.sh 0x0x1-local
Version inattendue : {"status":"ok","version":"0.0.1-local"}
Version incorrecte : code 1
```

La première requête a eu lieu pendant le démarrage : le script a réessayé et le
test a réussi. Le second test a bien refusé une mauvaise version. J'ai aussi simulé
une application qui ne répond pas : le script s'arrête avec le code 1. Le conteneur
de test a ensuite été supprimé.

#### Étape 6 – Transmettre l'image et préparer les déploiements

Le job `image` expose maintenant deux informations pour les jobs suivants :
`version` et `image`. La seconde contient l'adresse GHCR et le digest de l'image,
sous la forme `ghcr.io/luboys/vincytasks@sha256:...`. Si le digest manque, le job
s'arrête au lieu d'envoyer une adresse incomplète.

Le job `deploy-recette` attend la construction de l'image, se connecte à GHCR,
démarre cette image par son digest et vérifie la version avec le test de fumée.
Le job `deploy-production` attend la réussite de la recette et l'approbation de
l'environnement de production. Il effectue les mêmes opérations, puis prépare un
résumé avec l'image, la version, le commit, son auteur et la personne qui a lancé
le workflow. Chaque job de déploiement possède seulement les droits de lecture
nécessaires pour le code et les packages.

Vérifications effectuées en local :

- `actionlint` ne signale pas d'erreur dans le workflow ; Ruff et les 17 tests passent.
- La création de la référence a été simulée avec un digest d'exemple : le nom du
  dépôt est mis en minuscules et un digest vide provoque bien un code d'erreur 1.
- Le résumé de production a été généré avec des valeurs d'exemple et contient les
  informations attendues.
- Les commandes des jobs de recette et de production ont chacune démarré puis
  vérifié l'image locale par son digest. Résultat :

```text
deploy-recette : vincitasks@sha256:0d6374976005da77e5e0f9d758be36c90f3c061f7a1079efd8d34a892770ebf0
deploy-recette : {"status":"ok","version":"0.0.1-local"} ; test réussi
deploy-production : vincitasks@sha256:0d6374976005da77e5e0f9d758be36c90f3c061f7a1079efd8d34a892770ebf0
deploy-production : {"status":"ok","version":"0.0.1-local"} ; test réussi
```

Ces premiers essais utilisaient une image **locale**. Les modifications ont ensuite
été envoyées dans la [PR n°10](https://github.com/LuBoys/vincytasks/pull/10).
Sur GitHub, Ruff a réussi et les tests ont donné `25 passed` avec Python 3.11 et
`25 passed` avec Python 3.12. La PR a été approuvée puis fusionnée par @khiyou.

![Contrôles de la PR n°10 réussis](captures/jour2-controles-pr10.jpg)

![Approbation et fusion de la PR n°10](captures/jour2-pr10-fusionnee.jpg)

Après la fusion, le [pipeline de déploiement](https://github.com/LuBoys/vincytasks/actions/runs/49824219696)
a construit l'image et le job de recette a réussi, avec connexion à GHCR et test de
fumée. La capture suivante montre la production en attente d'une approbation :

![Production en attente d'approbation après une recette réussie](captures/jour2-attente-production.jpg)

Ces jobs démarrent des conteneurs temporaires sur GitHub Actions. Ils ne constituent
pas encore un déploiement sur un serveur AWS.

### TP 2C – Release et retour arrière

Le [workflow CD](.github/workflows/cd.yml) contient un job `release` qui attend la
production et ne s'exécute que pour un tag commençant par `v`. Il utilise
`gh release create` avec les notes automatiques et vérifie que le tag existe.

Le [workflow de retour arrière](.github/workflows/rollback.yml) se lance manuellement
avec un numéro comme `1.0.0`. Il utilise l'environnement `production`, vérifie le
format de la version et la disponibilité de l'image, puis exécute le déploiement et
le test de fumée. Une version mal formée ou une image inaccessible arrête le job.

Vérifications locales : les deux fichiers passent `actionlint`. Le test de la
préparation du retour arrière accepte `1.0.0`, refuse une version invalide et
s'arrête si le téléchargement de l'image est simulé en échec.

J'ai aussi simulé le passage de `1.1.0` à `1.0.0` avec deux images construites sur
mon Mac :

```text
Avant retour arrière : {"status": "ok", "version": "1.1.0"}
Page d’accueil, CSS et JavaScript : accessibles dans le conteneur
Après retour arrière : {"status": "ok", "version": "1.0.0"}
Temps local mesuré : 2.54 secondes
```

Ce temps est **une simulation locale** : il ne comprend ni GitHub ni l'approbation.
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

GitHub affiche **17 min 58 s** entre le lancement et la fin du workflow, attente de
l'approbation comprise. Le job a ensuite duré **15 s**. Ce test démarre un conteneur
temporaire sur un runner GitHub : ce n'est pas la durée de restauration d'un serveur
permanent ni la mesure d'une panne réelle.

Le TP propose `1.1.0` pour l'ajout de la priorité, mais cette fonctionnalité est déjà
sur `main` avant la création de `v1.0.0` dans notre historique. La nouvelle page
d'accueil apporte une fonctionnalité supplémentaire ; la validation plus stricte des
imports doit aussi être vérifiée pour les clients existants avant de conclure à une
compatibilité complète. Après la fusion de la PR n°10, le tag `v1.1.0` a été créé
sur le commit `cc6ed51` et envoyé sur GitHub. Son
[pipeline de publication](https://github.com/LuBoys/vincytasks/actions/runs/49825535820)
a publié l'image `ghcr.io/luboys/vincytasks:1.1.0`, puis la recette a réussi. Le digest
vérifié avec `docker buildx imagetools inspect` est
`sha256:e2d7b0b006c570e81a9f1a2120e89031a4f424e5b8780e7c04b7b6761fd3a271`.
@khiyou a approuvé la production, puis le déploiement et le test de fumée ont
réussi. Le dernier job a créé la [release GitHub v1.1.0](https://github.com/LuBoys/vincytasks/releases/tag/v1.1.0)
avec les notes générées automatiquement.

![Image 1.1.0 construite et recette réussie, production en attente](captures/jour2-version-1-1-recette.jpg)

![Pipeline 1.1.0 approuvé, production et release réussies](captures/jour2-production-release-reussie.jpg)

![Release GitHub v1.1.0](captures/jour2-release-1-1.jpg)

### Page d'accueil et préparation AWS

La page d'accueil permet d'ajouter et terminer une tâche. La recherche SQL et
l'import YAML ont été sécurisés et testés. Les tests locaux donnaient 25 succès
sur Python 3.11 et 3.12 ; Ruff et `pip-audit` passaient aussi.

![Page de VinciTasks et ajout d'une tâche en local](captures/jour2-application-locale.jpg)

J'ai étudié un déploiement AWS, puis décidé de ne pas l'utiliser : **aucune instance
n'a été créée**. Les jeux de permissions `TPVinciLightsail` et
`TPVinciCreditsLecture` ont été attribués à `tp-cicd` ; le premier permet de créer
plusieurs ressources et n'impose pas de plafond de coût. Le crédit utilisable n'a
pas pu être confirmé. Les essais de déploiement du TP restent donc ceux des
conteneurs temporaires GitHub.

### Bonus locaux du TP 2C

Le fichier [docker-compose.yml](docker-compose.yml) construit et lance l'application
en une commande, accessible uniquement depuis l'ordinateur :

```bash
docker compose up --build
```

On peut préciser une version, par exemple `APP_VERSION=2.3.0-local docker compose up --build`.
Un volume conserve la base des tâches entre les remplacements du conteneur.
Vérification faite dans un projet Compose temporaire, arrêté après le test :

```text
docker compose config : OK
Creation puis remplacement du conteneur : OK
Tache conservee dans le volume : OK
/health : {"status": "ok", "version": "2.3.0-local"}
```

L'image a aussi été reconstruite en `linux/amd64` et testée localement avec un
volume `/data` : le point `/health` répond et une tâche reste présente après le
remplacement du conteneur. L'image construite occupe 194 822 924 octets d'après
`docker image inspect`. Ce test n'est pas un déploiement AWS.

Le [manifeste Kubernetes](k8s/vincytasks.yml) décrit un `Deployment`, une mise à
jour `RollingUpdate`, une `readinessProbe` sur `/health` et un `Service` interne.
Le YAML et la cohérence des sélecteurs ont été vérifiés en local. L'image `1.1.0`
indiquée dans le manifeste est publiée ; le manifeste n'a pas été déployé sur un cluster.
La base SQLite reste temporaire et n'est pas partagée entre les pods ; ce manifeste
est une démonstration et ne garantit pas la conservation des données.

Le bonus `release-please` n'est pas encore mis en place. Il faut d'abord articuler
la création automatique du tag et de la release avec l'approbation de production.
De plus, les événements créés avec le `GITHUB_TOKEN` standard ne déclenchent pas
automatiquement les autres workflows : il faudra prévoir une authentification adaptée
pour que la CI et le déploiement s'exécutent bien.

Le déploiement AWS a été abandonné. Le retour arrière a été vérifié sur un runner
GitHub temporaire.

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

### TP 3A – Recherche de secrets

| Étape | Résultat |
|---|---|
| 1. Inventaire | Un exemple fictif trouvé dans l'historique avec Gitleaks. |
| 2. Réaction | Procédure pour une vraie clé écrite ci-dessous. |
| 3. Variables | Secrets lus depuis l'environnement ; 27 tests réussis au moment du test. |
| 4. Gitleaks | Historique analysé et faux jeton refusé par le hook. |
| 5. Workflows | Permissions réduites et actions fixées par SHA. |
| 6. Dependabot | Configuré chaque semaine ; PR à observer après la fusion dans `main`. |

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
Ils passent `actionlint` en local. La CI et Gitleaks ont aussi tourné sur la PR ;
les workflows de déploiement n'ont pas été relancés pour cette PR.

[dependabot.yml](.github/dependabot.yml) vérifie chaque semaine `pip`,
`github-actions` et `docker`. Aucune PR Dependabot n'a encore été observée.

### TP 3B – Pipeline de sécurité

| Étape | Ce qui a été fait | Résultat ou preuve |
|---|---|---|
| 7. Analyses | Ajout de Semgrep, Bandit, pip-audit et Trivy dans `security.yml` | Analyses lancées en local et sur la PR n°13. |
| 7. SBOM | Génération d'un inventaire CycloneDX de l'image | 103 composants en local ; artefact enregistré 90 jours sur GitHub. |
| 8. Contrôles | Secrets, Bandit, SCA et image rendus obligatoires sur `main` | PR bloquée : Bandit et l'analyse de l'image échouent. |

Le workflow est configuré pour se lancer lors d'une PR vers `main`, d'un push sur
`main`, chaque lundi à 6 h UTC ou manuellement. La planification et le lancement
manuel seront disponibles quand le fichier sera présent sur `main`. Les jobs sont
en parallèle. Le contrôle Semgrep n'est pas obligatoire ; Gitleaks, Bandit, l'audit
des dépendances et l'analyse de l'image sont des contrôles bloquants.

Le fichier SARIF de Semgrep est envoyé à Code scanning. J'ai utilisé
`upload-sarif` v4 au lieu de la v3 indiquée dans le TP, car GitHub annonce la fin
de la v3 en décembre 2026. Les actions ajoutées sont fixées à leur SHA.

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
a été créé même si l'analyse de l'image a échoué. GitHub indique une expiration
au 17/03/2027, soit 90 jours après sa création. Les résultats SARIF sont bien
enregistrés par GitHub pour la PR ; l'affichage complet dans Security › Code
scanning demande une connexion au compte autorisé.

La règle de `main` demande maintenant `Secrets (gitleaks)`, `bandit`, `sca` et
`image`, en plus de Ruff et des deux tests Python déjà obligatoires. La relecture
et les autres protections restent en place. La fusion est bloquée jusqu'à la
correction des contrôles rouges et l'approbation demandée. Comme le nouveau workflow
est encore dans la branche de la PR, une autre PR qui ne contient pas ce workflow
ne pourra pas produire ces nouveaux contrôles requis avant son intégration.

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

Pour les bonus, CodeQL trouve 3 alertes sur la copie ancienne et 0 sur le code
corrigé ; Semgrep en trouve 16 puis 0. Les deux outils n'analysent pas exactement
les mêmes fichiers ni les mêmes règles. La règle Semgrep `debug=True` a été testée.
Le [résumé des analyses](captures/jour3-codeql-resultats.txt) contient le détail.

Sur la [PR n°14](https://github.com/LuBoys/vincytasks/pull/14), les
[contrôles de sécurité](https://github.com/LuBoys/vincytasks/actions/runs/50072271949)
du commit `0273ae9` passent. CodeQL et Semgrep ne trouvent aucune alerte.
Ruff et les tests Python passent aussi. Le
[SBOM](https://github.com/LuBoys/vincytasks/actions/runs/50072271949/artifacts/17126290055)
est conservé 90 jours.

![Contrôles de sécurité réussis sur la PR n°14](captures/jour3-securite-pr14.jpg)

Cosign est préparé pour signer avec OIDC et vérifier avant déploiement et retour
arrière. Un [test local](captures/jour3-cosign-local.txt) avec une clé temporaire
accepte une signature valide et refuse un contenu modifié. Ce test, sans journal
de transparence, ne vérifie pas OIDC ; le workflow utilise la vérification normale.
Les anciennes images non signées seront refusées. La signature OIDC reste à
tester lors d'un prochain déploiement.

| Règle | Contrôle automatique | Où | Preuve | Limite ou suite |
|---|---|---|---|---|
| R1 Secrets | Gitleaks | Hook et job `secrets` | Hook refusé, Gitleaks vert sur PR n°14 | Exemple fictif encore dans l'historique ; une fuite peut être manquée. |
| R2 Revue | Approbation requise | Règle de `main` et environnement `production` | Réglages GitHub | Vérifier aussi l'origine des tags de déploiement. |
| R3 Vulnérabilités | pip-audit et Trivy | Jobs `sca` et `image` | Résultats locaux | Une alerte ARM reste ; Trivy ignore celles sans correctif dans la CI. |
| R4 Analyse du code | Bandit, Semgrep, CodeQL | Workflow sécurité | PR n°14 et rapports locaux | Semgrep et CodeQL ne sont pas des contrôles obligatoires. |
| R5 Image | Utilisateur non root et Trivy | Dockerfile et job `image` | Image locale testée | Le scan de PR ne garantit pas chaque image publiée par tag. |
| R6 SBOM | Génération CycloneDX | Job `image` | Artefact de la PR n°14 | À relier à chaque image réellement publiée. |
| R7 Permissions | Droits par job et secret d'environnement | Workflows et GitHub | Fichiers et réglages | Les droits restent à vérifier régulièrement. |
| R8 Exceptions | Non couverte | `.trivyignore` commenté | Validation en attente | Faire valider par le responsable et limiter à 30 jours. |
| R9 Tests dynamiques | Non couverte | Aucun job DAST | Aucune preuve | Ajouter un contrôle DAST en recette. |
| R10 Conservation | Conservation 90 jours | Réglage Actions et artefact SBOM | Réglage GitHub et artefact | Vérifier le réglage de conservation régulièrement. |

## Jour 4 – DAST, non-régression, performance du pipeline
