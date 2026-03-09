import sys
from pathlib import Path

# Provide access to the src directory
current_dir = Path(__file__).resolve().parent
src_dir = current_dir.parent / "src"
sys.path.insert(0, str(src_dir))

from dynaproc import FiniteMassSimulation, plot_curves

def main():
    # 1. Provide the path to the simulation directory
    # Note: Using the provided path structure from the project
    sim_dir = current_dir.parent / "results" / "finite-mass" / "6kg-6ms"
    
    print(f"Loading simulation from: {sim_dir}")
    
    # 2. Instantiate the FiniteMassSimulation object
    # This automatically finds All_data.csv or Accel.csv, reads it, parsing node metadata.
    # It also attempts to parse folder parameters based on naming conventions.
    sim = FiniteMassSimulation(sim_dir)
    print(f"Loaded successfully! Details: {sim}")
    
    # 3. Select Data (Curves) to visualize!
    # Because of the OOP design, we can easily select exact curves we want.
    # Let's say we want to plot the Z-Acceleration
    
    z_accel_curve = sim.get_curve("z_acceleration", node_id="13513")
    if not z_accel_curve:
         print(f"Could not find Z acceleration data! Available: {sim.curves.keys()}")
         return
         
    print(f"Retrieved curve: {z_accel_curve}")
    print(f"Max value: {z_accel_curve.get_max()}")
    
    print("Applying filters...")
    # 4. We can apply filters easily. Let's make copies so we can compare RAW vs FILTERED.
    import copy
    
    # Raw Data
    raw_accel = copy.deepcopy(z_accel_curve)
    raw_accel.name = "Raw Acceleration"
    
    # Butterworth Filter (cutoff 200 Hz)
    butter_accel = copy.deepcopy(z_accel_curve)
    butter_accel.name = "Butterworth Filtered"
    butter_accel.apply_butterworth_filter(cutoff_freq=200, order=4)
    
    # SAE J211 CFC-60 Filter (standard for crash/impact simulations)
    cfc_accel = copy.deepcopy(z_accel_curve)
    cfc_accel.name = "CFC 60 Filtered"
    cfc_accel.apply_cfc_filter(cfc=60)
    
    # 5. Bring them together into a visualization using Matplotlib!
    curves_to_plot = [raw_accel, butter_accel, cfc_accel]
    
    output_png = current_dir / "finite_mass_accel_plot.png"
    print(f"Generating Matplotlib graph at {output_png}...")
    
    # This saves a PNG version!
    fig, ax = plot_curves(
        curves=curves_to_plot,
        title=f"Acceleration Comparison: {sim.label}",
        xlabel="Time [s]",
        ylabel="Z-Acceleration [m/s/kg]",
        save_path=str(output_png),
        show=False 
    )
    
    print("Done. Check the PNG file to view the graph.")
    
if __name__ == "__main__":
    main()
