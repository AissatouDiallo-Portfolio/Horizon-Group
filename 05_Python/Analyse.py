# Aissatou Diallo / Horizon Group
"""Chaîne locale de Horizon Group. Les données sont simulées, sans connexion externe."""

import argparse, sqlite3, tempfile, sys
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score, roc_auc_score, brier_score_loss
from threadpoolctl import threadpool_limits

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "07_Data"
SQL = BASE / "04_SQL"
sys.path.insert(0, str(BASE / "06_DL"))
from Reseau import construire_reseau
from Evaluation import bilan_complet

SEED = 3110
GROUPES = ["Conseil", "Logiciels", "Support", "Formation"]
FAMILLES = ["Forfait", "Régie", "Abonnement"]
SIGNAUX = ["Alertes", "Occupation", "IndexCout", "Duree"]
CIBLE = "Résultat opérationnel avant amortissements inférieur au budget"
DETAIL = ["Plan", "CA", "ChargesPlan", "Charges", "Objectif", "EBITDA"]
GRANULARITE = "ligne de contrat mensuelle"


def serie_200(rng, frequence, partition, premiers):
    """200 observations passées par unité. Écriture puis lecture Parquet par bloc.
    Jalons décalés parmi les 200 derniers points projet. La modélisation ne lit que le compte agrégé.
    """
    n = len(frequence)
    t = pa.table(
        {
            "Ligne": np.repeat(premiers, 200),
            "Ordre": np.tile(np.arange(200, dtype="int16"), n),
            "Alerte": (rng.random((n, 200)) < frequence[:, None]).ravel().astype("int8"),
        }
    )
    pq.write_table(t, partition, compression="zstd")
    groupes = (
        pq.read_table(partition, columns=["Ligne", "Alerte"])
        .group_by("Ligne")
        .aggregate([("Alerte", "sum")])
    )
    return groupes.sort_by("Ligne")["Alerte_sum"].to_numpy()


def collecte(repertoire, copies=1):
    """Simule les exports mensuels et les flux d'événements. N'écrit pas de données privées."""
    rng = np.random.default_rng(SEED)
    morceaux = []
    for t in range(48):
        n = len(GROUPES) * len(FAMILLES) * 18 * copies
        debut = t * n + 1
        indice = np.arange(debut, debut + n, dtype="int32")
        a = np.arange(n) // (len(FAMILLES) * 18 * copies)
        b = np.arange(n) // (18 * copies) % len(FAMILLES)
        mois = 1 + t % 12
        saison = np.sin((mois - 1) * np.pi / 6)
        u, v, w, j = rng.random((4, n))
        frequence = np.clip(0.008 + 0.34 * u**2 + 0.05 * (a == 2) + 0.018 * saison, 0.003, 0.68)
        path = repertoire / ("lot_%02d.parquet" % t)
        signaux = serie_200(rng, frequence, path, indice)
        x = signaux / 200

        def eur(x):
            return np.rint(x).astype(int)

        d = dict(
            ID=indice,
            Mois="%d-%02d" % (2022 + t // 12, mois),
            Groupe=np.array(GROUPES)[a],
            Famille=np.array(FAMILLES)[b],
            Alertes=signaux,
        )
        occ = eur(56 + 44 * v)
        idx = eur(94 + 16 * w)
        duree = eur(3 + j * 33)
        plan = eur(
            (11000 + 28000 * rng.random(n))
            * (1 + 0.06 * (t // 12))
            * (1 + 0.14 * saison + 0.09 * b)
        )
        fprev = eur(plan * (0.74 + 0.035 * b))
        ca = eur(
            plan
            * (1.015 - 0.15 * x + 0.0028 * (occ - 79) - 0.023 * (a == 2) + rng.normal(0, 0.047, n))
        )
        charges = eur(fprev * (0.998 + 0.005 * (idx - 100) + 0.04 * x + rng.normal(0, 0.03, n)))
        d.update(
            Occupation=occ,
            IndexCout=idx,
            Duree=duree,
            Cible=(ca - charges < plan - fprev).astype(int),
            Plan=plan,
            CA=ca,
            ChargesPlan=fprev,
            Charges=charges,
            Objectif=plan - fprev,
            EBITDA=ca - charges,
        )
        morceaux.append(pd.DataFrame(d))
    df = pd.concat(morceaux, ignore_index=True)
    # Réinjecter des défauts de collecte connus pour contrôler le nettoyage.
    df.loc[::47, "Groupe"] = " " + df.loc[::47, "Groupe"] + " "
    bad = df.iloc[:9].copy()
    bad.ID = -np.arange(1, 10)
    bad["Alertes"] = -5
    df = pd.concat((df, df.iloc[11:34], bad), ignore_index=True)
    return df


def nettoyer(df):
    df = df.copy()
    df["Groupe"] = df.Groupe.str.strip()
    df["Famille"] = df.Famille.str.strip()
    fenetre = pd.period_range("2022-01", "2025-12", freq="M").astype(str)
    quantites = ["ID", "Alertes", "Occupation", "IndexCout", "Duree", "Cible"] + DETAIL
    for k in quantites:
        df[k] = pd.to_numeric(df[k], errors="coerce")
    valide = (
        df.Mois.isin(fenetre)
        & (df.ID > 0)
        & df.Groupe.isin(GROUPES)
        & df.Famille.isin(FAMILLES)
        & df.Alertes.between(0, 200)
        & df.Occupation.between(0, 100)
        & (df.IndexCout > 0)
        & (df.Duree > 0)
        & df.Cible.isin([0, 1])
        & df.notna().all(axis=1)
        & df[quantites].mod(1).eq(0).all(axis=1)
        & (df[["Plan", "CA", "ChargesPlan", "Charges"]] >= 0).all(axis=1)
        & (df.CA - df.Charges == df.EBITDA)
        & (df.Plan - df.ChargesPlan == df.Objectif)
        & (df.Cible == (df.EBITDA < df.Objectif))
    )
    # Une ligne incorrecte ne doit pas évincer la première occurrence correcte.
    doublon = df.ID.where(valide).duplicated() & valide
    ambigus = df.loc[valide & df.duplicated("ID", keep=False)].drop_duplicates()
    if ambigus.ID.duplicated().any():
        raise ValueError("Deux lignes métiers différentes utilisent le même identifiant.")
    df["Motif"] = np.where(~valide, "Hors domaine", np.where(doublon, "Doublon", ""))
    rejet = df[df.Motif != ""].copy()
    net = df[df.Motif == ""].drop(columns="Motif").copy().sort_values("ID").reset_index(drop=True)
    net[quantites] = net[quantites].astype("int64")
    if (
        not net.ID.is_unique
        or len(net) + len(rejet) != len(df)
        or net.Mois.nunique() != 48
        or net.groupby(["Mois", "Groupe", "Famille"]).ngroups != 576
    ):
        raise ValueError("Couverture ou comptage des lignes incorrect.")
    return net, rejet


def variables(net):
    # Référentiels définis avant l'entraînement. Aucune statistique de test pour l'encodage.
    x = net[SIGNAUX + ["Groupe", "Famille"]].copy()
    for k, c in [("Groupe", GROUPES), ("Famille", FAMILLES)]:
        x[k] = pd.Categorical(x[k], categories=sorted(c))
    return pd.get_dummies(x, dtype=float)


def periodes(net):
    train = net.Mois.between("2022-01", "2023-09")
    val = net.Mois.between("2024-01", "2024-09")
    test = net.Mois.between("2025-01", "2025-12")
    return train, val, test


def estimer(net, cible="Cible"):
    """Découpage temporel avec 3 mois de battement, sans variable d'issue."""
    X = variables(net)
    y = net[cible]
    train, val, test = periodes(net)
    scores = []
    details = net.loc[test, ["ID", "Mois", "Groupe", "Famille", cible]].copy()
    for nom, model in [
        ("Logistique", make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))),
        (
            "Gradient",
            HistGradientBoostingClassifier(
                max_iter=80, max_leaf_nodes=11, l2_regularization=1.5, random_state=SEED
            ),
        ),
        ("Neurones", construire_reseau(SEED)),
    ]:
        model.fit(X.loc[train], y.loc[train])
        for periode, mask in [("Validation", val), ("Test", test)]:
            pred = model.predict_proba(X.loc[mask])[:, 1]
            vrai = y.loc[mask].to_numpy()
            k = int(np.ceil(len(pred) * 0.1))
            detectes = int(vrai[np.argsort(-pred, kind="stable")[:k]].sum())
            scores.append(
                dict(
                    Jeu=periode,
                    Modele=nom,
                    Cible=cible,
                    Population=len(pred),
                    Positifs=int(vrai.sum()),
                    Examines=k,
                    Detectes=detectes,
                    Precision=detectes / k,
                    Rappel=detectes / int(vrai.sum()),
                    AP=average_precision_score(vrai, pred),
                    AUC=roc_auc_score(vrai, pred),
                    Brier=brier_score_loss(vrai, pred),
                )
            )
            if periode == "Test":
                details[nom] = pred
    scores = pd.DataFrame(scores)
    choix = (
        scores.loc[scores.Jeu == "Validation"].sort_values("AP", ascending=False).iloc[0].Modele
    )
    scores["Retenu"] = (scores.Modele == choix).astype(int)
    details["Score"] = details[choix]
    details["Rang"] = details.Score.rank(ascending=False, method="first").astype(int)
    return scores, details.sort_values("Rang")


def exporter(brut, sortie):
    sortie.mkdir(exist_ok=True, parents=True)
    net, rejets = nettoyer(brut)
    rejets.to_csv(sortie / "Rejets.csv", index=False)
    net.to_parquet(sortie / "Observations.parquet", index=False, compression="zstd")
    with threadpool_limits(1):
        perf, risque = estimer(net)
    perf.to_csv(sortie / "Evaluation.csv", index=False, float_format="%.8f")
    risque.to_csv(sortie / "Scores.csv.gz", index=False, float_format="%.8f")
    agr = net.groupby(["Mois", "Groupe", "Famille"], as_index=False).agg(
        Nombre=("ID", "count"), **{k: (k, "sum") for k in ["Cible", "Alertes"] + DETAIL}
    )
    agr.to_csv(sortie / "Mensuel.csv", index=False)
    with sqlite3.connect(sortie / "Etude.sqlite") as db:
        for name, tab in [
            ("Faits", net),
            ("Mensuel", agr),
            ("Scores", risque),
            ("Evaluation", perf),
        ]:
            tab.to_sql(name, db, index=False, if_exists="replace")
        db.executescript((SQL / "Preparation.sql").read_text(encoding="utf8"))
        assert db.execute("SELECT SUM(Nombre) FROM Mensuel").fetchone()[0] == len(net)
    bilan_complet(sortie)
    print(len(net), "observations acceptées,", len(rejets), "rejets.")
    print(perf.round(4).to_string(index=False))
    return net, agr, perf, risque


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--collecte",
        action="store_true",
        help="Reconstruire les 48 partitions Parquet dans un répertoire temporaire.",
    )
    ap.add_argument(
        "--copies",
        type=int,
        default=1,
        help="Multiplier la taille du banc de test. Utiliser avec --collecte.",
    )
    ap.add_argument("--sortie", type=Path, default=BASE / "Recalcul")
    ap.add_argument(
        "--conserver", action="store_true", help="Garder les partitions du flux collecté."
    )
    args = ap.parse_args()
    if args.copies < 1 or ((args.copies > 1 or args.conserver) and not args.collecte):
        ap.error("Vérifier les paramètres de collecte.")
    if args.sortie.resolve() in (OUT.resolve(), BASE.resolve()):
        ap.error("Utiliser un répertoire de recalcul distinct des données de référence.")
    args.sortie.mkdir(exist_ok=True, parents=True)
    if args.collecte:
        with tempfile.TemporaryDirectory() as temp:
            rep = args.sortie / "Flux" if args.conserver else Path(temp)
            rep.mkdir(exist_ok=True)
            brut = collecte(rep, args.copies)
            brut.to_csv(args.sortie / "Extraction.csv.gz", index=False)
    else:
        brut = pd.read_csv(OUT / "Extraction.csv.gz")
    exporter(brut, args.sortie)


if __name__ == "__main__":
    main()
