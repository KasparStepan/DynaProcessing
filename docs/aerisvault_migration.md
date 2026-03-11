# DynaProcessing Analytics Migration

This document details the migration of purely mathematical and physical tracking analyses from the `AerisVault` web application directly into the core `DynaProcessing` back-end library.

## Rationale
By extending the `dynaproc.models.Curve` object, we ensure that **any** software built on top of `DynaProcessing` (such as `AerisVault`) has immediate access to sophisticated signal processing tools without having to rewrite or manage raw Pandas/NumPy logic.

## Added Features

The following math endpoints have been natively integrated and are available on any initialized `Curve`:

### 1. `Curve.get_peaks(prominence: float = 0.1, distance: int = 10)`
Analyzes the internal time-series values to find local maximums. 
* *Returns*: A dictionary specifying the quantity of peaks, the timestamps they occurred, and their exact values.

### 2. `Curve.get_settling_time(tolerance: float = 0.05, reference_window: float = 0.1)`
Calculates the exact timestamp when a curve stabilizes within a mathematical tolerance band (e.g., when a velocity formally levels off).
* *Returns*: A dictionary detailing whether the system settled (`True/False`), the timestamp of settling, and the final steady-state value.

### 3. `Curve.get_dominant_frequencies(num_freqs: int = 5)`
Executes a Fast-Fourier Transform (FFT) on the raw signal trace to isolate vibrational noise vs primary physical oscillation paths. 
* *Returns*: A dictionary highlighting the most dominant physical frequencies `[Hz]` and their magnitude scales.

### 4. `Curve.detect_deployment(threshold_factor: float = 0.1)`
Locates the specific time signature where a force breaches a designated minimum boundary (e.g. Parachute pin-pull deployment).
* *Returns*: A dictionary establishing the detection index and explicit time stamp.

### 5. `Curve.check_oscillations(min_frequency: float = 0.1, max_frequency: float = 10.0)`
A band-passed physics sweep that uses FFT magnitudes to state whether a given object is rhythmically physically swaying/oscillating outside standard noise.

---

## Future Extensions Roadmap 🚀

Moving forward, the primary goal is ensuring `DynaProcessing` can serve as the **indisputable core** for `AerisVault`. 

### Target Additions
1. **Multi-Simulation Diffing:** Implement a `compare_curves(c1, c2)` feature that outputs exactly the RMSE and standard-deviations bounds between two distinct runs.
2. **Convergence Analysis:** A math suite establishing how closely an entire `.dat` timeline mirrors a secondary `.dat` timeline from a previous mesh size to formally prove aerodynamic convergence.
3. **Automated Event Detection Pipelines:** Expanding the `to_G=True` automatic logic to include `auto_detect_events=True`. The Job logic could automatically scan Force profiles, determine when deployment and Peak Loads occurred, and print those boundaries immediately on the Matplotlib PDF output grids without requiring user intervention.
4. **Metadata Preservation:** Making sure that when `AerisVault` calls for the `z_acceleration` of a drop test, the `Curve.metadata` explicitly holds notes regarding node definitions, physical locations, and element sizes that can be automatically populated into the Web UI.
