import sys
import os
from pathlib import Path

# Provide robust path addition regardless of where the script is executed from
repo_root = Path(__file__).resolve().parent.parent
if str(repo_root / "src") not in sys.path:
    sys.path.append(str(repo_root / "src"))

from dynaproc.analysis.postprocess import Job

def main():
    print("Running Example 3: PDF Export Workflow")
    print("This script demonstrates how to extract and process data, but instead of plotting it inline, save all the figures directly to a paginated PDF document.\n")

    finite_mass_dir = repo_root / "results" / "finite-mass" / "6kg-6ms"
    output_file = Path(__file__).resolve().parent / "finite_mass_report.pdf"
    
    print(f"Loading data from: {finite_mass_dir}")
    
    # By passing the `output_pdf` parameter, `Job.process()` will suppress inline visual output 
    # and generate the configured document. 
    
    job = Job(
        directory=finite_mass_dir,
        variables=["z_acceleration", "resultant_velocity"],
        to_G=True,             
        filter_type="cfc",     
        filter_settings=60,    
        output_pdf=output_file,  # This dictates the PDF export feature
        plot_settings={
            "grid_major": True,
            "grid_minor": True,
            "title": "Drop Test Report",
            "figsize": (12, 8)   # Widescreen format for the PDF
        }
    )

    print(f"Processing and exporting to {output_file}...")
    # Execute the pipeline
    job.process()

    if os.path.exists(output_file):
        print(f"Successfully generated: {output_file}")

if __name__ == "__main__":
    main()
