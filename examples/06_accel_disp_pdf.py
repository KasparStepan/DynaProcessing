import sys
import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.backends.backend_pdf import PdfPages

# Proveďte přístup k adresáři src
current_dir = Path(__file__).resolve().parent
src_dir = current_dir.parent / "src"
sys.path.insert(0, str(src_dir))

from dynaproc import FiniteMassSimulation, plot_curves

def main():
    # 1. Cesta k adresáři se simulací
    sim_dir = current_dir.parent / "results" / "finite-mass" / "6kg-6ms"
    
    print(f"Načítání simulace z: {sim_dir}")
    
    # 2. Inicializace FiniteMassSimulation
    sim = FiniteMassSimulation(sim_dir)
    node_id = "13513"
    
    # 3. Příprava dat
    import copy
    
    # Z-akcelerace v G
    z_accel = sim.get_curve("z_acceleration", node_id=node_id)
    g_accel = copy.deepcopy(z_accel)
    g_accel.name = "Z-Zrychlení [G]"
    g_accel.values = g_accel.values / 9.81
    g_accel.apply_moving_average_filter(window_size=30)
    
    # Z-posunutí (displacement)
    z_disp = sim.get_curve("z_displacement", node_id=node_id)
    z_disp_plot = copy.deepcopy(z_disp)
    z_disp_plot.name = "Z-Posunutí [m]"
    
    # Z-rychlost (velocity)
    z_vel = sim.get_curve("z_velocity", node_id=node_id)
    z_vel_plot = copy.deepcopy(z_vel)
    z_vel_plot.name = "Z-Rychlost [m/s]"
    
    # 4. Generování PDF se třemi grafy
    pdf_path = current_dir / "results_report.pdf"
    print(f"Generování PDF reportu (3 stránky): {pdf_path}...")
    
    with PdfPages(pdf_path) as pdf:
        # První stránka: Zrychlení
        fig1, ax1 = plot_curves(
            curves=[g_accel],
            title=f"Zrychlení: {sim.label} (Uzel {node_id})",
            xlabel="Čas [s]",
            ylabel="Z-Zrychlení [G]",
            show=False
        )
        pdf.savefig(fig1)
        plt.close(fig1)
        
        # Druhá stránka: Rychlost
        fig2, ax2 = plot_curves(
            curves=[z_vel_plot],
            title=f"Rychlost: {sim.label} (Uzel {node_id})",
            xlabel="Čas [s]",
            ylabel="Z-Rychlost [m/s]",
            show=False
        )
        pdf.savefig(fig2)
        plt.close(fig2)
        
        # Třetí stránka: Posunutí
        fig3, ax3 = plot_curves(
            curves=[z_disp_plot],
            title=f"Posunutí: {sim.label} (Uzel {node_id})",
            xlabel="Čas [s]",
            ylabel="Z-Posunutí [m]",
            show=False
        )
        pdf.savefig(fig3)
        plt.close(fig3)
        
    print(f"Hotovo. Report uložen v {pdf_path}")

if __name__ == "__main__":
    main()
