# Horizon Group V2 • Première ouverture sous Windows

Aissatou Diallo / Horizon Group

**Le fichier PBIX reste à produire.** Les fichiers fournis sont les sources d’un projet Power BI en mode Import. Ils ont fait l’objet de contrôles techniques hors Desktop. Ils ne contiennent aucun cache de données préchargé.

## Première ouverture

1. Extraire toute l’archive dans un chemin court, par exemple `C:\HG2`. Si le téléchargement vient du navigateur, travailler dans un dossier local de confiance.
2. Dans `01_BI/P`, ouvrir `Aissatou_Diallo_HG.pbip` avec une version récente de Microsoft Power BI Desktop pour Windows. Conserver à côté les dossiers `HG.Report` et `HG.SemanticModel`. Les deux archives utilisent le même chemin, 01_BI/P.
3. Si l’option de préversion des projets ou du format PBIR est proposée et désactivée dans cette version, l’activer dans les options puis redémarrer Desktop.
4. Cliquer sur **Accueil**, puis **Actualiser**. Attendre le chargement des huit tables. Le rapport lit deux copies compressées des sources dans les requêtes. Il ne nécessite pas de chemin à reconfigurer.
5. Choisir 2025, tous les pôles et tous les contrats. Le contrôle de départ est un EBITDA de 16 794 513 € pour un budget de 18 743 894 €. Consulter le [guide](Guide/Guide.pdf) pour les détails.

## Recette et conversion

Dans l’archive complète, ouvrir `17_Tests/Recette_Desktop.html`. Cette fiche locale permet de copier les quatre requêtes et de sauvegarder les résultats. Commencer sans rôle actif par les 44 tests de `Controle_Desktop.dax` puis par les 220 contrôles de `Controle_55_mesures.dax`. Examiner aussi les cas par mois et par pôle. Tester les quatre rôles individuellement dans le rapport.

Après contrôle, quitter la simulation de rôle et réinitialiser les sélections de chaque page. Depuis **Fichier**, choisir **Enregistrer sous**, sélectionner le format Power BI Desktop (*.pbix) et saisir `HorizonGroup_V2.pbix`. Fermer Desktop et rouvrir cette copie. Tester ensuite le PBIX seul sur un second poste avec Desktop, sans actualiser. Conserver le PBIP initial.

Si une erreur survient, conserver son texte et la version de Desktop. Masquer les éventuels chemins personnels avant de transmettre la capture. Éviter toute diffusion du PBIX avant la fin de la recette.

[Procédure Microsoft sur les projets Desktop](https://learn.microsoft.com/fr-fr/power-bi/developer/projects/projects-overview)

