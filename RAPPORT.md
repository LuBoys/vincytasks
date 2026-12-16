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

Le YAML a été lu et ses éléments principaux ont été vérifiés en local. Le fichier
n'a pas encore été envoyé sur un projet GitLab : aucun pipeline GitLab n'a donc été
lancé pour le moment.

### Bonus – Signature SSH des commits

Une clé SSH `ed25519` dédiée au TP a été créée avec une phrase secrète. Dans ce
dépôt, `gpg.format` vaut `ssh` et `commit.gpgsign` vaut `true` : Git utilisera cette
clé pour signer les nouveaux commits. Sa clé publique a été enregistrée comme clé de
signature sur mon compte GitHub ; la clé privée reste sur mon ordinateur.

Pour vérifier la signature sans modifier l'historique du projet, j'ai créé puis
verifié un commit dans un dépôt temporaire. Git a reconnu une bonne signature pour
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
contournement. La signature sera aussi vérifiée par GitHub après l'envoi du commit.
Après un redémarrage, la clé peut être rechargée avec
`ssh-add ~/.ssh/id_ed25519_vincytask_signing` en saisissant sa phrase secrète.

Captures à ajouter : la règle des signatures sur GitHub et le badge `Verified` du
commit, qui ne pourra apparaître sur GitHub qu'après son envoi.

### Bonus – Hook avant commit

Le hook [.githooks/pre-commit](.githooks/pre-commit) lance `ruff check .` avant un
commit. Il est activé dans ce dépôt avec `git config --local core.hooksPath .githooks`.
Le [README](README.md) explique comment le réactiver après un clonage.

J'ai testé le hook dans un dépôt temporaire, pour ne pas modifier l'historique du projet :

```text
Code correct : commit accepté (code 0)
erreur.py:1:8: F401 [*] `os` imported but unused
Found 1 error.
Code avec erreur Ruff : commit refusé (code 1), HEAD inchangé
```

Dans le projet, `ruff check .` affiche `All checks passed!` et `pytest -q` affiche
`17 passed in 0.07s`.
Une capture du résultat du hook dans le terminal reste à ajouter.

## Jour 2 – Build, versionnement et déploiement continu

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

## Jour 4 – DAST, non-régression, performance du pipeline
