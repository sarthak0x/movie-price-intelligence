import os
from datetime import datetime
import pandas as pd
from sqlalchemy import select, func
from .db import SessionLocal, PriceSnapshot
from .data import validate_frame, frame_to_records, records_to_frame
from .model import train_time_split, forecast_curve


def ingest_csv_bytes(content: bytes):
    frame=validate_frame(pd.read_csv(pd.io.common.BytesIO(content)))
    rows=frame_to_records(frame)
    with SessionLocal() as db:
        db.add_all(rows); db.commit()
    return len(rows)

def get_history(city="Indore"):
    with SessionLocal() as db:
        records=db.scalars(select(PriceSnapshot).where(PriceSnapshot.city==city).order_by(PriceSnapshot.captured_at)).all()
        return records_to_frame(records)

def train(city="Indore"):
    data=get_history(city)
    if data.empty: raise ValueError("No observations stored yet. Import authorised CSV snapshots first.")
    model,mae,n_train,n_test,featured=train_time_split(data)
    return model,mae,n_train,n_test,featured

def get_counts():
    with SessionLocal() as db:
        return db.scalar(select(func.count()).select_from(PriceSnapshot)) or 0
