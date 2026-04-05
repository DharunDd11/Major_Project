import sys
import os
import json
import numpy as np

sys.path.append(os.path.dirname(__file__))

from optimizer.pso    import run_pso
from optimizer.ga     import run_ga
from optimizer.hybrid import run_hybrid
from results.plots    import plot_all_results

def print_banner():
    print("\n" + "="*60)
    print("   🚦 Hybrid PSO-GA Traffic Signal Optimizer")
    print("   Simulation Based Evaluation of Hybrid")
    print("   Optimization Technologies")
    print("   B.V. Raju Institute of Technology")
    print("="*60)

def print_summary(pso_fitness, ga_fitness, hybrid_fitness,
                  pso_time, ga_time, hybrid_time):
    print("\n" + "="*60)
    print("📊 FINAL RESULTS SUMMARY")
    print("="*60)
    print(f"{'Algorithm':<20} {'Best Fitness':>15} {'Time (s)':>12}")
    print("-"*60)
    print(f"{'Standalone PSO':<20} {pso_fitness:>15.4f} {pso_time:>12.2f}")
    print(f"{'Standalone GA':<20} {ga_fitness:>15.4f} {ga_time:>12.2f}")
    print(f"{'Hybrid PSO-GA':<20} {hybrid_fitness:>15.4f} {hybrid_time:>12.2f}")
    print("="*60)

    best = min(pso_fitness, ga_fitness, hybrid_fitness)
    if best == hybrid_fitness:
        print("🏆 Hybrid PSO-GA achieved the BEST result!")
    elif best == pso_fitness:
        print("🏆 Standalone PSO achieved the best result!")
    else:
        print("🏆 Standalone GA achieved the best result!")

    if hybrid_fitness < pso_fitness:
        improvement = ((pso_fitness - hybrid_fitness) / pso_fitness) * 100
        print(f"✅ Hybrid improved over PSO by: {improvement:.1f}%")
    if hybrid_fitness < ga_fitness:
        improvement = ((ga_fitness - hybrid_fitness) / ga_fitness) * 100
        print(f"✅ Hybrid improved over GA  by: {improvement:.1f}%")
    print("="*60)

def main():
    print_banner()
    print("\n⚙️  Starting optimization experiments...")
    print("   Each algorithm will run for 20 iterations")
    print("   with 10 particles/chromosomes per iteration.")
    print("   Please wait — SUMO simulations take some time.\n")

    # ── Run all 3 algorithms ──
    pso_fitness,    pso_curve,    pso_time,    pso_pos    = run_pso()
    ga_fitness,     ga_curve,     ga_time,     ga_pos     = run_ga()
    hybrid_fitness, hybrid_curve, hybrid_time, hybrid_pos = run_hybrid()

    # ── Print Summary ──
    print_summary(
        pso_fitness, ga_fitness, hybrid_fitness,
        pso_time,    ga_time,    hybrid_time
    )

    # ── Save ALL results to JSON ──
    os.makedirs("results", exist_ok=True)
    all_results = {
        "pso": {
            "fitness"  : pso_fitness,
            "curve"    : pso_curve,
            "time"     : pso_time,
            "solution" : pso_pos
        },
        "ga": {
            "fitness"  : ga_fitness,
            "curve"    : ga_curve,
            "time"     : ga_time,
            "solution" : ga_pos
        },
        "hybrid": {
            "fitness"  : hybrid_fitness,
            "curve"    : hybrid_curve,
            "time"     : hybrid_time,
            "solution" : hybrid_pos
        },
        # Also save solutions separately for live_demo.py
        "pso_solution"    : pso_pos,
        "ga_solution"     : ga_pos,
        "hybrid_solution" : hybrid_pos
    }

    with open("results/best_solutions.json", "w") as f:
        json.dump(all_results, f, indent=2)
    print("✅ All results saved to results/best_solutions.json")

    # ── Generate Graphs ──
    plot_all_results(
        pso_curve, ga_curve, hybrid_curve,
        pso_time,  ga_time,  hybrid_time
    )

    print("\n🎉 Project Complete!")
    print("   results/convergence_curve.png")
    print("   results/execution_time.png")
    print("   results/box_plot.png")
    print("   results/best_solutions.json")
    print("\n💡 Now run: python dashboard.py")
    print("   Results will load instantly! ⚡\n")

if __name__ == "__main__":
    main()