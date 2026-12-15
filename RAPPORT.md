# Rapport de TP – CI/CD M1

Nom(s) : Lucas
Dépôt : https://github.com/LuBoys/vincytasks

## Jour 1 – Contrôle des changements et premier pipeline

### Règles de protection de `main`

- Une pull request est obligatoire : les changements ne sont pas ajoutés directement à `main`.
- Une approbation est obligatoire : une autre personne doit relire les changements.
- La revue d'un propriétaire du code est requise lorsqu'un fichier a un propriétaire :
  la personne responsable vérifie les changements qui la concernent.
- Les approbations sont annulées après de nouveaux changements : le code modifié doit être relu.
- Toutes les conversations doivent être résolues avant la fusion : les remarques ne sont pas oubliées.
- La suppression de la branche et les pushs forcés sont interdits : ils protègent l'historique.
- La liste de contournement est vide : personne ne peut ignorer ces règles par défaut.

### Preuve du refus de push direct

Une tentative de push vers `main` a été refusée avec l'erreur `GH013` ; GitHub indique
que les changements doivent passer par une pull request.

![Refus du push direct vers main](captures/refus-push-direct.png)

### Pipeline et cache

- Première exécution sans cache : le job a duré 16 secondes, dont 5 secondes pour
  installer les dépendances avec `pip`.
- Échec volontaire : `test_health` attendait `ko` alors que l'application répondait `ok`.
  Les logs affichent `AssertionError: assert 'ok' == 'ko'`.
- Délai de détection : environ 22 secondes entre la fin du push et la constatation de
  l'échec sur GitHub. Un retour rapide aide l'équipe à corriger l'erreur avant de poursuivre
  d'autres changements sur une base cassée.
- Le changement volontaire a été annulé avec `git revert` et le pipeline est revenu au vert.
- [Exécution en échec](https://github.com/LuBoys/vincytasks/actions/runs/49530030955) ·
  [exécution après correction](https://github.com/LuBoys/vincytasks/actions/runs/49536644882).
- Cache des dépendances : durées du premier et du second passage à compléter en partie 1C.

### Difficultés rencontrées

- La règle de protection devait cibler `main` pour être appliquée.
- Le code de départ doit être proposé par pull request car la protection est déjà active.
- Les relecteurs doivent accepter leur invitation pour pouvoir approuver les changements.

## Jour 2 – Build, versionnement et déploiement continu

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

## Jour 4 – DAST, non-régression, performance du pipeline
