# Vérifier Horizon Group V2

Aissatou Diallo / Horizon Group

Le [rapport de contrôle](Validation.pdf) distingue les essais terminés sous Linux des étapes nécessaires dans Power BI Desktop. Ouvrir la [fiche de recette](Recette_Desktop.html) dans un navigateur pour consigner les tests Windows. Les 24 réponses sont initialement « Non testé ». Le bouton JSON permet une reprise, le bouton texte produit un compte rendu lisible. Les réponses ne quittent pas le poste.

## Étape 1 · Contrôler les sources

Depuis la racine décompressée, utiliser Python 3.10 ou plus récent pour les scripts standard. Les dépendances des modèles sont précisées dans le dossier 05. Travailler sur une copie et conserver le fichier d’origine.

| Contrôle | Procédure | Portée |
|---|---|---|
| Structure | `python 17_Tests/Verifier_structure.py` | Références des objets, géométrie du canevas, liens entre les définitions, concordance des sources embarquées, périmètres des quatre rôles et 560 projections. |
| Données et modèles | `python 05_Python/Verifier.py --entrainer` | Nettoyage, contrôles SQL, 240 comparaisons, séparation temporelle, reproduction des trois modèles et références de calcul dans Excel. |
| Analyse financière | `python 08_Analyse/Comparer_scenarios.py` | Recalcul indépendant des hypothèses, des variations et des erreurs passées. |
| Démonstration web | `node 17_Tests/Verifier_web.cjs --liens` | Depuis l’archive complète. Calculs locaux des 400 scénarios, 20 comparaisons historiques, classements et 10 ressources. |

Les 560 scénarios croisent 80 périmètres avec sept couples de taux. Les autres séries recoupent ces scénarios. Éviter de les additionner.

### Traces des essais de structure

- [tom1.log](Preuves/tom1.log) et [tom2.log](Preuves/tom2.log) consignent la lecture de la V1 puis de la V2 par Microsoft.AnalysisServices 19.113.11 sous .NET 8, en mode Power BI. Une sérialisation puis une nouvelle lecture TMDL conservent les nombres de tables et de mesures. Aucun serveur Analysis Services n’a exécuté ces mesures.
- [P-schemas.json](Preuves/P-schemas.json) contient les adresses des 16 schémas Microsoft utilisés. Le contrôle couvre 145 fichiers déclarant un schéma, notamment PBIP, PBIR, PBISM, pages, visuels et signets. Les thèmes et le fichier BIM ne figurent pas dans ce décompte. Les schémas ne garantissent pas que chaque option visuelle sera interprétée par Desktop.
- [parser.log](Preuves/parser.log) couvre les huit requêtes M analysées avec @microsoft/powerquery-parser 6.1.0. [lex.log](Preuves/lex.log) reprend le tri des dépendances des 55 mesures et l’analyse lexicale des quatre requêtes de test. Les nombres à côté des fichiers DAX comptent les unités lexicales. Aucune évaluation de données n’intervient dans ces deux opérations.
- [verify.log](Preuves/verify.log) présente les résultats du contrôle structurel reproductible. Les autres protocoles sont [Tests_Finance.md](Tests_Finance.md), [Tests_Python_SQL.md](Tests_Python_SQL.md) et [Tests_Web.md](Tests_Web.md).

## Étape 2 · Exécuter les contrôles dans Power BI Desktop

Après actualisation, dans la vue Requête DAX, créer une requête vide par fichier et exécuter le texte complet. Utiliser la syntaxe DAX avec séparateurs standard. Si le logiciel signale une erreur, relever la première ligne, le texte intégral et la version installée. Quitter la simulation de rôle avant tout contrôle au niveau du groupe.

| Requête | Résultat attendu |
|---|---|
| [Controle_Desktop.dax](Controle_Desktop.dax) | Exactement 44 lignes avec le statut OK. Totaux, période absente, filtres, registre, projections et classement. Voir [Attendus_DAX.csv](Attendus_DAX.csv). |
| [Controle_55_mesures.dax](Controle_55_mesures.dax) | 220 lignes avec le statut OK, 55 par pôle en 2025. Tous contrats, méthode Logistique, croissance des ventes de 5 %, hausse des charges de 3 %. L’horizon M01 isole janvier 2026. Voir [Attendus_55_mesures.csv](Attendus_55_mesures.csv). |
| [Controle_mensuel.dax](Controle_mensuel.dax) | 18 périodes identiques à [Prevision_18_mois.csv](../07_Data/Prevision_18_mois.csv), à un centime d’arrondi près. |
| [Detail_RLS.dax](Detail_RLS.dax) | Quatre pôles et les totaux du fichier [Attendus_RLS.csv](Attendus_RLS.csv). Cette requête seule ne prouve pas la sécurité par ligne. |

Le [générateur de contrôles](Construire_controle_mesures.py) relit le catalogue des mesures dans son ordre de livraison et les CSV de référence. Il réécrit uniquement la seconde requête et ses 220 valeurs attendues. Après modification du catalogue, revoir également l’association des intitulés aux calculs du générateur.

## Étape 3 · Tester l’usage réel

Tester les relations, les cinq signets et les pages contextuelles dans le rapport. Pour chaque rôle, vérifier séparément que les trois pôles exclus restent invisibles dans les deux faits, y compris après suppression des filtres et pendant l’extraction. Comparer les montants au guide et aux références par pôle.

Enregistrer ensuite une copie PBIX sans simulation de rôle. Fermer Desktop, rouvrir le PBIX et tester une copie seule sur un autre poste. Conserver le fichier effectivement testé, sa version, les captures, les résultats des requêtes et le compte rendu daté. Une anomalie doit être corrigée puis retestée avant la diffusion.

## Vérification de la fiche elle-même

La saisie locale a fait l’objet d’un essai dans Chromium sous Linux. Les quatre textes DAX intégrés concordent avec les fichiers. Un statut d’échec et un commentaire accentué ont été exportés en texte et en JSON, puis restitués depuis le JSON. L’affichage a été contrôlé à 360, 768 et 1 460 pixels sans appel réseau. Les résultats d’essai du formulaire sont exclus de l’archive.

