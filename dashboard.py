import os
import sys
import json
import threading
from flask import Flask, render_template, jsonify

sys.path.append(os.path.dirname(__file__))

app = Flask(__name__)

RESULTS_FILE = os.path.join(os.path.dirname(__file__), 'results', 'best_solutions.json')

# ─── Global Results Storage ─────────────────────────────────
results = {
    "status"   : "idle",
    "pso"      : None,
    "ga"       : None,
    "hybrid"   : None,
    "progress" : ""
}

# ─── Load Saved Results ──────────────────────────────────────
def load_saved_results():
    """Load results from previous main.py run instantly."""
    global results
    try:
        with open(RESULTS_FILE, 'r') as f:
            saved = json.load(f)

        # Check if full results are saved
        if "pso" in saved and "curve" in saved["pso"]:
            results["pso"]      = {
                "fitness" : round(saved["pso"]["fitness"], 4),
                "curve"   : saved["pso"]["curve"],
                "time"    : round(saved["pso"]["time"], 2)
            }
            results["ga"]       = {
                "fitness" : round(saved["ga"]["fitness"], 4),
                "curve"   : saved["ga"]["curve"],
                "time"    : round(saved["ga"]["time"], 2)
            }
            results["hybrid"]   = {
                "fitness" : round(saved["hybrid"]["fitness"], 4),
                "curve"   : saved["hybrid"]["curve"],
                "time"    : round(saved["hybrid"]["time"], 2)
            }
            results["status"]   = "done"
            results["progress"] = "✅ Results loaded from previous run!"
            print("✅ Loaded saved results instantly!")
            return True
        else:
            print("⚠️  Old format detected — please run main.py first!")
            return False
    except FileNotFoundError:
        print("⚠️  No saved results found — run main.py first!")
        return False
    except Exception as e:
        print(f"⚠️  Error loading results: {e}")
        return False

# ─── Run Fresh Optimization ──────────────────────────────────
def run_optimization():
    """Run fresh optimization if no saved results."""
    global results

    from optimizer.pso    import run_pso
    from optimizer.ga     import run_ga
    from optimizer.hybrid import run_hybrid

    results["status"]   = "running"
    results["progress"] = "🐦 Running Standalone PSO..."

    pso_fitness, pso_curve, pso_time, pso_pos = run_pso()
    results["pso"] = {
        "fitness" : round(pso_fitness, 4),
        "curve"   : pso_curve,
        "time"    : round(pso_time, 2)
    }
    results["progress"] = "🧬 Running Standalone GA..."

    ga_fitness, ga_curve, ga_time, ga_pos = run_ga()
    results["ga"] = {
        "fitness" : round(ga_fitness, 4),
        "curve"   : ga_curve,
        "time"    : round(ga_time, 2)
    }
    results["progress"] = "🔀 Running Hybrid PSO-GA..."

    hybrid_fitness, hybrid_curve, hybrid_time, hybrid_pos = run_hybrid()
    results["hybrid"] = {
        "fitness" : round(hybrid_fitness, 4),
        "curve"   : hybrid_curve,
        "time"    : round(hybrid_time, 2)
    }

    # Save results
    os.makedirs("results", exist_ok=True)
    all_results = {
        "pso"    : {"fitness": pso_fitness,    "curve": pso_curve,    "time": pso_time,    "solution": pso_pos},
        "ga"     : {"fitness": ga_fitness,     "curve": ga_curve,     "time": ga_time,     "solution": ga_pos},
        "hybrid" : {"fitness": hybrid_fitness, "curve": hybrid_curve, "time": hybrid_time, "solution": hybrid_pos},
        "pso_solution"    : pso_pos,
        "ga_solution"     : ga_pos,
        "hybrid_solution" : hybrid_pos
    }
    with open(RESULTS_FILE, "w") as f:
        json.dump(all_results, f, indent=2)

    results["status"]   = "done"
    results["progress"] = "✅ Optimization Complete!"

# ─── Routes ─────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/run', methods=['POST'])
def run():
    if results["status"] == "running":
        return jsonify({"message": "Already running!"}), 400
    results["status"]  = "idle"
    results["pso"]     = None
    results["ga"]      = None
    results["hybrid"]  = None
    thread = threading.Thread(target=run_optimization)
    thread.daemon = True
    thread.start()
    return jsonify({"message": "Optimization started!"})

@app.route('/status')
def status():
    return jsonify(results)

@app.route('/load', methods=['POST'])
def load():
    """Load saved results instantly."""
    success = load_saved_results()
    if success:
        return jsonify({"message": "Results loaded!", "status": "done"})
    else:
        return jsonify({"message": "No saved results — run main.py first!"}), 404

# ─── Run App ─────────────────────────────────────────────────
if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚦 Hybrid PSO-GA Traffic Dashboard")
    print("   Open http://localhost:5000 in browser")
    print("="*50)

    # Auto-load saved results on startup
    load_saved_results()

    print("\n")
    app.run(debug=False, port=5000)