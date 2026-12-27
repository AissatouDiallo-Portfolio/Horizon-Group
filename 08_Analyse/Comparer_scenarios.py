# Aissatou Diallo / Horizon Group
"""Horizon Group | Aissatou Diallo. Scénarios déterministes et tests rétrospectifs.
Python 3.9+ sans dépendance. Exécuter depuis n'importe quel répertoire.
Les données simulées sont lues sans modification. Les sorties sont imprimées en euros.
"""
from collections import defaultdict
import csv
from decimal import Decimal as D
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / '07_Data' / 'Mensuel.csv'
SCENARIOS = [(0, 0), (4, 3), (5, 3), (5, 4), (5, 5), (7, 3), (-2, 5)]


def historique():
    sommes = defaultdict(lambda: [D(0), D(0)])
    cles = set()
    with SOURCE.open(encoding='utf-8-sig', newline='') as fichier:
        for r in csv.DictReader(fichier):
            cle = (r['Mois'], r['Groupe'], r['Famille'])
            if cle in cles:
                raise ValueError(f'Doublon {cle}')
            cles.add(cle)
            an, m = map(int, r['Mois'].split('-'))
            ca, cout = D(r['CA']), D(r['Charges'])
            if ca - cout != D(r['EBITDA']) or D(r['Plan']) - D(r['ChargesPlan']) != D(r['Objectif']):
                raise ValueError(f'Incohérence budgétaire {cle}')
            sommes[an, m][0] += ca
            sommes[an, m][1] += cout
    attendues = {(f'{an}-{m:02}', g, f) for an in range(2022, 2026)
                 for m in range(1, 13) for g in ['Conseil', 'Formation', 'Logiciels', 'Support']
                 for f in ['Régie', 'Abonnement', 'Forfait']}
    if cles != attendues:
        raise ValueError('Le périmètre ne couvre pas les 576 combinaisons attendues.')
    return dict(sommes)


def projeter(h, base, ventes, charges, horizon=18):
    """Les taux sont exprimés en points entiers, 5 désigne une hausse de 5 %."""
    for i in range(horizon):
        n, m = 1 + i // 12, 1 + i % 12
        a, b = h[base, m]
        ca = a * (1 + D(ventes) / 100) ** n
        cout = b * (1 + D(charges) / 100) ** n
        yield (base + n, m), ca, cout, ca - cout


def tester(h, bases, horizon, ventes, charges):
    erreurs, reels = [], []
    for base in bases:
        for cle, _, _, ebitda in projeter(h, base, ventes, charges, horizon):
            ca, cout = h[cle]
            reels.append(abs(ca - cout))
            erreurs.append(ebitda - (ca - cout))
    absolu = sum(map(abs, erreurs))
    return sum(erreurs), absolu / len(erreurs), 100 * absolu / sum(reels)


if __name__ == '__main__':
    h = historique()
    print('Janvier 2026 à juin 2027 | taux CA, taux charges, CA, charges, EBITDA, marge')
    for v, c in SCENARIOS:
        a, b, e = (sum(xs) for xs in list(zip(*projeter(h, 2025, v, c)))[1:])
        print(f'{v:+}% {c:+}%   {a:13.2f}   {b:13.2f}   {e:12.2f}   {100 * e / a:.2f}%')
    for bases, horizon in [([2022, 2023, 2024], 12), ([2022], 18), ([2023], 18)]:
        print(f'Bases {bases} sur {horizon} mois chacune | taux CA, taux charges, biais cumulé, MAE, WAPE')
        for v, c in [(0, 0), (5, 3), (5, 5)]:
            biais, mae, wape = tester(h, bases, horizon, v, c)
            print(f'{v:+}% {c:+}%   {biais:+12.2f}   {mae:10.2f}   {wape:.2f}%')
