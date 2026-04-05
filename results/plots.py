import matplotlib.pyplot as plt
import numpy as np
import os

# ─── Output folder ──────────────────────────────────────────
OUTPUT_DIR = os.path.join(os.path.dirname(__file__))

# ─── Plot 1: Convergence Curve ──────────────────────────────
def plot_convergence(pso_curve, ga_curve, hybrid_curve):
    """
    Plot fitness value over iterations for all 3 algorithms.
    Shows how fast each algorithm converges.
    """
    plt.figure(figsize=(10, 6))

    iterations = range(1, len(pso_curve) + 1)

    plt.plot(iterations, pso_curve,    'b-o', label='Standalone PSO',    linewidth=2, markersize=4)
    plt.plot(iterations, ga_curve,     'r-s', label='Standalone GA',     linewidth=2, markersize=4)
    plt.plot(iterations, hybrid_curve, 'g-^', label='Hybrid PSO-GA',     linewidth=2, markersize=4)

    plt.title('Convergence Curve: PSO vs GA vs Hybrid PSO-GA', fontsize=14, fontweight='bold')
    plt.xlabel('Iteration / Generation', fontsize=12)
    plt.ylabel('Best Fitness (Total Vehicle Waiting Time)', fontsize=12)
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, 'convergence_curve.png')
    plt.savefig(path, dpi=150)
    plt.show()
    print(f"✅ Convergence curve saved to: {path}")


# ─── Plot 2: Execution Time Comparison ──────────────────────
def plot_execution_time(pso_time, ga_time, hybrid_time):
    """
    Bar chart comparing execution time of all 3 algorithms.
    """
    plt.figure(figsize=(8, 6))

    algorithms = ['Standalone PSO', 'Standalone GA', 'Hybrid PSO-GA']
    times      = [pso_time, ga_time, hybrid_time]
    colors     = ['#2196F3', '#F44336', '#4CAF50']

    bars = plt.bar(algorithms, times, color=colors, width=0.5, edgecolor='black')

    # Add value labels on top of bars
    for bar, t in zip(bars, times):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.5,
            f'{t:.1f}s',
            ha='center', va='bottom', fontsize=11, fontweight='bold'
        )

    plt.title('Comparison of Execution Time', fontsize=14, fontweight='bold')
    plt.xlabel('Algorithm', fontsize=12)
    plt.ylabel('Execution Time (seconds)', fontsize=12)
    plt.grid(True, axis='y', alpha=0.3)
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, 'execution_time.png')
    plt.savefig(path, dpi=150)
    plt.show()
    print(f"✅ Execution time chart saved to: {path}")


# ─── Plot 3: Box Plot of Final Fitness Values ───────────────
def plot_box(pso_curve, ga_curve, hybrid_curve):
    """
    Box plot showing consistency of each algorithm.
    Smaller box = more consistent results.
    """
    plt.figure(figsize=(8, 6))

    data   = [pso_curve, ga_curve, hybrid_curve]
    labels = ['Standalone PSO', 'Standalone GA', 'Hybrid PSO-GA']
    colors = ['#2196F3', '#F44336', '#4CAF50']

    bp = plt.boxplot(data, labels=labels, patch_artist=True, notch=False)

    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    plt.title('Box Plot of Final Fitness Values', fontsize=14, fontweight='bold')
    plt.xlabel('Algorithm', fontsize=12)
    plt.ylabel('Fitness Value (Total Vehicle Waiting Time)', fontsize=12)
    plt.grid(True, axis='y', alpha=0.3)
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, 'box_plot.png')
    plt.savefig(path, dpi=150)
    plt.show()
    print(f"✅ Box plot saved to: {path}")


# ─── Plot All ───────────────────────────────────────────────
def plot_all_results(pso_curve, ga_curve, hybrid_curve,
                     pso_time, ga_time, hybrid_time):
    """Generate all 3 plots at once."""
    print("\n📊 Generating result graphs...")
    plot_convergence(pso_curve, ga_curve, hybrid_curve)
    plot_execution_time(pso_time, ga_time, hybrid_time)
    plot_box(pso_curve, ga_curve, hybrid_curve)
    print("\n✅ All graphs generated and saved in results/ folder!")


# ─── Run Directly ───────────────────────────────────────────
if __name__ == "__main__":
    # Test with dummy data
    iterations = 20
    pso_curve    = [5000 - i * 150 + np.random.randint(-50, 50) for i in range(iterations)]
    ga_curve     = [5200 - i * 120 + np.random.randint(-80, 80) for i in range(iterations)]
    hybrid_curve = [4900 - i * 180 + np.random.randint(-30, 30) for i in range(iterations)]

    plot_all_results(
        pso_curve, ga_curve, hybrid_curve,
        pso_time=120.5, ga_time=145.2, hybrid_time=135.8
    )