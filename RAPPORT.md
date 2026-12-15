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

### Premier pipeline et test en echec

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

### Deux jobs, rapports et cache

Le nouveau pipeline lance Ruff d'abord, puis les tests en Python 3.11 et 3.12. Les
deux versions ont chacune réussi les 17 tests et produit un rapport JUnit. Un rapport
est aussi envoyé quand les tests échouent, sauf si le job est annulé avant les tests.
Le cache `pip` utilise `requirements.txt` et `requirements-dev.txt` pour sa clé.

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
L'approbation précédente doit être renouvelée après l'ajout de nouveaux commits.
Un badge CI et l'annulation des anciennes exécutions sur une même branche ont été ajoutés.
Le badge reflète l'état du workflow disponible sur GitHub.

### Difficultés rencontrées

- La règle de protection devait cibler `main` pour être appliquée.
- Le code de départ a dû passer par une pull request car la protection était déjà active.
- Les relecteurs devaient accepter leur invitation pour pouvoir approuver les changements.
- Le test d'un échec annule une partie de la matrice : il faut regarder chaque job
  pour distinguer un test raté d'un job annulé.

## Jour 2 – Build, versionnement et déploiement continu

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

## Jour 4 – DAST, non-régression, performance du pipeline
