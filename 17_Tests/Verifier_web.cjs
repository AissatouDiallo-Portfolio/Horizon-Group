// Aissatou Diallo / Horizon Group
/* Contrôles hors ligne du moteur JavaScript. Depuis la racine du dossier extrait,
   exécuter node 17_Tests/Verifier_web.cjs. Nécessite Node.js 18 ou plus. */
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict'), vm=require('node:vm');
const root=path.resolve(__dirname,'..'), site='02_Web/';
const lire=f=>fs.readFileSync(path.join(root,f),'utf8');
const lib=lire(site+'Interface/data.js')+'\n'+lire(site+'Interface/calculs.js');
const moteur=vm.runInNewContext(lib+'\n;({data, total,perimetre,prevision,epreuve})',Object.create(null),{timeout:2000});
const {data,total,perimetre,prevision}=moteur;
const source=lire('07_Data/Mensuel.csv').replace(/^\uFEFF/,'').trim().split(/\r?\n/);
const entete=source.shift().split(',');
const brut=source.map(l=>Object.fromEntries(l.split(',').map((v,j)=>[entete[j],j<3?v:Number(v)])));
assert.deepEqual(JSON.parse(JSON.stringify(data.rows)),brut);
const somme=(rows,k)=>rows.reduce((v,q)=>v+q[k],0);
const proche=(v,ref)=>assert(Math.abs(v-ref)<0.000001,'Mesure incohérente '+v+' / '+ref);
let nb=0,essais=0;
for(const année of [2022,2023,2024,2025])for(const groupe of ['','Support','Conseil','Logiciels','Formation'])for(const type of ['','Régie','Forfait','Abonnement']){
  const choix={year:année,group:groupe,family:type};
  const selection=brut.filter(m=>m.Mois.startsWith(année+'-')&&(!groupe||m.Groupe===groupe)&&(!type||m.Famille===type));
  const valeurs=total(perimetre(choix));
  for(const k of ['Nombre','Plan','CA','Charges','ChargesPlan','EBITDA','Objectif','Cible'])assert.equal(valeurs[k],somme(selection,k));
  assert.equal(valeurs.Ecart,somme(selection,'EBITDA')-somme(selection,'Objectif'));
  proche(valeurs.Marge,somme(selection,'EBITDA')/somme(selection,'CA'));
  const janvJuin=selection.filter(m=>m.Mois<=année+'-06');
  nb++;
  for(const [a,b] of [[5,3],[0,0],[-10,20],[20,-10],[3,7]]){
    const s=prevision(choix,a,b);
    assert.equal(s.lignes.length,18);
    assert.equal(s.trimestres.length,6);
    assert.equal(s.lignes[0].Mois,(année+1)+'-01');
    assert.equal(s.lignes.at(-1).Mois,(année+2)+'-06');
    const controle=(k,t)=>somme(selection,k)*(1+t/100)+somme(janvJuin,k)*(1+t/100)**2;
    const chiffreAffaires=controle('CA',a), charges=controle('Charges',b);
    proche(s.global.CA,chiffreAffaires);proche(s.global.Charges,charges);
    proche(s.global.EBITDA,chiffreAffaires-charges);proche(s.global.Marge,(chiffreAffaires-charges)/chiffreAffaires);
    proche(somme(s.trimestres,'EBITDA'),s.global.EBITDA);
    if(!a&&!b)proche(s.global.Ecart,0);
    essais++;
  }
}
const v=prevision({year:2025,group:'',family:''},5,3).lignes;
lire('07_Data/Prevision_18_mois.csv').trim().split(/\r?\n/).slice(1).forEach((ligne,n)=>{
 const [d,a,b,c]=ligne.split(',');
 assert.equal(v[n].Mois,d);proche(v[n].CA,+a);proche(v[n].Charges,+b);proche(v[n].EBITDA,+c);
});
assert.equal(somme(data.mensuel,'Examines'),264);
assert.equal(somme(data.mensuel,'Detectes'),259);
const annual=data.perf.find(x=>x.Retenu===1&&x.Jeu==='Test');
assert.equal(annual.Examines,260);assert.equal(annual.Detectes,257);
let controles=0;
lire('07_Data/Backtest_18_mois.csv').trim().split(/\r?\n/).slice(1).forEach(ligne=>{
 const [an,g,mode,ind,horizon,real,proj,biais,mae,rmse,wape]=ligne.split(',');
 if(ind!=='EBITDA'||!['Constant','Scenario_5_3'].includes(mode))return;
 const [a,b]=mode==='Constant'?[0,0]:[5,3];
 const calcul=moteur.epreuve({group:g==='Tous'?'':g,family:''},a,b).find(x=>x.base===+an);
 proche(calcul.realise,+real);proche(calcul.projete,+proj);proche(calcul.biais,+biais);
 proche(calcul.mae,+mae);proche(calcul.wape,+wape);
 controles++;
});
assert.equal(controles,20);
console.log('Vingt tests rétrospectifs concordants.');
console.log(nb+' périmètres et '+essais+' scénarios concordants. Contrôle du tri mensuel et annuel terminé.');
if(process.argv.includes('--liens')){
 const refs=[...lire(site+'Interface/app.js').matchAll(/['"](?:\.\.\/)?(\d\d_[a-z_A-Z]+\/[A-Za-z_0-9./]+\.(?:xlsx|zip|pdf|pptx|jpg|mp4))['"]/g)].map(x=>x[1]);
 assert.equal(refs.length,10);
 for(const f of refs)assert(fs.statSync(path.join(root,f)).size>0,f);
 console.log('Présence des '+refs.length+' ressources et vidéo locales confirmée.');
}
