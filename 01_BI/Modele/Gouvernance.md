# Horizon Group | Modèle, flux et habilitations

Aissatou Diallo / Horizon Group

**Contrôle de gestion • Clôture 2025 • V2 du 25 décembre 2026**

La direction financière cherche à expliquer l’écart au budget, apprécier le risque sur les 18 mois suivants puis affecter 22 contrôles mensuels. Les montants en euros, les contrats et les signaux d’activité sont simulés.

## Flux de données

```mermaid
flowchart TD
  A["48 lots locaux de signaux simulés"] --> B["Extraction.csv.gz"]
  B --> C["Python, contrôles et rejets"]
  C --> D["Faits propres et agrégats SQLite"]
  C --> E["Modèles et Scores.csv.gz"]
  D --> F["Excel, rapports et démonstration locale"]
  B --> G["Power Query • Finance"]
  G --> H["Power Query • Revue"]
  E --> H
  G --> I["Mesures DAX et rapport PBIR"]
  H --> I
```

La génération traite 2 073 600 événements par lots Parquet temporaires sur une seule machine. Le brut de référence contient 10 400 lignes. Les contrôles écartent 23 copies exactes et 9 observations hors domaine. Les agrégats de gestion utilisent 10 368 lignes et donnent 576 combinaisons mensuelles. Le cahier des données et les scripts se trouvent dans les dossiers 04 à 07.

L’extraction brute et les scores sont encodés séparément en Base64 et gzip dans les partitions Import. Power Query relit le CSV, promeut les en-têtes, applique les types, contrôle les domaines et dédoublonne. Un identifiant valide répété avec des valeurs différentes bloque le traitement. La génération de scores relève des scripts Python. Actualiser Desktop relit l’instantané enregistré, sans entraîner de modèle.

## Relations du modèle

```mermaid
flowchart LR
  P["Pole • 4"] -->|1 à plusieurs| F["Finance • 10 368 écritures"]
  P -->|1 à plusieurs| R["Revue • 10 368 classements"]
  C["Calendrier • 1 461 dates"] --> F
  C --> R
  T["Contrat • 3 modalités"] --> F
  T --> R
```

Les six relations sont actives et unidirectionnelles. Utiliser le champ de la dimension dans les filtres destinés aux deux faits. Aucun lien entre les faits ne multiplie les écritures. Finance possède une clé ID unique. Revue utilise une clé logique composée de la méthode et de l’identifiant de l’écriture. La colonne Montant y reprend uniquement la part défavorable, positive en valeur absolue.

- **Calendrier** couvre chaque jour du 1er janvier 2022 au 31 décembre 2025. Les faits portent la date du premier jour du mois. Une sélection d’un autre jour seul n’a pas de faits. Présenter le mois comme plus petit niveau d’analyse. La hiérarchie suit l’exercice, le trimestre et le mois.
- **Pole** représente la responsabilité budgétaire. **Contrat** représente le mode de facturation. Les sources ne décrivent ni une région, ni un portefeuille client, ni une date de règlement. Ces axes nécessiteraient des clés sources supplémentaires.
- **Croissance, Inflation et Horizon** restent indépendantes des faits. Le premier taux porte sur les ventes, le second sur les charges. Les entiers de −10 à +20 sont convertis en pourcentages dans les mesures. L’horizon contient les 18 mois à calculer.

Les clés et cardinalités se trouvent dans [Relations.csv](Relations.csv). Le dictionnaire de chaque champ est dans [Champs.csv](Champs.csv). Les formules, formats et motifs de création des mesures sont dans [Indicateurs.csv](Indicateurs.csv).

## Règles d’interprétation

| Question | Règle et raison |
| --- | --- |
| Comment lire l’EBITDA ? | Dans cette étude, il correspond aux ventes moins les charges opérationnelles. La marge divise les totaux. Un dénominateur nul donne une cellule vide. |
| Pourquoi l’effet charges est-il négatif ? | Une hausse de dépenses au-dessus du plan réduit le résultat. La variation des ventes et l’effet charges doivent expliquer tout l’écart d’EBITDA. |
| Peut-on comparer plusieurs années agrégées ? | Les mesures N−1 et les cumuls annuels exigent un exercice unique. La comparaison est vide si le précédent manque. Le cumul glissant attend douze mois disponibles. |
| Quelle période sert à la projection ? | Le dernier exercice visible en l’absence d’un choix unique. Les mois 1 à 12 reprennent les montants des mois homologues avec un facteur annuel. Les mois 13 à 18 appliquent ce facteur deux fois. Seul le contexte de calendrier est retiré à la relecture. |
| Que se passe-t-il sans segment ? | Les hypothèses de repli sont +5 % de ventes et +3 % de charges. Le scénario de comparaison applique le taux des ventes aux deux composantes. Les filtres de pôle et de contrat demeurent actifs. |
| Pourquoi la page Risques reste-t-elle sur 2025 ? | Il s’agit de l’échantillon de test indépendant disponible. Aucune extrapolation des scores aux années d’apprentissage. Les cartes suivent la régression, le tableau compare les quatre méthodes. |
| Quand le classement est-il calculé ? | Avant les filtres de lecture, par mois et méthode. Le tri décroissant du score, puis croissant de l’identifiant, attribue 22 places groupe. Les filtres ne redistribuent pas les places. |
| Pourquoi certains totaux sont-ils vides ? | Les mesures comparatives de revue exigent une méthode unique pour éviter de compter le même dossier quatre fois. Les cartes de revue imposent la régression logistique. |

## Droits de lecture

| Rôle de démonstration | Périmètre exclusif | Écritures en 2025 | Chiffre d’affaires attendu |
| --- | --- | ---: | ---: |
| Lecture_CON | Conseil | 648 | 21 147 215 € |
| Lecture_FOR | Formation | 648 | 20 910 186 € |
| Lecture_LOG | Logiciels | 648 | 20 573 272 € |
| Lecture_SUP | Support | 648 | 20 295 505 € |

Le filtre statique de chaque rôle porte sur `Pole[Pole]`. Il doit atteindre les deux faits. Un lecteur de pôle doit voir les trois contrats de son périmètre, y compris après effacement des segments. Contrôler les exclusions dans Registre et dans le détail. La somme des quatre CA doit rester égale à 82 926 178 € pour le groupe. Les résultats de référence par rôle sont dans le dossier 17. Le filtrage effectif reste à éprouver dans Desktop.

La sécurité de ligne est distincte de la distribution du fichier. L’auteur peut modifier le modèle. Un PBIX, un PBIP ou une extraction confié à un tiers expose potentiellement tout le contenu. Une publication ultérieure dans Power BI Service nécessiterait l’affectation des comptes de lecture, le test de chaque habilitation et une revue des appartenances multiples. Des rôles cumulés peuvent élargir le périmètre. Les destinataires autorisés à modifier le modèle disposent de droits étendus. Aucune affectation ni publication dans le service n’a été réalisée.

## Maintenance et contrôles

1. Le responsable du contrôle de gestion valide la période, la ventilation des charges, les hypothèses et le seuil de 22 dossiers. La valeur de ce seuil est une contrainte du cas.
2. Le responsable des données conserve les rejets et contrôle les clés ainsi que le pont de résultat. Il rapproche SQLite, les fichiers Excel et les scripts du dossier 17.
3. L’analyste réévalue les scores sur une période hors entraînement avant toute révision. Surveiller la dérive des données, la couverture des montants et les faux négatifs. Toute décision de correction reste humaine.
4. La source active de Desktop est le fichier `HG.SemanticModel/model.bim`. Les fichiers `.pq` et `.dax` sont des exports de lecture. Modifier un CSV voisin n’actualise pas la copie intégrée. Pour changer d’exercice, travailler sur une copie versionnée, remplacer les deux instantanés, ajuster le calendrier, les contrôles de volume et les tests indépendants, puis refaire la recette.
5. Consigner la version logicielle, les résultats et les anomalies. Tester le fichier enregistré sur un poste indépendant avant diffusion. Le dossier 17 donne les valeurs de référence et une fiche de saisie locale.

[Documentation Microsoft du projet de modèle sémantique](https://learn.microsoft.com/fr-fr/power-bi/developer/projects/projects-dataset) · [Sécurité au niveau des lignes](https://learn.microsoft.com/fr-fr/fabric/security/service-admin-row-level-security)

