import matplotlib.pyplot as plt
from typing import List, Optional, Tuple
from dynaproc.models.curve import Curve

def plot_curves(
    curves: List[Curve], 
    labels: Optional[List[str]] = None,
    title: str = "LS-DYNA Simulation Results",
    xlabel: str = "Time",
    ylabel: str = "Value",
    save_path: Optional[str] = None,
    show: bool = True,
    figsize: Tuple[int, int] = (10, 6)
):
    """
    Plots a list of Curve objects using Matplotlib.
    
    Returns:
        tuple: (fig, ax) Matplotlib figure and axes objects.
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    for i, curve in enumerate(curves):
        lbl = labels[i] if labels is not None and i < len(labels) else curve.name
        
        # Append filter info to label if it exists
        if curve.filter_history:
             lbl += f" ({', '.join(curve.filter_history)})"
             
        ax.plot(curve.time, curve.values, label=lbl)

    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, linestyle='--', alpha=0.7)
    ax.legend(loc='best')
    
    plt.tight_layout()
    
    if save_path:
        # Infer format from extension or default to png
        fig.savefig(save_path, dpi=300)
        print(f"Plot saved to: {save_path}")
        
    if show:
        plt.show()
        
    return fig, ax
