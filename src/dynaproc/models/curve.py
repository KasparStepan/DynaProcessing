import numpy as np
from typing import Optional, Dict, Any, List

from dynaproc.analysis.filters import (
    apply_cfc_filter, 
    apply_butterworth_filter,
    apply_moving_average_filter
)

class Curve:
    """
    Represents a single time-series data curve extracted from LS-DYNA results.
    Handles basic operations, filtering, and metadata.
    """
    def __init__(
        self, 
        time: np.ndarray, 
        values: np.ndarray, 
        name: str = "Unknown",
        node_id: Optional[str] = None,
        units: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.raw_time = np.array(time)
        self.raw_values = np.array(values)
        
        # Current active state (could be filtered)
        self.time = self.raw_time.copy()
        self.values = self.raw_values.copy()
        
        # Meta info
        self.name = name
        self.node_id = node_id
        self.units = units
        self.metadata = metadata or {}
        
        self.filter_history: List[str] = []

    def reset_filter(self):
        """Restores the values to raw, unfiltered data."""
        self.time = self.raw_time.copy()
        self.values = self.raw_values.copy()
        self.filter_history = []
        return self

    def _update_state(self, new_values: np.ndarray, filter_desc: str):
        """Internal helper to update the current filtered state."""
        self.values = new_values
        self.filter_history.append(filter_desc)
        return self

    def apply_cfc_filter(self, cfc: float = 60):
        """
        Applies SAE J211 CFC Filter.
        Default CFC=60 is common for impact/crash simulations.
        """
        filtered_vals = apply_cfc_filter(self.time, self.values, cfc=cfc)
        return self._update_state(filtered_vals, f"CFC-{cfc}")

    def apply_butterworth_filter(self, cutoff_freq: float, order: int = 4):
        """
        Applies a Butterworth low-pass filter.
        """
        filtered_vals = apply_butterworth_filter(self.time, self.values, cutoff_freq, order)
        return self._update_state(filtered_vals, f"Butterworth(fc={cutoff_freq}, order={order})")

    def apply_moving_average_filter(self, window_size: int = 5):
        """
        Applies a moving average filter.
        """
        filtered_vals = apply_moving_average_filter(self.values, window_size)
        return self._update_state(filtered_vals, f"MovingAvg(w={window_size})")

    def get_max(self):
        """Returns maximum value and the time it occurred."""
        idx = np.argmax(self.values)
        return self.values[idx], self.time[idx]

    def get_min(self):
        """Returns minimum value and the time it occurred."""
        idx = np.argmin(self.values)
        return self.values[idx], self.time[idx]
        
    def __len__(self):
        return len(self.time)
        
    def __repr__(self):
        filter_str = f", Filters: {self.filter_history}" if self.filter_history else ""
        return f"<Curve(name='{self.name}', node='{self.node_id}', points={len(self)}{filter_str})>"
