# Aissatou Diallo / Horizon Group
"""Vérification locale et indépendante. Aucun moteur Power BI n'est démarré.
Usage : python 17_Tests/Verifier_structure.py
Python 3.10 ou plus récent, bibliothèque standard uniquement.
"""
import base64, csv, datetime, gzip, io, json, math, re, sqlite3, itertools
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BI=ROOT/'01_BI'
P=BI/'P'
SRC=ROOT/'07_Data'
def read(path):
    raw=path.read_bytes()
    assert not raw.startswith(b'\xef\xbb\xbf'), path
    return json.loads(raw.decode('utf-8'))
def csv_read(data):
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
def check(test, msg):
    if not test: raise ValueError(msg)
def compare(x,y):
    check(math.isclose(x,y,abs_tol=1.e-5,rel_tol=1.e-11),f'{x} != {y}')
prj=read(P/'Aissatou_Diallo_HG.pbip')
report=P/prj['artifacts'][0]['report']['path']
sm=(report/read(report/'definition.pbir')['datasetReference']['byPath']['path']).resolve()
check(sm.parent==P.resolve(),'Référence hors projet')
read(sm/'definition.pbism')
model=read(sm/'model.bim')['model']
tables={t['name']:t for t in model['tables']}
cols={k:{v['name'] for v in t['columns']} for k,t in tables.items()}
measures={m['name']:m for t in tables.values() for m in t.get('measures',[])}
check(len(tables)==8 and len(measures)==55,'Schéma inattendu')
for t,table in tables.items():
    part=table['partitions'][0]
    check(part['mode']=='import',t)
    expr='\n'.join(part['source']['expression'])
    check(expr==(BI/'Requetes'/(t+'.pq')).read_text(encoding='utf-8').strip(),t)
    check(not re.search(r'(File\.Contents|Web\.Contents|Sql\.Database|Odbc\.|Folder\.Files)',expr,re.I),'Dépendance externe')
    if t in ('Finance','Revue'):
        enc=''.join(re.findall(r'"([A-Za-z0-9+/=]{200,})"',expr))
        source='Extraction' if t=='Finance' else 'Scores'
        data=gzip.decompress(base64.b64decode(enc))
        check(data==gzip.decompress((SRC/(source+'.csv.gz')).read_bytes()),'Copie embarquée différente')
        if t=='Finance':raw=csv_read(data)
        else:scores=csv_read(data)
for name,m in measures.items():
    expr=m['expression']
    check('ALL(' not in expr.upper().replace("ALLSELECTED(","(") and '2025' not in expr,'Contexte à revoir pour '+name)
    for tab,col in re.findall(r"(?:'([^']+)')?\[([^\]]+)\]",expr):
        check(col in (cols[tab] if tab else measures),'Référence '+m['name']+' : '+tab+' '+col)
    cleaned=re.sub(r'"[^"]*"|\[[^\]]+\]','',expr)
    stack=[]
    for ch in cleaned:
        if ch in '({':stack.append(ch)
        if ch in ')}':check(stack and stack.pop()=={')':'(','}':'{'}[ch],name)
    check(not stack,name)
def field_info(f):
    typ,e=next(iter(f.items()))
    table=e['Expression']['SourceRef']['Entity']
    prop=e['Property']
    check(table in tables and (prop in cols[table] if typ=='Column' else prop in {m['name'] for m in tables[table]['measures']}),prop)
    return table+'.'+prop
d=report/'definition'
for pkg in read(d/'report.json')['resourcePackages']:
    for itm in pkg['items']:check((report/'StaticResources'/pkg['name']/itm['path']).is_file(),itm['path'])
order=read(d/'pages/pages.json')['pageOrder']
bookmarks={t['name']:read(d/'bookmarks'/(t['name']+'.bookmark.json')) for t in read(d/'bookmarks/bookmarks.json')['items']}
check(len(order)==7 and len(bookmarks)==5,'Navigation')
nvis=0; nlinks=0; boxes=[]; fields=set()
for ix,page_name in enumerate(order):
    path=d/'pages'/page_name
    page=read(path/'page.json')
    check(page['name']==page_name,'Renvoi de page erroné')
    if page.get('pageBinding'):
        bind=page['pageBinding']['parameters'][0]
        check(bind['boundFilter']==page['filterConfig']['filters'][0]['name'] and field_info(bind['fieldExpr'])=='Pole.Pole',page_name)
    boxes=[];slicers=set();links=set();bk=None
    for f in sorted(path.rglob('visual.json')):
        j=read(f);v=j['visual'];xy=j['position'];nvis+=1
        check(j['name']==f.parent.name,'Identifiant de visuel')
        l,t=xy['x'],xy['y'];r,b=l+xy['width'],t+xy['height']
        check(0<=l<r<=page['width'] and 0<=t<b<=page['height'],'Hors page')
        for x1,y1,x2,y2 in boxes:check(l>=x2 or x1>=r or t>=y2 or y1>=b,'Chevauchement')
        boxes.append((l,t,r,b))
        if v['visualType']=='slicer':slicers.add(j['name'])
        for spec in v.get('query',{}).get('queryState',{}).values():
            for obj in spec['projections']:
                key=field_info(obj['field']);fields.add(key)
                check(key==obj['queryRef'],'Projection incohérente')
        for orddef in v.get('query',{}).get('sortDefinition',{}).get('sort',[]):field_info(orddef['field'])
        vo=v['visualContainerObjects']
        if 'visualLink' in vo:
            nlinks+=1
            props=vo['visualLink'][0]['properties']
            dec=lambda k:props[k]['expr']['Literal']['Value'].strip("'")
            if dec('type')=='PageNavigation':
                links.add(dec('navigationSection'))
            if dec('type')=='Bookmark':
                bk=bookmarks[dec('bookmark')]
        if 'visualTooltip' in vo:check(vo['visualTooltip'][0]['properties']['section']['expr']['Literal']['Value'].strip("'")==order[6],'Infobulle')
    if ix<6:check(links==set(order[:5]),'Cibles de boutons')
    if ix<5:
        check(set(bk['options']['targetVisualNames'])==slicers,'Signet et segments')
        check(set(bk['explorationState']['sections'][page_name]['visualContainers'])==slicers,'Signet hors page')
print(len(order),'pages,',nvis,'visuels,',nlinks,'actions,',len(bookmarks),'signets. Cibles et géométrie cohérentes.')
print(len(tables),'tables,',len(measures),'mesures. Références, parenthèses et sources embarquées vérifiées.')
# Recalcul indépendant des deux faits. On ne simule pas un moteur DAX.
facts={};duplicates=invalid=0
for line in raw:
    n=int(line['ID']);line['Groupe']=line['Groupe'].strip()
    if n<=0 or not 0<=int(line['Alertes'])<=200:invalid+=1;continue
    if n in facts:
        check(facts[n]==line,'Doublon contradictoire');duplicates+=1;continue
    check(int(line['CA'])-int(line['Charges'])==int(line['EBITDA']),'Égalité réel')
    check(int(line['Plan'])-int(line['ChargesPlan'])==int(line['Objectif']),'Égalité budget')
    check(int(line['Cible'])==int(int(line['EBITDA'])<int(line['Objectif'])),'Cible')
    facts[n]=line
check([len(raw),invalid,duplicates,len(facts)]==[10400,9,23,10368],'Volumétrie')
poles=['Conseil','Formation','Logiciels','Support']
types=['Régie','Forfait','Abonnement']
cal={datetime.date(2022,1,1)+datetime.timedelta(days=n) for n in range(1461)}
check(max(cal)==datetime.date(2025,12,31),'Calendrier')
check(len(model['relationships'])==6,'Relations')
for rel in model['relationships']:
    check(rel['fromCardinality']=='many' and rel['toCardinality']=='one' and rel['isActive'] and rel['crossFilteringBehavior']=='oneDirection','Cardinalités')
    check(rel['fromColumn'] in cols[rel['fromTable']] and rel['toColumn'] in cols[rel['toTable']],'Clés')
for f in facts.values():
    check(f['Groupe'] in poles and f['Famille'] in types and datetime.date.fromisoformat(f['Mois']+'-01') in cal,'Orphelin')
check(len({s['ID'] for s in scores})==len(scores)==2592,'Scores manquants')
stats={};ranklog={}
for modelname in ['Logistique','Neurones','Gradient','Plan']:
    g=defaultdict(list)
    for score in scores:
        n=int(score['ID']);f=facts[n]
        check(all(score[k]==f[k] for k in ['Groupe','Famille','Cible','Mois']),'Correspondance scores')
        value=float(score[modelname]) if modelname!='Plan' else int(f['Plan'])
        check(modelname=='Plan' or 0<=value<=1,'Probabilité hors limites')
        g[f['Mois']].append((-value,n))
    assert len(g)==12
    for mois,items in g.items():
        check(len(items)==216,mois)
        for rank,(_,n) in enumerate(sorted(items),1):
            f=facts[n];amount=max(0,int(f['Objectif'])-int(f['EBITDA']))
            if modelname=='Logistique':ranklog[n]=rank
            for seg in ['Tous',f['Groupe']]:
                s=stats.setdefault((modelname,seg),[0]*6)
                for i,v in enumerate((1,int(f['Cible']),rank<=22,(rank<=22)*int(f['Cible']),amount,amount*(rank<=22))):
                    s[i]+=v
for r in csv_read((SRC/'Performance_poles.csv').read_bytes()):
    check(stats[(r['Modele'],r['Groupe'])]==[int(r[k]) for k in ('Lignes','Positifs','Controles','Detectes','EcartBrut','MontantRepere')],'Classement')
for r in csv_read((SRC/'Revue_mensuelle.csv').read_bytes()):check(ranklog[int(r['ID'])]==int(r['RangMensuel']),'Rang mensuel')
roles=model['roles']
check(len(roles)==4,'Rôles')
for role in roles:
    perm,=role['tablePermissions']
    check(perm['name']=='Pole' and role['modelPermission']=='read','Règle de rôle')
    group=re.fullmatch(r"""'Pole'\[Pole\] = "([^"]+)\"""",perm['filterExpression'])[1]
    check(group in poles and sum(f['Groupe']==group for f in facts.values())==2592,'Périmètre Finance')
    check(sum(stats[m,group][0] for m in ['Logistique','Neurones','Gradient','Plan'])==2592,'Périmètre Revue')
    for fact in ['Finance','Revue']:
        check(any(x['fromTable']==fact and x['toTable']=='Pole' and x['securityFilteringBehavior']=='oneDirection' for x in model['relationships']),'Propagation attendue')
print('Deux faits réconciliés, 2 592 rangs vérifiés. Quatre périmètres de rôles calculés sur source.')
sql=(ROOT/'04_SQL/Scenario.sql').read_text(encoding='utf-8').replace('(2025,NULL,NULL,0.05,0.03)','(?,?,?,?,?)')
n=0
with sqlite3.connect((SRC/'Etude.sqlite').as_uri()+'?mode=ro',uri=True) as db:
    for year,pole,family in itertools.product(range(2022,2026),[None]+poles,[None]+types):
        ff=[f for f in facts.values() if f['Mois'][:4]==str(year) and pole in (None,f['Groupe']) and family in (None,f['Famille'])]
        sums={c:sum(int(f[c]) for f in ff) for c in ('CA','Charges','Plan','ChargesPlan','EBITDA','Objectif')}
        check(sums['CA']-sums['Plan']+sums['ChargesPlan']-sums['Charges']==sums['EBITDA']-sums['Objectif'],'Pont')
        for va,ch in [(5,3),(5,5),(4,3),(5,4),(-10,20),(20,-10),(0,0)]:
            projected=[]
            for k,rate in [('CA',va),('Charges',ch)]:
                h1=sum(int(f[k]) for f in ff if int(f['Mois'][5:])<=6)
                projected.append(sums[k]*(1+rate/100)+h1*(1+rate/100)**2)
            result=db.execute(sql,(year,pole,family,va/100,ch/100)).fetchone()
            check(result[3]==18,'Nombre de mois');compare(result[1],projected[0]);compare(result[2],projected[1]);compare(result[0],projected[0]-projected[1])
            n+=1
print(n,'projections contrôlées entre lignes comptables et agrégats SQL. Aucun résultat Desktop, DAX, Power Query ou RLS natif n’est certifié par ce script.')

