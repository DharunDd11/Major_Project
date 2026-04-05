import os
import sys
import time
import json
import numpy as np
import subprocess

sys.path.append(os.path.dirname(__file__))
sys.path.append(r"C:\Program Files (x86)\Eclipse\Sumo\tools")

import traci

# ─── Configuration ──────────────────────────────────────────
SUMO_GUI    = r"C:\Program Files (x86)\Eclipse\Sumo\bin\sumo-gui.exe"
SUMO_BINARY = r"C:\Program Files (x86)\Eclipse\Sumo\bin\sumo.exe"
SUMO_CONFIG = os.path.abspath(os.path.join(os.path.dirname(__file__), 'network', 'traffic.sumocfg'))
PORT        = 8874

# ─── Load Real Solutions ─────────────────────────────────────
try:
    with open(os.path.join(os.path.dirname(__file__), 'results', 'best_solutions.json'), 'r') as f:
        saved = json.load(f)
    PSO_SOLUTION    = saved["pso_solution"]
    GA_SOLUTION     = saved["ga_solution"]
    HYBRID_SOLUTION = saved["hybrid_solution"]
    print("✅ Loaded real solutions from optimization run!")
except:
    print("⚠️  Using default solutions")
    PSO_SOLUTION    = [45, 30, 35, 40]
    GA_SOLUTION     = [30, 30, 30, 30]
    HYBRID_SOLUTION = [50, 25, 40, 35]

# ─── Start SUMO ──────────────────────────────────────────────
def start_sumo(gui=True):
    try:
        traci.close()
    except:
        pass

    binary = SUMO_GUI if gui else SUMO_BINARY
    sumo_cmd = [
        binary,
        '-c', SUMO_CONFIG,
        '--remote-port', str(PORT),
        '--no-warnings', 'true',
        '--no-step-log', 'true',
        '--start',
        '--quit-on-end',
        '--delay', '30'
    ]

    subprocess.Popen(sumo_cmd)
    time.sleep(5)

    for attempt in range(5):
        try:
            traci.init(PORT)
            print(f"  ✅ SUMO connected! (attempt {attempt + 1})")
            return True
        except:
            print(f"  ⏳ Waiting... attempt {attempt + 1}/5")
            time.sleep(2)

    return False

# ─── Run Demo ────────────────────────────────────────────────
def run_demo(solution, name, steps=300):
    print(f"\n{'='*55}")
    print(f"  🚦 LIVE DEMO: {name}")
    print(f"  Signal Timings: {[int(s) for s in solution]}")
    print(f"{'='*55}")

    if not start_sumo(gui=True):
        print("❌ Could not connect!")
        return None

    tls_ids = list(traci.trafficlight.getIDList())
    print(f"  Traffic Lights: {tls_ids}")
    print(f"  ▶ Watch the SUMO window!\n")

    total_wait     = 0.0
    total_vehicles = 0
    max_wait       = 0.0

    for step in range(steps):
        for i, tls in enumerate(tls_ids):
            green_dur = int(np.clip(
                solution[i] if i < len(solution) else 30,
                10, 60
            ))
            cycle = green_dur * 2
            links = traci.trafficlight.getControlledLinks(tls)
            n     = max(len(links), 1)
            state = 'G' * n if step % cycle < green_dur else 'r' * n
            traci.trafficlight.setRedYellowGreenState(tls, state)

        traci.simulationStep()
        vehs = traci.vehicle.getIDList()
        for v in vehs:
            w = traci.vehicle.getWaitingTime(v)
            total_wait     += w
            total_vehicles += 1
            if w > max_wait:
                max_wait = w

        if step % 50 == 0:
            avg = total_wait / max(total_vehicles, 1)
            print(f"  Step {step:3d}/{steps} | "
                  f"Vehicles: {len(vehs):3d} | "
                  f"Avg Wait: {avg:.2f}s")

    avg_wait = total_wait / max(total_vehicles, 1)

    print(f"\n  ✅ {name} Complete!")
    print(f"  Avg Wait : {avg_wait:.4f}s")
    print(f"  Max Wait : {max_wait:.2f}s")

    try:
        traci.close()
    except:
        pass

    time.sleep(2)
    return avg_wait

# ─── Compare All 3 ───────────────────────────────────────────
def compare_all():
    print("\n🔄 Running all 3 demos one after another...")
    print("Watch each SUMO window — it closes automatically!\n")

    r1 = run_demo(PSO_SOLUTION,    "Standalone PSO")
    r2 = run_demo(GA_SOLUTION,     "Standalone GA")
    r3 = run_demo(HYBRID_SOLUTION, "Hybrid PSO-GA")

    print("\n" + "="*55)
    print("  📊 FINAL COMPARISON")
    print("="*55)
    print(f"  🐦 PSO    Avg Wait: {r1:.4f}s")
    print(f"  🧬 GA     Avg Wait: {r2:.4f}s")
    print(f"  🔀 Hybrid Avg Wait: {r3:.4f}s")

    best = min(r1, r2, r3)
    print()
    if best == r3:
        print("  🏆 Hybrid PSO-GA wins!")
    elif best == r1:
        print("  🏆 Standalone PSO wins!")
    else:
        print("  🏆 Standalone GA wins!")
    print("="*55)

# ─── Main ────────────────────────────────────────────────────
def main():
    print("\n" + "="*55)
    print("  🚦 Hybrid PSO-GA Traffic — LIVE DEMO MODE")
    print("  B.V. Raju Institute of Technology")
    print("="*55)

    print("\nWhich demo do you want to run?")
    print("  1. Standalone PSO Solution")
    print("  2. Standalone GA Solution")
    print("  3. Hybrid PSO-GA Solution  ← Best!")
    print("  4. Compare All Three")

    choice = input("\nEnter choice (1-4): ").strip()

    if choice == '1':
        run_demo(PSO_SOLUTION, "Standalone PSO")
    elif choice == '2':
        run_demo(GA_SOLUTION, "Standalone GA")
    elif choice == '3':
        run_demo(HYBRID_SOLUTION, "Hybrid PSO-GA")
    elif choice == '4':
        compare_all()
    else:
        print("Invalid choice!")

if __name__ == "__main__":
    main()