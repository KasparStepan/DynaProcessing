import pytest
import numpy as np

from dynaproc.models.curve import Curve

def generate_test_curve(curve_type="sine", length=1000, dt=0.01):
    time = np.arange(0, length * dt, dt)
    if curve_type == "sine":
        # Pure 5Hz sine wave
        freq = 5.0 
        values = np.sin(2 * np.pi * freq * time)
    elif curve_type == "step":
        # Step function from 0 to 10 at index 500
        values = np.zeros_like(time)
        values[500:] = 10.0
        # Add some slight noise to test settling bands
        values[501:] += np.random.normal(0, 0.1, len(time)-501)
    elif curve_type == "deployment":
        values = np.zeros_like(time)
        values[100:200] = np.linspace(0, 50, 100)  # ramp up to 50N
        values[200:] = 50.0                        # steady state
    else:
        values = np.zeros_like(time)
        
    return Curve(time=time, values=values, name=f"test_{curve_type}")


def test_get_peaks():
    curve = generate_test_curve("sine")
    
    # 5Hz over 10 seconds (1000 * 0.01) = 50 full wavelengths/peaks
    result = curve.get_peaks(prominence=0.8, distance=10)
    
    assert result['num_peaks'] > 45 
    assert np.all(np.array(result['peak_values']) > 0.9) # Sine wave peaks at 1.0


def test_get_settling_time():
    curve = generate_test_curve("step")
    
    # Step moves to ~10.0 with 0.1 noise at t=5.0s (index 500)
    # Using a 5% tolerance
    result = curve.get_settling_time(tolerance=0.05, reference_window=0.1)
    
    assert result['settled'] is True
    # Settling index should be immediately after the step activates
    assert result['settling_index'] >= 500 
    assert 9.0 < result['settling_value'] < 11.0


def test_get_dominant_frequencies():
    curve = generate_test_curve("sine")
    
    result = curve.get_dominant_frequencies(num_freqs=1)
    dominant = result['dominant_frequencies'][0]
    
    # We generated a 5.0 Hz sine wave
    assert 4.8 < dominant < 5.2 


def test_detect_deployment():
    curve = generate_test_curve("deployment")
    
    result = curve.detect_deployment(threshold_factor=0.5)
    
    assert result['detected'] is True
    # Max force is 50. 0.5 threshold = 25. 
    # Ramp up is from idx 100 to 200, so 25 should hit exactly at idx 150
    assert 145 < result['deployment_index'] < 155
    assert 24.0 < result['deployment_force'] < 26.0

def test_compare_rmse():
    # Make a 10Hz high-res simulation
    curve_1 = generate_test_curve("sine", length=500, dt=0.01)
    
    # Make a divergent, coarse, time-shifted 2Hz "simulation"
    time_2 = np.arange(0.005, 500 * 0.05, 0.05)
    vals_2 = np.sin(2 * np.pi * 5.0 * time_2) + 0.1 # Same freq, but +0.1 amplitude offset everywhere
    curve_2 = Curve(time=time_2, values=vals_2, name="coarse_sine")
    
    # Math evaluates the RMSE difference after temporally syncing their X-axes
    rmse_diff = curve_1.compare_rmse(curve_2)
    
    # Since we added a pure 0.1 upward DC shift and interpolated, RMSE should equal roughly 0.1
    assert 0.09 < rmse_diff < 0.11

def test_get_difference():
    # Make a 10Hz high-res simulation
    curve_1 = generate_test_curve("sine", length=500, dt=0.01)
    
    # Second curve exactly matches except scaled by 2
    curve_2 = Curve(time=curve_1.time, values=(curve_1.values * 2.0), name="double_sine")
    
    diff_curve = curve_1.get_difference(curve_2)
    
    # (2*value) - (1*value) = 1*value (which is just the first curve)
    assert np.allclose(diff_curve.values, curve_1.values)
    assert "Interp_Alignment" in diff_curve.filter_history
    assert "Difference_Synthesis" in diff_curve.filter_history

