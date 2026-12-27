<p><a href="https://aissatoudiallo-portfolio.github.io/Horizon-Group/"><img src="visuels/projets.png" width="129" alt="Mes projets"></a> &nbsp; <a href="https://aissatoudiallo-portfolio.github.io/Horizon-Group/#HG/video"><img src="visuels/lecture.png" width="154" alt="Vidéo Power BI"></a> <a href="09_Note/Synthese.pdf"><img src="visuels/fiche.png" width="147" alt="Synthèse PDF"></a> <a href="#fichiers-et-code"><img src="visuels/sources.png" width="162" alt="Fichiers et code"></a></p>

<img src="visuels/entete.jpg" width="100%" alt="Horizon Group · Pourquoi l’EBITDA reste-t-il sous le budget ?">

<table><tr><td width="43%"><a href="https://aissatoudiallo-portfolio.github.io/Horizon-Group/#HG/video"><img src="visuels/demo.jpg" width="100%" alt="Voir la vidéo Power BI · Horizon Group"></a></td><td valign="middle"><strong>En 2025, le pôle Support concentre 1 068 278 € des 1 949 381 € de retard du groupe. Les abonnements expliquent à eux seuls 467 092 € de cet écart.</strong><br><br>Je rapprocherais les contrats, les factures et les avoirs du Support pour distinguer les décalages de facturation des ventes perdues. Pour les engagements à dix-huit mois, je retiendrais le scénario prudent de 27,74 M€ d’EBITDA.</td></tr></table>

| EBITDA sur un an | Écart au budget | Part du Support |
| :--- | :--- | :--- |
| **+7,1 %** | **−1,95 M€** | **54,8 %** |

Aissatou Diallo · Données simulées · [Télécharger la vidéo MP4](https://github.com/AissatouDiallo-Portfolio/Horizon-Group/raw/refs/heads/main/14_Videos/HG_PowerBI_Aissatou_Diallo.mp4) · [Rapport détaillé](08_Analyse/Analyse.pdf)

## Ma démarche

Je reconstitue l’écart d’EBITDA de chaque pôle à partir des ventes et des charges. Je projette ensuite les résultats de janvier 2026 à juin 2027 avec une croissance annuelle des ventes de 5 % et deux hypothèses de hausse des charges, 3 % ou 5 %.

**Point de vigilance**

L’objectif de 30,56 M€ suppose une hausse des charges limitée à 3 % par an. Il reste à confronter ce plafond aux engagements déjà pris.

## Fichiers et code

<a href="https://github.com/AissatouDiallo-Portfolio/Horizon-Group/archive/refs/heads/main.zip"><img src="visuels/zip.png" width="152" alt="Télécharger le projet complet en ZIP"></a>

Pour consulter les résultats sans logiciel supplémentaire, ouvrez la synthèse ou la vidéo. Pour explorer les mesures dans Power BI Desktop, décompressez le ZIP Power BI dans un dossier court et ouvrez **Aissatou_Diallo_HG.pbip** en conservant les dossiers associés. La vidéo illustre le fonctionnement attendu du rapport. Les contrôles locaux sont détaillés dans la [fiche de validation](17_Tests/Validation.pdf).

| Ressource | Contenu | Accès |
| --- | --- | --- |
| Synthèse | Décision proposée et principaux chiffres | [PDF](09_Note/Synthese.pdf) |
| Analyse détaillée | Hypothèses, résultats et limites | [PDF](08_Analyse/Analyse.pdf) |
| Power BI | Projet PBIP, modèle et fichiers associés | [ZIP](https://github.com/AissatouDiallo-Portfolio/Horizon-Group/raw/refs/heads/main/01_BI/HG_BI_Aissatou_Diallo.zip) |
| Guide Power BI | Ouverture du rapport et navigation | [PDF](01_BI/Guide/Guide.pdf) |
| Excel | Classeur de pilotage | [XLSX](https://github.com/AissatouDiallo-Portfolio/Horizon-Group/raw/refs/heads/main/03_Excel/Pilotage.xlsx) |
| Données Excel | Classeur source | [XLSX](https://github.com/AissatouDiallo-Portfolio/Horizon-Group/raw/refs/heads/main/03_Excel/Sources.xlsx) |
| SQL | Passerelle.sql | [SQL](04_SQL/Passerelle.sql) |
| Base SQLite | Données et vues à interroger | [SQLite](https://github.com/AissatouDiallo-Portfolio/Horizon-Group/raw/refs/heads/main/07_Data/Etude.sqlite) |
| Mesures DAX | Définition et calcul des indicateurs | [DAX](01_BI/DAX/Catalogue.dax) |
| Python | Préparation et analyse | [PY](05_Python/Analyse.py) |
| Notebook | Étapes de calcul et interprétation | [IPYNB](05_Python/Etude.ipynb) |
| Modélisation | Comparaison de modèles et réseau de neurones | [PY](06_DL/Reseau.py) |
| Données | Dictionnaire.csv | [CSV](https://github.com/AissatouDiallo-Portfolio/Horizon-Group/raw/refs/heads/main/07_Data/Dictionnaire.csv) |
| Présentation | Support de restitution | [PPTX](https://github.com/AissatouDiallo-Portfolio/Horizon-Group/raw/refs/heads/main/10_Slides/Comite.pptx) |
| Contrôles | Vérifications effectuées et limites | [PDF](17_Tests/Validation.pdf) |
| Vidéo | Aperçu simulé du rapport Power BI | [MP4](https://github.com/AissatouDiallo-Portfolio/Horizon-Group/raw/refs/heads/main/14_Videos/HG_PowerBI_Aissatou_Diallo.mp4) |

## Vérifier le résultat

Dans Etude.sqlite, exécuter Passerelle.sql et filtrer le Support en 2025. Les ventes inférieures de 772 066 € au budget et les charges supplémentaires de 296 212 € expliquent ensemble le retard de 1 068 278 €.

[Requêtes SQL](04_SQL) · [Scripts Python](05_Python) · [Données](07_Data) · [Documentation Power BI](01_BI) · [Tests](17_Tests)

---

© Aissatou Diallo · [Conditions de réutilisation](NOTICE.md) · [Mes projets](https://aissatoudiallo-portfolio.github.io/Horizon-Group/)
