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

Une signature permet à GitHub de vérifier qu'un commit a été signé avec ma clé.
J'ai créé une clé SSH `ed25519` dédiée au TP avec une phrase secrète. Elle est
différente d'une clé utilisée pour se connecter à GitHub.

#### Où se trouvent la clé et les réglages ?

Sur mon Mac, les deux fichiers sont dans le dossier caché `~/.ssh` :

- `id_ed25519_vincytask_signing` est la clé **privée**. Elle reste sur mon Mac et
  elle est protégée par ma phrase secrète.
- `id_ed25519_vincytask_signing.pub` est la clé **publique**. Je l'ai ajoutée à mon
  compte GitHub comme clé de signature sous le nom `VincyTask - signature`.

La clé publique est associée à mon compte GitHub : elle peut être reconnue pour mes
commits dans d'autres dépôts si je configure Git pour l'utiliser. Avant cet ajout,
aucune clé SSH de signature n'était enregistrée sur mon compte. La clé de connexion
SSH déjà présente n'a pas été modifiée.

Dans ce projet, les réglages Git sont enregistrés dans le fichier caché `.git/config`.
Voici les lignes utiles, avec le nom de session du Mac remplacé par `<utilisateur>` :

```ini
[gpg]
    format = ssh
[user]
    signingkey = /Users/<utilisateur>/.ssh/id_ed25519_vincytask_signing.pub
[commit]
    gpgsign = true
```

`gpg.format = ssh` choisit une signature SSH ; `user.signingkey` indique la clé
publique à utiliser pour identifier la clé privée ; `commit.gpgsign = true` demande
à Git de signer automatiquement les nouveaux commits.

J'ai ajouté ces réglages avec les commandes suivantes :

```bash
git config --local gpg.format ssh
git config --local user.signingkey ~/.ssh/id_ed25519_vincytask_signing.pub
git config --local commit.gpgsign true
```

L'option `--local` concerne cette copie du dépôt et toutes ses branches. Elle ne
configure pas automatiquement les autres dépôts ou une nouvelle copie clonée.
Le dossier `.git` n'est pas envoyé dans les commits. J'ai aussi configuré le fichier
`.git/allowed-signers-vincytask` pour vérifier mes signatures en local.

Après un redémarrage, la clé peut être rechargée avec la commande ci-dessous. Le
terminal demande alors la phrase secrète : elle ne doit pas être partagée.

```bash
ssh-add ~/.ssh/id_ed25519_vincytask_signing
```

Sur un autre ordinateur, il faut disposer d'une clé de signature et configurer Git
pour cette copie du dépôt ; une nouvelle clé dédiée peut être créée et sa partie
publique ajoutée au compte GitHub.

GitHub et GitLab sont deux services différents : ajouter la clé publique sur GitHub
ne l'ajoute pas automatiquement sur GitLab. J'ai donc ajouté la même clé
**publique** `~/.ssh/id_ed25519_vincytask_signing.pub` à mon compte GitLab avec le
type **Signing**. Pour la vérification, l'adresse du commit doit aussi correspondre
à une adresse vérifiée sur ce compte. La clé privée sans `.pub` reste sur mon Mac.

Après cet ajout, [GitLab indique `verified` pour le commit `2a9f1eb`](https://gitlab.com/api/v4/projects/90382716/repository/commits/2a9f1ebaaadbdf5da19777ecde7f5e3cc475456f/signature).
Le commit `179ac23`, consulté avant l'ajout de la clé, indique encore
[`unknown_key` sur GitLab](https://gitlab.com/api/v4/projects/90382716/repository/commits/179ac2326a72c862dfbd99c5a535e7ef70df9a15/signature)
au dernier contrôle. La raison reste à confirmer. J'ai vérifié en local que les deux
commits portent une signature valide avec la même clé publique.

#### Vérification de la signature

J'ai vérifié en local le commit qui ajoute les bonus :

```text
$ git log -1 --format='%h %s | signature=%G?' 2a9f1eb
2a9f1eb chore: ajouter les bonus CI et la signature SSH | signature=G
```

La lettre `G` indique que Git a vérifié une bonne signature avec la clé configurée
localement. `git verify-commit 2a9f1eb` confirme aussi la signature `ED25519` de
la clé d'empreinte `SHA256:sqcYmkOZvfFQzj6Dhj0SkYZZYLbJDSylGa1eM3IMcQA`.

La règle `required_signatures` est active sur `main`. Vérification des règles avec
la commande GitHub CLI :

```text
$ gh api repos/LuBoys/vincytasks/rulesets/29570703 --jq '.enforcement, (.rules[] | .type)'
active
deletion
non_fast_forward
pull_request
required_status_checks
required_signatures
```

Les règles de PR et de contrôles sont restées actives, sans compte dans la liste de
contournement. Cette règle concerne la branche `main` du dépôt sur GitHub et s'applique
aux nouvelles modifications qui doivent la respecter. Après l'envoi de la branche,
GitHub indique une signature valide pour les commits
[`2a9f1eb`](https://github.com/LuBoys/vincytasks/commit/2a9f1ebaaadbdf5da19777ecde7f5e3cc475456f)
et [`179ac23`](https://github.com/LuBoys/vincytasks/commit/179ac2326a72c862dfbd99c5a535e7ef70df9a15).

Sur GitHub, la règle de protection de `main` impose les commits signés et les trois
contrôles. Le commit `2a9f1eb` porte le badge `Verified` :

![Règle des commits signés et contrôles obligatoires](captures/regles-signature-controles.jpg)

![Badge Verified du commit signé](captures/signature-commit-verified.jpg)

### Bonus – Hook avant commit

Le hook [.githooks/pre-commit](.githooks/pre-commit) lance `ruff check .` avant un
commit. Lors du bonus, il était activé avec `git config --local core.hooksPath .githooks`.
Au jour 3, `pre-commit` lance ce même contrôle Ruff et ajoute Gitleaks. Le
[README](README.md) explique comment activer les deux après un clonage.

Quand je valide un commit avec son message, Git lance d'abord le hook. Si Ruff trouve
une erreur, le commit est refusé pour que je puisse la corriger. Si Ruff réussit,
Git signe le commit avec la clé SSH puis le crée en local. GitHub vérifiera ensuite
la signature lorsque j'enverrai le commit.

Le hook vérifie les fichiers Python du projet, y compris les fichiers modifiés qui ne
sont pas encore ajoutés au commit. Il lance Ruff uniquement : les tests `pytest` sont
lancés séparément et par le pipeline GitHub lors d'une PR vers `main`.

Cette capture GitHub Actions, prise lors d'une exécution précédente, montre le
contrôle `Lint (ruff)` au vert. Elle montre la CI GitHub, pas le hook local :

![Contrôle Ruff et tests réussis dans GitHub Actions](captures/matrice-succes.jpg)

J'ai testé le hook en local dans un dépôt temporaire, pour ne pas modifier l'historique
du projet. Résultat avec un code correct, puis avec un import inutilisé :

```text
Essai du hook dans un dépôt temporaire :
Code correct :
All checks passed!
Commit accepté : code 0
Code incorrect :
erreur.py:1:8: F401 [*] `os` imported but unused
Found 1 error.
Commit refusé : code 1 ; HEAD inchangé
```

J'ai aussi relancé Ruff et les tests dans le projet :

```text
$ .venv/bin/ruff check .
All checks passed!

$ .venv/bin/pytest -q
.................                                                        [100%]
17 passed in 0.05s
```

Une capture du résultat du hook dans le terminal reste à ajouter.

## Jour 2 – Build, versionnement et déploiement continu

### TP 2A – Construction de l'image Docker

La branche de travail est `feat/conteneurisation`. Le [Dockerfile](Dockerfile) utilise
deux étapes basées sur `python:3.12-slim` : la première installe les dépendances dans
`/install`, puis la seconde récupère le résultat et le code nécessaire à l'application.
Le fichier [.dockerignore](.dockerignore) exclut notamment `.git`, `.venv`, les tests
et les bases SQLite du contexte envoyé à Docker.

L'application est lancée par Gunicorn sur le port 8000 avec l'utilisateur `10001`.
La version est passée avec `APP_VERSION`, la base est créée dans
`/tmp/vincitasks.db` et le `HEALTHCHECK` interroge `/health`.

#### Essai local et comparaison

J'ai construit l'image avec la version locale demandée, puis démarré le conteneur
et contrôlé l'API et son utilisateur :

```text
$ docker build --build-arg APP_VERSION=0.0.1-local -t vincitasks:local .
$ docker run -d --name vt -p 127.0.0.1:8000:8000 vincitasks:local
$ curl http://127.0.0.1:8000/health
{"status":"ok","version":"0.0.1-local"}
$ docker exec vt id
uid=10001(appuser) gid=10001(appgroup) groups=10001(appgroup)
$ docker exec vt ls -l /tmp/vincitasks.db
-rw-r--r-- 1 appuser appgroup 12288 Dec 16 11:13 /tmp/vincitasks.db
$ docker inspect --format "{{.State.Health.Status}}" vt
healthy
```

La base a bien été créée dans `/tmp` par `appuser`, une tâche a pu être ajoutée et
l'état du conteneur est passé à `healthy`. Le conteneur de test a ensuite été supprimé.
J'ai aussi vérifié le contenu du dossier de l'application dans l'image :

```text
$ docker run --rm --network none --entrypoint sh vincitasks:local -c 'ls -a /app'
.
..
app
wsgi.py
```

#### Vérification de la variable APP_VERSION

Pour vérifier la valeur par défaut et la valeur donnée au build, j'ai construit
deux images de test. Les `sha256` ci-dessous sont leurs identifiants **locaux** ;
ce n'est pas le digest d'une image publiée sur GHCR.

```text
$ docker build -q -t vincitasks:preuve-defaut .
sha256:b48c268c6e0082a1a9023c3e77ad494a354ed640572fbcb4d90f2ad87466642e
$ docker build -q --build-arg APP_VERSION=2.0.0 -t vincitasks:preuve-version .
sha256:e2407e17df9482d86be256d69f2b31b6ad7072845901b35b159cb564bd9e52d9
```

Dans chaque image, j'ai appelé `/health` avec le client de test Flask pour lire la
version utilisée par l'application :

```text
$ docker run --rm --network none --entrypoint python vincitasks:preuve-defaut \
  -c 'from app import create_app; print(create_app().test_client().get("/health").get_json())'
{'status': 'ok', 'version': '0.1.0'}

$ docker run --rm --network none --entrypoint python vincitasks:preuve-version \
  -c 'from app import create_app; print(create_app().test_client().get("/health").get_json())'
{'status': 'ok', 'version': '2.0.0'}
```

Sans `--build-arg`, le Dockerfile utilise donc `0.1.0`. Avec `--build-arg`, il
utilise la version demandée. Ce test interne complète le test réseau avec `curl`
effectué sur le conteneur `vt`.

J'ai reconstruit le même Dockerfile en remplaçant `python:3.12-slim` par
`python:3.12` dans les deux étapes. Mesure avec `docker images` sur mon Mac
(`linux/arm64`) :

| Image de base | Image construite | Taille affichée |
|---|---|---:|
| `python:3.12-slim` | `vincitasks:local` | 220 MB |
| `python:3.12` | `vincitasks:full` | 1,64 GB |

Extrait de la commande exécutée après les deux tests de version :

```text
$ docker images --format 'table {{.Repository}}\t{{.Tag}}\t{{.Size}}' --filter reference='vincitasks:*'
REPOSITORY   TAG              SIZE
vincitasks   preuve-version   220MB
vincitasks   preuve-defaut    220MB
vincitasks   full             1.64GB
vincitasks   local            220MB
```

Les images `vincitasks:local` et `vincitasks:full` répondent avec la version
`0.0.1-local`. L'image slim est environ 87 % plus petite lors de cette mesure ;
les tailles peuvent varier selon l'architecture et la version des images de base.

#### Publication prévue sur GitHub

Le workflow [cd.yml](.github/workflows/cd.yml) est prêt pour les pushs sur `main` et
les tags `v*.*.*`. Il prépare Buildx, se connecte à GHCR avec `GITHUB_TOKEN`, calcule
les tags `sha-...` et de version, puis construit l'image avec le cache GitHub Actions.
Le job ne demande que les permissions `contents: read` et `packages: write`.

Vérifications effectuées en local : `actionlint` ne signale pas d'erreur sur le
workflow, Ruff réussit et les **17 tests** de l'application passent :

```text
$ docker run --rm --network none -i rhysd/actionlint:latest - < .github/workflows/cd.yml
$ printf 'Code de sortie : %s\n' "$?"
Code de sortie : 0

$ .venv/bin/ruff check .
All checks passed!
$ .venv/bin/pytest -q
.................                                                        [100%]
17 passed in 0.16s
```

Après l'envoi de la branche, la [CI de la PR n°8](https://github.com/LuBoys/vincytasks/actions/runs/49785630970)
a aussi réussi sur le commit `c645210` :

| Contrôle GitHub | Résultat dans le journal | Preuve |
|---|---|---|
| Ruff | `All checks passed!` | [Voir le job](https://github.com/LuBoys/vincytasks/actions/runs/49785630970/job/153379803686) |
| Python 3.11 | `17 passed in 0.17s` | [Voir le job](https://github.com/LuBoys/vincytasks/actions/runs/49785630970/job/153380017838) |
| Python 3.12 | `17 passed in 0.23s` | [Voir le job](https://github.com/LuBoys/vincytasks/actions/runs/49785630970/job/153380017779) |

La [PR n°8](https://github.com/LuBoys/vincytasks/pull/8) a été
[approuvée par @khiyou](https://github.com/LuBoys/vincytasks/pull/8#pullrequestreview-6370197990),
puis fusionnée dans `main` avec le commit `cfc5247`.

`actionlint` vérifie le workflow localement ; il ne publie pas l'image et ne remplace
pas une exécution réelle sur GitHub. Après la fusion, le [CD sur `main`](https://github.com/LuBoys/vincytasks/actions/runs/49786093324)
a réussi et publié `ghcr.io/luboys/vincytasks:sha-cfc5247`, avec le digest
`sha256:23b49ca4f1bba45eb6d8c0b0cec8cc6b1a3846cfc5426d27a9062dc981e6c80a`.
Le tag annoté `v1.0.0` a ensuite été créé sur le commit `d7376c4` de `main` et
envoyé sur GitHub. La [construction déclenchée par ce tag](https://github.com/LuBoys/vincytasks/actions/runs/49822171732)
a réussi et a publié `ghcr.io/luboys/vincytasks:1.0.0`. La vérification du registre
donne le digest suivant :

```text
$ docker buildx imagetools inspect ghcr.io/luboys/vincytasks:1.0.0
Digest: sha256:9bc5284a2e1d6441715475ef40fcd8443561aecca7febd99e44e5d49ee851f29
Platform: linux/amd64
```

Un **tag** est un nom lisible, comme `1.0.0`, qui peut être réutilisé pour désigner
une image. Un **digest** est une empreinte `sha256` qui identifie précisément le
contenu d'une image : si le contenu change, l'empreinte change aussi.

Capture de la construction réussie sur le tag `v1.0.0` :

![Construction de l'image 1.0.0 réussie sur GitHub Actions](captures/jour2-image-1-0-0-github.jpg)

La construction affiche aussi un avertissement concernant d'anciennes versions de
certaines actions. Il ne bloque pas cette publication et sera à traiter lors d'une
mise à jour des actions.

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

La page d'accueil présente l'application et permet d'ajouter et terminer une tâche.
Pour préparer une démonstration publique, la recherche utilise une requête SQL
paramétrée, l'import utilise `yaml.safe_load` avec validation, les secrets d'exemple
ne sont plus écrits en dur et la taille des requêtes est limitée. Des tests couvrent
notamment une tentative d'injection SQL et un document YAML dangereux.

J'ai aussi mis à jour Flask, Werkzeug, Jinja2, Gunicorn et Requests après avoir
contrôlé leurs versions. Le fichier `.gitignore` ignore maintenant les fichiers
`.env` pour éviter d'ajouter par erreur des secrets au dépôt.

Vérifications effectuées en local avec les nouvelles dépendances :

```text
Python 3.11 (conteneur Docker) : 25 passed in 0.46s
Python 3.12 (conteneur Docker) : 25 passed in 0.25s
ruff check --no-cache . : All checks passed!
pip-audit -r requirements.txt : No known vulnerabilities found
```

J'ai reconstruit l'image Docker, puis testé l'application lancée en local :

```text
Page accueil : 200
Health : {"status": "ok", "version": "1.1.0-local"}
Creation de tache : 201 Test local
Image Docker locale et application : OK
```

L'audit indique les vulnérabilités connues au moment du test ; il ne prouve pas
que l'application est totalement sécurisée. Ces résultats viennent du terminal :
ils ne sont pas des captures d'une exécution sur AWS.

La capture suivante montre un essai **local** : une tâche de démonstration a été
ajoutée avec la priorité haute dans un conteneur temporaire. Elle ne montre pas AWS.

![Page de VinciTasks et ajout d'une tâche en local](captures/jour2-application-locale.jpg)

L'utilisateur `tp-cicd` s'est d'abord connecté à AWS via Identity Center avec le rôle
de lecture réseau `ReserveLabNetworkRead`. Ce rôle ne permettait pas de consulter les
offres Lightsail. Le jeu de permissions `TPVinciLightsail` a ensuite été attribué à
`tp-cicd` et vérifié avec un profil AWS séparé. La consultation de l'offre en région
Paris fonctionne :

```text
Offre IPv4 : nano_3_0, active
Prix : 5 USD/mois ; mémoire : 0,5 Go ; disque : 20 Go
Transfert inclus : 1 024 Go/mois ; système : Linux/Unix
Image système : ubuntu_24_04, disponible
Zone Paris : eu-west-3a, disponible
```

Aucune instance AWS n'a été créée pour ce TP pendant cette préparation. Le choix final
est de ne pas déployer sur AWS et de conserver les essais GitHub Actions du TP.
Le budget annoncé était de 5 € par mois au maximum. Le déploiement et le retour arrière
du workflow utilisent des conteneurs temporaires du runner GitHub. Les tâches ne sont pas protégées
par un compte utilisateur. Sans volume, la base SQLite du conteneur reste temporaire :
cette application reste une démo de TP, pas un service destiné à des données
confidentielles.

Pour étudier les coûts, [AWS indique](https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-bundles.html)
un tarif de base de 5 $/mois pour la plus petite instance Linux avec IPv4, et de
3,50 $/mois pour la plus petite instance IPv6 seule. Ces prix sont en dollars : il
faut encore vérifier le montant total en euros avec les taxes et les éventuels frais
de trafic. Le test IPv6 du navigateur donnait 0/10 ; l'offre IPv4 a ensuite été
choisie pour simplifier l'accès. À titre indicatif, avec le
[taux BCE du 15 décembre 2026](https://www.ecb.europa.eu/stats/eurofxref/shared/pdf/2026/12/20261215.pdf),
5 $ font environ 4,66 € avant taxes, soit environ 5,59 € avec une TVA supposée de
20 %, sans frais supplémentaires. Le taux et la taxe appliquée au compte peuvent
varier. L'utilisation éventuelle d'un crédit reste à vérifier ; le statut et le solde
estimé affichés dans la console ne permettent pas encore de conclure. Une alerte de
budget AWS ne garantit pas à elle seule un plafond de dépense. Aucun serveur permanent
n'a été créé à ce stade.

Pour donner à `tp-cicd` un accès de création, une proposition de politique IAM a
été préparée dans [autorisations-lightsail-tp.json](aws/autorisations-lightsail-tp.json)
à partir des [actions envisagées](aws/actions-lightsail-iam.txt), avec
IAM Policy Autopilot. Le champ `Id` a été retiré du résultat car il n'est pas valide
dans une politique d'identité IAM. Une validation locale avec Parliament indique
`IAM policy valid: True`. Cette politique a été attribuée au jeu `TPVinciLightsail`
par l'utilisateur, et la connexion avec ce rôle a été vérifiée.
Elle autorise la lecture des offres, la création d'instances et l'ajout d'étiquettes
Lightsail sur le compte : `Resource: "*"` ne limite pas la création à une seule
instance ni au tarif de 5 $. Elle ne configure pas CloudFront ni ne supprime
d'instance ; elle ne remplace pas le jeu de permissions de ReserveLab.

Une [politique de lecture des crédits](aws/autorisations-credits-lecture.json) a
également été préparée : elle permet de lire des informations de facturation et
les crédits, sans permettre de les modifier. Elle a été attribuée à `tp-cicd` dans
le jeu `TPVinciCreditsLecture`. La connexion avec ce rôle fonctionne, mais AWS
refuse encore la lecture des crédits car l'accès IAM à la facturation n'est pas
activé pour ce compte. Le solde utilisable reste donc à confirmer.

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

| Étape | Ce qui a été fait | Résultat ou preuve |
|---|---|---|
| 1. Inventaire | Analyse de l'historique avec Gitleaks et du code avec Bandit | Un exemple fictif trouvé dans l'historique ; une alerte Bandit sur `wsgi.py`. |
| 2. Réaction | Procédure écrite pour le cas d'une vraie clé exposée | Révoquer d'abord, prévenir l'équipe, puis vérifier les journaux et l'historique. |
| 3. Variables | Valeurs lues depuis l'environnement ; `SECRET_KEY` ajoutée sur GitHub | 27 tests réussis et passage de la variable au conteneur verifié en local. |
| 4. Gitleaks | Workflow et hook préparés ; ancien exemple ignoré précisément | Scan de l'historique vert et faux jeton refusé dans un dépôt de test. |
| 5. Workflows | Permissions limitées et actions fixées par leur SHA | Les quatre workflows passent `actionlint` en local. |
| 6. Dependabot | Configuration hebdomadaire pour pip, GitHub Actions et Docker | Fichier sur la PR ; PR Dependabot à observer après la fusion dans `main`. |

Les fichiers du TP 3A sont préparés sur une branche de travail. Le secret
d'environnement et les réglages GitHub indiqués plus bas existent déjà sur GitHub.

#### 1. Inventaire

J'ai lancé Gitleaks sur l'historique Git avec les valeurs masquées. Il signale une
ancienne valeur dans `app/config.py` ; elle n'est plus écrite en dur dans le fichier
actuel. J'ai confirmé qu'il s'agit d'un exemple fictif fourni pour le TP.

| Fichier et ligne | Règle Gitleaks | Vrai secret ou faux positif ? | Justification |
|---|---|---|---|
| `app/config.py:10`, commit `f90a587` | `generic-api-key` | Exemple fictif confirmé | Valeur du support du professeur, présente dans l'historique mais retirée du code actuel. |

Le scan initial trouvait **1 signalement** et renvoyait le code `1`. Les valeurs
elles-mêmes ne sont pas recopiées dans le rapport :

```text
Gitleaks, avant l'exception : 1 signalement ; code 1
Gitleaks, apres l'exception : 0 signalement ; code 0
```

Avec `bandit -r app wsgi.py`, le code actuel ne donne aucune alerte `B105`. Il
signale par contre `B104` dans `wsgi.py:6` : le serveur de développement écoute sur
toutes les interfaces. Le code contient aussi `debug=True` ; ces points seront traités
dans la partie 3C.

J'ai aussi analysé une copie temporaire de l'ancien `app/config.py` : Bandit y trouve
deux alertes `B105`, aux lignes 8 et 10. Les outils ne donnent pas exactement la même
liste : Gitleaks recherche des motifs de secrets dans l'historique Git, tandis que
Bandit examine le code Python qu'on lui donne et applique ses propres règles.

#### 2. Que faire si ces valeurs étaient réelles ?

1. Révoquer ou désactiver les clés exposées chez le fournisseur sans attendre, au
   plus tard sous 24 h comme le demande la PSSI, puis créer de nouvelles clés avec
   seulement les droits nécessaires. Supprimer le texte du dépôt ne désactive pas
   une clé.
2. Prévenir le propriétaire du service, l'équipe et le responsable sécurité avec un
   canal adapté, sans recopier la valeur du secret dans un message ou dans le rapport.
3. Regarder les journaux du fournisseur, les connexions et les opérations effectuées
   depuis l'exposition pour chercher une utilisation anormale. En cas de doute,
   suivre la procédure d'incident de l'équipe.
4. Mettre les nouvelles valeurs dans un gestionnaire de secrets, supprimer les valeurs
   du code courant et relancer les controles. Vérifier aussi les copies et les accès.
5. Si nécessaire, organiser la réécriture de l'historique avec l'équipe : elle réduit
   la présence des valeurs dans le dépôt, mais oblige les collaborateurs à se
   resynchroniser et ne nettoie pas automatiquement les clones, forks ou caches.
   Elle ne remplace jamais la révocation de la clé exposée.

#### 3. Mettre les secrets dans l'environnement

Dans [app/config.py](app/config.py), `SECRET_KEY`, `STORAGE_ACCESS_KEY_ID` et
`STORAGE_SECRET_ACCESS_KEY` sont lues avec `os.environ.get`. Si une variable manque,
sa valeur par défaut est une chaîne vide ; ce n'est pas une vraie clé de production.

Une nouvelle `SECRET_KEY` a été enregistrée comme secret de l'environnement GitHub
`production`. Sa valeur n'est ni dans le code ni dans ce rapport. Le workflow de
déploiement et celui de retour arrière la transmettent à [deploy.sh](scripts/deploy.sh),
qui la passe au conteneur avec `-e SECRET_KEY`.

J'ai reconstruit une image locale et testé avec une valeur de test générée pour
l'occasion. Le conteneur a bien reçu la variable et l'application l'a lue. Le test
n'affiche aucune clé. Deux tests ont aussi été ajoutés dans
[tests/test_config.py](tests/test_config.py) pour vérifier les valeurs absentes et
les valeurs fournies.

```text
Python 3.11 : 27 tests réussis
Python 3.12 : 27 tests réussis
Ruff : All checks passed!
Variable transmise au conteneur et lue par l'application : oui
Demarrage du conteneur sans variable : oui, valeur vide
```

#### 4. Gitleaks et hook avant commit

Le fichier [.gitleaksignore](.gitleaksignore) contient uniquement l'empreinte du
signalement `generic-api-key` confirmé comme exemple fictif. La date indiquée est
celle de la vérification, le 17/12/2026 : il n'y avait pas de vraie clé à révoquer
pour cet exemple. Une nouvelle fuite dans un autre commit reste détectable.

Après cet ajout, le scan local de l'historique complet renvoie `0` et ne trouve plus
de signalement non ignoré. Cela ne prouve pas qu'aucun secret n'existe : un outil peut
en manquer, et l'exemple reste visible dans l'historique.

Le workflow [security.yml](.github/workflows/security.yml) récupère l'historique
complet. Il utilise Gitleaks v3 : la version v2 de l'énoncé est ancienne et utilise
Node 20. Une étape supplémentaire vérifie tout l'historique, car l'action ne scanne
pas forcément tous les anciens commits lors d'une PR ou d'un push.

Le fichier [.pre-commit-config.yaml](.pre-commit-config.yaml) lance Ruff et Gitleaks
avant un commit. `pre-commit install` a été lancé dans cette copie ; l'ancien réglage
`core.hooksPath` a été retiré pour que Git lance bien les deux contrôles. L'ancien
script Ruff reste utilisé. Dans un dépôt temporaire, j'ai testé un faux jeton sans
l'envoyer sur GitHub :

```text
Commit avec code correct : accepte
Ruff sur le code correct : reussi
Commit avec faux jeton : refuse par Gitleaks
Historique apres le refus : inchange
```

La [sortie complète du test](captures/jour3-hook-sortie.txt) est conservée sans
afficher le faux jeton. La capture ci-dessous montre le fichier de sortie affiché,
pas le terminal au moment du test. Sur GitHub,
**Secret scanning** et **Push protection** étaient déjà activés ; il n'a donc pas
été nécessaire de modifier ces réglages.

![Sortie enregistrée du test du hook](captures/jour3-hook-preuve.jpg)

#### 5. Protéger les workflows

Les workflows ont `permissions: {}` au niveau global puis les droits utiles pour
chaque job. Les étapes `checkout` ne conservent pas les identifiants Git avec
`persist-credentials: false`. Les versions de `actions/checkout` et
`actions/setup-python` sont fixées par un SHA complet, avec la version en commentaire.

J'ai vérifié qu'aucune commande `run:` n'utilise directement une expression
`${{ github.event... }}`. Les quatre fichiers passent `actionlint` en local. La CI
et le contrôle des secrets ont aussi été lancés sur la PR ; les workflows de
déploiement et de retour arrière n'ont pas été relancés pour cette PR.

#### 6. Dependabot

Le fichier [dependabot.yml](.github/dependabot.yml) demande une recherche de mises à
jour chaque semaine pour `pip`, `github-actions` et `docker`. Aucune nouvelle PR
Dependabot n'a encore été observée pour ce fichier.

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

#### Résultats en local

```text
Ruff : OK
Python 3.11 : 27 tests réussis
Python 3.12 : 27 tests réussis
pip-audit -r requirements.txt : aucune vulnérabilité connue
Trivy sur les fichiers : aucune vulnérabilité HIGH ou CRITICAL avec correctif
Bandit : 1 alerte MEDIUM
Semgrep : 13 avertissements
Trivy sur l'image locale : 11 signalements HIGH
SBOM : format CycloneDX, 103 composants
```

Ces résultats sont ceux de l'analyse locale du 17/12/2026. Les images et les bases
de vulnérabilités évoluent : une nouvelle analyse peut donner une liste différente.
Le détail provient des rapports des outils et les problèmes seront à corriger en 3C.

| Outil | Règle | Fichier et lignes | Sévérité / constat |
|---|---|---|---|
| Bandit | `B104` | `wsgi.py:6` | MEDIUM : le serveur de développement écoute sur toutes les interfaces. |
| Semgrep | `avoid_app_run_with_bad_host` | `wsgi.py:6` | warning : même point signalé sur l'adresse d'écoute. |
| Semgrep | `dependabot-missing-cooldown` | `.github/dependabot.yml:3, 7, 11` | warning : délai d'attente absent pour les trois écosystèmes. |
| Semgrep | `github-actions-mutable-action-tag` | `.github/workflows/cd.yml:27, 30, 38, 47, 85, 116` ; `ci.yml:51` ; `rollback.yml:28` | warning : huit actions utilisent un tag au lieu d'un SHA complet. |
| Semgrep | `allow-privilege-escalation-no-securitycontext` | `k8s/vincytasks.yml:21` | warning : réglage de sécurité du conteneur Kubernetes à vérifier. |

Trivy a trouvé les signalements suivants dans l'image locale basée sur
`python:3.12-slim` du [Dockerfile](Dockerfile), pas dans les fichiers Python :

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
architecture au moment du test. Il n'est pas ignoré et devra être revérifié.
Le [résumé Trivy](captures/jour3-trivy-local.txt) montre les deux architectures.

![Sorties des tests de sécurité avant et après correction](captures/jour3-tests-securite.jpg)

Pour les bonus, CodeQL trouve 3 alertes sur la copie ancienne et 0 sur le code
corrigé ; Semgrep en trouve 16 puis 0. Les deux outils n'analysent pas exactement
les mêmes fichiers ni les mêmes règles. La règle Semgrep `debug=True` a été testée.
Le [résumé des analyses](captures/jour3-codeql-resultats.txt) contient le détail.

Cosign est préparé pour signer avec OIDC et vérifier avant déploiement et retour
arrière. Un [test local](captures/jour3-cosign-local.txt) avec une clé temporaire
accepte une signature valide et refuse un contenu modifié. Ce test, sans journal
de transparence, ne vérifie pas OIDC ; le workflow utilise la vérification normale.
Les anciennes images non signées seront refusées. CodeQL et Cosign devront aussi
être vérifiés sur GitHub après l'envoi de cette branche.

| Règle | Contrôle automatique | Où | Preuve | Limite ou suite |
|---|---|---|---|---|
| R1 Secrets | Gitleaks | Hook et job `secrets` | Hook refusé, PR n°13 verte | Exemple fictif encore dans l'historique ; une fuite peut être manquée. |
| R2 Revue | Approbation requise | Règle de `main` et environnement `production` | Réglages GitHub | Vérifier aussi l'origine des tags de déploiement. |
| R3 Vulnérabilités | pip-audit et Trivy | Jobs `sca` et `image` | Résultats locaux | Une alerte ARM reste ; Trivy ignore celles sans correctif dans la CI. |
| R4 Analyse du code | Bandit, Semgrep, CodeQL | Workflow sécurité | Tests et rapports locaux | Semgrep et CodeQL ne sont pas des contrôles obligatoires. |
| R5 Image | Utilisateur non root et Trivy | Dockerfile et job `image` | Image locale testée | Le scan de PR ne garantit pas chaque image publiée par tag. |
| R6 SBOM | Génération CycloneDX | Job `image` | Artefact de la PR n°13 | À relier à chaque image réellement publiée. |
| R7 Permissions | Droits par job et secret d'environnement | Workflows et GitHub | Fichiers et réglages | Les droits restent à vérifier régulièrement. |
| R8 Exceptions | Non couverte | `.trivyignore` commenté | Validation en attente | Faire valider par le responsable et limiter à 30 jours. |
| R9 Tests dynamiques | Non couverte | Aucun job DAST | Aucune preuve | Ajouter un contrôle DAST en recette. |
| R10 Conservation | Conservation 90 jours | Réglage Actions et artefact SBOM | Réglage GitHub et artefact | Vérifier le réglage de conservation régulièrement. |

## Jour 4 – DAST, non-régression, performance du pipeline
