"""Phase 5: train a linear baseline and gradient boosting, compare MAE on a time-based split."""
import os
import joblib, pandas as pd, psycopg
from dotenv import load_dotenv
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from features import build_features

load_dotenv()
CAT = ["town", "flat_type"]


def load() -> pd.DataFrame:
    # TODO: SELECT month, town, flat_type, storey_range, floor_area_sqm, remaining_lease, resale_price FROM resale
    raise NotImplementedError


def split_by_time(df: pd.DataFrame, test_months: int = 6):
    # TODO: test = the last `test_months` months, train = everything before. NOT a random split. Why?
    raise NotImplementedError


def make(model) -> Pipeline:
    pre = ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), CAT)], remainder="passthrough")
    return Pipeline([("pre", pre), ("model", model)])


if __name__ == "__main__":
    train, test = split_by_time(load())
    X_train, y_train = build_features(train), train["resale_price"].astype(float)
    X_test, y_test = build_features(test), test["resale_price"].astype(float)

    for name, m in [("linear", LinearRegression()),
                    ("gboost", HistGradientBoostingRegressor(max_iter=300))]:
        pipe = make(m).fit(X_train, y_train)
        print(f"{name}: MAE = {mean_absolute_error(y_test, pipe.predict(X_test)):,.0f} SGD")

    # TODO: refit the best one and joblib.dump it to model.joblib
    # TODO (price range): quantile models with loss="quantile", quantile=0.1 and 0.9 -> model_low/high.joblib;
    #                     check what share of test prices falls inside [low, high]
