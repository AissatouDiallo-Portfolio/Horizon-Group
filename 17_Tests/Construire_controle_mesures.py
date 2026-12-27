# Aissatou Diallo / Horizon Group
"""Construit une seconde requête de vérification DAX et son référentiel.
La requête doit ensuite être exécutée dans Desktop. Python 3.10+, bibliothèque standard.
"""
import csv
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
DATA = ROOT / "07_Data"

def source(name):
    with (DATA / name).open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))

monthly = source("Mensuel.csv")
stats = {r["Groupe"]: r for r in source("Performance_poles.csv")
         if r["Modele"] == "Logistique" and r["Groupe"] != "Tous"}
groups = sorted(stats)
columns = re.findall(r"^([^/\n][^\n]*) =$", (ROOT / "01_BI/DAX/Catalogue.dax")
                     .read_text(encoding="utf-8-sig"), re.MULTILINE)
assert len(columns) == 55 and columns[-1] == "Couverture logistique"
assert len(groups) == 4

def total(col, group=None, period="2025"):
    return sum(int(line[col]) for line in monthly if line["Mois"].startswith(period)
               and (group is None or line["Groupe"] == group))

ordered = sorted(groups, key=lambda g: total("EBITDA", g) - total("Objectif", g))

def values(g):
    rev, plan, costs, cost_plan, actual, goal, n, bad = (
        total(c, g) for c in ("CA", "Plan", "Charges", "ChargesPlan", "EBITDA", "Objectif", "Nombre", "Cible"))
    prior = total("EBITDA", g, "2024")
    diff = actual - goal
    gross, reviewed, hits, money = [int(stats[g][k]) for k in (
        "EcartBrut", "Controles", "Detectes", "MontantRepere")]
    assert n == int(stats[g]["Lignes"]) and bad == int(stats[g]["Positifs"])
    projected_sales = total("CA", g, "2025-01") * 1.05
    projected_cost = total("Charges", g, "2025-01") * 1.03
    result = projected_sales - projected_cost
    base = total("EBITDA", g, "2025-01") * 1.05
    return [
        rev, plan, costs, cost_plan, actual, goal, rev-plan, costs-cost_plan, cost_plan-costs,
        diff, diff/abs(goal), actual/rev, goal/plan, (actual/rev - goal/plan)*100,
        n, bad, bad/n, gross, rev/total("CA"), ordered.index(g)+1, 0, 0,
        "Sous le budget" if diff < 0 else "Au-dessus du budget" if diff > 0 else "Conforme",
        total("CA", g, "2024"), prior, actual-prior, (actual-prior)/abs(prior), actual, goal,
        actual, diff/12, 2025, .05, .03, "2026-01", projected_sales, projected_cost, result,
        result/projected_sales, base, result-base, n, bad, reviewed, hits, money,
        hits/reviewed, hits/bad, money/gross, reviewed-hits, reviewed, hits, hits/bad, money, money/gross
    ]

def literal(x):
    if isinstance(x, str):
        return '"' + x.replace('"', '""') + '"'
    return format(x, ".12f").rstrip("0").rstrip(".")

matrix = {g: values(g) for g in groups}
assert all(len(row) == len(columns) for row in matrix.values())
with (OUT / "Attendus_55_mesures.csv").open("w", newline="", encoding="utf-8-sig") as out:
    writer = csv.writer(out, delimiter=";")
    writer.writerow(["Pole", "Mesure", "Valeur de référence"])
    for g in groups:
        writer.writerows((g, k, v) for k, v in zip(columns, matrix[g]))

query = """// Sans rôle. 4 pôles x 55 mesures. Les 220 lignes doivent toutes afficher OK.
// 2025, tous contrats, régression logistique, horizon M01, croissance 5 % et charges 3 %.
// Les montants sont comparés avant formatage. Les observations nulles sont signalées.
EVALUATE
VAR ResultatsGroupe =
    SUMMARIZECOLUMNS(
        'Pole'[Pole],
        TREATAS({2025}, 'Calendrier'[Exercice]),
        TREATAS({1}, 'Horizon'[Pas]),
        TREATAS({5}, 'Croissance'[Points]),
        TREATAS({3}, 'Inflation'[Points]),
        TREATAS({"Logistique"}, 'Revue'[Methode]),
"""
query += ",\n".join(f'        "__m{i:02}", [{name}]' for i, name in enumerate(columns,1))
query += "\n    )\nRETURN\n    UNION(\n"
expressions = []
for index, name in enumerate(columns):
    ref = f"[__m{index+1:02}]"
    pairs = ", ".join(f'"{g}", {literal(matrix[g][index])}' for g in groups)
    expected = "SWITCH('Pole'[Pole], " + pairs + ")"
    condition = f"ABS({ref}-ValeurSource) <= 0.000001"
    def display(x):
        return f'FORMAT({x},"0.########","en-US")'
    if isinstance(matrix[groups[0]][index], str):
        condition = f"{ref} == ValeurSource"
        def display(x):
            return x
    expressions.append(f"""        SELECTCOLUMNS(ResultatsGroupe,
            "Perimetre", 'Pole'[Pole], "Ordre", {index+1}, "Indicateur", "{name}",
            "Attendu", {display(expected)}, "Observe", {display(ref)},
            "Statut", VAR ValeurSource = {expected}
                RETURN IF(NOT ISBLANK({ref}) && NOT ISBLANK(ValeurSource) && {condition}, "OK", "A REVOIR")
        )""")
query += ",\n".join(expressions) + "\n    )\nORDER BY [Perimetre], [Ordre]\n"
(OUT / "Controle_55_mesures.dax").write_text(query, encoding="utf-8")
print("Références produites pour", len(columns)*len(groups), "comparaisons dans Power BI.")

