import warnings
from pathlib import Path
from typing import Dict, Optional, List
import pandas as pd

from dynaproc.models.simulation import BaseSimulation
from dynaproc.models.curve import Curve
from dynaproc.io.metadata import parse_infinite_mass_directory
from dynaproc.io.lsdyna_csv import parse_infinite_mass_dat

class InfiniteMassSimulation(BaseSimulation):
    """
    Represents an Infinite Mass simulation run.
    Parses '.dat' files (ICFD drag forces).
    """
    def __init__(self, directory_path: str | Path):
        super().__init__(directory_path)
        
        try:
            self.metadata = parse_infinite_mass_directory(self.dir_path)
        except ValueError as e:
            warnings.warn(str(e))
            
        self.curves: Dict[str, Curve] = {}
        self._load_data()
        
    def _load_data(self):
        """Looks for .dat files in the directory and parses them."""
        # Typically the file might have the name of the parachute type, e.g. Scrab_40ms.dat
        # For robustness, we will try to find the first .dat file that contains time and Fpx data.
        dat_files = list(self.dir_path.glob("*.dat"))
        
        loaded = False
        for dat_file in dat_files:
            parsed_curves = parse_infinite_mass_dat(dat_file)
            if parsed_curves:
                self.curves = {c.name: c for c in parsed_curves}
                loaded = True
                break
                
        if not loaded:
            warnings.warn(f"No valid .dat file found in {self.dir_path}")

    def get_curve(self, curve_name: str) -> Optional[Curve]:
        return self.curves.get(curve_name)

    @property
    def fpx(self) -> Optional[Curve]:
        return self.get_curve("Fpx")

    @property
    def fpy(self) -> Optional[Curve]:
        return self.get_curve("Fpy")
        
    @property
    def fpz(self) -> Optional[Curve]:
        return self.get_curve("Fpz")

    @property
    def label(self) -> str:
        """Friendly label derived from metadata."""
        if not self.metadata:
             return self.dir_path.name
        m = self.metadata
        return f"{m.get('parachute_type')} {m.get('size')} | {m.get('flow_velocity')} ({m.get('simulation_type')})"
