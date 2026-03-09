import sys
from pathlib import Path

# Provide robust path addition regardless of where the script is executed from
repo_root = Path(__file__).resolve().parent.parent
if str(repo_root / "src") not in sys.path:
    sys.path.append(str(repo_root / "src"))

from dynaproc.analysis.postprocess import Job

def main():
    print("Running Example 2: Finite Mass Analysis (Accelerations)")
    print("This script demonstrates how to extract nodal accelerations and velocities from a finite mass simulation, apply a filter, convert units, and plot.\n")

    finite_mass_dir = repo_root / "results" / "finite-mass" / "6kg-6ms"
    print(f"Loading data from: {finite_mass_dir}")
    
    # Finite Mass simulation directories usually contain All_data.csv or Accel.csv.
    # We instruct the Job to apply a CFC 60 filter, and convert all curves with 'acceleration' 
    # in their name from m/s^2 to Gs automatically.
    
    job = Job(
        directory=finite_mass_dir,
        variables=["z_acceleration", "resultant_velocity"],
        to_G=True,             # Converts z_acceleration (but not resultant_velocity) to Gs
        filter_type="cfc",     # Options: 'cfc', 'butterworth', 'moving_average'
        filter_settings=60,    # Defines the CFC class. (E.g. filter_settings=(100, 4) for Butterworth)
        plot_settings={
            "grid_major": True,
            "grid_minor": True
        }
    )
    
    # The .process() method handles the I/O loading, filtering, conversions, and rendering the Matplotlib axes inline.
    print("Processing and generating plots...")
    job.process()
    print("Finished.")

if __name__ == "__main__":
    main()
