from pathlib import Path
from typing import Dict, Any

class BaseSimulation:
    """
    Base class for any LS-DYNA Simulation holding logic and metadata.
    """
    def __init__(self, directory_path: str | Path):
        self.dir_path = Path(directory_path)
        if not self.dir_path.exists() or not self.dir_path.is_dir():
             raise FileNotFoundError(f"Simulation directory not found: {self.dir_path}")
             
        self.metadata: Dict[str, Any] = {}
        
    def summary(self) -> str:
        """Returns a string summary of the simulation."""
        meta_str = ", ".join(f"{k}={v}" for k, v in self.metadata.items())
        return f"<{self.__class__.__name__}: {self.dir_path.name} | {meta_str}>"
        
    def __repr__(self):
        return self.summary()
