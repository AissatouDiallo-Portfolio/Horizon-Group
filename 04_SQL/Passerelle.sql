-- Aissatou Diallo / Horizon Group
-- Décomposition additive du retard du groupe par pôle.
-- Un écart de charges positif dégrade l'EBITDA. Le signe est déjà inversé dans EffetCharges.
WITH b AS (
 SELECT substr(Mois,1,4) AS Annee, Groupe, SUM(Plan) AS BudgetCA,
        SUM(CA) AS CA, SUM(CA-Plan) AS EffetVentes, SUM(ChargesPlan-Charges) AS EffetCharges,
        SUM(EBITDA) AS EBITDA, SUM(Objectif) AS CibleEBITDA, SUM(EBITDA-Objectif) AS Ecart
   FROM Mensuel GROUP BY substr(Mois,1,4),Groupe
)
SELECT *,1.0*EBITDA/NULLIF(CA,0) AS Marge,
       Ecart-EffetVentes-EffetCharges AS ControleZero,
       1.0*Ecart/NULLIF(SUM(Ecart) OVER (PARTITION BY Annee),0) AS ContributionNette,
       EBITDA-LAG(EBITDA) OVER (PARTITION BY Groupe ORDER BY Annee) AS VariationEBITDA
  FROM b ORDER BY Annee,Groupe;

