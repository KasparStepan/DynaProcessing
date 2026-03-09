import numpy as np

def get_sampling_frequency(time_array: np.ndarray) -> float:
    """
    Computes average sampling frequency from a time array.
    """
    if len(time_array) < 2:
         raise ValueError("Time array must have at least 2 points to determine sampling frequency.")
    dt_mean = np.mean(np.diff(time_array))
    if dt_mean <= 0:
         raise ValueError("Time array must be monotonically increasing.")
    return 1.0 / dt_mean

def apply_cfc_filter(time: np.ndarray, data: np.ndarray, cfc: float) -> np.ndarray:
    """
    Applies an SAE J211 CFC (Channel Frequency Class) filter.
    The CFC is related to the cut-off frequency.
    """
    fs = get_sampling_frequency(time)
    
    # SAE J211 specifies a 4-pole Butterworth low-pass filter
    # Cutoff frequency fc is 5/3 * CFC
    fc = cfc * (5.0 / 3.0)
    
    # Nyquist frequency is half the sampling frequency
    nyq = 0.5 * fs
    
    if fc >= nyq:
        # If cutoff frequency is higher than nyquist, no effective filtering can be done.
        # SAE J211 standard requires fs >= 10 * CFC frequency, so this shouldn't happen for valid data.
        return data.copy()

    # Normalize the frequency
    normal_cutoff = fc / nyq
    
    from scipy import signal
    # Get the filter coefficients (order 4 for SAE J211)
    b, a = signal.butter(4, normal_cutoff, btype='low', analog=False)
    
    # Apply filter forwards and backwards to ensure zero phase shift
    return signal.filtfilt(b, a, data)


def apply_butterworth_filter(time: np.ndarray, data: np.ndarray, cutoff_freq: float, order: int = 4) -> np.ndarray:
    """
    Applies a standard Butterworth low-pass filter.
    """
    fs = get_sampling_frequency(time)
    nyq = 0.5 * fs
    
    if cutoff_freq >= nyq:
        return data.copy()
        
    normal_cutoff = cutoff_freq / nyq
    
    from scipy import signal
    b, a = signal.butter(order, normal_cutoff, btype='low', analog=False)
    
    return signal.filtfilt(b, a, data)


def apply_moving_average_filter(data: np.ndarray, window_size: int) -> np.ndarray:
    """
    Applies a simple moving average filter.
    """
    if window_size < 1:
        raise ValueError("Window size must be at least 1")
    if window_size == 1:
        return data.copy()
        
    window = np.ones(int(window_size))/float(window_size)
    # Use 'same' mode to keep the array the same length, pad edges with edge values
    return np.convolve(data, window, 'same')
