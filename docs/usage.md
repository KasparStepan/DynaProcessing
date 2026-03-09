# DynaProcessing Usage Guide

This guide details how to construct and execute post-processing analysis pipelines using the **DynaProcessing** `Job` interface.

## The `Job` Class

The entry point for any analysis is the `Job` object found in `dynaproc.analysis.postprocess`. By initializing a `Job` with your specific parameters, the tool handles file I/O loading, data extraction, signal filtering, metric conversions, and plotting automatically.

### Basic Implementation
```python
from dynaproc.analysis.postprocess import Job

my_job = Job(
    directory="path/to/simulation/dir",
    variables=["Variable1", "Variable2"]
)
my_job.process()
```

When `.process()` is called:
1. The tool searches the directory to determine if it is an **Infinite Mass** (`.dat` files) or **Finite Mass** (`.csv` files) simulation.
2. It parses the files and extracts the curves matching the `variables` list.
3. Because no output explicitly defines a `.pdf` file, it will invoke `matplotlib.pyplot.show()` to render the graphical UI.

---

## Job Configuration Parameters

### Core Parameters
* **`directory`** (`str` or `Path`): Path to the folder containing your LS-DYNA results.
* **`variables`** (`List[str]`): List of the curve property names you wish to extract.
  * *For Finite Mass:* Nodal columns found in `All_data.csv` (e.g. `z_acceleration`, `resultant_velocity`).
  * *For Infinite Mass:* Variables found in `.dat` like `Fpx`, `Fpz`, `Mpz`. **Note:** The Z-axis forces inside Infinite Mass simulations are automatically inverted to adhere to general engineering aerodynamic standards!

### Unit Conversions
* **`to_G`** (`bool`): If set to `True`, the tool automatically converts the unit of any curve whose name contains `"acceleration"` from $m/s^2$ into standard $G$-forces ($/ 9.80665$).

### Digital Filters
You can apply digital signal filters across all extracted curves inside the job.

* **`filter_type`** (`str`): The type of filter to apply. Valid options:
  * `"cfc"`: SAE J211 Channel Frequency Class Filter (crash & impact testing standard).
  * `"butterworth"`: Basic low-pass filter.
  * `"moving_average"`: Basic smoothing filter.
* **`filter_settings`** (`Any`): The threshold argument provided to the filter.
  * If `"cfc"`, provide the setting as a float (e.g., `60`).
  * If `"butterworth"`, provide the argument as a tuple of `(cutoff_frequency, order)` or a flat float for the cutoff.
  * If `"moving_average"`, provide the window size integer.

### Aerodynamics Calculation
* **`calc_drag_coeff`** (`bool`): When `True`, any curves representing Force values (like `Fpx` or `Fpz`) will automatically derive and plot an additional dimensionless Drag Coefficient timeline. 
* **`velocity`** (`float`): The reference velocity (m/s). *Required if `calc_drag_coeff=True`*.
* **`area`** (`float`): The reference area ($m^2$). *Required if `calc_drag_coeff=True`*.
* **`rho`** (`float`): The air density argument. Defaults to `1.225`.

### Output & Rendering
* **`combine_plots`** (`bool`): If `True`, all variable curves are grouped and integrated onto a single shared set of Matplotlib axes. If `False`, individual graphs are created per variable. Default `ylabel` units are automatically deduced if not overridden.
* **`output_pdf`** (`str`): If provided (e.g., `"report.pdf"`), the `Job` will export a clean, paginated presentation document containing the plotted graphs instead of opening a local graphical rendering window.
* **`plot_settings`** (`dict`): A dictionary of optional keyword arguments forwarded to Matplotlib to dictate the appearance:
  * `title`: Override the title constraint.
  * `xlabel`: Define a custom X-Axis label (defaults to `"Time [s]"`).
  * `ylabel`: Override custom Y-Axis constraints (if omitted, the system generates automated SI labels based on properties: "Force [N]", "Acceleration [m/s^2]", etc.).
  * `grid_major` / `grid_minor`: (`bool`) Flag indicating grid rendering.
  * `figsize`: A tuple of `(width, height)` defining the output window logic.
