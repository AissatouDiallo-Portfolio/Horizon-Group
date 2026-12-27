# Prédire le risque de retard budgétaire

Aissatou Diallo / Horizon Group

## Question de gestion

Chaque mois, 216 observations de contrats arrivent en revue budgétaire. L’équipe ne peut en examiner que 22. L’enjeu est de repérer les écarts avant la clôture en utilisant uniquement les informations disponibles au lancement. Un cas positif signifie que l’EBITDA du mois est inférieur à l’objectif de ce contrat.

Le script construit les variables, entraîne trois modèles et mesure les écarts que chacun aurait permis de placer en tête de liste. Le montant d’un écart entre dans l’évaluation après la clôture. Il n’est jamais utilisé pour calculer le score.

## Reproduction sous Windows

Depuis la racine du dossier décompressé, avec Python 3.12 disponible dans le terminal, créer un environnement de travail dédié.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r 05_Python\requirements.txt
.\.venv\Scripts\python.exe 05_Python\Verifier.py --entrainer
.\.venv\Scripts\python.exe 05_Python\Analyse.py
.\.venv\Scripts\python.exe 05_Python\Analyse.py --collecte --sortie Essai
.\.venv\Scripts\python.exe 06_DL\Reseau.py
```

Une fois les bibliothèques installées, les calculs sont locaux. Sous Linux ou macOS, utiliser l’exécutable Python de l’environnement et les séparateurs de chemin adaptés. La création de l’environnement et la consultation du notebook sont facultatives pour ouvrir les supports fournis.

| Fichier | Rôle |
| --- | --- |
| Analyse.py | Relit le brut livré, contrôle les données, entraîne les modèles, crée les vues SQL et appelle Evaluation.py. |
| Evaluation.py | Recalcule la file mensuelle, les erreurs par pôle, la calibration et les trajectoires financières. |
| Verifier.py | Vérifie le jeu livré, les cas limites, les requêtes et les valeurs enregistrées des deux classeurs. Le drapeau `--entrainer` ajoute le réentraînement. |
| Etude.ipynb | Sept cellules de calcul avec sorties. Dans un environnement Jupyter disposant du même noyau, ouvrir depuis ce dossier ou la racine du projet. |
| ../06_DL/Reseau.py | Définit le réseau et permet de le tester séparément avec la même architecture. |

La première exécution d’Analyse.py crée `Recalcul`. Ajouter `--collecte` pour régénérer les événements antérieurs et le brut. `--conserver` conserve les 48 partitions et `--copies 5` multiplie par cinq le nombre de lignes de la simulation. Les deux dernières options nécessitent `--collecte`. Un changement d’échelle donne un autre échantillon et d’autres scores. Utiliser un dossier distinct avec `--sortie` pour préserver un essai précédent.

## Variables et périodes

Les quatre signaux numériques sont le nombre de jalons décalés sur les 200 derniers, le taux de charge réservé, l’indice de coûts et la durée du contrat. Les quatre pôles et les trois catégories de contrats sont encodés à partir de référentiels fixes. Les onze entrées ne contiennent ni le réalisé ni les résultats du mois.

| Échantillon | Période | Lignes | Utilisation |
| --- | --- | ---: | --- |
| Apprentissage | Janvier 2022 à septembre 2023 | 4 536 | Ajuster les paramètres et les transformations |
| Validation | Janvier à septembre 2024 | 1 944 | Départager les modèles selon la précision moyenne (AP) |
| Test | Janvier à décembre 2025 | 2 592 | Quantifier les résultats du choix arrêté |
| Marges temporelles | Quatrième trimestre 2023 et quatrième trimestre 2024 | 1 296 | Laisser les résultats se stabiliser sans les introduire dans l’ajustement |

La graine de simulation vaut 3110. Les variables de la régression et du réseau sont standardisées sur la période d’apprentissage. Les arbres de gradient boosting utilisent les valeurs d’origine. La régression obtient la meilleure AP de validation. Ce classement reste figé avant de mesurer les résultats du test.

## Résultats sur les douze mois du test

| Tri | AP validation | AP test | AUC test | Brier | Détections sur 264 contrôles | Montants défavorables repérés |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Régression logistique | 0,8864 | 0,8755 | 0,8057 | 0,1727 | 259 | 897 221 € |
| Gradient boosting | 0,8764 | 0,8658 | 0,7915 | 0,1792 | 255 | 847 281 € |
| Réseau de neurones | 0,8818 | 0,8697 | 0,7995 | 0,1755 | 253 | 856 298 € |
| Montant budgété décroissant | | | | | 158 | 535 602 € |

L’AP synthétise la précision aux différents niveaux de rappel. L’AUC indique la capacité à ordonner les observations positives avant les négatives. Le Brier est la moyenne des erreurs quadratiques entre probabilité annoncée et résultat binaire. Un Brier plus faible est préférable. Un simple classement par budget ne produit aucune probabilité.

**Lecture financière.** Les 1 619 lignes sous budget cumulent 3 426 978 € d’écarts défavorables. Les autres lignes compensent en partie ce montant, ce qui ramène l’écart net du groupe à −1 949 381 €. Les 897 221 € couverts par la revue représentent 26,18 % des écarts bruts défavorables. La revue ne démontre aucune économie réalisée.

**Capacité limitée.** Parmi les 264 lignes retenues par la régression, 259 sont positives. La précision atteint 98,11 %, mais le rappel reste limité à 16,00 %. Les 1 360 autres écarts passent hors de la sélection. Un taux de détection élevé dans la file ne dispense donc pas de contrôles comptables globaux.

Les 147 places attribuées au pôle Support concentrent plus de la moitié du dispositif. Une expérimentation pourrait réserver quelques créneaux à un échantillon aléatoire des autres dossiers pour mesurer les risques laissés de côté. Il faudrait mesurer les heures engagées et les corrections effectives avant de chiffrer un bénéfice.

## Deux conventions de classement

**Revue mensuelle V2.** Chaque mois, 10 % de 216 lignes, arrondis au supérieur, donnent 22 places. Les scores sont triés par ordre décroissant, avec l’identifiant croissant pour départager les égalités. Le filtre de pôle décrit le résultat de la file commune. Il ne redistribue pas les 22 places.

**Classement historique V1.** Les fichiers Evaluation.csv et Scores.csv.gz décrivent aussi le classement annuel rétrospectif de 2025. Le premier dixième de 2 592 lignes, arrondi au supérieur, comprend 260 lignes dont 257 écarts. Les anciennes présentations utilisent ce repère annuel. Il suppose de connaître tous les mois de 2025. La comparaison opérationnelle porte sur les 264 contrôles mensuels et ne réutilise jamais le rang annuel.

## Prévision à 18 mois

Le scénario de gestion utilise le profil saisonnier du dernier exercice et deux hypothèses annuelles distinctes, +5 % pour les ventes et +3 % pour les charges. Il ne dépend pas du modèle de classement. Au niveau du groupe, sa projection de janvier 2026 à juin 2027 atteint 30 557 305,56 € d’EBITDA.

| Base | Période observée | WAPE sans croissance | WAPE à +5 % et +3 % | Biais cumulé du scénario |
| --- | --- | ---: | ---: | ---: |
| 2022 | Janvier 2023 à juin 2024 | 8,30 % | 8,34 % | +1 890 016 € |
| 2023 | Janvier 2024 à juin 2025 | 8,77 % | 7,94 % | +1 867 888 € |

La WAPE rapporte la somme des erreurs absolues mensuelles à celle des réalisations en valeur absolue. Le biais cumulé additionne les projections moins les réalisations. Les deux fenêtres se chevauchent pendant six mois. Le scénario de croissance surestime le résultat dans les deux cas. Les erreurs observées invitent à réviser les hypothèses à chaque clôture plutôt qu’à présenter cette projection comme un engagement.

## Conditions d’utilisation

Les données simulées contiennent des relations fixées par construction. Les performances ne mesurent aucune efficacité en entreprise. Il faudrait confirmer la date de disponibilité de chaque signal, vérifier l’indépendance des contrats récurrents, suivre la dérive et soumettre les alertes à une revue humaine. Les performances agrégées ne justifient ni une évaluation individuelle ni un arbitrage automatique.

