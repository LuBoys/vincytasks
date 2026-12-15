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
  elle regroupe le rapport et les améliorations du pipeline ; sa revue et sa fusion restent à faire.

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

Les 17 tests passent et Ruff ne trouve pas d'erreur. Les tests en Python 3.11 et 3.12
sont aussi prévus dans la matrice GitHub.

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

Le nouveau pipeline est configuré pour que Ruff passe d'abord, puis que les tests tournent
en Python 3.11 et 3.12. Chaque version conserve son rapport JUnit, même en cas d'échec.
Le cache `pip` prend en compte `requirements.txt` et `requirements-dev.txt`.

| Installation des dépendances | Durée observée |
|---|---|
| Sans cache | 5 secondes |
| Premier passage avec cache | A mesurer sur GitHub |
| Deuxième passage avec cache | A mesurer sur GitHub |

Les durées avec cache et les resultats GitHub des deux versions de Python seront ajoutés
après les exécutions.

### Controles obligatoires et badge

La règle GitHub de `main` demande les trois contrôles `Lint (ruff)`,
`Tests (Python 3.11)` et `Tests (Python 3.12)`, avec une branche à jour. La capture d'une
PR bloquée par un test en échec reste à faire après leur première exécution.

Un badge CI et l'annulation des anciennes exécutions sur une même branche ont été ajoutés.
Le badge reflète l'état du workflow disponible sur GitHub.

### Difficultés rencontrées

- La règle de protection devait cibler `main` pour être appliquée.
- Le code de départ a dû passer par une pull request car la protection était déjà active.
- Les relecteurs devaient accepter leur invitation pour pouvoir approuver les changements.
- Le nouveau pipeline doit être exécuté avant de mesurer le cache et de verifier les
  contrôles obligatoires.

## Jour 2 – Build, versionnement et déploiement continu

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

## Jour 4 – DAST, non-régression, performance du pipeline
