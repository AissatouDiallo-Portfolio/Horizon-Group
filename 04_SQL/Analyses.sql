-- Aissatou Diallo / Horizon Group
-- Où faut-il réviser le budget ?  |  Exécuter dans Etude.sqlite
-- Évolution annuelle par segment
SELECT *, Indicateur1-LAG(Indicateur1) OVER (PARTITION BY Groupe ORDER BY Annee) AS Variation FROM V_Pilotage ORDER BY Annee,Groupe;

-- Trajectoire budgétaire
SELECT Mois, SUM(CA-Plan) AS Effet_CA,SUM(ChargesPlan-Charges) AS Effet_couts,SUM(EBITDA-Objectif) AS Ecart FROM Mensuel GROUP BY Mois;

-- Moyenne mobile simple des trois derniers indicateurs mensuels
WITH serie AS (SELECT Mois, SUM(EBITDA)-SUM(Objectif) AS Valeur FROM Mensuel GROUP BY Mois) SELECT Mois,Valeur,AVG(Valeur) OVER(ORDER BY Mois ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS Tendance_3_mois FROM serie ORDER BY Mois;

-- Classement annuel V1 rétrospectif, vingt premières lignes
SELECT ID, Groupe, Famille, ROUND(Score,4) AS Score, Cible FROM V_Revue ORDER BY Rang LIMIT 20;

-- Couverture annuelle V1. Pour le tri exploitable mois par mois, ouvrir Revue_mensuelle.sql.
SELECT Groupe, COUNT(*) AS Cas, SUM(Cible) AS Positifs, SUM(CASE WHEN Rang<=260 THEN Cible ELSE 0 END) AS Trouves FROM V_Revue GROUP BY Groupe;