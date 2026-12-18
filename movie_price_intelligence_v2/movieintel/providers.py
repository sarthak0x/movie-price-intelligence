"""Provider integration contracts. No unofficial scraping is implemented.

Implement a provider only after receiving documented API access and permission.
"""
from abc import ABC, abstractmethod
from typing import Iterable
from .schema import SnapshotIn

class CinemaDataProvider(ABC):
    name: str
    @abstractmethod
    def fetch_price_snapshots(self, city: str) -> Iterable[SnapshotIn]:
        """Return authorised, timestamped ticket quotes for the requested city."""
        raise NotImplementedError

class ManualCSVProvider(CinemaDataProvider):
    name = "manual_csv"
    def fetch_price_snapshots(self, city: str):
        # CSV uploads are handled by the ingestion endpoint; this is a named adapter contract.
        return []

# Future adapters: BookMyShowPartnerProvider, PVRINOXPartnerProvider, DistrictPartnerProvider.
# Do not implement these by reverse-engineering private endpoints or bypassing access controls.
