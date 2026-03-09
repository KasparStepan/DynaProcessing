import pytest
import numpy as np
from pathlib import Path
import tempfile
import pandas as pd

from dynaproc.models.curve import Curve
from dynaproc.io.metadata import parse_finite_mass_directory, parse_infinite_mass_directory
from dynaproc.analysis.filters import get_sampling_frequency

def test_sampling_frequency():
    t = np.array([0, 0.1, 0.2, 0.3, 0.4])
    fs = get_sampling_frequency(t)
    assert np.isclose(fs, 10.0)

def test_curve_creation_and_filtering():
    t = np.linspace(0, 1, 1000) # 1000 Hz
    # Make a clean signal (5 Hz) + high frequency noise (100 Hz)
    clean = np.sin(2 * np.pi * 5 * t)
    noise = 0.5 * np.sin(2 * np.pi * 100 * t)
    val = clean + noise
    
    curve = Curve(time=t, values=val, name="test_force")
    assert len(curve) == 1000
    
    # Butter filter
    curve.apply_butterworth_filter(cutoff_freq=20)
    assert "Butterworth(fc=20, order=4)" in curve.filter_history[0]
    
    # Noise should be attenuated, so max amplitude should be closer to 1 than 1.5
    assert np.max(curve.values) < 1.1

    # Reset
    curve.reset_filter()
    assert len(curve.filter_history) == 0
    assert np.max(curve.values) > 1.4  # the raw signal has the noise


def test_metadata_extraction():
    fm_dir = "cross_2m_6kg_6ms"
    fm_meta = parse_finite_mass_directory(fm_dir)
    assert fm_meta["parachute_type"] == "cross"
    assert fm_meta["size"] == "2m"
    assert fm_meta["mass"] == "6kg"
    assert fm_meta["initial_velocity"] == "6ms"
    
    im_dir = "scrab_1.5m_40ms_folded_test2"
    im_meta = parse_infinite_mass_directory(im_dir)
    assert im_meta["parachute_type"] == "scrab"
    assert im_meta["size"] == "1.5m"
    assert im_meta["flow_velocity"] == "40ms"
    assert im_meta["simulation_type"] == "folded"
    assert im_meta["additional_info"] == "test2"
