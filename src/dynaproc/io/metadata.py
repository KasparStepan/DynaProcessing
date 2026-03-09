import re
from pathlib import Path
from typing import Dict, Any, Optional

def parse_finite_mass_directory(directory_path: str | Path) -> Dict[str, str]:
    """
    Parses a finite mass simulation directory name.
    Expected format: {parachute_type}_{size}_{mass}_{initial_velocity}
    Example: cross_2m_6kg_6ms
    """
    dirname = Path(directory_path).name
    parts = dirname.split("_")
    
    if len(parts) != 4:
        raise ValueError(
            f"Invalid finite mass directory name format: '{dirname}'. "
            f"Expected 4 parts separated by underscores, found {len(parts)}."
        )
        
    return {
        "parachute_type": parts[0],
        "size": parts[1],
        "mass": parts[2],
        "initial_velocity": parts[3]
    }

def parse_infinite_mass_directory(directory_path: str | Path) -> Dict[str, str]:
    """
    Parses an infinite mass simulation directory name.
    Expected format: {parachute_type}_{size}_{flow_velocity}_{simulation_type}[_{additional_info}]
    Example: scrab_2m_40ms_folded
    """
    dirname = Path(directory_path).name
    parts = dirname.split("_")
    
    if len(parts) < 4:
        raise ValueError(
            f"Invalid infinite mass directory name format: '{dirname}'. "
            f"Expected at least 4 parts separated by underscores, found {len(parts)}."
        )
        
    metadata = {
        "parachute_type": parts[0],
        "size": parts[1],
        "flow_velocity": parts[2],
        "simulation_type": parts[3],
        "additional_info": "_".join(parts[4:]) if len(parts) > 4 else ""
    }
    
    return metadata
