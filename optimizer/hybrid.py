import numpy as np
import time
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from simulation.sumo_runner import run_simulation

N_PARTICLES    = 10
N_ITERATIONS   = 20
W              = 0.5
C1             = 1.5
C2             = 1.5
GA_INTERVAL    = 5
MUTATION_RATE  = 0.1
CROSSOVER_RATE = 0.8
BOUNDS         = (25, 60)
N_DIMENSIONS   = 4

def tournament_selection(population, fitness_vals, k=3):
    idx  = np.random.choice(len(population), k, replace=False)
    best = idx[np.argmin(fitness_vals[idx])]
    return population[best].copy()

def crossover(parent1, parent2):
    if np.random.rand() < CROSSOVER_RATE and len(parent1) > 1:
        pt = np.random.randint(1, len(parent1))
        c1 = np.concatenate([parent1[:pt], parent2[pt:]])
        c2 = np.concatenate([parent2[:pt], parent1[pt:]])
    else:
        c1, c2 = parent1.copy(), parent2.copy()
    return c1, c2

def mutate(chromosome):
    mutated = chromosome.copy()
    for i in range(len(mutated)):
        if np.random.rand() < MUTATION_RATE:
            mutated[i] += np.random.normal(0, 5)
    return np.clip(mutated, BOUNDS[0], BOUNDS[1])

def apply_ga_operators(particles, fitness_vals):
    n          = len(particles)
    new_particles = particles.copy()
    sorted_idx = np.argsort(fitness_vals)
    worst_idx  = sorted_idx[n // 2:]
    offspring  = []

    while len(offspring) < len(worst_idx):
        p1     = tournament_selection(particles, fitness_vals)
        p2     = tournament_selection(particles, fitness_vals)
        c1, c2 = crossover(p1, p2)
        c1     = mutate(c1)
        c2     = mutate(c2)
        offspring.append(c1)
        if len(offspring) < len(worst_idx):
            offspring.append(c2)

    for i, idx in enumerate(worst_idx):
        new_particles[idx] = offspring[i]

    return new_particles

def run_hybrid():
    print("\n" + "="*50)
    print("🔀 Running Hybrid PSO-GA...")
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
        print(f"  Hybrid Iteration {iteration + 1}/{N_ITERATIONS} | Best Fitness: {gbest_fitness:.2f}")

        fitness_vals = np.array([
            run_simulation(p, gui=False) for p in particles
        ])

        for i in range(N_PARTICLES):
            if fitness_vals[i] < pbest_fitness[i]:
                pbest_fitness[i]   = fitness_vals[i]
                pbest_positions[i] = particles[i].copy()
            if fitness_vals[i] < gbest_fitness:
                gbest_fitness  = fitness_vals[i]
                gbest_position = particles[i].copy()

        r1 = np.random.rand(N_PARTICLES, N_DIMENSIONS)
        r2 = np.random.rand(N_PARTICLES, N_DIMENSIONS)
        velocities = (W  * velocities
                    + C1 * r1 * (pbest_positions - particles)
                    + C2 * r2 * (gbest_position  - particles))
        particles = np.clip(particles + velocities, BOUNDS[0], BOUNDS[1])

        if (iteration + 1) % GA_INTERVAL == 0:
            print(f"    🧬 Applying GA operators at iteration {iteration + 1}...")
            particles    = apply_ga_operators(particles, fitness_vals)
            particles[0] = gbest_position.copy()

        convergence_curve.append(gbest_fitness)

    execution_time = time.time() - start_time

    print(f"\n✅ Hybrid PSO-GA Complete!")
    print(f"   Best Signal Timing : {gbest_position}")
    print(f"   Best Fitness       : {gbest_fitness:.2f}")
    print(f"   Execution Time     : {execution_time:.2f}s")

    return gbest_fitness, convergence_curve, execution_time, gbest_position.tolist()

if __name__ == "__main__":
    best_fitness, curve, exec_time, pos = run_hybrid()