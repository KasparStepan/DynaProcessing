import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional
import io
import re

from dynaproc.models.curve import Curve

def parse_lsdyna_csv(filepath: str | Path) -> Dict[str, Dict[str, Curve]]:
    """
    Parses a typical LS-DYNA CSV file (like All_data.csv or Accel.csv) which has issues like:
    - Trailing commas forming an "Unnamed" column at the end
    - Multiple "Time" columns paired with specific data columns
    - Headers in the format: data_name@node_id- (e.g., z_acceleration@13513-)
    
    Returns:
       A dictionary mapping node_id -> { curve_name -> Curve_object }
       e.g. {"13513": {"z_acceleration": Curve}}
    """
    
    with open(filepath, 'r') as f:
        lines = f.readlines()
        
    if not lines:
        return {}

    # Find the header line (usually starts with "Time")
    header_idx = -1
    for idx, line in enumerate(lines):
        if line.strip().lower().startswith("time"):
            header_idx = idx
            break
            
    if header_idx == -1:
        # Fallback to first line if no 'Time' line found
        header_idx = 0

    headers = lines[header_idx].strip().split(',')
    
    # LS-DYNA CSVs often have a trailing comma at the end of every line.
    if headers and headers[-1] == '':
        headers = headers[:-1]
        
    # Load data skipping everything before and including the header line
    df = pd.read_csv(filepath, skiprows=header_idx + 1, header=None)
    
    # Check if there's a trailing empty column in the dataframe too
    if df.shape[1] > len(headers):
        df = df.iloc[:, :len(headers)]
        
    # The columns are expected to be in pairs: Time, Value, Time, Value, etc.
    curves_data = {}
    
    for i in range(0, len(headers), 2):
        if i + 1 >= len(headers):
             break
             
        time_heading = headers[i].strip()
        data_heading = headers[i+1].strip()
        
        # Normally time_heading is 'Time', but let's just make sure we are grabbing a pair
        if not 'Time' in time_heading and not 'time' in time_heading:
            # Maybe the format differs slightly, we try our best.
            pass
            
        time_col = df.iloc[:, i].dropna().values
        data_col = df.iloc[:, i+1].dropna().values
        
        # Ensure they have the same length (they should)
        min_len = min(len(time_col), len(data_col))
        time_col = time_col[:min_len]
        data_col = data_col[:min_len]

        # Parse the heading: 'z_acceleration@13513-'
        match = re.match(r"(.*)@(\d+)-?", data_heading)
        if match:
            curve_name = match.group(1)
            node_id = match.group(2)
        else:
            # Fallback if the format doesn't match
            curve_name = data_heading
            node_id = "global"

        if node_id not in curves_data:
            curves_data[node_id] = {}
            
        curve_obj = Curve(
            time=time_col,
            values=data_col,
            name=curve_name,
            node_id=node_id
        )
        
        curves_data[node_id][curve_name] = curve_obj
        
    return curves_data
    
def parse_infinite_mass_dat(filepath: str | Path) -> List[Curve]:
    """
    Parses LS-DYNA ICFD Drag Forces and Moments .dat file.
    e.g. Scrab_40ms.dat
    Format usually starts with text headers and has space separated columns.
    Example header: time, Fpx,Fpy, Fpz,Fvx, Fvy,Fvz, Mpx,Mpy, Mpz,Mvx, Mvy,Mvz
    
    Returns a list of Curve objects.
    """
    import pandas as pd
    
    # Read to find the header line that doesn't start with space/LS-DYNA
    # Usually it's the one starting with 'time,' or just 'time'
    header_line = ""
    skip_lines = 0
    with open(filepath, 'r') as f:
        for idx, line in enumerate(f):
            # Sometimes it's lowercase 'time', sometimes 'Time'
            line_str = line.strip()
            if line_str.lower().startswith('time'):
                header_line = line_str
                skip_lines = idx + 1
                # If there are duplicate header rows, let's keep searching to find the last one
                
    if not header_line:
         return []
         
    # Clean the header
    header_line = header_line.replace(',', ' ') # sometimes comma separated, sometimes space
    headers = [h.strip() for h in header_line.split() if h.strip()]
    
    # Load the actual data using pandas, sep='\s+'
    df = pd.read_csv(filepath, skiprows=skip_lines, sep='\s+', header=None, names=headers, on_bad_lines='skip')
    
    # Convert 'D' exponents (Fortran syntax) to 'e' if they exist, but pandas usually handles them or E
    curves = []
    if 'time' in df.columns:
        time_data = df['time'].values
    elif 'Time' in df.columns:
        time_data = df['Time'].values
    else:
        # Fallback to column 0
        time_data = df.iloc[:, 0].values

    for col in df.columns:
        if col.lower() == 'time':
            continue
            
        vals = df[col].values
        # Invert Z-directed forces/moments for standard engineering sign convention
        if col.lower().endswith('z'):
             vals = vals * -1.0
             
        c = Curve(
            time=time_data,
            values=vals,
            name=col,
            node_id=None
        )
        curves.append(c)
        
    return curves
