# Procès-verbal de contrôle de la chaîne de données

Aissatou Diallo / Horizon Group

**Horizon Group V2, édition du 25 décembre 2026.** Contrôles effectués sur Python 3.12.16 sous Linux. Les sources sont simulées. Les résultats ci-dessous concernent les fichiers techniques fournis.

| Vérification effectivement exécutée | Résultat observé |
| --- | --- |
| Préservation de la source | Les huit fichiers de données de référence sont identiques octet par octet à ceux de la première archive. |
| Collecte depuis la graine 3110 | Les 48 lots, soit 2 073 600 événements antérieurs, reproduisent le brut décompressé. |
| Relecture indépendante du brut | Les deux exécutions retrouvent les mêmes rejets, agrégats, résultats de modèles et sorties V2. Les contenus des quatre tables SQLite ont été comparés ainsi que les observations Parquet. |
| Nettoyage | 10 400 lignes reçues, 23 doublons exacts et 9 lignes hors domaine exclus, 10 368 lignes retenues. |
| Cas négatifs | Sept perturbations sur le CA manquant, les alertes, le pôle, la cible, l’EBITDA, le mois et l’occupation sont écartées. Une huitième perturbation, deux versions valides sous la même clé, bloque le traitement. |
| SQLite | L’intégrité du fichier est confirmée. Les huit contrôles de Qualite.sql renvoient zéro erreur. Les quatre pôles sur quatre années réconcilient l’écart d’EBITDA avec l’effet ventes et l’effet charges. |
| Scénarios SQL et Python | 240 comparaisons concordantes sur les ventes, les charges et l’EBITDA cumulés. Le calcul couvre 4 exercices × 5 sélections de pôle × 4 sélections de contrat × 3 couples de taux. |
| Limites des scénarios | Année absente, pôle inconnu, type de contrat inconnu et taux inférieur à −100 % rejetés. La marge reste vide quand les ventes sont nulles. |
| Valeurs enregistrées dans les classeurs | Les valeurs de Simulation!C12 dans Pilotage.xlsx et Forecast!G15 dans Prevision_18_mois.xlsx concordent avec les 30 557 305,56 € obtenus par SQLite. |
| Entrées des modèles | Les onze variables restent identiques lors d’une modification des montants budgétés, des montants réalisés et de la cible. Les périodes d’apprentissage, de validation et de test sont disjointes. |
| Réentraînement | Les probabilités et métriques des trois modèles concordent avec les résultats archivés. Le réseau indépendant retrouve les probabilités publiées avec un écart absolu maximal inférieur à 0,000000005. |
| Revue mensuelle | Les 12 files de 22 lignes reproduisent 264 contrôles. SQL et Python retrouvent les mêmes effectifs détectés et les mêmes sommes par pôle et au total. |
| Notebook | Les sept cellules de code ont été exécutées avec Python dans l’ordre du carnet. Les sorties sont enregistrées et la structure du fichier a été contrôlée avec nbformat. |

## Réexécution depuis la racine du projet

Après installation des dépendances décrites dans le dossier Python, exécuter les commandes suivantes dans un répertoire de travail décompressé.

```text
python 05_Python/Verifier.py --entrainer
python 05_Python/Analyse.py --collecte --sortie Recalcul_collecte
python 05_Python/Analyse.py --sortie Recalcul_brut
python 06_DL/Reseau.py
```

Le contrôle compare les valeurs numériques des résultats avec les archives livrées. Les horodatages internes des conteneurs compressés peuvent varier. De petits écarts d’arrondi dépendent des bibliothèques numériques. Pour une comparaison reproductible, utiliser la version de Python et les dépendances indiquées, sans modifier les fichiers de référence.

## Limites de validation

La lecture des valeurs enregistrées dans les classeurs ne lance pas le moteur de calcul de Microsoft Excel. Les contrôles SQLite et Python ne chargent ni le modèle tabulaire ni les expressions DAX dans Power BI Desktop. Ils fournissent des chiffres de référence à rapprocher lors de la recette sur Windows. Le composant visuel Jupyter n’a pas été testé.

La précision de 98,11 % concerne les 264 positions de revue sur une simulation. La couverture des 1 619 lignes défavorables n’atteint que 16,00 %. Les 897 221 € repérés ne doivent jamais être présentés comme des économies réalisées.

