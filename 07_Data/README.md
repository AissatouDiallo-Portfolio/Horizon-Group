# Registre des données d’Horizon Group

Aissatou Diallo / Horizon Group

Le jeu de référence reproduit une activité de services sur 48 mois, de janvier 2022 à décembre 2025. Tous les contrats, montants et signaux sont simulés. L’identifiant désigne une observation et n’identifie aucune personne.

## Flux et niveau de détail

1. La collecte locale génère 200 jalons par observation. PyArrow écrit puis agrège 48 lots Parquet temporaires, soit 2 073 600 événements. Seuls les volumes d’alertes par ligne sont conservés dans les fichiers de distribution.
2. L’extraction contient 10 400 lignes, dont 23 doublons et 9 lignes hors domaine introduits pour vérifier les contrôles. La préparation normalise les libellés, vérifie les bornes, l’unicité et les identités comptables. Une contradiction entre deux lignes valides portant la même clé provoque un arrêt.
3. Les 10 368 observations retenues couvrent quatre pôles et trois types de contrat. Chaque combinaison fournit 18 lignes par mois. Le poids égal des groupes résulte de la simulation et ne reflète aucune répartition réelle du marché.
4. L’agrégation donne 576 lignes mensuelles. La modélisation de risque conserve le détail des 2 592 observations de test en 2025. Le scénario à 18 mois utilise les ventes et charges agrégées.
5. SQLite conserve les tables historiques Faits, Mensuel, Scores et Evaluation, ainsi que les vues V_Metier, V_Pilotage et V_Revue. Les sorties supplémentaires de la V2 sont des fichiers CSV séparés. La base d’origine demeure inchangée.

## Fichiers historiques

| Fichier | Contenu |
| --- | --- |
| Extraction.csv.gz | Brut de 10 400 lignes. pandas sait le décompresser directement. |
| Rejets.csv | Clés, montants et raison de rejet de chaque ligne exclue |
| Observations.parquet | 10 368 faits propres, détail par observation |
| Mensuel.csv | 576 agrégats sur la clé Mois, Groupe et Famille |
| Dictionnaire.csv | Champs élémentaires et unités. Une somme de Cible donne un nombre de lignes défavorables. |
| Etude.sqlite | Base autonome et vérifiable |
| Evaluation.csv | Six lignes, une par jeu de validation ou de test et par modèle. Les colonnes Examines et Detectes concernent le premier dixième de la période entière. |
| Scores.csv.gz | Scores sur 2025 et rang annuel, du plus élevé au plus faible |

## Sorties supplémentaires V2

| Fichier | Lecture |
| --- | --- |
| Revue_mensuelle.csv | 2 592 lignes de test. RangMensuel recommence à 1 chaque mois, Revu vaut 1 pour les 22 premières places. EcartDefavorable vaut max(Objectif − EBITDA, 0), même si la ligne n’est pas sélectionnée. |
| Performance_poles.csv | Résultats de chaque stratégie par pôle avec un total Tous. Isoler Tous ou les pôles avant toute somme pour éviter de compter deux fois les lignes. |
| Performance_mois.csv | 12 mois par stratégie. La sélection est commune à tous les pôles. |
| Capacite.csv | Sensibilité du modèle retenu à cinq quotas mensuels |
| Calibration.csv | Classes de probabilité, effectifs, moyenne annoncée et fréquence observée. La borne supérieure est incluse. La borne inférieure est exclue, sauf zéro. |
| Prevision_18_mois.csv | Trajectoire groupe sous hypothèses de croissance de 5 % des ventes et 3 % des charges |
| Backtest_18_mois.csv | Erreurs des trajectoires appliquées aux exercices 2022 et 2023. Trois agrégats, deux méthodes et cinq périmètres. Isoler Tous pour le groupe. |
| Backtest_detail.csv | Détail de l’EBITDA mensuel projeté et réalisé par période et méthode pour le groupe |

## Définitions à conserver lors d’une jointure

- **Cible** vaut 1 quand l’EBITDA est strictement sous son objectif. Les comptes positifs sont donc des alertes défavorables.
- **Score** est la probabilité produite par le modèle retenu en validation. Les scores ne sont disponibles qu’en 2025. Les autres années ne représentent ni des zéros ni une absence de risque.
- **MontantRepere** est la somme des écarts défavorables sur les seules lignes revues. **Couverture** divise cette somme par la totalité des écarts bruts défavorables. **BiaisProba** mesure la probabilité moyenne moins la fréquence observée.
- **MAE** est la moyenne des erreurs absolues par mois. **RMSE** est la racine de la moyenne des erreurs au carré. **WAPE** rapporte la somme des erreurs absolues à la somme des réalisations en valeur absolue.
- Les mesures de probabilité du tri par budget sont laissées vides. Ce tri ne produit aucune probabilité.

## Gouvernance proposée pour un usage réel

Le contrôle de gestion vérifie la version du budget et la clôture. L’équipe données contrôle les clés, les transformations et le rapprochement des totaux. Le responsable de pôle examine les alertes de son périmètre et documente la décision. Le responsable du modèle suit les erreurs, la calibration et la couverture par pôle à chaque période.

Les CSV et SQLite exposent toutes les lignes à toute personne détenant les fichiers. Aucun rôle Power BI ne protège une copie de ces fichiers. Pour un usage réel, séparer les extractions selon les habilitations, limiter les colonnes, protéger le stockage et tenir un registre des versions. Ne jamais publier les données contractuelles réelles dans un dépôt public.

Les partitions de collecte sont traitées successivement sur une seule machine. Le jeu agrégé et les matrices d’apprentissage tiennent en mémoire. L’essai à plusieurs millions d’événements démontre une technique de traitement par lots, sans attester une exploitation distribuée.

