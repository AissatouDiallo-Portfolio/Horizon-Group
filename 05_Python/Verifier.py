# Aissatou Diallo / Horizon Group
"""Contrôles sans modification des sources. Lancer avec Python 3.12 et les dépendances fournies."""

import argparse
import itertools
import math
from pathlib import Path
import sqlite3
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from Analyse import BASE, SQL, OUT, GROUPES, FAMILLES, nettoyer, variables, periodes, estimer
from Evaluation import projeter, classer


def compare(left, right):
    pd.testing.assert_frame_equal(
        left.reset_index(drop=True),
        right.reset_index(drop=True),
        check_dtype=False,
        check_exact=False,
        atol=1e-7,
        rtol=1e-10,
    )


def validation_nettoyage():
    brut = pd.read_csv(OUT / "Extraction.csv.gz")
    net, rejets = nettoyer(brut)
    assert len(brut) == 10400 and len(net) == 10368 and net.ID.nunique() == 10368
    assert rejets.Motif.value_counts().to_dict() == {"Doublon": 23, "Hors domaine": 9}
    compare(net, pd.read_parquet(OUT / "Observations.parquet"))
    compare(rejets, pd.read_csv(OUT / "Rejets.csv"))
    for field, value in [
        ("CA", None),
        ("Alertes", 201),
        ("Groupe", "Inconnu"),
        ("Cible", -1),
        ("EBITDA", 0),
        ("Mois", "2025-13"),
        ("Occupation", 101),
    ]:
        faux = net.iloc[[0]].copy()
        faux.loc[0, field] = value
        repare, quarantaine = nettoyer(pd.concat([faux, net], ignore_index=True))
        assert len(quarantaine) == 1 and quarantaine.Motif.iloc[0] == "Hors domaine", field
        compare(repare, net)
    ambigu = net.iloc[[0]].copy()
    ambigu["Occupation"] = 40
    try:
        nettoyer(pd.concat([net, ambigu], ignore_index=True))
    except ValueError as err:
        assert "identifiant" in str(err)
    else:
        raise AssertionError("Une clé contradictoire aurait dû être bloquée.")
    print(
        "Qualité OK. 10 400 lignes brutes, 10 368 conservées, 32 exclues et 8 perturbations contrôlées."
    )
    return net


def validation_sql(net):
    with sqlite3.connect((OUT / "Etude.sqlite").resolve().as_uri() + "?mode=ro", uri=True) as db:
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        for req in (SQL / "Analyses.sql").read_text(encoding="utf8").split(";"):
            if req.strip():
                assert db.execute(req).fetchall()

        def lire(nom):
            return pd.read_sql_query((SQL / nom).read_text(encoding="utf8"), db)

        compare(net, pd.read_sql_query("SELECT * FROM Faits ORDER BY ID", db))
        mensuel = pd.read_csv(OUT / "Mensuel.csv")
        compare(
            mensuel, pd.read_sql_query("SELECT * FROM Mensuel ORDER BY Mois,Groupe,Famille", db)
        )
        assert (lire("Qualite.sql").Erreurs == 0).all()
        assert (lire("Passerelle.sql").ControleZero == 0).all()
        assert (mensuel.groupby("Mois").size() == 12).all() and len(mensuel) == 576
        scores = pd.read_sql_query("SELECT * FROM Scores ORDER BY Rang", db)
        compare(scores, pd.read_csv(OUT / "Scores.csv.gz"))
        compare(
            pd.read_sql_query("SELECT * FROM Evaluation ORDER BY rowid", db),
            pd.read_csv(OUT / "Evaluation.csv"),
        )
        livre = pd.read_csv(OUT / "Revue_mensuelle.csv")
        r = classer(scores, "Score")
        compare(r[livre.columns[:-1]], livre.iloc[:, :-1])
        net_id = net.set_index("ID").loc[livre.ID]
        np.testing.assert_array_equal(
            (net_id.Objectif - net_id.EBITDA).clip(lower=0), livre.EcartDefavorable
        )
        assert (livre.groupby("Mois").Revu.sum() == 22).all()
        recap = lire("Revue_mensuelle.sql")
        perf = pd.read_csv(OUT / "Performance_poles.csv").query("Modele=='Logistique'")
        for row in recap.itertuples():
            ligne = perf[perf.Groupe == row.Pole].iloc[0]
            assert (row.Controles, row.Detectes, row.MontantRepere, row.TotalDefavorable) == (
                ligne.Controles,
                ligne.Detectes,
                ligne.MontantRepere,
                ligne.EcartBrut,
            )
        print(
            "SQL OK. Base, fichiers, formules du compte de résultat, file mensuelle groupe et pôles."
        )
        requete = (SQL / "Scenario.sql").read_text(encoding="utf8")
        cle = "VALUES (2025,NULL,NULL,0.05,0.03)"
        assert requete.count(cle) == 1
        # Paramètres liés pour éviter toute construction de SQL à partir des filtres.
        param = requete.replace(cle, "VALUES (?,?,?,?,?)")
        reference = db.execute(requete).fetchone()[0]
        n = 0
        for an, g, f, (h, k) in itertools.product(
            range(2022, 2026),
            [None, *GROUPES],
            [None, *FAMILLES],
            [(0.05, 0.03), (0.0, 0.0), (-0.1, -0.02)],
        ):
            verif = db.execute(param, (an, g, f, h, k)).fetchone()
            tr = projeter(mensuel, an, g, f, h, k)
            np.testing.assert_allclose(
                tr[["EBITDA", "CA", "Charges"]].sum().to_numpy(),
                verif[:3],
                atol=0.00001,
                rtol=1e-12,
            )
            assert verif[3] == 18 and verif[-1] == "OK"
            n += 1
        for a in [
            (2026, None, None, 0.05, 0.03),
            (2025, "HorsListe", None, 0.05, 0.03),
            (2025, None, "HorsListe", 0.05, 0.03),
            (2025, None, None, -2, 0.03),
        ]:
            assert db.execute(param, a).fetchone()[0] is None
            try:
                projeter(mensuel, *a)
            except ValueError:
                pass
            else:
                raise AssertionError(a)
        assert db.execute(param, (2025, None, None, -1, 0)).fetchone()[4] is None
        compare(projeter(mensuel), pd.read_csv(OUT / "Prevision_18_mois.csv"))
        print(
            n,
            "scénarios SQL et Python concordants, 4 filtres ou hypothèses invalides écartés, CA nul protégé.",
        )
        return reference


def validation_modele(net, entrainer):
    train, val, test = periodes(net)
    assert (train.sum(), val.sum(), test.sum()) == (4536, 1944, 2592)
    assert not (train & val | train & test | val & test).any()
    assert net.Mois[train].max() < net.Mois[val].min() < net.Mois[test].min()
    x = variables(net)
    assert x.shape[1] == 11
    # Modifier le réalisé et les sorties sans changer les entrées de l'algorithme.
    alt = net.copy()
    alt[["CA", "Charges", "Objectif", "Cible", "Plan", "EBITDA", "ChargesPlan"]] = 0
    compare(x, variables(alt))
    evals = pd.read_csv(OUT / "Evaluation.csv")
    meilleur = evals[evals.Jeu == "Validation"].sort_values("AP", ascending=False).iloc[0].Modele
    assert (evals.Retenu.astype(bool) == (evals.Modele == meilleur)).all()
    scores = pd.read_csv(OUT / "Scores.csv.gz")
    assert scores.ID.is_unique and set(scores.ID) == set(net.loc[test, "ID"])
    assert (scores.Score == scores[meilleur]).all()
    if entrainer:
        with threadpool_limits(limits=1):
            perf, pred = estimer(net)
        compare(perf, evals)
        compare(pred, scores)
        print(
            "Réentraînement OK. Accord des 3 modèles avec les sorties archivées à la précision du contrôle."
        )
    print("Découpage temporel, entrées, sélection sur validation et intégrité des scores OK.")


def validation_excel(reference, livre, feuille, cellule):
    f = BASE / "03_Excel" / livre
    if not f.exists():
        print(livre, "absent, lecture du résultat enregistré non exécutée.")
        return
    with ZipFile(f) as z:
        sheets = ET.fromstring(z.read("xl/workbook.xml")).find("{*}sheets")
        elem = next(s for s in sheets if s.attrib["name"] == feuille)
        rid = next(v for k, v in elem.attrib.items() if k.endswith("}id"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        ref = next(r.attrib["Target"] for r in rels if r.attrib["Id"] == rid)
        sheet = ET.fromstring(z.read(ref[1:] if ref.startswith("/") else "xl/" + ref))
        valeur = sheet.find(".//{*}c[@r='" + cellule + "']/{*}v")
        assert valeur is not None and math.isclose(
            reference, float(valeur.text), abs_tol=0.00001, rel_tol=1e-10
        )
    print(livre, feuille + "!" + cellule, "conforme au scénario SQL sur la valeur enregistrée.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Retirer l’option -O pour conserver les assertions.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--entrainer", action="store_true", help="Rejouer les trois modèles sur le jeu livré."
    )
    args = parser.parse_args()
    net = validation_nettoyage()
    reference = validation_sql(net)
    validation_excel(reference, "Pilotage.xlsx", "Simulation", "C12")
    validation_excel(reference, "Prevision_18_mois.xlsx", "Forecast", "G15")
    validation_modele(net, args.entrainer)
    print("Contrôles Python et SQLite terminés.")
