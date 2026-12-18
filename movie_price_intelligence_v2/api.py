import os, secrets
from datetime import datetime
from fastapi import FastAPI, UploadFile, File, Header, HTTPException
from .db import init_db
from .schema import PredictionIn
from .service import ingest_csv_bytes, get_history, train
from .model import forecast_curve

app=FastAPI(title="Movie Price Intelligence API", version="2.0.0", description="Historical cinema ticket-price intelligence for Indore. Live provider feeds require authorised credentials.")
@app.on_event("startup")
def startup(): init_db()

@app.get("/health")
def health(): return {"status":"ok","market":"Indore","live_provider_feeds":False}

@app.post("/ingest/csv")
async def ingest_csv(file: UploadFile=File(...), x_ingest_token: str|None=Header(default=None)):
    expected=os.getenv("INGEST_API_TOKEN", "")
    if not expected or not x_ingest_token or not secrets.compare_digest(expected,x_ingest_token):
        raise HTTPException(status_code=401,detail="Valid ingestion token required.")
    if not file.filename.lower().endswith(".csv"): raise HTTPException(status_code=400,detail="Upload a CSV file.")
    try: count=ingest_csv_bytes(await file.read())
    except Exception as e: raise HTTPException(status_code=400,detail=str(e))
    return {"inserted_snapshots":count,"source":"CSV upload","live_data":False}

@app.get("/history")
def history(city: str="Indore"):
    df=get_history(city)
    if df.empty: return {"count":0,"rows":[]}
    return {"count":len(df),"rows":df.tail(500).astype(str).to_dict(orient="records")}

@app.post("/train")
def train_endpoint(city: str="Indore"):
    try: _,mae,n_train,n_test,_=train(city)
    except ValueError as e: raise HTTPException(status_code=400,detail=str(e))
    return {"city":city,"validation":"chronological holdout","mae_inr":round(mae,2),"train_rows":n_train,"test_rows":n_test,"note":"Out-of-time validation; not a guarantee of future price."}

@app.post("/predict")
def predict(req: PredictionIn):
    try:
        model,mae,n_train,n_test,_=train(req.city)
        curve=forecast_curve(model,req.model_dump())
    except ValueError as e: raise HTTPException(status_code=400,detail=str(e))
    best=curve.iloc[0].to_dict()
    return {"best_booking_date":best["buy_date"],"predicted_low_inr":float(best["predicted_price_inr"]),"validation_mae_inr":round(mae,2),"train_rows":n_train,"test_rows":n_test,"forecast":curve.to_dict(orient="records"),"is_live_quote":False}
