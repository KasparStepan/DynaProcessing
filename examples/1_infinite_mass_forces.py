import sys
from pathlib import Path

# Provide robust path addition regardless of where the script is executed from
repo_root = Path(__file__).resolve().parent.parent
if str(repo_root / "src") not in sys.path:
    sys.path.append(str(repo_root / "src"))

from dynaproc.analysis.postprocess import Job

def main():
    print("Running Example 1: Infinite Mass Analysis (Forces & Aerodynamics)")
    print("This script demonstrates how to load an infinite mass .dat file, extract forces, calculate the dimensionless drag coefficient, and plot the results.\n")

    # Point this to the directory containing your `.dat` file.
    infinite_mass_dir = repo_root / "results" / "inifnite-mass" / "scrab" / "40ms"
    print(f"Loading data from: {infinite_mass_dir}")
    
    # In Infinite Mass analysis, the vertical axis components (e.g., Fpz, Fvz, Mpz) 
    # are automatically inverted to follow standard engineering conventions.
    # We simultaneously calculate the Drag Coefficient by setting calc_drag_coeff=True.
    
    job = Job(
        directory=infinite_mass_dir,
        variables=["Fpx", "Fpz"],      # We want the horizontal (X) and vertical (Z) pressure forces
        calc_drag_coeff=True,          # Instructs the job to also compute Cd for any force curves
        velocity=40.0,                 # Required for Cd calculation (m/s)
        area=10.0,                     # Required for Cd calculation (m^2)
        combine_plots=True,            # This will plot both forces on a single graph
        plot_settings={
            "grid_major": True,
            "grid_minor": True,
            "title": "Combined X and Z Forces"
        }
    )
    
    # Process and visualize. 
    # Because we did not specify output_pdf, calling .process() will display the plots via matplotlib.show()
    print("Processing and generating plots...")
    job.process()
    print("Finished.")

if __name__ == "__main__":
    main()
