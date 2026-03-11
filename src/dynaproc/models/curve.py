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

    def to_g(self):
        """
        Converts the current values from m/s^2 to Gs.
        G = 9.80665 m/s^2.
        """
        new_values = self.values / 9.80665
        self.units = "G"
        return self._update_state(new_values, "to_G")

    def calculate_drag_coefficient(self, v: float, A: float, rho: float = 1.225):
        """
        Calculates the drag coefficient Cd = 2 * F / (rho * v^2 * A).
        Returns a new Curve object representing the dimensionless Drag Coefficient.
        """
        if v == 0 or A == 0:
             raise ValueError("Velocity (v) and Area (A) must be > 0 to calculate drag coefficient.")
             
        cd_values = (2.0 * self.values) / (rho * (v**2) * A)
        
        # Create a new curve to hold the coefficient
        new_curve = Curve(
            time=self.time.copy(),
            values=cd_values,
            name=f"{self.name}_Cd",
            node_id=self.node_id,
            units="dimensionless",
            metadata=self.metadata.copy()
        )
        new_curve.filter_history = self.filter_history.copy()
        new_curve.filter_history.append(f"Cd(v={v}, A={A}, rho={rho})")
        return new_curve
        
    def get_peaks(self, prominence: float = 0.1, distance: int = 10) -> Dict:
        """
        Detects local maximums across the time-series array.
        Returns a dictionary containing peak indices, times, and values.
        """
        from dynaproc.analysis.statistics import StatisticalAnalyzer
        return StatisticalAnalyzer.peak_detection(self.values, self.time, prominence, distance)
        
    def get_settling_time(self, tolerance: float = 0.05, reference_window: float = 0.1) -> Dict:
        """
        Calculates the exact timestamp when the curve value stabilizes within a tolerance band.
        """
        from dynaproc.analysis.statistics import StatisticalAnalyzer
        return StatisticalAnalyzer.settling_time(self.values, self.time, tolerance, reference_window)
        
    def get_dominant_frequencies(self, num_freqs: int = 5) -> Dict:
        """
        Performs Fast-Fourier Transform (FFT) frequency spectrum analysis to find primary oscillations.
        """
        from dynaproc.analysis.statistics import StatisticalAnalyzer
        return StatisticalAnalyzer.frequency_analysis(self.values, self.time, num_frequencies)
        
    def detect_deployment(self, threshold_factor: float = 0.1) -> Dict:
        """
        Detects deployment initiation by tracking when the curve breaches a threshold.
        """
        from dynaproc.analysis.events import EventDetector
        return EventDetector.detect_deployment(self.values, self.time, threshold_factor)
        
    def check_oscillations(self, min_frequency: float = 0.1, max_frequency: float = 10.0) -> Dict:
        """
        Analyzes the trace using FFT to determine if there is an active physical oscillation.
        """
        from dynaproc.analysis.events import EventDetector
        return EventDetector.detect_oscillations(self.values, self.time, min_frequency, max_frequency)
        
    def compare_rmse(self, other_curve: 'Curve') -> float:
        """
        Interpolates this curve and another disjoint curve to a single temporal baseline, 
        then evaluates and returns the explicit Root Mean Square Error (RMSE) difference bounded between them.
        """
        from dynaproc.analysis.comparison import SimulationComparator
        return SimulationComparator.calculate_rmse(self, other_curve)
        
    def get_difference(self, other_curve: 'Curve') -> 'Curve':
        """
        Takes another curve, aligns them temporally, and returns a newly synthesized Curve
        mapping the explicit vector math of (other_curve - this).
        """
        from dynaproc.analysis.comparison import SimulationComparator
        return SimulationComparator.calculate_differences(self, other_curve)
        
    def __len__(self):
        return len(self.time)
        
    def __repr__(self):
        filter_str = f", Filters: {self.filter_history}" if self.filter_history else ""
        return f"<Curve(name='{self.name}', node='{self.node_id}', points={len(self)}{filter_str})>"
