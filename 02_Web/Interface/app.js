// Aissatou Diallo / Horizon Group
"use strict";
// Tableau local. Les résultats et le registre partagent leurs filtres.
// La prévision conserve un périmètre indépendant et toujours annuel.
const $=s=>document.querySelector(s), root=$('#main');
const rubriques=['resultats','previsions','modeles','donnees','ressources'];
const mois=['Janv.','Févr.','Mars','Avr.','Mai','Juin','Juil.','Août','Sept.','Oct.','Nov.','Déc.'];
const mesures=[['Ecart','Écart d’EBITDA'],['CA','Chiffre d’affaires'],['EBITDA','EBITDA'],['Marge','Marge EBITDA']];
let page=0, r=defaut(), p=defaut(), tauxCA=5, tauxCharges=3, indicateur=0, debut=0, periode='mensuel', jeu='Test';
const nb=(v,n=0)=>v.toLocaleString('fr-FR',{minimumFractionDigits:n,maximumFractionDigits:n});
const pourcent=v=>v==null?'n.d.':nb(100*v,1)+' %';
const euros=v=>v==null?'n.d.':Math.abs(v)>=1000000?nb(v/1000000,2)+' M€':Math.abs(v)>=1000?nb(v/1000,1)+' k€':nb(v)+' €';
const exact=v=>v==null?'n.d.':nb(v)+' €';
const signe=v=>v>0?'+':'';
const pts=v=>v==null?'n.d.':signe(v)+nb(v*100,1)+' pt';
const diff=(v,w)=>v==null||w==null?null:v-w;
const niveau=x=>x<0?'neg':x>0?'pos':'';
const montant=(v,eft=v)=>`<span class="${niveau(eft)}" title="${exact(v)}">${signe(v)}${euros(v)}</span>`;
const bouton=(texte,fn,cl='',id='')=>`<button type="button" ${id?'id="'+id+'"':''} class="${cl}" onclick="${fn}">${texte}</button>`;
const dt=(f,l='')=>l+[f.group||'Tous les pôles',f.family||'Tous contrats'].join(' • ');
const tableau=(h,lignes,cl='')=>`<div class="table" tabindex="0"><table class="${cl}"><thead><tr>${h.map(k=>'<th scope="col">'+k+'</th>').join('')}</tr></thead><tbody>${lignes.map(l=>'<tr>'+l.map((x,n)=>n?'<td>'+x+'</td>':'<th scope="row">'+x+'</th>').join('')+'</tr>').join('')}</tbody></table></div>`;
const bloc=(titre,html,cl='',action='')=>`<section class="bloc ${cl}"><div class="bhead"><h2>${titre}</h2>${action}</div>${html}</section>`;
const titre=(petit,grand,actions='')=>`<div class="titre"><div><div class="kicker">${petit}</div><h1>${grand}</h1></div>${actions}</div>`;
function filtres(f){
  const sel=(id,label,v,valeurs,tout='')=>`<label>${label}<select id="${id}" onchange="modifier('${id}',this.value)">${(tout?['',...valeurs]:valeurs).map(z=>`<option value="${z}" ${v===z?'selected':''}>${z||tout}</option>`).join('')}</select></label>`;
  return `<div class="filtres">${sel('year',page===1?'Année de base':'Exercice',f.year,exercices)}${sel('group','Pôle',f.group,poles,'Tous les pôles')}${sel('family','Type de contrat',f.family,contrats,'Tous les contrats')}${bouton('<span aria-hidden="true">↺</span> Réinitialiser','raz()','effacer','reset')}</div>`
}
function modifier(champ,val) {
  (page===1?p:r)[champ]=champ==='year'?+val:val;
  debut=0;afficher(champ);
}
function raz(){
  if(page===1){p=defaut();tauxCA=5;tauxCharges=3}
  else {r=defaut();indicateur=0;debut=0}
  afficher('reset');
}
function filtrerPole(j) {
  r.group=r.group===poles[j]?'':poles[j];debut=0;afficher('g'+j);
}
function versPrevision(){
  p={...r};
  if(page===1)afficher();
  else location.hash='previsions';
}
function graphe(lignes,cle){
  const valeurs=lignes.map(o=>o[cle]), fmt=cle==='Marge'?pourcent:euros;
  const mini=Math.min(...valeurs), maxi=Math.max(...valeurs);
  const w=740,h=181, xx=j=>39+j*60,yy=v=>135-(v-mini)*104/(maxi-mini||1);
  const points=valeurs.map((v,j)=>xx(j)+','+yy(v)).join(' ');
  return `<svg class="courbe" aria-label="Série mensuelle de ${mesures[indicateur][1]}" viewBox="0 0 ${w} ${h}"><defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#168e85" stop-opacity=".27"/><stop offset="1" stop-color="#168e85" stop-opacity=".02"/></linearGradient></defs>
  ${[31,83,135].map(y=>`<path d="M25 ${y}H715" stroke="#c6dcd9" stroke-dasharray="3 5"/>`).join('')}
  ${maxi>=0&&mini<0?`<path d="M25 ${yy(0)}H715" stroke="#748884"/>`:''}
  <polygon points="39,145 ${points} 699,145" fill="url(#a)"/>
  <polyline points="${points}" fill="none" stroke="#10746f" stroke-width="3.3" stroke-linejoin="round"/>
  ${valeurs.map((v,j)=>{
    let bas=v===mini, haut=v===maxi;
    return `<g class="point"><title>${mois[j]} · ${cle==='Marge'?pourcent(v):exact(v)}</title><circle cx="${xx(j)}" cy="${yy(v)}" r="5.5" stroke="#fff" stroke-width="2" fill="${bas?'#b75233':'#10746f'}"/><text x="${xx(j)}" y="171">${mois[j]}</text>${bas||haut?`<text class="chiffre" x="${Math.max(52,Math.min(xx(j),685))}" y="${yy(v)-14}">${fmt(v)}</text>`:''}<rect x="${xx(j)-25}" y="0" width="50" height="152" fill="transparent"/></g>`
  }).join('')}</svg>`;
}
function resultats(){
  const lignes=perimetre(r), s=total(lignes), prec=perimetre({...r,year:r.year-1});
  const avant=prec.length?total(prec):null;
  const cle=mesures[indicateur][0], fmt=cle==='Marge'?pourcent:euros;
  const kpis=mesures.map(([champ,lib],n)=>{
    const v=s[champ], comparaison=avant?diff(v,avant[champ]):null, part=champ==='Marge';
    const libelle=comparaison==null?'Historique initial':(part?pts(comparaison):signe(comparaison)+euros(comparaison))+' vs '+(r.year-1);
    return `<button type="button" class="ind ${n===indicateur?'actif':''}" id="k${n}" title="${lib} · ${part?pourcent(v):exact(v)}" aria-pressed="${n===indicateur}" onclick="indicateur=${n};afficher('k${n}')"><span>${lib}</span><strong>${part?pourcent(v):euros(v)}</strong><small>${libelle}</small></button>`
  }).join('');
  const parPole=poles.map(g=>total(perimetre({...r,group:g})));
  const m=Math.max(...parPole.map(z=>Math.abs(z[cle])))||1;
  const groupes=parPole.map((z,j)=>{
    const valeur=z[cle];
    return `<button type="button" class="groupe" id="g${j}" aria-pressed="${poles[j]===r.group}" title="${poles[j]} · ${cle==='Marge'?pourcent(valeur):exact(valeur)}" onclick="filtrerPole(${j})"><span>${poles[j]}</span><b>${fmt(valeur)}</b><span class="rail"><span style="width:${100*Math.abs(valeur)/m}%"></span></span></button>`
  }).join('');
  const ratioEcarts=diff(s.Marge,s.TauxBudget);
  const etat=tableau(['Indicateur','Budget','Réalisé','Écart'],[
    ['Chiffre d’affaires',euros(s.Plan),euros(s.CA),montant(s.CA-s.Plan)],
    ['Charges',euros(s.ChargesPlan),euros(s.Charges),montant(s.Charges-s.ChargesPlan,s.ChargesPlan-s.Charges)],
    ['EBITDA',euros(s.Objectif),euros(s.EBITDA),montant(s.Ecart)],
    ['Marge EBITDA',pourcent(s.TauxBudget),pourcent(s.Marge),pts(ratioEcarts)]],'compte');
  const pont=[['EBITDA budgété',exact(s.Objectif)],['Effet chiffre d’affaires',montant(s.CA-s.Plan)],['Effet charges',montant(s.ChargesPlan-s.Charges)],['EBITDA réalisé',exact(s.EBITDA)]];
  return titre('Contrôle de gestion budgétaire','Compte de résultat',filtres(r))+
    `<div class="indicateurs">${kpis}</div><div class="grille">${bloc('Réalisé et budget',etat,'',bouton('Voir les prévisions','versPrevision()','lien','appliquer'))}
    ${bloc('Comparaison des pôles','<div class="groupes">'+groupes+'</div>','','<small>'+mesures[indicateur][1]+'</small>')}
    ${bloc(mesures[indicateur][1]+' par mois',graphe(mensuel(lignes),cle),'tendance','<span class="mini">'+r.year+'</span>')}
    ${bloc('Du budget au réalisé','<div class="pont">'+pont.map(v=>'<div><span>'+v[0]+'</span><b>'+v[1]+'</b></div>').join('')+'</div>')}
    </div><div class="contexte">Cliquer sur une carte pour changer la courbe et la comparaison. Un clic sur un pôle isole ses résultats. Les quatre pôles restent visibles pour comparaison.</div>`;
}
function slider(id,nom,v){
  return `<label for="${id}"><span>${nom}</span><output id="o${id}" for="${id}">${signe(v)}${v} %</output></label><input id="${id}" type="range" min="-10" max="20" step="1" value="${v}" oninput="ajuster(this.id,+this.value)"><div class="graduation"><span>−10 %</span><span>+20 %</span></div>`
}
function ajuster(id,v){
  if(id==='r0')tauxCA=v; else tauxCharges=v;
  $('#o'+id).textContent=signe(v)+v+' %'; montrerPrevision();
}
function previsions(){
  return titre('Hypothèses annuelles · périmètre indépendant','Prévision à 18 mois',filtres(p))+
    `<div class="projection"><div class="pilotage"><div class="kicker">Janv. ${p.year+1} à juin ${p.year+2}</div><div class="sortie" aria-live="polite" id="resultat"></div><span>EBITDA cumulé sur 18 mois</span>${slider('r0','Variation du chiffre d’affaires',tauxCA)}${slider('r1','Variation des charges',tauxCharges)}<div class="actions">${bouton('Reprendre les filtres de Résultats','versPrevision()','inverse','sync')}${bouton('Exporter les 18 mois','exporter(true)','inverse')}</div></div><div class="bloc"><div class="bhead"><h2>Trajectoire trimestrielle</h2><span class="mini">${p.year+1} – ${p.year+2}</span></div><div id="calcul"></div></div></div>
    <div class="explication"><b>Mode de calcul</b> Chaque mois reprend le même mois de l’exercice choisi. Les six derniers mois appliquent une seconde fois les variations annuelles. La comparaison à taux nuls répète les douze mois de référence puis le premier semestre. La simulation conserve ses propres filtres.</div>
    <details class="bloc controle"><summary>Tester mes taux sur deux périodes passées</summary><div id="retour"></div></details>`;
}
function montrerPrevision(){
  const sc=prevision(p,tauxCA,tauxCharges),v=sc.global;
  $('#resultat').textContent=euros(v.EBITDA);$('#resultat').title=exact(v.EBITDA);
  const comparaison=epreuve(p,tauxCA,tauxCharges);
  const constant=epreuve(p,0,0);
  $('#retour').innerHTML='<p>Les seuls exercices offrant les 18 mois suivants complets sont 2022 et 2023. Chaque test utilise le pôle et le contrat choisis, avec les deux taux affichés.</p>'+
    tableau(['Base','EBITDA réel','Projeté','Biais cumulé','WAPE','WAPE à taux nuls'],comparaison.map((o,n)=>[o.base,euros(o.realise),euros(o.projete),signe(o.biais)+euros(o.biais),pourcent(o.wape),pourcent(constant[n].wape)]))+
    '<p>Un biais positif traduit une surestimation. Le WAPE divise la somme des erreurs mensuelles absolues par la somme des montants réels absolus. Plus il est bas, plus la projection s’approche des montants observés. Les deux fenêtres se recouvrent sur six mois.</p>';
  const rendu=(a,titre)=>[titre,euros(a.CA),euros(a.Charges),euros(a.EBITDA),pourcent(a.Marge)];
  $('#calcul').innerHTML=tableau(['Période','CA','Charges','EBITDA','Marge'],[...sc.trimestres.map(l=>rendu(l,l.titre)),rendu(v,'Cumul')],'proj')+
    `<div class="comparatif">Écart d’EBITDA par rapport au scénario à taux nuls <strong>${montant(v.Ecart)}</strong></div><div class="detail">${dt(p)} · ${exact(v.EBITDA)} d’EBITDA</div>`;
}
function modeles(){
  const labels={Logistique:'Régression logistique',Gradient:'Gradient boosting',Neurones:'Réseau de neurones'};
  const tab=data.perf.filter(m=>m.Jeu===jeu);
  const base=data.perf.find(m=>m.Jeu==='Test'&&m.Retenu===1);
  const mens=periode==='mensuel', d=mens?data.mensuel.reduce((z,a)=>z+a.Detectes,0):base.Detectes;
  const capacite=mens?data.mensuel.reduce((z,a)=>z+a.Examines,0):base.Examines;
  const alt=(a,fn,choix)=>bouton(a,fn,'onglet '+(choix?'on':''));
  const episode=`<div class="choix">${alt('Mensuel',"periode='mensuel';afficher()",mens)}${alt('Annuel',"periode='annuel';afficher()",!mens)}</div>`;
  const liste=`<div class="choix">${alt('Validation',"jeu='Validation';afficher()",jeu==='Validation')}${alt('Test',"jeu='Test';afficher()",jeu==='Test')}</div>`;
  const modeles=tableau(['Modèle','AP','AUC','Brier','Rappel'],tab.map(v=>[labels[v.Modele],nb(v.AP,3),nb(v.AUC,3),nb(v.Brier,3),pourcent(v.Rappel)]),'modeles');
  const exemple=mens?tableau(['Mois 2025','Cas avérés','Revues','Cas trouvés','Rappel'],data.mensuel.map((v,i)=>[mois[i],v.Cas,v.Examines,v.Detectes,pourcent(v.Detectes/v.Cas)])):tableau(['Identifiant','Mois','Pôle','Contrat','Score','Cas avéré'],data.rank.map(([id,date,g,h,y,score])=>[id,date,g,h,pourcent(score),y?'Oui':'Non']));
  return titre('Classement rétrospectif · tous les pôles','Risque d’écart défavorable')+
    `<div class="grille qualification">${bloc('Comparaison des modèles',modeles+`<p>${jeu==='Test'?'Test sur 2025, hors apprentissage.':'Validation de janvier à septembre 2024.'} Les mesures de rappel portent sur les 10 % de lignes les mieux classées de cette période, arrondis au supérieur.</p><p>La régression logistique est retenue selon la précision moyenne (AP) de validation. L’AUC mesure la capacité à distinguer les cas. Plus le score de Brier est faible, plus les probabilités sont proches des issues observées.</p>`,'',liste)}
      <div class="pilotage tri"><div class="kicker">Test 2025 · ${labels[base.Modele]}</div><div class="sortie">${d} / ${nb(base.Positifs)}</div><span>cas retrouvés dans ${capacite} revues</span>
      <div class="metriques"><div>Précision<b>${pourcent(d/capacite)}</b></div><div>Rappel<b>${pourcent(d/base.Positifs)}</b></div></div><p>${mens?'22 dossiers par mois, soit 264 revues sur l’année.':'260 dossiers retenus sur toute l’année en une fois.'} Le classement vise les lignes dont l’EBITDA est inférieur au budget. Il ne détermine pas la prévision financière.</p></div>
    </div>${bloc(mens?'Sélection par mois':'Dix premiers dossiers sur l’année',exemple,'',episode)}<div class="explication">L’évaluation couvre les mêmes 2 592 observations de test. Arrondir 10 % au supérieur chaque mois donne quatre revues de plus que le tri annuel. La différence entre les deux rappels tient donc aussi à la capacité retenue.</div>`
}
const limite=10;
function donnees(){
  const liste=perimetre(r);
  const lignes=liste.slice(debut,debut+limite).map(x=>[x.Mois,x.Groupe,x.Famille,x.Nombre,nb(x.CA),nb(x.Charges),nb(x.Objectif),nb(x.EBITDA),montant(x.EBITDA-x.Objectif)]);
  return titre('Périmètre partagé avec Résultats','Contrats et budget',filtres(r))+
    bloc('Agrégats mensuels en euros',tableau(['Mois','Pôle','Contrat','Lignes','CA','Charges','EBITDA prévu','EBITDA réel','Écart'],lignes,'registre'),'',
    bouton('Exporter les '+liste.length+' lignes','exporter(false)','principal','export'))+
    `<div class="pagination"><button type="button" ${debut===0?'disabled':''} onclick="debut-=limite;afficher()">Précédent</button><span>${debut+1} à ${Math.min(debut+limite,liste.length)} sur ${liste.length}</span><button type="button" id="next" ${debut+limite>=liste.length?'disabled':''} onclick="debut+=limite;afficher()">Suivant</button></div>`;
}
function exporter(proj){
  let lignes,nom;
  if(proj){
    lignes=prevision(p,tauxCA,tauxCharges).lignes.map(m=>({
      Mois:m.Mois,Exercice:p.year,Pole:p.group||'Tous',Contrat:p.family||'Tous',Variation_CA_pct:tauxCA,
      Variation_charges_pct:tauxCharges,CA_EUR:m.CA.toFixed(2).replace('.',','),Charges_EUR:m.Charges.toFixed(2).replace('.',','),
      EBITDA_EUR:m.EBITDA.toFixed(2).replace('.',',')
    }));
    nom='Prevision_'+p.year;
  }else {
    lignes=perimetre(r).map(m=>({...m,Ecart:m.EBITDA-m.Objectif}));nom='Budget_'+r.year;
  }
  const cellule=x=>'"'+String(x).replaceAll('"','""')+'"';
  const csv=[Object.keys(lignes[0]),...lignes.map(Object.values)].map(l=>l.map(cellule).join(';')).join('\r\n');
  const lien=document.createElement('a');
  lien.href=URL.createObjectURL(new Blob(['\ufeff'+csv],{type:'text/csv;charset=utf-8'}));
  lien.download='Horizon_'+nom+'.csv';lien.click();setTimeout(()=>URL.revokeObjectURL(lien.href),4000);
}
function ressources(){
  const dl=[
    ['Projet source Power BI','01_BI/HG_BI_Aissatou_Diallo.zip','PBIP · ZIP'],
    ['Guide de prise en main','01_BI/Guide/Guide.pdf','PDF'],
    ['Analyse financière','08_Analyse/Analyse.pdf','PDF'],
    ['Note de direction','09_Note/Synthese.pdf','PDF'],
    ['Prévisions par pôle','03_Excel/Prevision_18_mois.xlsx','XLSX'],
    ['Classeur de pilotage','03_Excel/Pilotage.xlsx','XLSX'],
    ['Tables sources','03_Excel/Sources.xlsx','XLSX'],
    ['Présentation en comité','10_Slides/Comite.pptx','PPTX'],
    ['Rapport de contrôle','17_Tests/Validation.pdf','PDF'],
  ];
  return titre('Horizon Group · V2','Dossier du projet')+
    `<div class="grille docs"><div><video controls preload="metadata" playsinline src="../14_Videos/HG_PowerBI_Aissatou_Diallo.mp4"></video><h2>Aperçu simulé du rapport Power BI</h2>
     <p>Filtres, prévisions et priorisation des revues. Navigation simulée à partir du projet PBIP.</p></div>
    <div class="bloc fichiers">${dl.map(([t,path,format])=>`<a href="../${path}" ${format==='PDF'?'target="_blank" rel="noopener"':'download'}>${t}<small>${format}</small></a>`).join('')}</div></div>
    <div class="explication"><b>Power BI Desktop</b> Le téléchargement contient le projet source PBIP. L’ouverture et l’enregistrement au format PBIX sont à vérifier sous Windows. Les indicateurs de cette démonstration sont calculés localement en JavaScript.</div>`;
}
function afficher(focus){
  document.querySelectorAll('nav a').forEach((a,n)=>{if(n===page)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
  root.innerHTML=[resultats,previsions,modeles,donnees,ressources][page]();
  if(page===1)montrerPrevision();
  if(focus)document.getElementById(focus)?.focus({preventScroll:true});
}
function naviguer(){
  page=Math.max(0,rubriques.indexOf(location.hash.slice(1)));
  afficher();window.scrollTo(0,0);
}
window.addEventListener('hashchange',naviguer);naviguer();

