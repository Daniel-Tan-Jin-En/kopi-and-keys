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
    cols = ["town", "resale_price", "month", "flat_type",
            "storey_range", "floor_area_sqm", "remaining_lease"]
    query = "SELECT town, resale_price, month, flat_type, storey_range, floor_area_sqm, remaining_lease FROM resale"
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        rows = conn.execute(query).fetchall()
    return pd.DataFrame(rows, columns=cols)
    


def split_by_time(df: pd.DataFrame, test_months: int = 6):
    months = sorted(df["month"].unique())    # every month, oldest first
    cutoff = months[-test_months]            # 6th from the end: July 2026
    train = df[df["month"] < cutoff]         # pandas: before the cutoff
    test = df[df["month"] >= cutoff]         # pandas: the cutoff and later
    return train, test


def make(model):
    # turns words like "BEDOK" into columns of 0s and 1s
    encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    # use it on town and flat_type, leave the other columns alone
    words_to_numbers = ColumnTransformer([("cat", encoder, CAT)], remainder="passthrough")
    # join the two: first words to numbers, then the model
    return Pipeline([("pre", words_to_numbers), ("model", model)])


if __name__ == "__main__":
    # get all the sales from Neon
    df = load()

    #hide the last 6 months for the exam
    train, test = split_by_time(df)

    #the questions (X) = facts about each flat
    X_train = build_features(train)
    X_test = build_features(test)

    #the answers (y) = the real prices
    y_train = train["resale_price"].astype(float)
    y_test = test["resale_price"].astype(float)

    #the simple model
    linear = make(LinearRegression())
    linear.fit(X_train, y_train)                                  # study
    linear_guesses = linear.predict(X_test)                       # take the exam
    linear_error = mean_absolute_error(y_test, linear_guesses)    # mark it
    print(f"linear: MAE = {linear_error:,.0f} SGD")

    #the smarter model, same 3 moves
    gboost = make(HistGradientBoostingRegressor(max_iter=300,random_state=42))
    gboost.fit(X_train, y_train)
    gboost_guesses = gboost.predict(X_test)
    gboost_error = mean_absolute_error(y_test, gboost_guesses)
    print(f"gboost: MAE = {gboost_error:,.0f} SGD")

    X_all = build_features(df)
    y_all = df["resale_price"].astype(float)
    final_model = make(HistGradientBoostingRegressor(max_iter=300,random_state=42))
    final_model.fit(X_all, y_all)
    joblib.dump(final_model, "model.joblib")
    print("saved model.joblib")
    # TODO: price range (low and high)