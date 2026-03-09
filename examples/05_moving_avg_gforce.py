import sys
from pathlib import Path

# Proveďte přístup k adresáři src
current_dir = Path(__file__).resolve().parent
src_dir = current_dir.parent / "src"
sys.path.insert(0, str(src_dir))

from dynaproc import FiniteMassSimulation, plot_curves

def main():
    # 1. Cesta k adresáři se simulací
    sim_dir = current_dir.parent / "results" / "finite-mass" / "6kg-6ms"
    
    print(f"Načítání simulace z: {sim_dir}")
    
    # 2. Inicializace FiniteMassSimulation (načte All_data.csv)
    sim = FiniteMassSimulation(sim_dir)
    
    # 3. Výběr dat (Z-akcelerace pro uzel 13513)
    z_accel_curve = sim.get_curve("z_acceleration", node_id="13513")
    
    if not z_accel_curve:
         print(f"Nepodařilo se najít data pro Z-zrychlení!")
         return
         
    # 4. Aplikace klouzavého průměru a převod na G
    import copy
    
    # Konstanta pro převod z m/s^2 na G
    G_CONST = 9.81
    
    # Vytvoření kopie křivky pro G-zrychlení
    g_accel = copy.deepcopy(z_accel_curve)
    g_accel.name = "Zrychlení [G] (Klouzavý průměr)"
    
    # Převod hodnot na G
    g_accel.values = g_accel.values / G_CONST
    
    # Aplikace filtru klouzavého průměru (window_size=30)
    g_accel.apply_moving_average_filter(window_size=30)
    
    # 5. Vizualizace pomocí Matplotlib
    output_png = current_dir / "moving_avg_gforce.png"
    print(f"Generování grafu v G: {output_png}...")
    
    plot_curves(
        curves=[g_accel],
        title=f"Zrychlení v G (Moving Avg, n=30): {sim.label}",
        xlabel="Čas [s]",
        ylabel="Z-Zrychlení [G]",
        save_path=str(output_png),
        show=False 
    )
    
    print(f"Hotovo. Max G: {g_accel.get_max()[0]:.2f}")

if __name__ == "__main__":
    main()
