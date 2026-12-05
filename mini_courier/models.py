"""Data model for the Mini-Courier Planner."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Parcel:
    parcel_id: str      # e.g. "P01"
    destination: int    # graph node id (0 is the depot, so destinations are >= 1)
    weight: int         # kg (integer, needed for the knapsack DP table)
    priority: int       # 1 (low) .. 5 (urgent)
    deadline_hr: int    # hours from now by which it must be delivered
    revenue: int        # money earned for delivering this parcel

    @property
    def value(self) -> int:
        """Knapsack value: revenue plus a bonus for high-priority parcels."""
        return self.revenue + 10 * self.priority
