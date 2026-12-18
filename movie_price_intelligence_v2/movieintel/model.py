from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

CAT = ["city", "theatre", "movie", "showtime", "format", "seat_class"]
NUM = ["lead_days", "show_hour", "show_weekday", "is_weekend", "occupancy_pct"]
FEATURES = CAT + NUM

def make_features(df: pd.DataFrame) -> pd.DataFrame:
    d=df.copy()
    d["captured_at"] = pd.to_datetime(d["captured_at"])
    d["show_date"] = pd.to_datetime(d["show_date"])
    d["lead_days"]=(d.show_date-d.captured_at).dt.total_seconds()/86400
    d["show_hour"]=pd.to_datetime(d.showtime, format="%H:%M", errors="coerce").dt.hour
    d["show_weekday"]=d.show_date.dt.dayofweek
    d["is_weekend"]=(d.show_weekday>=5).astype(int)
    return d

def train_time_split(raw: pd.DataFrame):
    d=make_features(raw).dropna(subset=FEATURES+["ticket_price_inr"])
    if len(d)<50:
        raise ValueError(f"Need at least 50 valid real snapshots to train; found {len(d)}. Demo data must not be used to claim real accuracy.")
    d=d.sort_values("captured_at")
    cut=max(1, int(len(d)*0.8))
    train,test=d.iloc[:cut],d.iloc[cut:]
    if test.empty: raise ValueError("Not enough later observations for time-based validation.")
    prep=ColumnTransformer([
        ("cat",Pipeline([("impute",SimpleImputer(strategy="most_frequent")),("onehot",OneHotEncoder(handle_unknown="ignore"))]),CAT),
        ("num",SimpleImputer(strategy="median"),NUM)])
    model=Pipeline([("prep",prep),("rf",RandomForestRegressor(n_estimators=300,min_samples_leaf=3,max_features=0.9,random_state=42,n_jobs=-1))])
    model.fit(train[FEATURES],train.ticket_price_inr)
    pred=model.predict(test[FEATURES])
    mae=float(mean_absolute_error(test.ticket_price_inr,pred))
    # Refit on all available observations after reporting out-of-time error.
    model.fit(d[FEATURES],d.ticket_price_inr)
    return model,mae,len(train),len(test),d

def forecast_curve(model, request: dict, today=None):
    today=today or datetime.now().date()
    show_date=pd.Timestamp(request["show_date"]).date()
    lead=(show_date-today).days
    if lead<0: raise ValueError("Show date must be today or in the future.")
    leads=sorted(set([lead]+[x for x in [30,21,14,10,7,5,3,1,0] if x<=lead]), reverse=True)
    rows=[]
    for n in leads:
        buy=today+timedelta(days=0) # overwritten below
        buy=show_date-timedelta(days=n)
        rows.append({"city":request.get("city","Indore"),"theatre":request["theatre"],"movie":request["movie"],
          "showtime":request["showtime"],"format":request.get("format","2D"),"seat_class":request.get("seat_class","Regular"),
          "lead_days":float(n),"show_hour":float(int(request["showtime"][:2])),"show_weekday":float(show_date.weekday()),
          "is_weekend":float(show_date.weekday()>=5),"occupancy_pct":float(request.get("occupancy_pct",50)),
          "buy_date":buy.isoformat(),"days_before_show":n})
    curve=pd.DataFrame(rows)
    curve["predicted_price_inr"]=np.maximum(1,model.predict(curve[FEATURES])).round(0)
    return curve.sort_values(["predicted_price_inr","buy_date"]).reset_index(drop=True)
