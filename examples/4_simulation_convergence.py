import os
from pathlib import Path

# Since this is an example script inside the library structure, 
# we resolve relative to the file location to ensure it runs anywhere
BASE_DIR = Path(__file__).parent.parent.resolve()
DATA_DIR_1 = BASE_DIR / "data" / "Infinite_mass_drop_test"
DATA_DIR_2 = BASE_DIR / "data" / "Infinite_mass_drop_test" # Duplicated for demo scale
DATA_DIR_3 = BASE_DIR / "data" / "Infinite_mass_drop_test" # Duplicated for demo scale

import sys
sys.path.append(str(BASE_DIR / "src"))

from dynaproc.analysis.postprocess import ComparisonJob

# --- Mesh Convergence Example --- #
# Here we pretend we have 3 simulations with different mesh densities: Coarse -> Medium -> Fine (Reference)
# In reality we are just loading the same directory 3 times, but the architecture processes it natively.
directories = [DATA_DIR_1, DATA_DIR_2, DATA_DIR_3]

convergence_job = ComparisonJob(
    directories=directories,
    variable="Fpz",         # Variable to extract from all runs
    reference_idx=2,        # The final 'fine' mesh directory in the list will be treated as Absolute Truth
    plot_settings={
        "title": "Z-Force Grid Independence Check",
        "figsize": (12, 7)
    }
)

# This will:
# 1. Fetch Fpz from all 3 directories
# 2. Interpolate them mathematically onto the exact same timestamps
# 3. Calculate Root-Mean-Square Error (RMSE) of Mesh 1 vs Mesh 3, and Mesh 2 vs Mesh 3
# 4. Print the physical deviations to console
# 5. Bring up a Matplotlib overlay explicitly highlighting the reference curve vs the converging traces
convergence_job.process()
