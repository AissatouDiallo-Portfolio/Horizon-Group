# Aissatou Diallo / Horizon Group
"""Vérification hors échantillon des files de contrôle et des projections.
Aucun chiffre d'affaires réalisé ni écart de clôture ne sert au tri.
"""

from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score, brier_score_loss

RACINE = Path(__file__).resolve().parents[1]
DATA = RACINE / "07_Data"
MODELES = ("Logistique", "Gradient", "Neurones", "Plan")


def diviser(a, b):
    return float(a / b) if b else np.nan


def classer(t, modele, part=0.10):
    """Capacité au niveau du groupe. Les filtres ne créent aucune place en plus."""
    if not 0 <= part <= 1:
        raise ValueError("La capacité doit être une proportion.")
    r = t.sort_values(["Mois", modele, "ID"], ascending=[True, False, True]).copy()
    r["RangMensuel"] = r.groupby("Mois").cumcount() + 1
    seuil = np.ceil(part * r.groupby("Mois").ID.transform("size"))
    r["Revu"] = (r.RangMensuel <= seuil).astype(int)
    return r


def bilan(t, modele):
    y = t.Cible
    v = int(t.Revu.sum())
    vp = int((y * t.Revu).sum())
    positifs = int(y.sum())
    total = int(t.EcartDefavorable.sum())
    reperes = int((t.EcartDefavorable * t.Revu).sum())
    resultat = dict(
        Modele=modele,
        Lignes=len(t),
        Positifs=positifs,
        Controles=v,
        Detectes=vp,
        FauxPositifs=v - vp,
        FauxNegatifs=positifs - vp,
        VraisNegatifs=len(y) - positifs - v + vp,
        Precision=diviser(vp, v),
        Rappel=diviser(vp, positifs),
        Prevalence=y.mean(),
        EcartBrut=total,
        MontantRepere=reperes,
        Couverture=diviser(reperes, total),
    )
    # Le budget est une heuristique de classement, jamais une probabilité.
    if modele != "Plan":
        pred = t[modele]
        resultat.update(
            AP=average_precision_score(y, pred) if positifs else np.nan,
            AUC=roc_auc_score(y, pred) if y.nunique() == 2 else np.nan,
            Brier=brier_score_loss(y, pred),
            BiaisProba=pred.mean() - y.mean(),
        )
    return resultat


def revue(faits, scores, sortie):
    infos = faits[["ID", "Objectif", "EBITDA", "Plan"]]
    t = scores.merge(infos, how="left", on="ID", validate="1:1")
    assert t.notna().all().all() and t.Mois.str.startswith("2025-").all()
    t["EcartDefavorable"] = (t.Objectif - t.EBITDA).clip(lower=0)
    assert (t.Cible == (t.EcartDefavorable > 0)).all()
    retenu = classer(t, "Score")
    cols = [
        "ID",
        "Mois",
        "Groupe",
        "Famille",
        "Cible",
        "Score",
        "RangMensuel",
        "Revu",
        "EcartDefavorable",
    ]
    retenu[cols].to_csv(sortie / "Revue_mensuelle.csv", index=False, float_format="%.8f")
    performances = []
    historique = []
    for modele in MODELES:
        file = classer(t, modele)
        performances.append({"Groupe": "Tous", **bilan(file, modele)})
        for g, s in file.groupby("Groupe"):
            performances.append({"Groupe": g, **bilan(s, modele)})
        for m, s in file.groupby("Mois"):
            historique.append({"Mois": m, **bilan(s, modele)})
    perf = pd.DataFrame(performances)
    perf.to_csv(sortie / "Performance_poles.csv", index=False, float_format="%.8f")
    pd.DataFrame(historique).to_csv(
        sortie / "Performance_mois.csv", index=False, float_format="%.8f"
    )
    cout = []
    for part in [0.05, 0.10, 0.15, 0.20, 0.30]:
        cout.append(dict(Part=part, **bilan(classer(t, "Score", part), "Score")))
    pd.DataFrame(cout).to_csv(sortie / "Capacite.csv", index=False, float_format="%.8f")
    # Les probabilités s'interprètent par classe de score et sans seuil de décision automatique.
    tab = []
    for modele in MODELES[:3]:
        b = pd.cut(t[modele], np.linspace(0, 1, 11), right=True, include_lowest=True, labels=False)
        for k, z in t.groupby(b):
            tab.append(
                dict(
                    Modele=modele,
                    Min=k / 10,
                    Max=(k + 1) / 10,
                    Nombre=len(z),
                    Probabilite=z[modele].mean(),
                    Frequence=z.Cible.mean(),
                    Biais=z[modele].mean() - z.Cible.mean(),
                )
            )
    pd.DataFrame(tab).to_csv(sortie / "Calibration.csv", index=False, float_format="%.8f")
    return perf


def projeter(mensuel, exercice=2025, pole=None, contrat=None, hausse_ca=0.05, hausse_charges=0.03):
    if not np.all(np.isfinite([hausse_ca, hausse_charges])) or min(hausse_ca, hausse_charges) < -1:
        raise ValueError("Les deux taux doivent être finis et au moins égaux à -100 %.")
    t = mensuel[mensuel.Mois.str.startswith(str(exercice) + "-")].copy()
    if pole is not None:
        t = t[t.Groupe == pole]
    if contrat is not None:
        t = t[t.Famille == contrat]
    dates = pd.period_range(str(exercice) + "-01", periods=12, freq="M").astype(str)
    n = 12 * (4 if pole is None else 1) * (3 if contrat is None else 1)
    if (
        len(t) != n
        or t.duplicated(["Mois", "Groupe", "Famille"]).any()
        or set(t.Mois) != set(dates)
        or t[["CA", "Charges"]].isna().any().any()
    ):
        raise ValueError("Exercice incomplet, clé en double ou filtre non reconnu.")
    base = t.groupby("Mois")[["CA", "Charges"]].sum().sort_index().to_numpy()
    profil = base[np.arange(18) % 12]
    rythme = np.array([1 + hausse_ca, 1 + hausse_charges])
    horizon = np.where(np.arange(18) < 12, 1, 2)[:, None]
    estimation = pd.DataFrame(profil * rythme**horizon, columns=["CA", "Charges"])
    estimation["Mois"] = pd.period_range(str(exercice + 1) + "-01", periods=18, freq="M").astype(
        str
    )
    estimation["EBITDA"] = estimation.CA - estimation.Charges
    return estimation[["Mois", "CA", "Charges", "EBITDA"]]


def retrospectif(t, sortie):
    """Horizon 18 mois sans filtrer les observations sur leur résultat."""
    synthese = []
    detail = []
    for annee in (2022, 2023):
        for g in [None, *sorted(t.Groupe.unique())]:
            reel = t if g is None else t[t.Groupe == g]
            reel = reel.groupby("Mois")[["CA", "Charges", "EBITDA"]].sum()
            for scenario, a, b in [("Constant", 0, 0), ("Scenario_5_3", 0.05, 0.03)]:
                projet = projeter(t, annee, g, None, a, b).set_index("Mois")
                observe = reel.loc[projet.index]
                assert len(observe) == 18
                for mesure in ["CA", "Charges", "EBITDA"]:
                    erreur = projet[mesure] - observe[mesure]
                    synthese.append(
                        dict(
                            Base=annee,
                            Groupe=g or "Tous",
                            Methode=scenario,
                            Indicateur=mesure,
                            Mois=18,
                            TotalReel=observe[mesure].sum(),
                            TotalProjete=projet[mesure].sum(),
                            BiaisCumule=erreur.sum(),
                            MAE=erreur.abs().mean(),
                            RMSE=np.sqrt((erreur**2).mean()),
                            WAPE=diviser(erreur.abs().sum(), observe[mesure].abs().sum()),
                        )
                    )
                if g is None:
                    for mois, row in projet.iterrows():
                        detail.append(
                            dict(
                                Base=annee,
                                Methode=scenario,
                                Mois=mois,
                                EBITDAReel=observe.loc[mois, "EBITDA"],
                                EBITDAProjete=row.EBITDA,
                                Erreur=row.EBITDA - observe.loc[mois, "EBITDA"],
                            )
                        )
    pd.DataFrame(synthese).to_csv(
        sortie / "Backtest_18_mois.csv", index=False, float_format="%.8f"
    )
    pd.DataFrame(detail).to_csv(sortie / "Backtest_detail.csv", index=False, float_format="%.8f")
    projeter(t).to_csv(sortie / "Prevision_18_mois.csv", index=False, float_format="%.8f")


def bilan_complet(sortie):
    with sqlite3.connect(
        (sortie / "Etude.sqlite").resolve().as_uri() + "?mode=ro", uri=True
    ) as db:
        f = pd.read_sql_query("SELECT * FROM Faits", db)
        s = pd.read_sql_query("SELECT * FROM Scores", db)
        t = pd.read_sql_query("SELECT * FROM Mensuel", db)
    perf = revue(f, s, sortie)
    retrospectif(t, sortie)
    print(
        perf.query("Groupe=='Tous'")[
            ["Modele", "Controles", "Detectes", "Rappel", "MontantRepere", "Couverture"]
        ]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sortie", type=Path, default=RACINE / "Recalcul")
    arg = ap.parse_args()
    if not (arg.sortie / "Etude.sqlite").is_file():
        ap.error("Lancer Analyse.py avant l'évaluation.")
    bilan_complet(arg.sortie)
