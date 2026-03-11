import numpy as np
from scipy import signal
from typing import Dict, List, Optional, Tuple

class StatisticalAnalyzer:
    """
    Advanced mathematical analyses extracted and adapted from AerisVault.
    Operates on standard NumPy arrays extracted from dynaproc Curves.
    """
    
    @staticmethod
    def peak_detection(
        data: np.ndarray,
        time: np.ndarray,
        prominence: float = 0.1,
        distance: int = 10
    ) -> Dict:
        """
        Detects local maximums across the time-series array.
        """
        # Calculate prominence threshold based on the total signal range
        data_range = data.max() - data.min()
        prom_val = prominence * data_range if data_range > 0 else 0.1
        
        # Find peaks
        peaks, properties = signal.find_peaks(
            data,
            prominence=prom_val,
            distance=distance
        )
        
        return {
            'peak_indices': peaks.tolist(),
            'peak_times': time[peaks].tolist() if len(peaks) > 0 else [],
            'peak_values': data[peaks].tolist() if len(peaks) > 0 else [],
            'num_peaks': len(peaks),
            'prominences': properties.get('prominences', []).tolist() if 'prominences' in properties else []
        }

    @staticmethod
    def settling_time(
        data: np.ndarray,
        time: np.ndarray,
        tolerance: float = 0.05,
        reference_window: float = 0.1
    ) -> Dict:
        """
        Calculates the exact timestamp when a signal settles inside a specific tolerance band.
        Uses the trailing edge of the data to calculate the steady-state mean.
        """
        # Use last portion of data as the expected steady-state theoretical value
        ref_start_idx = int((1.0 - reference_window) * len(data))
        steady_value = np.mean(data[ref_start_idx:])
        
        # Calculate tolerance bounds based on a percentage of the steady state
        tol_band = abs(steady_value * tolerance) if steady_value != 0 else tolerance
        
        # Boolean mask tracking if the signal is inside the mathematical band
        within_tolerance = np.abs(data - steady_value) <= tol_band
        
        # Look for sustained settling (must stay completely settled until the end of the simulation)
        settling_idx = None
        for i in range(len(within_tolerance)):
            if np.all(within_tolerance[i:]):
                settling_idx = i
                break
        
        if settling_idx is not None:
            return {
                'settling_time': time[settling_idx],
                'settling_value': steady_value,
                'settled': True,
                'settling_index': settling_idx
            }
        else:
            return {
                'settling_time': None,
                'settling_value': steady_value,
                'settled': False,
                'settling_index': None
            }
            
    @staticmethod
    def frequency_analysis(
        data: np.ndarray,
        time: np.ndarray,
        num_frequencies: int = 5
    ) -> Dict:
        """
        Performs Fast-Fourier Transform (FFT) frequency spectrum analysis to find primary oscillations.
        """
        # Calculate average sampling frequency from the timestamp array
        dt = np.mean(np.diff(time))
        fs = 1.0 / dt if dt > 0 else 1.0
        
        # Remove DC component (baseline scalar shift) by centering around zero
        data_centered = data - np.mean(data)
        
        # Perform 1D Discrete Fourier Transform for real input
        n = len(data_centered)
        fft_values = np.fft.rfft(data_centered)
        fft_freqs = np.fft.rfftfreq(n, dt)
        fft_magnitude = np.abs(fft_values)
        
        # Grab dominant frequencies (skipping DC offset at [0])
        if len(fft_magnitude) > 1:
            sorted_indices = np.argsort(fft_magnitude[1:])[::-1] + 1 
            top_indices = sorted_indices[:num_frequencies]
            
            dominant_freqs = fft_freqs[top_indices].tolist()
            dominant_mags = fft_magnitude[top_indices].tolist()
        else:
            dominant_freqs = []
            dominant_mags = []
            
        return {
            'sampling_frequency': fs,
            'nyquist_frequency': fs / 2.0,
            'dominant_frequencies': dominant_freqs,
            'dominant_magnitudes': dominant_mags,
            'all_frequencies': fft_freqs.tolist(),
            'all_magnitudes': fft_magnitude.tolist()
        }
