import numpy as np
from typing import List, Dict

from dynaproc.models.curve import Curve

class SimulationComparator:
    """
    Mathematical comparator used to evaluate convergence and error between distinct LS-DYNA simulations.
    Adapted from the AerisVault comparison engine.
    """

    @staticmethod
    def align_time_series(curves: List[Curve]) -> List[Curve]:
        """
        Takes a list of Curves (e.g. from highly varying mesh density runs with different timesteps) 
        and mathematically interpolates them down onto a single, standardized global time vector.
        """
        if not curves:
            return []
            
        # Find the absolute global time range bounds across all simulations
        start_time = max(c.time.min() for c in curves)
        end_time = min(c.time.max() for c in curves)
        
        # Create a common time vector using the highest resolution sampling rate found
        max_points = max(len(c) for c in curves)
        common_time = np.linspace(start_time, end_time, max_points)
        
        aligned_curves = []
        for c in curves:
            # Interpolate the raw simulation values onto the new homogenized time scale
            interpolated_values = np.interp(common_time, c.time, c.values)
            
            # Construct a clone of the curve object hosting the new interpolated math
            new_curve = Curve(
                time=common_time,
                values=interpolated_values,
                name=f"{c.name}_aligned",
                node_id=c.node_id,
                units=c.units,
                metadata=c.metadata.copy() if c.metadata else None
            )
            new_curve.filter_history = c.filter_history.copy()
            new_curve.filter_history.append("Interp_Alignment")
            aligned_curves.append(new_curve)
            
        return aligned_curves

    @staticmethod
    def calculate_rmse(curve1: Curve, curve2: Curve) -> float:
        """
        Calculates the Root Mean Square Error (RMSE) between two distinct simulation curves.
        Automatically aligns their timevectors via interpolation before comparing.
        """
        aligned = SimulationComparator.align_time_series([curve1, curve2])
        c1, c2 = aligned[0], aligned[1]
        
        # Calculate MSE
        mse = ((c1.values - c2.values) ** 2).mean()
        return float(np.sqrt(mse))

    @staticmethod
    def calculate_differences(curve1: Curve, curve2: Curve) -> Curve:
        """
        Returns a newly synthesized Curve whose values explicitly represent the 
        mathematical difference (curve2 - curve1) at every timestep.
        """
        aligned = SimulationComparator.align_time_series([curve1, curve2])
        c1, c2 = aligned[0], aligned[1]
        
        diff_values = c2.values - c1.values
        
        diff_curve = Curve(
            time=c1.time,
            values=diff_values,
            name=f"{c2.name}_Minus_{c1.name}",
            units=c1.units
        )
        diff_curve.filter_history.append("Difference_Synthesis")
        return diff_curve

    @staticmethod
    def convergence_analysis(curves: List[Curve], reference_idx: int) -> Dict:
        """
        Analyzes simulation convergence assuming the curves list is ordered by mesh refinement.
        Takes a designated "reference" index (usually the highest resolution base case) 
        and calculates the RMSE errors of all other simulations against it.
        """
        if len(curves) < 2:
            return {'errors': []}
            
        ref_curve = curves[reference_idx]
        others = [c for i, c in enumerate(curves) if i != reference_idx]
        
        errors = []
        for other_c in others:
            err = SimulationComparator.calculate_rmse(ref_curve, other_c)
            errors.append(err)
            
        return {
            'reference_curve': ref_curve.name,
            'errors': errors
        }
