# Le réseau de neurones apporte-t-il un gain ?

Aissatou Diallo / Horizon Group

Le réseau est un challenger de la régression logistique. Les deux modèles reçoivent exactement les mêmes données disponibles avant la clôture. Leur comparaison utilise le même découpage dans le temps, la même cible et le même quota mensuel.

## Rejouer le réseau

Depuis la racine du dossier extrait, après installation des dépendances de `05_Python/requirements.txt`, lancer `python 06_DL/Reseau.py`. Le script réentraîne le réseau sur les données Parquet livrées, calcule ses métriques et rapproche les probabilités obtenues des 2 592 probabilités archivées. Il n’utilise aucun fichier de modèle sérialisé.

## Choix techniques

- Onze variables en entrée. Les quatre variables quantitatives sont complétées par sept indicatrices de catégorie.
- Standardisation ajustée sur la période d’apprentissage. Trois couches cachées de 32, 16 et 8 unités appliquent la fonction ReLU. La sortie logistique représente le risque de finir sous le budget.
- Les poids et les biais représentent 1 057 paramètres. Le calcul est de 12 × 32 + 33 × 16 + 17 × 8 + 9.
- Optimiseur Adam, taux initial de 0,003, pénalisation L2 de 0,1 et plafond de 140 époques. Le contrôle reproduit s’est arrêté après 22 époques.
- Le mécanisme d’arrêt anticipé utilise 16 % de la période d’apprentissage, tirés en interne. Ce sous-ensemble aléatoire intervient uniquement pour l’arrêt du réseau. Les comparaisons finales reposent sur la validation ultérieure de 2024 et sur le test 2025.

## Décision

| Indicateur | Régression | Réseau |
| --- | ---: | ---: |
| AP de validation | 0,8864 | 0,8818 |
| AUC du test | 0,8057 | 0,7995 |
| Brier du test | 0,1727 | 0,1755 |
| Écarts détectés sur 264 revues mensuelles | 259 | 253 |
| Montant brut des écarts repérés | 897 221 € | 856 298 € |

La régression a été retenue sur le seul critère d’AP de validation. Le réseau ne justifie pas sa complexité supplémentaire sur ces données tabulaires. Les six détections supplémentaires de la régression sur le test constituent un constat rétrospectif. Cet écart ne garantit pas une supériorité générale.

Un prochain essai utile consisterait à exploiter les séquences de jalons dans leur ordre temporel, si l’historique réel est disponible et si les dates de collecte sont fiables. Ici, seules les fréquences d’alerte agrégées sont transmises au modèle.

