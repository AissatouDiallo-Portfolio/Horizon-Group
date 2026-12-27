-- Aissatou Diallo / Horizon Group
-- SQLite. Paramètres à modifier sur la seule ligne VALUES.
-- NULL conserve tous les pôles ou tous les contrats.
-- Exemple de sélection plus étroite avec VALUES (2024,'Support','Régie',0.05,0.03).
-- Les taux sont annuels. Seuls les exercices complets et les filtres valides passent.
WITH RECURSIVE
param(exercice,pole,contrat,hausse_ca,hausse_charges) AS (
    VALUES (2025,NULL,NULL,0.05,0.03)
),
source AS (
    SELECT m.Mois, m.Groupe, m.Famille, m.CA, m.Charges
      FROM Mensuel AS m CROSS JOIN param AS p
     WHERE substr(m.Mois,1,4)=CAST(p.exercice AS TEXT)
       AND (p.pole IS NULL OR m.Groupe=p.pole)
       AND (p.contrat IS NULL OR m.Famille=p.contrat)
       AND p.hausse_ca>=-1 AND p.hausse_charges>=-1
),
coherence AS (
    SELECT COUNT(*) AS cellules,
           COUNT(DISTINCT Mois) AS mois_couverts,
           COUNT(DISTINCT Mois||'/'||Groupe||'/'||Famille) AS uniques,
           COUNT(CA)+COUNT(Charges) AS valeurs
      FROM source
),
base AS (
    SELECT s.Mois, SUM(s.CA) AS ca, SUM(s.Charges) AS charges
      FROM source AS s CROSS JOIN coherence AS c CROSS JOIN param AS p
     WHERE c.mois_couverts=12 AND c.cellules=c.uniques AND c.valeurs=2*c.cellules
       AND c.cellules=12*(CASE WHEN p.pole IS NULL THEN 4 ELSE 1 END)
                         *(CASE WHEN p.contrat IS NULL THEN 3 ELSE 1 END)
     GROUP BY s.Mois
),
projection(rang,periode,ca,charges) AS (
    SELECT CAST(substr(Mois,6,2) AS INTEGER),
           date(Mois||'-01','+1 year'),ca*(1+hausse_ca),charges*(1+hausse_charges)
      FROM base CROSS JOIN param
    UNION ALL
    SELECT rang+12, date(periode,'+1 year'),ca*(1+hausse_ca),charges*(1+hausse_charges)
      FROM projection CROSS JOIN param
     WHERE rang<=6
)
SELECT SUM(ca-charges) AS Resultat, SUM(ca) AS CA_18_mois,
       SUM(charges) AS Charges_18_mois, COUNT(*) AS NombreMois,
       1.0*SUM(ca-charges)/NULLIF(SUM(ca),0) AS Marge,
       CASE WHEN COUNT(*)=18 THEN 'OK' ELSE 'Périmètre invalide ou incomplet' END AS Controle
  FROM projection;

