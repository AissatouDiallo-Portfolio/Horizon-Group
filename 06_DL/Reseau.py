# Aissatou Diallo / Horizon Group
"""Réseau tabulaire de comparaison. Les étiquettes futures restent exclues de l'ajustement."""

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier


def construire_reseau(graine):
    """Perceptron multicouche à 3 couches cachées, 32 puis 16 puis 8 neurones."""
    return make_pipeline(
        StandardScaler(),
        MLPClassifier(
            hidden_layer_sizes=(32, 16, 8),
            activation="relu",
            solver="adam",
            alpha=0.1,
            early_stopping=True,
            validation_fraction=0.16,
            learning_rate_init=0.003,
            max_iter=140,
            random_state=graine,
        ),
    )


if __name__ == "__main__":
    # Une graine identique et des lignes ordonnées sont nécessaires au contrôle de reproductibilité.
    import sys
    from pathlib import Path
    import numpy as np
    import pandas as pd
    from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
    from threadpoolctl import threadpool_limits

    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / "05_Python"))
    from Analyse import OUT, SEED, variables, periodes

    net = pd.read_parquet(OUT / "Observations.parquet").sort_values("ID").reset_index(drop=True)
    x = variables(net)
    train, val, test = periodes(net)
    y = net.Cible
    mlp = construire_reseau(SEED)
    with threadpool_limits(limits=1):
        mlp.fit(x.loc[train], y.loc[train])
        reseau = mlp.steps[-1][1]
        print("Époques réalisées", reseau.n_iter_)
        print(
            "Paramètres du réseau, biais compris",
            sum(t.size for t in reseau.coefs_ + reseau.intercepts_),
        )
        for jeu, mask in [("Validation", val), ("Test", test)]:
            proba = mlp.predict_proba(x.loc[mask])[:, 1]
            obs = y.loc[mask]
            print(
                jeu,
                "AP",
                round(average_precision_score(obs, proba), 5),
                "AUC",
                round(roc_auc_score(obs, proba), 5),
                "Brier",
                round(brier_score_loss(obs, proba), 5),
            )
        ref = (
            pd.read_csv(OUT / "Scores.csv.gz").set_index("ID").loc[net.loc[test, "ID"], "Neurones"]
        )
        print(
            "Écart absolu maximal avec les scores archivés", np.max(np.abs(ref.to_numpy() - proba))
        )
        np.testing.assert_allclose(ref.to_numpy(), proba, rtol=0, atol=1e-6)
