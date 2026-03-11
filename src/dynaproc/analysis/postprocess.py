import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from pathlib import Path
from typing import List, Optional, Dict, Any, Union

from dynaproc.models.finite_mass import FiniteMassSimulation
from dynaproc.models.infinite_mass import InfiniteMassSimulation
from dynaproc.models.curve import Curve

class Job:
    """
    Declarative interface for running post-processing steps on LS-DYNA simulation results.
    Allows extracting variables, applying filters, unit conversions, deriving coefficients,
    and outputting to PDF in one step.
    """
    def __init__(
        self,
        directory: Union[str, Path],
        variables: List[str],
        to_G: bool = False,
        filter_type: Optional[str] = None,
        filter_settings: Any = None,
        calc_drag_coeff: bool = False,
        velocity: Optional[float] = None,
        area: Optional[float] = None,
        rho: float = 1.225,
        combine_plots: bool = False,
        output_pdf: Optional[str] = None,
        plot_settings: Optional[Dict[str, Any]] = None
    ):
        self.directory = Path(directory)
        self.variables = variables
        
        # Post-processing flags
        self.to_G = to_G
        self.filter_type = filter_type
        self.filter_settings = filter_settings
        
        # Aerodynamics flags
        self.calc_drag_coeff = calc_drag_coeff
        self.velocity = velocity
        self.area = area
        self.rho = rho
        
        # Output flags
        self.combine_plots = combine_plots
        self.output_pdf = output_pdf
        self.plot_settings = plot_settings or {}
        
        # Internal state
        self.simulation = None
        self.processed_curves: List[Curve] = []
        
    def _load_simulation(self):
        """Intelligently load the correct simulation type based on directory contents."""
        if not self.directory.exists():
            raise FileNotFoundError(f"Simulation directory not found: {self.directory}")
            
        is_finite = list(self.directory.glob("All_data.csv")) or list(self.directory.glob("Accel.csv"))
        is_infinite = list(self.directory.glob("*.dat"))
        
        if is_finite:
             self.simulation = FiniteMassSimulation(self.directory)
        elif is_infinite:
             self.simulation = InfiniteMassSimulation(self.directory)
        else:
             raise ValueError(f"Could not determine simulation type in {self.directory} (missing .csv or .dat)")

    def _extract_and_process_curves(self):
         """Iterate through variables, locate curves, apply filters and conversions."""
         self.processed_curves = []
         
         for var_name in self.variables:
             curve = self.simulation.get_curve(var_name)
             if not curve:
                  print(f"Warning: Variable '{var_name}' not found in {self.directory.name}. Skipping.")
                  continue
                  
             # Apply filters
             if self.filter_type:
                 ft = str(self.filter_type).lower()
                 if ft == "cfc":
                     settings = float(self.filter_settings) if self.filter_settings is not None else 60.0
                     curve.apply_cfc_filter(cfc=settings)
                 elif ft == "butterworth":
                     # expects settings to be a tuple (cutoff, order) or just cutoff freq
                     if isinstance(self.filter_settings, tuple) or isinstance(self.filter_settings, list):
                         curve.apply_butterworth_filter(cutoff_freq=float(self.filter_settings[0]), order=int(self.filter_settings[1]))
                     else:
                         curve.apply_butterworth_filter(cutoff_freq=float(self.filter_settings))
                 elif ft in ["moving_average", "mov_average", "moving average"]:
                     settings = int(self.filter_settings) if self.filter_settings is not None else 5
                     curve.apply_moving_average_filter(window_size=settings)
                     
             # Apply Unit Conversions
             if self.to_G and "acceleration" in curve.name.lower():
                 curve.to_g()
                 
             self.processed_curves.append(curve)
             
             # Calculate Drag Coefficient if requested and applicable
             if self.calc_drag_coeff and ("fpx" in curve.name.lower() or "force" in curve.name.lower()):
                 if self.velocity is None or self.area is None:
                     raise ValueError("Velocity and Area must be provided to calculate drag coefficient.")
                 cd_curve = curve.calculate_drag_coefficient(v=self.velocity, A=self.area, rho=self.rho)
                 self.processed_curves.append(cd_curve)

    def _get_curve_property_and_unit(self, curve: Curve):
        lname = curve.name.lower()
        if curve.units:
            return ("Property", curve.units)
        elif "acceleration" in lname:
            return ("Acceleration", "m/s^2")
        elif "velocity" in lname:
            return ("Velocity", "m/s")
        elif "force" in lname or lname.startswith("f"):
            return ("Force", "N")
        elif "moment" in lname or lname.startswith("m"):
            return ("Moment", "N*m")
        return ("Value", "-")

    def _generate_plot(self, ax, curve: Curve):
        """Renders a single curve onto an axis using plot settings."""
        lbl = curve.name
        if curve.filter_history:
             lbl += f" ({', '.join(curve.filter_history)})"

        color = self.plot_settings.get("color", None) # Let matplotlib default if None
        ax.plot(curve.time, curve.values, label=lbl, color=color)
        
        prop, inferred_unit = self._get_curve_property_and_unit(curve)

        ax.set_xlabel(self.plot_settings.get("xlabel", "Time [s]"))
        if not self.combine_plots:
            ax.set_title(self.plot_settings.get("title", f"{curve.name} over Time"))
            ax.set_ylabel(self.plot_settings.get("ylabel", f"{curve.name.capitalize()} [{inferred_unit}]"))
        
        if self.plot_settings.get("grid_major", True):
             ax.grid(True, which='major', linestyle='-', alpha=0.8)
        if self.plot_settings.get("grid_minor", False):
             ax.minorticks_on()
             ax.grid(True, which='minor', linestyle=':', alpha=0.5)
             
        if "xlim" in self.plot_settings:
             ax.set_xlim(self.plot_settings["xlim"])
        if "ylim" in self.plot_settings:
             ax.set_ylim(self.plot_settings["ylim"])
             
        ax.legend(loc='best')

    def process(self):
        """
        Executes the entire workflow defined by the configuration.
        """
        self._load_simulation()
        self._extract_and_process_curves()
        
        if not self.processed_curves:
            print("No valid curves processed. Exiting.")
            return

        if self.output_pdf:
            with PdfPages(self.output_pdf) as pdf:
                if self.combine_plots:
                    fig, ax = plt.subplots(figsize=self.plot_settings.get("figsize", (10, 6)))
                    for curve in self.processed_curves:
                        self._generate_plot(ax, curve)
                    
                    if "title" in self.plot_settings:
                        ax.set_title(self.plot_settings["title"])
                    else:
                        ax.set_title("Combined Variables over Time")
                    if "ylabel" in self.plot_settings:
                        ax.set_ylabel(self.plot_settings["ylabel"])
                    else:
                        unique_labels = []
                        for c in self.processed_curves:
                            prop, unit = self._get_curve_property_and_unit(c)
                            lbl = f"{prop} [{unit}]"
                            if lbl not in unique_labels:
                                unique_labels.append(lbl)
                        ax.set_ylabel(", ".join(unique_labels))
                        
                    plt.tight_layout()
                    pdf.savefig(fig)
                    plt.close(fig)
                else:
                    # One page per curve as standard
                    for curve in self.processed_curves:
                        fig, ax = plt.subplots(figsize=self.plot_settings.get("figsize", (10, 6)))
                        self._generate_plot(ax, curve)
                        plt.tight_layout()
                        pdf.savefig(fig)
                        plt.close(fig)
            print(f"Report exported to {self.output_pdf}")
        else:
            # If no PDF output, just show them interactively (good for Jupyter)
            if self.combine_plots:
                fig, ax = plt.subplots(figsize=self.plot_settings.get("figsize", (10, 6)))
                for curve in self.processed_curves:
                    self._generate_plot(ax, curve)
                    
                if "title" in self.plot_settings:
                    ax.set_title(self.plot_settings["title"])
                else:
                    ax.set_title("Combined Variables over Time")
                if "ylabel" in self.plot_settings:
                    ax.set_ylabel(self.plot_settings["ylabel"])
                else:
                    unique_labels = []
                    for c in self.processed_curves:
                        prop, unit = self._get_curve_property_and_unit(c)
                        lbl = f"{prop} [{unit}]"
                        if lbl not in unique_labels:
                            unique_labels.append(lbl)
                    ax.set_ylabel(", ".join(unique_labels))

                plt.tight_layout()
                plt.show()
                for curve in self.processed_curves:
                    fig, ax = plt.subplots(figsize=self.plot_settings.get("figsize", (10, 6)))
                    self._generate_plot(ax, curve)
                    plt.tight_layout()
                    plt.show()

class ComparisonJob:
    """
    Interface for directly comparing multiple LS-DYNA simulations (e.g. for Mesh Convergence).
    Takes a list of directories, extracts a nominated variable from all of them, computes RMSE 
    against a reference baseline simulation, and automatically plots the overlays and deviations.
    """
    def __init__(
        self,
        directories: List[Union[str, Path]],
        variable: str,
        reference_idx: int = 0,
        output_pdf: Optional[str] = None,
        plot_settings: Optional[Dict[str, Any]] = None
    ):
        self.directories = [Path(d) for d in directories]
        self.variable = variable
        self.reference_idx = reference_idx
        self.output_pdf = output_pdf
        self.plot_settings = plot_settings or {}
        
        self.curves: List[Curve] = []
        self.convergence_data: Dict = {}
        
    def _extract_curves(self):
        for idx, directory in enumerate(self.directories):
            if not directory.exists():
                print(f"Skipping {directory.name}: Path not found.")
                continue
                
            is_finite = list(directory.glob("All_data.csv")) or list(directory.glob("Accel.csv"))
            
            if is_finite:
                sim = FiniteMassSimulation(directory)
            else:
                sim = InfiniteMassSimulation(directory)
                
            curve = sim.get_curve(self.variable)
            if curve:
                # Rename the curve physically so it tracks which folder it came from
                curve.name = f"{directory.name}_{self.variable}"
                self.curves.append(curve)
            else:
                print(f"Warning: {self.variable} not found in {directory.name}.")

    def process(self):
        from dynaproc.analysis.comparison import SimulationComparator
        
        self._extract_curves()
        if len(self.curves) < 2:
            print("Need at least 2 valid simulations extracted to run a comparison.")
            return
            
        # Run convergence analytics (RMSE sweeps against reference)
        self.convergence_data = SimulationComparator.convergence_analysis(self.curves, self.reference_idx)
        print(f"Convergence against baseline '{self.curves[self.reference_idx].name}':")
        for idx, rmse in enumerate(self.convergence_data['errors']):
             # Real idx mapping for printing since convergence stripped out the reference index internally
             target = [c for i, c in enumerate(self.curves) if i != self.reference_idx][idx]
             print(f"  vs {target.name} -> RMSE: {rmse:.4f}")
             
        # Optional Plotting Route
        if self.output_pdf or not self.output_pdf: # In both jupyter or export modes
            # We enforce combined plotting so they overlay cleanly
            fig, ax = plt.subplots(figsize=self.plot_settings.get("figsize", (10, 6)))
            
            for idx, curve in enumerate(self.curves):
                 # Highlight the reference baseline curve by thickening it
                 lw = 2.5 if idx == self.reference_idx else 1.0
                 ls = '-' if idx == self.reference_idx else '--'
                 alpha = 1.0 if idx == self.reference_idx else 0.8
                 
                 ax.plot(curve.time, curve.values, label=curve.name, linewidth=lw, linestyle=ls, alpha=alpha)
                 
            ax.set_title(self.plot_settings.get("title", f"Convergence Comparison: {self.variable}"))
            ax.set_xlabel("Time [s]")
            ax.set_ylabel(self.curves[0].units if self.curves[0].units else "Value")
            ax.grid(True, linestyle='-', alpha=0.6)
            ax.legend(loc='best')
            
            if self.output_pdf:
                with PdfPages(self.output_pdf) as pdf:
                    pdf.savefig(fig)
                    plt.close(fig)
                print(f"Comparison report exported to {self.output_pdf}")
            else:
                plt.tight_layout()
                plt.show()
