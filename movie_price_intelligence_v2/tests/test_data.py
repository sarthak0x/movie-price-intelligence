import pandas as pd
from movieintel.data import validate_frame

def test_validate_frame_keeps_valid_snapshot():
    frame=pd.DataFrame([{"captured_at":"2026-11-01T10:00:00Z","show_date":"2026-11-08","city":"Indore","theatre":"T","movie":"M","showtime":"19:00","ticket_price_inr":220,"occupancy_pct":60,"format":"2D","seat_class":"Regular"}])
    out=validate_frame(frame)
    assert len(out)==1
    assert out.iloc[0].ticket_price_inr==220
