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
avec le commit `179ac23`. La branche `main` de GitLab n'a pas encore reçu ces modifications ;
sur GitHub, la PR du bonus a été fusionnée dans `main`.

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

Captures à ajouter : la règle des signatures sur GitHub et le badge `Verified` du
commit.

### Bonus – Hook avant commit

Le hook [.githooks/pre-commit](.githooks/pre-commit) lance `ruff check .` avant un
commit. Il est activé dans ce dépôt avec `git config --local core.hooksPath .githooks`.
Le [README](README.md) explique comment le réactiver après un clonage.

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
pas une exécution réelle sur GitHub. La publication sera vérifiée après la fusion
de la PR, puis après la création et l'envoi du tag `v1.0.0` sur `main`.

Un **tag** est un nom lisible, comme `1.0.0`, qui peut être réutilisé pour désigner
une image. Un **digest** est une empreinte `sha256` qui identifie précisément le
contenu d'une image : si le contenu change, l'empreinte change aussi. Le digest GHCR
de `1.0.0` sera ajouté au rapport après la publication.

Captures à ajouter : les commandes de test dans le terminal, puis l'image et ses tags
dans GitHub Packages après leur publication.

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

## Jour 4 – DAST, non-régression, performance du pipeline
