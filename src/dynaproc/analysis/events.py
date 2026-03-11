import numpy as np
from scipy import signal
from typing import Dict, List, Optional

class EventDetector:
    """
    Physics-based event recognition migrated from AerisVault.
    Works directly with NumPy arrays to locate physical events like deployment peaks and steady state entries.
    """
    
    @staticmethod
    def detect_deployment(
        data: np.ndarray,
        time: np.ndarray,
        threshold_factor: float = 0.1
    ) -> Dict:
        """
        Detects deployment initiation by tracking when a force breaches a specific threshold constraint.
        """
        force = np.abs(data)
        
        # Find threshold crossing based on the absolute maximum load peak
        threshold = threshold_factor * force.max()
        deployment_idx = np.where(force > threshold)[0]
        
        if len(deployment_idx) > 0:
            deployment_time = time[deployment_idx[0]]
            deployment_force = force[deployment_idx[0]]
            
            return {
                'detected': True,
                'deployment_time': float(deployment_time),
                'deployment_force': float(deployment_force),
                'deployment_index': int(deployment_idx[0])
            }
        else:
            return {'detected': False}

    @staticmethod
    def detect_oscillations(
        data: np.ndarray,
        time: np.ndarray,
        min_frequency: float = 0.1,
        max_frequency: float = 10.0
    ) -> Dict:
        """
        Analyzes the data trace using FFT components to determine if there is an active oscillation
        occurring within the specified physical bandwidth.
        """
        dt = np.mean(np.diff(time))
        fs = 1.0 / dt
        
        n = len(data)
        fft_values = np.fft.fft(data)
        fft_freq = np.fft.fftfreq(n, dt)
        
        # Apply a bandpass isolation mask
        freq_mask = (fft_freq >= min_frequency) & (fft_freq <= max_frequency)
        fft_freq_filtered = fft_freq[freq_mask]
        fft_magnitude_filtered = np.abs(fft_values[freq_mask])
        
        if len(fft_magnitude_filtered) > 0:
            dominant_idx = np.argmax(fft_magnitude_filtered)
            dominant_freq = fft_freq_filtered[dominant_idx]
            dominant_magnitude = fft_magnitude_filtered[dominant_idx]
            
            # Simple amplitude approximation based on min/max span
            amplitude = (data.max() - data.min()) / 2.0
            
            return {
                'oscillating': True,
                'dominant_frequency': float(abs(dominant_freq)),
                'period': float(1.0 / abs(dominant_freq)),
                'amplitude': float(amplitude),
                'fft_magnitude': float(dominant_magnitude)
            }
        else:
            return {'oscillating': False}
