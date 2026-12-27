# Horizon Group | Contrôle de gestion et prévision

Aissatou Diallo • Étude sur données simulées de 2022 à 2025

## Une démonstration en trois minutes

1. Dans **Pilotage.xlsx**, ouvrir la feuille **Synthèse**. Pour 2025, le groupe enregistre 16 794 513 € d’EBITDA, soit 1 949 381 € sous le budget. Le pôle Support porte 1 068 278 € de cet écart.
2. Dans **Prevision_18_mois.xlsx**, ouvrir **Forecast**. Sélectionner *Support* en E5 et *Abonnement* en G5. Laisser C5 sur 2025. À la ligne 54, rapprocher les ventes du budget (−335 533 €) puis les charges (+131 559 € de coûts, soit −131 559 € d’effet sur le résultat). I54 indique −467 092 €.
3. Rétablir *Tous* en E5 et G5. Avec +5 % de CA et +3 % de charges, G15 affiche 30 557 306 € d’EBITDA sur 18 mois. Passer la hausse des charges à 5 % en E6. L’EBITDA descend à 27 740 461 € après arrondi. La différence mesure la sensibilité du résultat aux hypothèses.
4. Rétablir E6 à 3 %. Le contrôle C7 doit indiquer *Complète*. Si C7 affiche *À revoir*, corriger les cellules de saisie avant d’utiliser les montants. Travailler dans une copie pour conserver la configuration initiale.

## Modifier les hypothèses

| Cellule de Forecast | Champ | Valeurs possibles | Référence |
|---|---|---|---|
| C5 | Dernier exercice observé | Année entière de 2022 à 2025 | 2025 |
| E5 | Pôle | Tous, Conseil, Formation, Logiciels ou Support | Tous |
| G5 | Contrat | Tous, Abonnement, Forfait ou Régie | Tous |
| C6 | Variation annuelle du CA | De −50 % à +100 % | 5 % |
| E6 | Variation annuelle des charges | De −50 % à +100 % | 3 % |

Saisir les taux avec leur signe %. Le filtre *Tous* correspond au caractère générique affiché en ligne 8. La marge en H15 divise l’EBITDA cumulé par le chiffre d’affaires cumulé. Le format entre parenthèses signale les valeurs négatives.

Les mois 1 à 12 reprennent le même mois de l’année de base et appliquent une fois les taux. Les mois 13 à 18 reprennent les six premiers mois projetés et appliquent à nouveau les taux. Les calculs utilisent les montants avant arrondi. Les dates dépendent de l’exercice choisi. La colonne I compare chaque mois projeté au même mois un an auparavant. Le cumul I15 utilise donc une base glissante. Pour comparer deux scénarios, relever G15 avant et après modification des taux.

Les lignes 42 à 54 analysent l’écart historique. L’effet CA se calcule par différence entre réalisé et budget. L’effet charges prend le signe inverse afin de traduire son impact sur l’EBITDA. Dans la feuille Synthèse de Pilotage, la ligne 12 présente au contraire le montant du dépassement des charges avec un signe positif.

## Contenu des classeurs

- **Sources.xlsx** regroupe les agrégats mensuels, les résultats d’évaluation des modèles et les définitions.
- **Pilotage.xlsx** présente les réalisations, le budget et la simulation du groupe sur base 2025. La feuille Simulation permet de modifier les deux taux en C6 et C7.
- **Prevision_18_mois.xlsx** étend le calcul aux filtres croisés. La feuille Donnees contient une copie des 576 lignes utiles de Mensuel.csv. Le champ Période est une date au premier jour du mois.

Les trois classeurs contiennent les données nécessaires à leur ouverture. Aucun script ni aucune macro n’est nécessaire. Les copies de données ne se synchronisent pas entre elles. Pour vérifier les calculs, exécuter **Comparer_scenarios.py** dans le dossier 08_Analyse avec Python 3.9 ou plus récent. La prévision suit les hypothèses financières, indépendamment du modèle de classement des dossiers.

## Import facultatif des données mensuelles

Dans un classeur de travail, saisir dans une cellule le chemin absolu de **07_Data/Mensuel.csv** et nommer cette cellule **CheminSource**. Créer une requête vide, ouvrir son éditeur avancé, coller le contenu de **PowerQuery.pq** et charger dans une feuille distincte. Vérifier les 576 lignes, les 12 colonnes et le CA de 2025 avant toute utilisation. La requête charge une table de contrôle et ne remplace aucune formule. Si le chemin change, actualiser la cellule nommée.

## Export PDF facultatif sous Excel de bureau

Enregistrer une copie de **Pilotage.xlsx** au format XLSM. Examiner le code de **ExportPDF.bas**, puis importer ce module dans le projet VBA de cette copie. Vérifier que le nom de la feuille *Synthèse* conserve ses accents après import du fichier Windows-1252. Exécuter **ExporterLaSynthese** si la politique locale autorise les macros. La procédure exporte B2:F27 de Synthèse dans un PDF horodaté à côté de la copie. Le fichier reste distinct de la note d’arbitrage remise à la direction.

Consulter **17_Tests/Tests_Finance.md** pour les essais effectués et les limites de validation.
