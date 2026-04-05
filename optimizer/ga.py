import numpy as np
import time
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from simulation.sumo_runner import run_simulation

N_POPULATION   = 10
N_ITERATIONS   = 20
MUTATION_RATE  = 0.1
CROSSOVER_RATE = 0.8
BOUNDS         = (25, 60)
N_DIMENSIONS   = 4

def tournament_selection(population, fitness_vals, k=3):
    selected_idx = np.random.choice(len(population), k, replace=False)
    best_idx     = selected_idx[np.argmin(fitness_vals[selected_idx])]
    return population[best_idx].copy()

def crossover(parent1, parent2):
    if np.random.rand() < CROSSOVER_RATE and len(parent1) > 1:
        point  = np.random.randint(1, len(parent1))
        child1 = np.concatenate([parent1[:point], parent2[point:]])
        child2 = np.concatenate([parent2[:point], parent1[point:]])
    else:
        child1, child2 = parent1.copy(), parent2.copy()
    return child1, child2

def mutate(chromosome):
    mutated = chromosome.copy()
    for i in range(len(mutated)):
        if np.random.rand() < MUTATION_RATE:
            mutated[i] += np.random.normal(0, 5)
    return np.clip(mutated, BOUNDS[0], BOUNDS[1])

def run_ga():
    print("\n" + "="*50)
    print("🧬 Running Standalone GA...")
    print("="*50)

    start_time = time.time()

    population      = np.random.uniform(BOUNDS[0], BOUNDS[1], (N_POPULATION, N_DIMENSIONS))
    best_fitness    = np.inf
    best_chromosome = population[0].copy()
    convergence_curve = []

    for generation in range(N_ITERATIONS):
        fitness_vals = np.array([
            run_simulation(chrom, gui=False) for chrom in population
        ])

        gen_best_idx = np.argmin(fitness_vals)
        if fitness_vals[gen_best_idx] < best_fitness:
            best_fitness    = fitness_vals[gen_best_idx]
            best_chromosome = population[gen_best_idx].copy()

        print(f"  GA Generation {generation + 1}/{N_ITERATIONS} | Best Fitness: {best_fitness:.2f}")

        new_population = [best_chromosome.copy()]
        while len(new_population) < N_POPULATION:
            parent1        = tournament_selection(population, fitness_vals)
            parent2        = tournament_selection(population, fitness_vals)
            child1, child2 = crossover(parent1, parent2)
            child1         = mutate(child1)
            child2         = mutate(child2)
            new_population.append(child1)
            if len(new_population) < N_POPULATION:
                new_population.append(child2)

        population = np.array(new_population)
        convergence_curve.append(best_fitness)

    execution_time = time.time() - start_time

    print(f"\n✅ GA Complete!")
    print(f"   Best Signal Timing : {best_chromosome}")
    print(f"   Best Fitness       : {best_fitness:.2f}")
    print(f"   Execution Time     : {execution_time:.2f}s")

    return best_fitness, convergence_curve, execution_time, best_chromosome.tolist()

if __name__ == "__main__":
    best_fitness, curve, exec_time, pos = run_ga()