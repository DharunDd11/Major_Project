import numpy as np
import time
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from simulation.sumo_runner import run_simulation

N_PARTICLES  = 10
N_ITERATIONS = 20
W            = 0.5
C1           = 1.5
C2           = 1.5
BOUNDS       = (25, 60)
N_DIMENSIONS = 4

def run_pso():
    print("\n" + "="*50)
    print("🐦 Running Standalone PSO...")
    print("="*50)

    start_time = time.time()

    particles       = np.random.uniform(BOUNDS[0], BOUNDS[1], (N_PARTICLES, N_DIMENSIONS))
    velocities      = np.zeros((N_PARTICLES, N_DIMENSIONS))
    pbest_positions = particles.copy()
    pbest_fitness   = np.full(N_PARTICLES, np.inf)
    gbest_position  = particles[0].copy()
    gbest_fitness   = np.inf
    convergence_curve = []

    for iteration in range(N_ITERATIONS):
        print(f"  PSO Iteration {iteration + 1}/{N_ITERATIONS} | Best Fitness: {gbest_fitness:.2f}")

        for i in range(N_PARTICLES):
            fitness = run_simulation(particles[i], gui=False)
            if fitness < pbest_fitness[i]:
                pbest_fitness[i]   = fitness
                pbest_positions[i] = particles[i].copy()
            if fitness < gbest_fitness:
                gbest_fitness  = fitness
                gbest_position = particles[i].copy()

        r1 = np.random.rand(N_PARTICLES, N_DIMENSIONS)
        r2 = np.random.rand(N_PARTICLES, N_DIMENSIONS)
        velocities = (W * velocities
                      + C1 * r1 * (pbest_positions - particles)
                      + C2 * r2 * (gbest_position  - particles))
        particles = np.clip(particles + velocities, BOUNDS[0], BOUNDS[1])
        convergence_curve.append(gbest_fitness)

    execution_time = time.time() - start_time

    print(f"\n✅ PSO Complete!")
    print(f"   Best Signal Timing : {gbest_position}")
    print(f"   Best Fitness       : {gbest_fitness:.2f}")
    print(f"   Execution Time     : {execution_time:.2f}s")

    return gbest_fitness, convergence_curve, execution_time, gbest_position.tolist()

if __name__ == "__main__":
    best_fitness, curve, exec_time, pos = run_pso()