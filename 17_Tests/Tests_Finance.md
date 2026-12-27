# Contrôles financiers | Horizon Group

Aissatou Diallo / Horizon Group

Les résultats ci-dessous concernent les copies livrées des données simulées et les calculs du cas. La date de référence est la clôture 2025.

## Concordance des sources

| Vérification effectuée | Résultat |
|---|---|
| Comparaison binaire de Pilotage.xlsx, Sources.xlsx, ExportPDF.bas et PowerQuery.pq avec les fichiers reçus | Quatre fichiers identiques |
| Lecture de Mensuel.csv et comparaison de Sources.xlsx, feuille Mensuel, B6:M581 | 576 lignes et douze champs identiques |
| Comparaison de Prevision_18_mois.xlsx, feuille Donnees, B7:H582 avec le CSV | 576 lignes identiques après conversion du mois en date |
| Unicité, exhaustivité et arithmétique | 48 mois × 4 pôles × 3 contrats. Pour chaque ligne, CA moins charges égale EBITDA et plan de CA moins budget de charges égale objectif |
| Pilotage, Synthèse C6:F13 | Les 32 indicateurs concordent avec les agrégats recalculés sur Mensuel.csv |
| Prévision, Forecast E20:H37 | Contrôle indépendant des quatre mesures sur les 18 mois, écart inférieur à 0,0001 par cellule |
| Excel, contrôle de structure | Trois archives XLSX intègres. Les 128 formules de Pilotage et les 271 de Prevision_18_mois contiennent des résultats enregistrés. Aucune cellule en erreur détectée |
| Vérification de mise en page | Rendu des trois classeurs par LibreOffice Calc. Contrôle des feuilles de synthèse et de simulation. Les montants 2025 et le cumul projeté concordent |
| Documents PDF | Six pages d’analyse et une page de synthèse relues après rendu. Aucun mot hors page |

## Tests de saisie et de recalcul

Les cinq cellules de sélection possèdent une règle de validation. Après réouverture du fichier de prévision dans un moteur de calcul de tableur, les sept configurations suivantes ont été comparées à une agrégation indépendante. Un huitième recalcul a rétabli les valeurs initiales.

| C5 | E5 | G5 | C6 | E6 | EBITDA en G15, arrondi au centime |
|---|---|---|---|---|---|
| 2025 | Tous | Tous | 5 % | 3 % | 30 557 305,56 € |
| 2023 | Logiciels | Forfait | 5 % | 3 % | 2 515 900,57 € |
| 2024 | Tous | Régie | 5 % | 3 % | 9 442 018,72 € |
| 2025 | Support | Tous | 5 % | 3 % | 6 745 816,76 € |
| 2025 | Support | Abonnement | 0 % | 3 % | 1 130 132,46 € |
| 2022 | Formation | Régie | −10 % | 10 % | −327 914,85 € |
| 2025 | Tous | Tous | 5 % | 5 % | 27 740 461,46 € |

La cellule C7 a signalé une saisie vide puis un taux de 101 % et a accepté 0 % puis 5 %. Le cumul de référence de Forecast G15 correspond à celui de Pilotage, Simulation C12. La cellule I54 vaut −1 949 381 € pour le groupe en 2025.

## Refaire les tests financiers

Depuis la racine du dossier, exécuter la commande suivante avec Python 3.9 ou supérieur.

~~~bash
python 08_Analyse/Comparer_scenarios.py
~~~

Le script contrôle les clés et les identités comptables du CSV puis calcule les projections avec des nombres décimaux. Les fenêtres de 18 mois sur bases 2022 et 2023 donnent des erreurs absolues pondérées de 8,34 % et 7,94 % avec +5 % de CA et +3 % de charges. La variante à +5 % et +5 % donne 3,87 % et 4,12 %. Les deux fenêtres ont six mois en commun. La comparaison complémentaire à horizon de douze mois porte sur trois exercices distincts.

## Limites des essais

Aucune session Excel de bureau n’a été exécutée. Le rendu Calc et les tests de calcul ne vérifient pas les menus natifs d’Excel. Le module VBA et la requête Power Query ont fait l’objet d’une lecture de code, sans exécution dans Microsoft Office. Le premier nécessite une copie XLSM de Pilotage et la seconde une plage nommée CheminSource. L’essai local proposé figure dans 03_Excel/Lire_moi.md. La qualité prédictive hors de l’historique simulé reste à mesurer.

## Support du comité de direction

Le fichier **10_Slides/Comite.pptx** comporte dix diapositives. Les contrôles de structure ont identifié cinq tableaux PowerPoint natifs, un graphique à deux courbes avec son classeur embarqué et dix pages de notes orales avec sources. Les 36 points du graphique et les valeurs du classeur intégré ont été rapprochés des deux scénarios recalculés sur les données mensuelles de 2025. Ces valeurs constituent un instantané autonome. Modifier les hypothèses dans Excel ne met pas automatiquement le diaporama à jour.

Les dix diapositives ont été contrôlées après rendu par LibreOffice Impress. Les captures des pages 3 et 9 proviennent de la démonstration web. Les neuf transitions Morph par objet de la version initiale sont présentes dans le fichier, avec fondu de repli. Le contrôle de leur définition n’inclut pas la lecture animée dans Microsoft PowerPoint. L’édition des objets dans cette application reste également à confirmer. La présentation utilise IBM Plex Sans. Le rendu peut varier si PowerPoint lui substitue une autre police.
