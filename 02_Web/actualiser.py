# Aissatou Diallo / Horizon Group
"""Régénère les données locales de la démonstration à partir des CSV de l’archive.

Nécessite uniquement Python 3. Utiliser le jeu 2022-2025 et le découpage fournis.
"""
from pathlib import Path
from csv import DictReader
from gzip import open as gzopen
import json, itertools, sys

def charger(fichier, ouverture=open):
    with ouverture(fichier, 'rt', encoding='utf-8-sig', newline='') as flux:
        return list(DictReader(flux))

def produire(racine):
    lignes = charger(racine/'Mensuel.csv')
    assert len(lignes) == 576, 'Il faut 48 mois, 4 pôles et 3 types de contrat.'
    for ligne in lignes:
        for champ in ('Nombre','Cible','Alertes','Plan','CA','ChargesPlan','Charges','Objectif','EBITDA'):
            ligne[champ] = int(ligne[champ])
        assert ligne['CA']-ligne['Charges'] == ligne['EBITDA']
        assert ligne['Plan']-ligne['ChargesPlan'] == ligne['Objectif']
    cles = {(r['Mois'],r['Groupe'],r['Famille']) for r in lignes}
    attendues = set(itertools.product([f'{a}-{m:02}' for a in range(2022,2026) for m in range(1,13)],
        ['Conseil','Formation','Logiciels','Support'],['Abonnement','Forfait','Régie']))
    assert cles == attendues
    evaluation = charger(racine/'Evaluation.csv')
    for ligne in evaluation:
        for champ in ('Population','Positifs','Examines','Detectes','Retenu'):
            ligne[champ] = int(ligne[champ])
        for champ in ('Precision','Rappel','AP','AUC','Brier'):
            ligne[champ] = float(ligne[champ])
    tri = sorted(charger(racine/'Scores.csv.gz',gzopen), key=lambda r:int(r['Rang']))
    assert len(tri)==2592 and all(int(r['Rang']) == i for i,r in enumerate(tri,1))
    scores = [[int(r['ID']),r['Mois'],r['Groupe'],r['Famille'],int(r['Cible']),float(r['Score'])] for r in tri[:10]]
    # L’ordre global du score sert aussi au tri interne à chaque mois.
    mensuel = []
    for mois in sorted({r['Mois'] for r in tri}):
        cas = [r for r in tri if r['Mois']==mois]
        n = (len(cas)+9)//10
        mensuel.append({'Mois':mois,'Total':len(cas),'Cas':sum(int(r['Cible']) for r in cas),
            'Examines':n,'Detectes':sum(int(r['Cible']) for r in cas[:n])})
    return {'rows':lignes,'perf':evaluation,'rank':scores,'mensuel':mensuel}

if __name__ == '__main__':
    dossier = Path(__file__).resolve().parent
    source = Path(sys.argv[1]) if len(sys.argv)>1 else dossier.parent/'07_Data'
    donnees = produire(source)
    (dossier/'Interface'/'data.js').write_text('// Aissatou Diallo / Horizon Group\n"use strict";\nconst data = '+json.dumps(donnees,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
    print('Copie actualisée. Recharger la page dans le navigateur.')

