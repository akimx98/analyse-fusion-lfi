# Dashboard Metabase concours

## Nom

`Concours - Alliance LFI et reste de la gauche`

## Logique

Le dashboard suit une progression analytique simple :

1. fixer le bon univers de comparaison ;
2. regarder plusieurs notions de performance ;
3. verifier si les groupes vivent dans des contextes comparables ;
4. auditer les cas communaux les plus sensibles.

## Cartes principales

- `Concours - Comparaison des univers`
  pour voir ce qui change quand on passe de l'univers large au sous-univers des alliances explicites.
- `Concours - Metriques centrales alliances explicites`
  pour comparer score t2, victoire, delta t1 -> t2 en points et en voix.
- `Concours - Victoire selon majorite de gauche au t1`
  pour tester si la penalite apparente concerne surtout la conversion du potentiel du premier tour.
- `Concours - Alliances explicites par taille de commune`
  pour voir si les alliances avec LFI sont surtout concentrees dans les grandes villes.
- `Concours - Point de repere 2020`
  pour remettre 2026 dans un contexte historique, avec prudence.
- `Concours - Support commun entre groupes`
  pour une lecture de robustesse sous support commun grossier.

## Cartes d'audit

- `Concours - Audit des communes explicites`
  pour lire chaque cas individuellement.
- `Concours - Gauche majoritaire au t1 mais battue au t2`
  pour les cas politiquement les plus sensibles.
- `Explorer - Concours communes`
  pour filtrer sans SQL sur le mart principal du concours.

## Point d'entree recommande

Pour une lecture rapide :

1. ouvrir `Concours - Comparaison des univers`
2. lire `Concours - Metriques centrales alliances explicites`
3. regarder `Concours - Victoire selon majorite de gauche au t1`
4. verifier `Concours - Point de repere 2020`
5. auditer ensuite les communes une par une
