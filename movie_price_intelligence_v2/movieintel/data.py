from datetime import datetime
import pandas as pd
from .db import PriceSnapshot

REQUIRED = ["captured_at", "show_date", "city", "theatre", "movie", "showtime", "ticket_price_inr", "occupancy_pct", "format", "seat_class"]

def validate_frame(frame: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED if c not in frame.columns]
    if missing:
        raise ValueError("Missing required CSV columns: " + ", ".join(missing))
    d = frame.copy()
    d["captured_at"] = pd.to_datetime(d["captured_at"], errors="coerce", utc=True).dt.tz_convert(None)
    d["show_date"] = pd.to_datetime(d["show_date"], errors="coerce", utc=True).dt.tz_convert(None)
    d["ticket_price_inr"] = pd.to_numeric(d["ticket_price_inr"], errors="coerce")
    d["occupancy_pct"] = pd.to_numeric(d["occupancy_pct"], errors="coerce")
    d["showtime"] = d["showtime"].astype(str).str.slice(0, 5)
    for c in ["city", "theatre", "movie", "format", "seat_class"]:
        d[c] = d[c].astype(str).str.strip()
    d = d.dropna(subset=["captured_at", "show_date", "ticket_price_inr"])
    d = d[(d.ticket_price_inr > 0) & d.occupancy_pct.between(0, 100) & (d.show_date >= d.captured_at)]
    d = d.drop_duplicates(subset=["captured_at", "show_date", "city", "theatre", "movie", "showtime", "format", "seat_class", "ticket_price_inr"])
    return d

def frame_to_records(d: pd.DataFrame):
    rows=[]
    for r in d.to_dict(orient="records"):
        rows.append(PriceSnapshot(
            captured_at=pd.Timestamp(r["captured_at"]).to_pydatetime(),
            show_date=pd.Timestamp(r["show_date"]).to_pydatetime(),
            city=str(r["city"]), theatre=str(r["theatre"]), movie=str(r["movie"]),
            showtime=str(r["showtime"]), ticket_price_inr=float(r["ticket_price_inr"]),
            occupancy_pct=float(r["occupancy_pct"]), format=str(r["format"]), seat_class=str(r["seat_class"]),
            platform=str(r.get("platform", "manual")), fees_included=bool(r.get("fees_included", False))))
    return rows

def records_to_frame(records):
    return pd.DataFrame([{
        "captured_at":r.captured_at,"show_date":r.show_date,"city":r.city,"theatre":r.theatre,
        "movie":r.movie,"showtime":r.showtime,"ticket_price_inr":r.ticket_price_inr,
        "occupancy_pct":r.occupancy_pct if r.occupancy_pct is not None else 50,
        "format":r.format,"seat_class":r.seat_class,"platform":r.platform,"fees_included":r.fees_included
    } for r in records])
