# Refaire les analyses avec SQLite

Aissatou Diallo / Horizon Group

Ouvrir une copie de `../07_Data/Etude.sqlite` dans un client SQLite. Les requêtes de lecture fonctionnent hors connexion. Les chiffres sont exprimés en euros, les proportions en décimal.

| Fichier | Utilisation |
| --- | --- |
| Qualite.sql | Les huit contrôles renvoient zéro anomalie sur la livraison. Les totaux par mois, pôle et type de contrat sont recalculés depuis Faits. |
| Passerelle.sql | Rapprocher les effets ventes et charges de la variation d’EBITDA. La dernière colonne compare l’EBITDA du pôle à l’exercice précédent. |
| Scenario.sql | Projeter 18 mois à partir d’une année complète. Modifier les cinq valeurs en tête de requête dans une copie de travail. |
| Revue_mensuelle.sql | Comparer les cas détectés, les faux positifs et les écarts défavorables couverts, dans chaque pôle et au total. |
| Analyses.sql | Rejouer les vues et les repères de la première étude. Ses deux dernières requêtes portent sur les 260 rangs de l’année entière. |
| Preparation.sql | Construire les vues et index à partir des tables importées par Analyse.py. Ce script écrit dans la base. Il est inutile sur la copie fournie, dont les vues sont déjà créées. |

## Cas à tester

- Avec `VALUES (2025,NULL,NULL,0.05,0.03)`, les ventes atteignent 136 778 887,93 € et les charges 106 221 582,37 €. Le résultat cumulé est de 30 557 305,56 € et la marge de 22,34 %.
- Avec `VALUES (2024,'Support','Régie',0.05,0.03)`, le périmètre est limité à la régie du pôle Support. L’horizon couvre janvier 2025 à juin 2026.
- Une année absente ou une catégorie non reconnue renvoie explicitement un périmètre invalide et un résultat NULL.

Le premier argument est l’exercice source. Les deux suivants reprennent les libellés exacts de Groupe et Famille. NULL signifie tous les membres. Les deux derniers arguments représentent la variation annuelle des ventes et celle des charges. Le taux de 5 % s’écrit 0.05 dans SQLite.

Chaque mois de l’année projetée reprend le même mois de l’exercice source. Les six mois suivants appliquent une deuxième fois les deux taux à la base déjà projetée. La requête vérifie que les douze mois de la sélection sont complets et que les clés ne se répètent pas.

Les agrégats du tableau de bord correspondent à Mensuel. Dans Faits, une ligne est une observation de contrat pour un mois donné. La jointure avec Scores est limitée aux observations de test 2025. Les lignes de la revue sont sélectionnées à l’échelle du groupe avant toute ventilation par pôle.

