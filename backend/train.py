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

    # the low and high models
    low = make(HistGradientBoostingRegressor(loss="quantile", quantile=0.1, max_iter=300, random_state=42))
    high = make(HistGradientBoostingRegressor(loss="quantile", quantile=0.9, max_iter=300, random_state=42))

    # training
    low.fit(X_train, y_train)
    high.fit(X_train, y_train)

    # model predictions
    low_guesses = low.predict(X_test)
    high_guesses = high.predict(X_test)

    # find the deviation
    inside = (y_test >= low_guesses) & (y_test <= high_guesses)
    print(f"inside the range: {inside.mean():.0%}")
    print(f"average width: {(high_guesses - low_guesses).mean():,.0f} SGD")
    
    middle = gboost.predict(X_test)
    too_high = middle > high_guesses
    too_low = middle < low_guesses
    print(f"price above high: {too_high.mean():.1%}")
    print(f"price below low: {too_low.mean():.1%}")

    #final model
    X_all = build_features(df)
    y_all = df["resale_price"].astype(float)
    final_model = make(HistGradientBoostingRegressor(max_iter=300,random_state=42))
    final_model.fit(X_all, y_all)
    joblib.dump(final_model, "model.joblib")
    print("saved model.joblib")


    # retrain low and high on ALL the sales, then save them
    low.fit(X_all, y_all)
    joblib.dump(low, "model_low.joblib")
    high.fit(X_all, y_all)
    joblib.dump(high, "model_high.joblib")
    print("saved low and high models")