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
    print(f"Úspěšně načteno! Detaily: {sim}")
    
    # 3. Výběr dat (křivek) k vizualizaci
    # Chceme Z-akceleraci (pro uzel 13513, který je v datech)
    z_accel_curve = sim.get_curve("z_acceleration", node_id="13513")
    
    if not z_accel_curve:
         print(f"Nepodařilo se najít data pro Z-zrychlení! Dostupné: {sim.curves.keys()}")
         return
         
    # 4. Aplikace různých filtrů pro porovnání
    import copy
    
    # CFC 60 (Standard pro automotive)
    cfc_accel = copy.deepcopy(z_accel_curve)
    cfc_accel.name = "CFC 60 (Standard)"
    cfc_accel.apply_cfc_filter(cfc=60)
    
    # Butterworthův filtr (Cut-off 150 Hz, 4. řád)
    butter_accel = copy.deepcopy(z_accel_curve)
    butter_accel.name = "Butterworth (150 Hz)"
    butter_accel.apply_butterworth_filter(cutoff_freq=150, order=4)
    
    # Klouzavý průměr (Moving Average - okno 20 vzorků)
    # Tento filtr je jednoduchý, ale může posunout fázi nebo vyhladit špičky jinak.
    moving_avg_accel = copy.deepcopy(z_accel_curve)
    moving_avg_accel.name = "Klouzavý průměr (n=20)"
    moving_avg_accel.apply_moving_average_filter(window_size=20)
    
    # 5. Vizualizace pomocí Matplotlib (srovnání filtrů)
    curves_to_plot = [cfc_accel, butter_accel, moving_avg_accel]
    
    output_png = current_dir / "filter_comparison.png"
    print(f"Generování srovnávacího grafu: {output_png}...")
    
    # Uložíme graf jako PNG
    fig, ax = plot_curves(
        curves=curves_to_plot,
        title=f"Filtrované Zrychlení: {sim.label}",
        xlabel="Čas [s]",
        ylabel="Z-Zrychlení [m/s^2]",
        save_path=str(output_png),
        show=False 
    )
    
    print("Hotovo. Graf najdete v souboru filter_comparison.png.")

if __name__ == "__main__":
    main()
