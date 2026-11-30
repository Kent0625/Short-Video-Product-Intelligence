"""Benchmark pre-exposure skip risk in standard candidate-pool recommendations."""
import duckdb
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, precision_score, recall_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from threadpoolctl import threadpool_limits

from src.analyze import OUT
from src.prepare import DB

FEATURES = ["tab", "hour", "log_duration"]


def run():
    with duckdb.connect(str(DB), read_only=True) as db:
        # Stable sampling uses only pre-exposure keys. Keep all test exposures.
        db.execute("""CREATE TEMP VIEW examples AS
            SELECT day, p.user_id, p.video_id, time_ms, tab, floor(hourmin/100) AS hour,
                ln(1+greatest(coalesce(video_duration, 0),0)) AS log_duration, quick_skip
            FROM playback p LEFT JOIN videos USING(video_id)
            WHERE is_rand=0 AND quick_skip IS NOT NULL""")
        train = db.sql("""SELECT * FROM examples WHERE day < DATE '2022-05-02'
            ORDER BY hash(user_id,video_id,time_ms,tab),user_id,video_id,time_ms,tab LIMIT 100000""").df()
        test = db.sql("SELECT * FROM examples WHERE day >= DATE '2022-05-02' ORDER BY time_ms,user_id,video_id,tab").df()
    X, y = test[FEATURES], test.quick_skip
    models = {
        "Logistic regression": LogisticRegression(max_iter=300),
        "Random forest": RandomForestClassifier(n_estimators=60, min_samples_leaf=80, n_jobs=2, random_state=42),
        "Gradient boosting": HistGradientBoostingClassifier(max_iter=65, max_leaf_nodes=15, random_state=42),
    }
    prior = float(train.quick_skip.mean())
    predictions = {"Training prevalence": np.full(len(test), prior)}
    importance = []
    for name, estimator in models.items():
        transform = ColumnTransformer([
            ("tab", OneHotEncoder(handle_unknown="ignore", sparse_output=False), ["tab"]),
            ("numeric", StandardScaler(), ["hour","log_duration"])])
        model = make_pipeline(transform, estimator)
        model.fit(train[FEATURES], train.quick_skip)
        predictions[name] = model.predict_proba(X)[:,1]
        if name == "Gradient boosting":
            sample = test.sample(min(10000,len(test)), random_state=42)
            imp = permutation_importance(model, sample[FEATURES], sample.quick_skip, scoring="average_precision",
                                         n_repeats=5, random_state=42)
            importance = list(zip(FEATURES, imp.importances_mean, imp.importances_std))
    scores, calibration = [], []
    for name, prob in predictions.items():
        pred = prob >= .5
        scores.append(dict(model=name, train_rows=len(train), test_rows=len(test), prevalence=y.mean(),
            roc_auc=roc_auc_score(y,prob), average_precision=average_precision_score(y,prob),
            brier=brier_score_loss(y,prob), precision=precision_score(y,pred,zero_division=0),
            recall=recall_score(y,pred,zero_division=0)))
        observed, mean = calibration_curve(y,prob,n_bins=10,strategy="uniform")
        calibration.extend(zip([name]*len(mean),mean,observed))
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(scores).to_csv(OUT/"models.csv",index=False)
    pd.DataFrame(calibration, columns=["model","predicted","observed"]).to_csv(OUT/"calibration.csv",index=False)
    pd.DataFrame(importance,columns=["feature","mean_ap_loss","sd_ap_loss"]).to_csv(OUT/"importance.csv",index=False)
    print(pd.DataFrame(scores).round(4).to_string(index=False))


if __name__ == "__main__":
    with threadpool_limits(limits=2):
        run()
