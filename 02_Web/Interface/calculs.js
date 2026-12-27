// Aissatou Diallo / Horizon Group
"use strict";
// Calculs sur les montants non arrondis. Les ratios utilisent les sommes du périmètre.
const poles=['Conseil','Formation','Logiciels','Support'];
const contrats=['Abonnement','Forfait','Régie'];
const exercices=[2025,2024,2023,2022];
const defaut=()=>({year:2025,group:'',family:''});
const perimetre=({year,group,family})=>data.rows.filter(r=>+r.Mois.slice(0,4)===year&&(!group||r.Groupe===group)&&(!family||r.Famille===family));
const ratio=(x,y)=>y===0?null:x/y;
function total(rows) {
  const v={Nombre:0,CA:0,Charges:0,Plan:0,ChargesPlan:0,Cible:0};
  for(const ligne of rows) for(const cle of Object.keys(v)) v[cle]+=ligne[cle];
  v.EBITDA=v.CA-v.Charges;
  v.Objectif=v.Plan-v.ChargesPlan;
  v.Ecart=v.EBITDA-v.Objectif;
  v.Marge=ratio(v.EBITDA,v.CA);
  v.TauxBudget=ratio(v.Objectif,v.Plan);
  return v;
}
function mensuel(rows) {
  const mois=Array.from({length:12},()=>[]);
  for(const ligne of rows)mois[+ligne.Mois.slice(5,7)-1].push(ligne);
  if(mois.some(m=>m.length===0))throw Error('Exercice de référence incomplet');
  return mois.map(total);
}
// Pour N+2, le taux annuel s’applique à la valeur déjà projetée de N+1.
function prevision(f,hausseCA,hausseCharges) {
  const base=mensuel(perimetre(f)),lignes=[];
  for (let n=0;n<18;n++) {
    const rang=n%12, an=1+Math.floor(n/12), ref=base[rang];
    const ca=ref.CA*(1+hausseCA/100)**an;
    const charges=ref.Charges*(1+hausseCharges/100)**an;
    lignes.push({Mois:(f.year+an)+'-'+String(rang+1).padStart(2,'0'),CA:ca,Charges:charges,
      EBITDA:ca-charges,Plan:ref.CA,ChargesPlan:ref.Charges,Cible:0,Nombre:0});
  }
  const trimestres=Array.from({length:6},(_,n)=>({
    ...total(lignes.slice(3*n,3*n+3)),titre:'T'+(1+n%4)+' '+(f.year+1+Math.floor(n/4))
  }));
  return {lignes,trimestres,global:total(lignes)};
}


// Deux fenêtres de 18 mois sont intégralement observées. L’exercice de base
// change, tandis que les filtres de pôle et de contrat restent identiques.
function epreuve(f,hausseCA,hausseCharges) {
  return [2022,2023].map(base=>{
    const segment={...f,year:base};
    const historique=[...mensuel(perimetre({...f,year:base+1})),
      ...mensuel(perimetre({...f,year:base+2})).slice(0,6)];
    const projection=prevision(segment,hausseCA,hausseCharges).lignes;
    const denominateur=historique.reduce((s,m)=>s+Math.abs(m.EBITDA),0);
    const erreurs=projection.map((m,n)=>m.EBITDA-historique[n].EBITDA);
    const absolu=erreurs.reduce((s,v)=>s+Math.abs(v),0);
    return {base,realise:total(historique).EBITDA,projete:total(projection).EBITDA,
      biais:erreurs.reduce((s,v)=>s+v,0),mae:absolu/18,wape:ratio(absolu,denominateur)};
  });
}
