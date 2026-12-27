# Horizon Group · démonstration du pilotage budgétaire

Aissatou Diallo / Horizon Group

Ouvrir **index.html** une fois le dossier extrait. L’application fonctionne en local dans un navigateur récent, avec JavaScript activé. Les chiffres sont issus d’un jeu simulé. Aucune donnée n’est envoyée à un serveur.

## Parcours de lecture

1. Dans **Résultats**, observer l’écart d’EBITDA. Le budget est de 18 743 894 € et le réalisé de 16 794 513 €. L’écart atteint donc −1 949 381 €.
2. Sélectionner **Support** dans la comparaison. L’écart tombe à −1 068 278 €. Le pôle représente environ 55 % de l’écart défavorable du groupe. Une deuxième sélection du même pôle rétablit la vue d’ensemble.
3. Avec **Support** sélectionné, cliquer sur **Voir les prévisions**. L’exercice de base, le pôle et le contrat sont repris. La projection conserve ensuite ses propres filtres. La navigation par l’onglet Prévisions permet de retrouver la dernière simulation.
4. Déplacer les deux curseurs de variation annuelle. Les mois 13 à 18 sont calculés à partir des mois 1 à 6 déjà projetés. **Réinitialiser** dans cette vue rétablit 2025, tous les pôles, tous les types de contrat, +5 % de ventes et +3 % de charges. Le cumul d’EBITDA est de 30 557 305,56 €.
5. Déplier **Tester mes taux sur deux périodes passées**. Les deux périodes d’origine disposant de 18 mois complets pour la comparaison sont 2022 et 2023. Elles se chevauchent. Le calcul de contrôle conserve le pôle et le type de contrat de la simulation. Il distingue les hypothèses du scénario et la performance constatée sur l’historique.
6. Dans **Modèles**, comparer la revue mensuelle et le classement annuel. Le périmètre de test complet est affiché pour éviter de présenter les performances d’ensemble comme celles d’un seul pôle.
7. Dans **Données**, exporter les lignes filtrées. Cette vue partage ses trois filtres avec Résultats. L’export de prévision comprend les dix-huit mois du scénario affiché.

Les totaux sont calculés avant arrondi. Les exports utilisent le point-virgule comme séparateur et la virgule décimale. Sur un petit écran, les tableaux larges peuvent défiler horizontalement.

## Emplacement des fichiers

Le dossier **Interface** contient le style, le code JavaScript, les polices et les données locales. Leurs chemins sont relatifs. Les indicateurs, les modèles et les exports restent utilisables si seul le dossier de démonstration est copié. La vidéo et les liens de téléchargement exigent les autres dossiers de l’archive à leur emplacement d’origine.

**Ressources** propose le projet source PBIP et sa documentation, les analyses, le code, les classeurs et les présentations. La vidéo illustre la navigation dans le rapport Power BI au moyen d’une simulation. Cette démonstration n’exécute aucun moteur DAX.

## Reproduire l’instantané

Le script facultatif **actualiser.py** relit les trois fichiers Mensuel.csv, Evaluation.csv et Scores.csv.gz dans le dossier 07_Data. Il vérifie le périmètre du cas puis remplace uniquement Interface/data.js. Depuis le dossier de démonstration, exécuter `python actualiser.py` avec Python 3 puis rouvrir la page. La consultation ordinaire ne nécessite aucune installation.

Le script s’applique au périmètre de l’étude et aux règles de classement fournies. En cas de changement de structure ou d’exercice, réexaminer les filtres, les comparaisons et les légendes avec les nouvelles données avant diffusion.
