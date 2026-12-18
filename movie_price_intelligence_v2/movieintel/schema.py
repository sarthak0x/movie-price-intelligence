from datetime import datetime
from pydantic import BaseModel, Field

class SnapshotIn(BaseModel):
    captured_at: datetime
    show_date: datetime
    city: str = "Indore"
    theatre: str
    movie: str
    showtime: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    ticket_price_inr: float = Field(gt=0)
    occupancy_pct: float | None = Field(default=None, ge=0, le=100)
    format: str = "2D"
    seat_class: str = "Regular"
    platform: str = "manual"
    fees_included: bool = False

class PredictionIn(BaseModel):
    city: str = "Indore"
    theatre: str
    movie: str
    show_date: datetime
    showtime: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    occupancy_pct: float = Field(default=50, ge=0, le=100)
    format: str = "2D"
    seat_class: str = "Regular"
