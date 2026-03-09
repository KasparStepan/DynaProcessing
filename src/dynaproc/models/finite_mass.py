import warnings
from pathlib import Path
from typing import Dict, Optional, List

from dynaproc.models.simulation import BaseSimulation
from dynaproc.models.curve import Curve
from dynaproc.io.metadata import parse_finite_mass_directory
from dynaproc.io.lsdyna_csv import parse_lsdyna_csv

class FiniteMassSimulation(BaseSimulation):
    """
    Represents a Finite Mass simulation run.
    Parses 'All_data.csv' and extracts common physics variables automatically.
    """
    def __init__(self, directory_path: str | Path):
        super().__init__(directory_path)
        
        # Try to parse metadata from directory name
        try:
            self.metadata = parse_finite_mass_directory(self.dir_path)
        except ValueError as e:
            warnings.warn(str(e))
            
        self.curves: Dict[str, Dict[str, Curve]] = {}
        
        self._load_data()
        
    def _load_data(self):
        """Loads data from the simulation folder."""
        # Typically looks for All_data.csv, fallback to Accel.csv if needed
        all_data_path = self.dir_path / "All_data.csv"
        accel_path = self.dir_path / "Accel.csv"
        
        if all_data_path.exists():
            self.curves = parse_lsdyna_csv(all_data_path)
        elif accel_path.exists():
            self.curves = parse_lsdyna_csv(accel_path)
        else:
            warnings.warn(f"No All_data.csv or Accel.csv found in {self.dir_path}")

    def get_curve(self, curve_name: str, node_id: Optional[str] = None) -> Optional[Curve]:
        """
        Retrieves a specific curve. If node_id is omitted, returns the first matching curve.
        """
        for n_id, node_curves in self.curves.items():
            if node_id and n_id != node_id:
                continue
            if curve_name in node_curves:
                return node_curves[curve_name]
        return None

    def get_all_curves_by_name(self, curve_name: str) -> List[Curve]:
        """Returns all curves matching a name (e.g. from multiple nodes)."""
        result = []
        for n_id, node_curves in self.curves.items():
             if curve_name in node_curves:
                 result.append(node_curves[curve_name])
        return result
        
    # Convenience properties for quick access
    @property
    def z_acceleration(self) -> Optional[Curve]:
        return self.get_curve("z_acceleration")
        
    @property
    def z_velocity(self) -> Optional[Curve]:
        return self.get_curve("z_velocity")

    @property
    def resultant_velocity(self) -> Optional[Curve]:
        return self.get_curve("resultant_velocity")

    @property
    def label(self) -> str:
        """Friendly label derived from metadata."""
        if not self.metadata:
            return self.dir_path.name
        m = self.metadata
        return f"{m.get('parachute_type')} {m.get('size')} | {m.get('mass')} ({m.get('initial_velocity')})"
