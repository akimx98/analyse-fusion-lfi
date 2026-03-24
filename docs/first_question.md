# Premiere question

## Question

Les listes de gauche ont-elles sous-performe quand l'union de la gauche incluait LFI, par rapport aux situations ou la gauche etait unie sans LFI ?

## Probleme d'identification

Il n'existe pas de contrefactuel direct dans les communes concernees. Les communes ou la gauche s'unit avec LFI ne sont pas un echantillon aleatoire: elles different probablement par taille, sociologie, conflictualite locale, offre concurrente, sortant, et histoire electorale.

## Ce que les fichiers officiels permettent deja

- identifier les listes et leurs nuances officielles au 1er et au 2d tour;
- reperer les maintiens, retraits et fusions de listes entre tours;
- mesurer les performances du 1er tour;
- controler l'effet du sortant;
- croiser avec taille de commune, densite, aire d'attraction, revenus et finances locales;
- ajouter des antecedents politiques via 2020.

## Ce que les fichiers officiels ne codent pas directement

La variable cle `union de gauche avec LFI` n'est pas directement observable dans tous les cas. Une liste d'union de la gauche peut etre codee `LUG` sans detail complet de sa composition. Il faut donc construire une variable de traitement enrichie.

## Variable de traitement recommandee

Construire une codification manuelle ou semi-manuelle au niveau liste-commune-tour:

- `gauche_unie_avec_lfi`
- `gauche_unie_sans_lfi`
- `gauche_non_unie`
- `hors_perimetre`

Priorite de codage:

1. Cas evidents par nuance officielle: `LFI` pour liste LFI autonome, `LUG` pour union de gauche.
2. Cas semi-evidents par intitule de liste.
3. Cas ambigus a enrichir via presse locale, professions de foi, pages de campagne ou mentions de fusion entre tours.

## Univers d'analyse conseille

- d'abord les communes de 1 000 habitants et plus;
- ensuite, en priorite, les communes avec une offre de gauche politiquement etiquetable;
- pour le 2d tour, les communes ou la gauche est presente ou issue d'une fusion.

## Variables de resultat

- score du 1er tour;
- qualification ou non pour le 2d tour;
- score du 2d tour une fois les resultats nationaux publies;
- victoire au 2d tour;
- evolution du score entre tours quand une liste comparable subsiste.

## Strategie empirique prudente

- analyse descriptive brute;
- modeles ajustes avec controles observables: population, densite, aires d'attraction, revenus, finances, region, sortant, antecedents 2020;
- comparaison sur echantillons apparies ou ponderes plutot que pretention causale forte;
- eventuellement effets fixes departementaux ou regionaux;
- presentation explicite comme estimation associative, pas comme effet causal propre.

## Etape suivante utile

Avant toute regression, coder proprement la composition politique des listes de gauche du 1er et du 2d tour dans les communes competitives. C'est le goulet d'etranglement principal de la question.
