-- Aissatou Diallo / Horizon Group
-- File de revue 2025. Le contrôle porte sur les 10 % prioritaires chaque mois.
-- Le score Logistique est arrêté sur validation, sans consulter les issues du test.
WITH classement AS (
  SELECT f.ID, f.Mois, f.Groupe, f.Famille, f.Cible, s.Score,
         MAX(f.Objectif-f.EBITDA,0) AS EcartDefavorable,
         ROW_NUMBER() OVER (PARTITION BY f.Mois ORDER BY s.Score DESC, f.ID) AS Position,
         COUNT(*) OVER (PARTITION BY f.Mois) AS Volume
  FROM Faits AS f JOIN Scores AS s ON f.ID=s.ID
),
revue AS (
  SELECT *,CASE WHEN Position<=(Volume+9)/10 THEN 1 ELSE 0 END AS Revu
    FROM classement
)
SELECT COALESCE(Groupe,'Tous') AS Pole, COUNT(*) AS Volume,
       SUM(Revu) AS Controles, SUM(Cible) AS Positifs, SUM(Revu*Cible) AS Detectes,
       SUM(Revu*(1-Cible)) AS FauxPositifs, SUM((1-Revu)*Cible) AS NonDetectes,
       1.0*SUM(Revu*Cible)/NULLIF(SUM(Revu),0) AS Precision,
       1.0*SUM(Revu*Cible)/NULLIF(SUM(Cible),0) AS Rappel,
       SUM(Revu*EcartDefavorable) AS MontantRepere, SUM(EcartDefavorable) AS TotalDefavorable
  FROM (SELECT * FROM revue UNION ALL
        SELECT ID,Mois,NULL,Famille,Cible,Score,EcartDefavorable,Position,Volume,Revu FROM revue)
 GROUP BY Groupe
 ORDER BY Groupe;

