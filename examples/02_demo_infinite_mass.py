import sys
from pathlib import Path

# Provide access to the src directory
current_dir = Path(__file__).resolve().parent
src_dir = current_dir.parent / "src"
sys.path.insert(0, str(src_dir))

from dynaproc import InfiniteMassSimulation, plot_curves

def main():
    # 1. Target the infinite mass simulation folder
    # Assuming folder follows something close to our naming convention
    sim_dir = current_dir.parent / "results" / "inifnite-mass" / "scrab" / "40ms"
    
    print(f"Loading simulation from: {sim_dir}")
    
    # 2. Instantiate BaseSimulation object
    # This automatically finds .dat files in the folder and parses them
    sim = InfiniteMassSimulation(sim_dir)
    print(f"Loaded successfully! Details: {sim}")
    
    # 3. Extract the Z direction forces
    # Usually the forces are listed as Fpz (Pressure Z force) or Fvz (Viscous Z force)
    # The property .fpz tries to safely grab it for us.
    force_z = sim.fpz
    
    if not force_z:
         print("Z direction pressure force not found!")
         # List available curves:
         print(f"Available curves: {list(sim.curves.keys())}")
         return
         
    # 4. As seen before, let's filter out some high-frequency numerical noise
    import copy
    
    raw_force = copy.deepcopy(force_z)
    raw_force.name = "Raw Fpz"
    
    filtered_force = copy.deepcopy(force_z)
    filtered_force.name = "Filtered CF-60 Fpz"
    filtered_force.apply_cfc_filter(cfc=60)
    
    # 5. Let's do some math directly using standard numpy functionality since the curve holds .time and .values
    import numpy as np
    
    print(f"Max Force experienced: {np.max(filtered_force.values):.2f}")
    
    # 6. Plot the results using Matplotlib
    output_png = current_dir / "infinite_mass_force_plot.png"
    print(f"Generating Matplotlib graph at {output_png}...")
    
    fig, ax = plot_curves(
        curves=[raw_force, filtered_force],
        title=f"Infinite Mass Drag Force Z: {sim.label}",
        xlabel="Time [s]",
        ylabel="Force [N]",
        save_path=str(output_png),
        show=False 
    )
    
    print("Done. Check the PNG file to view the graph.")
    
if __name__ == "__main__":
    main()
