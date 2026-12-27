-- Aissatou Diallo / Horizon Group
-- Tous les compteurs doivent valoir zéro pour le fichier de référence livré.
WITH brut AS (
 SELECT Mois,Groupe,Famille,COUNT(*) AS Nombre,SUM(Cible) AS Cible,
        SUM(Alertes) AS Alertes,SUM(Plan) AS Plan,SUM(CA) AS CA,
        SUM(ChargesPlan) AS ChargesPlan,SUM(Charges) AS Charges,
        SUM(Objectif) AS Objectif,SUM(EBITDA) AS EBITDA
   FROM Faits GROUP BY Mois,Groupe,Famille
),
manquants AS (SELECT * FROM brut EXCEPT SELECT * FROM Mensuel),
ajouts AS (SELECT * FROM Mensuel EXCEPT SELECT * FROM brut)
SELECT 'Agrégats absents' AS Controle,COUNT(*) AS Erreurs FROM manquants
UNION ALL SELECT 'Agrégats inattendus',COUNT(*) FROM ajouts
UNION ALL SELECT 'Identifiants manquants ou répétés',COUNT(*)-COUNT(DISTINCT ID) FROM Faits
UNION ALL SELECT 'Incohérences EBITDA',COUNT(*) FROM Faits
 WHERE EBITDA IS NULL OR Objectif IS NULL OR EBITDA<>CA-Charges OR Objectif<>Plan-ChargesPlan
    OR Cible IS NULL OR Cible<>CAST(EBITDA<Objectif AS INTEGER)
UNION ALL SELECT 'Périodes incomplètes',COUNT(*) FROM
 (SELECT Mois FROM Mensuel GROUP BY Mois HAVING COUNT(*)<>12 OR SUM(Nombre)<>216)
UNION ALL SELECT 'Mois manquants ou excédentaires',ABS(COUNT(DISTINCT Mois)-48) FROM Mensuel
UNION ALL SELECT 'Notes de risque non raccordées',COUNT(*) FROM Scores s LEFT JOIN Faits f ON s.ID=f.ID
 WHERE f.ID IS NULL OR f.Mois<>s.Mois OR f.Cible<>s.Cible OR f.Groupe<>s.Groupe
    OR f.Famille<>s.Famille OR s.Score IS NULL OR s.Score NOT BETWEEN 0 AND 1
UNION ALL SELECT 'Lignes test sans note',COUNT(*) FROM Faits f LEFT JOIN Scores s ON f.ID=s.ID
 WHERE f.Mois LIKE '2025-%' AND s.ID IS NULL;

