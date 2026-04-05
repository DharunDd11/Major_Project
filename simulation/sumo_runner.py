import os
import sys
import time
import traci
import subprocess
import numpy as np

# ─── SUMO Setup ────────────────────────────────────────────
SUMO_HOME   = r"C:\Program Files (x86)\Eclipse\Sumo"
SUMO_BINARY = r"C:\Program Files (x86)\Eclipse\Sumo\bin\sumo.exe"
SUMO_CONFIG = os.path.join(os.path.dirname(__file__), '..', 'network', 'traffic.sumocfg')

sys.path.append(os.path.join(SUMO_HOME, 'tools'))

PORT = 8873

# ─── Start SUMO ────────────────────────────────────────────
def start_sumo(gui=False):
    """Start SUMO simulation and connect via TraCI."""
    try:
        traci.close()
    except:
        pass

    binary = r"C:\Program Files (x86)\Eclipse\Sumo\bin\sumo-gui.exe" if gui else SUMO_BINARY

    sumo_cmd = [
        binary,
        '-c', os.path.abspath(SUMO_CONFIG),
        '--remote-port', str(PORT),
        '--no-warnings', 'true',
        '--no-step-log', 'true',
        '--start',
        '--quit-on-end'
    ]

    subprocess.Popen(
        sumo_cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    time.sleep(4)

    for attempt in range(5):
        try:
            traci.init(PORT)
            print(f"✅ SUMO connected via TraCI (attempt {attempt + 1})")
            return
        except Exception as e:
            print(f"  ⏳ Waiting for SUMO... attempt {attempt + 1}/5")
            time.sleep(2)

    raise Exception("❌ Could not connect to SUMO after 5 attempts!")

# ─── Stop SUMO ─────────────────────────────────────────────
def stop_sumo():
    """Close TraCI connection."""
    try:
        traci.close()
    except:
        pass
    time.sleep(1)

# ─── Get Traffic Light IDs ──────────────────────────────────
def get_tls_ids():
    """Return list of all traffic light IDs in simulation."""
    return list(traci.trafficlight.getIDList())

# ─── Apply Signal Timing Solution ──────────────────────────
def apply_tls_control(tls_ids, solution, step):
    """
    Manually control traffic lights using solution timing.
    solution: list of green phase durations (one per TLS)
    Alternates between Green and Red based on solution timing.
    """
    for i, tls in enumerate(tls_ids):
        # Get green duration from solution
        green_dur = int(np.clip(
            solution[i] if i < len(solution) else 30,
            10, 60
        ))
        cycle = green_dur * 2  # full cycle = green + red

        # Get number of links this TLS controls
        links = traci.trafficlight.getControlledLinks(tls)
        n = max(len(links), 1)

        # Alternate Green/Red based on step
        if step % cycle < green_dur:
            state = 'G' * n
        else:
            state = 'r' * n

        traci.trafficlight.setRedYellowGreenState(tls, state)

# ─── Fitness Evaluation ─────────────────────────────────────
def evaluate_fitness(solution, tls_ids, warmup=50, steps=300):
    """
    Evaluate how good a signal timing solution is.
    Returns average vehicle waiting time (lower = better).
    """
    # ── Warmup: let vehicles spawn ──
    for step in range(warmup):
        apply_tls_control(tls_ids, solution, step)
        traci.simulationStep()

    # ── Measurement phase ──
    total_wait    = 0.0
    total_vehicles = 0

    for step in range(steps):
        apply_tls_control(tls_ids, solution, warmup + step)
        traci.simulationStep()

        vehicles = traci.vehicle.getIDList()
        for veh in vehicles:
            wait = traci.vehicle.getWaitingTime(veh)
            total_wait    += wait
            total_vehicles += 1

    if total_vehicles == 0:
        print("  ⚠️  No vehicles detected!")
        return 9999.0

    avg_wait = total_wait / total_vehicles
    return avg_wait

# ─── Full Simulation Run ────────────────────────────────────
def run_simulation(solution, gui=False):
    """
    Run a complete simulation with a given signal timing solution.
    Returns the average waiting time (fitness value).
    """
    start_sumo(gui=gui)
    try:
        tls_ids = get_tls_ids()
        if len(tls_ids) == 0:
            print("⚠️  No traffic lights found!")
            stop_sumo()
            return 9999.0

        fitness = evaluate_fitness(solution, tls_ids)
        return fitness

    except Exception as e:
        print(f"⚠️  Simulation error: {e}")
        return 9999.0
    finally:
        stop_sumo()

# ─── Test Connection ────────────────────────────────────────
if __name__ == "__main__":
    print("Testing SUMO connection...")
    test_solution = [30, 30, 30, 30]
    fitness = run_simulation(test_solution, gui=False)
    print(f"✅ Test complete! Avg waiting time: {fitness:.4f}s")