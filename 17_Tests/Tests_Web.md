# Vérifications de la démonstration web

Aissatou Diallo / Horizon Group

La configuration vidéo et les liens décrits ici correspondent à l’édition signée. Les contrôles métier ci-dessous portent sur le code HTML et JavaScript de l’étude Horizon Group V2 et ses médias. Les résultats ne préjugent pas de l’exécution dans Power BI Desktop.

## Contrôles effectués

| Vérification | Résultat constaté |
| --- | --- |
| Instantané local | La régénération à partir des trois fichiers de 07_Data restitue le même fichier de données. Les 576 couples mois, pôle et contrat concordent avec les lignes de Mensuel.csv. |
| Filtres sur les agrégats | 80 périmètres contrôlés, soit quatre exercices, cinq sélections de pôles et quatre sélections de contrats, totaux compris. Les sommes et la marge pondérée concordent. |
| Projections | 400 scénarios contrôlés avec les taux annuels de ventes et de charges (+5, +3), (0, 0), (−10, +20), (+20, −10) et (+3, +7). Les dix-huit mois et les six trimestres se réconcilient avec le total indépendant. |
| Scénario de référence | Les dix-huit lignes coïncident avec Prevision_18_mois.csv, sur la base 2025 à +5 % et +3 %. EBITDA cumulé de 30 557 305,56 €. |
| Tests rétrospectifs | Vingt comparaisons avec Backtest_18_mois.csv sur les deux cohortes complètes, les quatre pôles et l’ensemble, à taux nuls et aux taux de référence. Les montants, le biais, la MAE et le WAPE concordent. |
| Modèles | La bascule entre les deux tris retrouve 259 cas pour 264 examens mensuels cumulés et 257 cas pour 260 examens annuels sur les mêmes 1 619 cas positifs. La validation et le test sont distincts. |
| Navigation et réinitialisation | Test des cinq rubriques dans Chromium en mode local. Passage de Résultats à Prévisions avec reprise puis modification indépendante du périmètre. Retour aux valeurs de référence vérifié. |
| Exports CSV | Téléchargement de 12 lignes pour 2022, Support, Forfait, de 144 lignes pour tout 2025 et des 18 mois projetés pour 2024, Support, Régie, avec ventes à +6 % et charges à +2 %. |
| Adaptation écran | Cinq vues testées à 320, 360, 390, 768, 1 024, 1 280 et 1 440 pixels de large. Aucun débordement global de page ou de boutons constaté. Les tableaux longs défilent dans leur propre cadre. |
| Confidentialité locale | Aucune requête HTTP ou HTTPS de l’application pendant la navigation testée. Aucun compte demandé. |
| Vidéo | Une simulation Power BI en 1 920 × 1 080, de 54 secondes. |

La vérification du moteur est reproductible avec Node.js 18 ou une version ultérieure, sans installation de modules supplémentaires. Depuis la racine extraite, exécuter `node 17_Tests/Verifier_web.cjs`. L’option `--liens` ajoute la vérification de présence des neuf documents et de la vidéo après assemblage de l’archive. Ce contrôle porte sur les chemins et la présence de contenu.

Le contrôle avec l’option de vérification des liens a été exécuté sur le dossier assemblé. Les dix ressources sont présentes et non vides.

## Limites

Les essais de navigation ont utilisé Chromium sous Linux. Ils ne garantissent pas le comportement de tous les navigateurs, d’un hébergement futur ou du lecteur de fichiers d’un téléphone. La page contient un projet source PBIP téléchargeable. Aucun bouton ne promet de PBIX validé.
