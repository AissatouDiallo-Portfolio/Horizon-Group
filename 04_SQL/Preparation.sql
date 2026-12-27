-- Aissatou Diallo / Horizon Group
CREATE INDEX IF NOT EXISTS i_date ON Faits(Mois,Groupe,Famille);
CREATE UNIQUE INDEX IF NOT EXISTS i_faits ON Faits(ID);
DROP VIEW IF EXISTS V_Metier;
CREATE VIEW V_Metier AS
 SELECT substr(Mois,1,4) AS Annee, Mois,Groupe,Famille, Nombre, Cible, Alertes, Plan,CA,ChargesPlan,Charges,Objectif,EBITDA FROM Mensuel;
DROP VIEW IF EXISTS V_Revue;
CREATE VIEW V_Revue AS SELECT f.*,s.Score,s.Rang FROM Faits f JOIN Scores s ON f.ID=s.ID;
DROP VIEW IF EXISTS V_Pilotage;
CREATE VIEW V_Pilotage AS
 SELECT Annee,Groupe,
    SUM(EBITDA)-SUM(Objectif) AS Indicateur1  -- Écart au budget
,
    SUM(CA) AS Indicateur2  -- Chiffre d’affaires
,
    SUM(EBITDA) AS Indicateur3  -- EBITDA
,
    1.0*(SUM(EBITDA))/NULLIF(SUM(CA),0) AS Indicateur4  -- Marge EBITDA
 FROM V_Metier GROUP BY Annee,Groupe;
